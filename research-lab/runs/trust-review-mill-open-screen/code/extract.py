"""Report and article records from the three corpora (plan sections 1-2). Reads no notice and no outcome.

  python3 -I code/extract.py plos [--sample 0.02]   -> data/reports_plos.jsonl.gz, data/articles_plos.tsv
  python3 -I code/extract.py f1000                  -> data/reports_f1000.jsonl.gz, data/articles_f1000.tsv
  python3 -I code/extract.py elife                  -> data/reports_elife.jsonl.gz, data/articles_elife.tsv
  (--sample writes *_pilot files: the 2% pilot of plan section 6, seed 20261206)

A report is one reviewer's free text in one round. Reports keep their raw text (tags stripped); cleaning is done in
clean.py. Signed reviewer names stay in data/ (git-ignored) and are used only for S5. Counts per segmentation method
are written to results/tables/extract_<corpus>.json for G2.
"""
import csv
import gzip
import hashlib
import html
import json
import random
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from datetime import date
from multiprocessing import Pool
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
ZIP = Path("/mnt/citations/research-lab/runs/trust-plos-reviewer-verdicts-predict-amendments/data/raw/allofplos.zip")
ZIP_SHA = "431fb8d5e3706cab777cc7171872f2a389a713874a7144b2a1710fd9bed36f53"
START, END = date(2019, 5, 1), date(2025, 12, 31)


def text_of(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def author_key(surname, given):
    sur = re.sub(r"[^a-z]", "", fold(surname).lower())
    ini = re.sub(r"[^a-z]", "", fold(given).lower())[:1]
    return f"{sur}_{ini}" if sur else ""


def xml_authors(main):
    keys = []
    for c in re.findall(r'<contrib contrib-type="author"[^>]*>(.*?)</contrib>', main, re.S):
        sur = re.search(r"<surname>(.*?)</surname>", c, re.S)
        giv = re.search(r"<given-names>(.*?)</given-names>", c, re.S)
        if sur:
            k = author_key(text_of(sur.group(1)), text_of(giv.group(1)) if giv else "")
            if k:
                keys.append(k)
    return sorted(set(keys))


def _date(seg, tag):
    m = re.search(tag + r'.*?(?:<day>(\d+)</day>\s*)?<month>(\d+)</month>\s*<year>(\d+)</year>', seg, re.S)
    if not m:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1) or 1))
    except ValueError:
        return None


# ---------------------------------------------------------------- PLOS
_z = None
REV = re.compile(r"Reviewer\s*#\s*(\d+)\s*:")
HEAD_A = re.compile(r"Review Comments to the Author")
END_A = re.compile(r"PLOS authors have the option to publish|Do you want your identity to be public"
                   # D3: PLOS Medicine / PLOS Biology letters end the reviewer section differently
                   r"|Any attachments provided with reviews can be seen|Requests from (?:the )?[Ee]ditors?\s*:"
                   r"|To submit your revised manuscript|(?:General )?[Ee]ditorial requests\s*:")
IDENT = re.compile(r"Do you want your identity to be public for this peer review\?(.*?)(?:\[NOTE|\*{5,}\s*\[|$)", re.S)
INSTR = re.compile(r"^\s*Please use the space provided to explain your answers.*?20,000 characters\)\s*", re.S)


def _init():
    global _z
    _z = zipfile.ZipFile(ZIP)


def letter_order(title):
    if re.search(r"Author response|Response to (?:Decision|Reviewers)", title, re.I):
        return None   # the authors' replies quote the reviewers; they are not reports
    m = re.search(r"Decision Letter\s*(\d+)", title, re.I)
    if m:
        return int(m.group(1))
    if re.search(r"Acceptance letter", title, re.I):
        return 10_000
    return None


def split_reviewers(block):
    """{reviewer number: text} from a block containing 'Reviewer #n:' labels; separators stripped."""
    out = {}
    marks = list(REV.finditer(block))
    for m, nxt in zip(marks, marks[1:] + [None]):
        seg = block[m.end(): nxt.start() if nxt else len(block)]
        seg = re.sub(r"\*{5,}", " ", seg).strip()
        n = int(m.group(1))
        if seg:
            out[n] = (out.get(n, "") + " " + seg).strip()
    return out


START_RE = re.compile(r"Reviewer'?s'? Responses to Questions|Reviewers'? ?comments\s*:|Comments to the Authors?\b"
                      r"|Comments from (?:the )?reviewers?\s*:|(?-i:REVIEWS\s*:)", re.I)   # last two: D3
ANSWER_ONLY = re.compile(r"^\(?(Yes|No|Partly|I Don't Know|N/?A|No Response|None)\)?\.?$", re.I)


def plos_letter(txt):
    """(method, {reviewer: text}, {reviewer: signed name}) for one letter's plain text.

    The reviewer section starts at the first of "Reviewer's Responses to Questions", "Reviewers' comments:" or
    "Comments to the Author(s)", and ends at the identity question. Inside it, each "Reviewer #n:" segment runs to
    the next label or the next ***** separator, whichever comes first; text after a separator is the next question's
    prompt, not the reviewer's. One-word questionnaire answers are dropped, and a reviewer's remaining segments are
    joined in order (D1: generalises plan section 1 to the PLOS journals whose letters have several question
    sections).
    """
    names = {}
    im = IDENT.search(txt)
    if im:
        for n, ans in split_reviewers(im.group(1)).items():
            m = re.match(r"Yes\s*:\s*(.+)", ans)
            if m:
                names[n] = m.group(1).strip()[:120]
    st = START_RE.search(txt)
    if not st:
        return "none", {}, names
    e = END_A.search(txt, st.end())
    block = txt[st.end(): e.start() if e else len(txt)]
    marks = list(REV.finditer(block))
    out = {}
    for m, nxt in zip(marks, marks[1:] + [None]):
        seg = block[m.end(): nxt.start() if nxt else len(block)]
        seg = re.split(r"\*{5,}", seg)[0].strip()
        if not seg or ANSWER_ONLY.match(seg):
            continue
        out.setdefault(int(m.group(1)), []).append(seg)
    if not out:
        return "answers_only" if marks else "none", {}, names
    return ("structured" if HEAD_A.search(block) else "sections"), {n: " ".join(v) for n, v in out.items()}, names


def plos_parse(name):
    raw = _z.read(name)
    if b'article-type="research-article"' not in raw[:3000]:
        return None
    x = raw.decode("utf-8", "replace")
    cut = x.find("<sub-article")
    main = x if cut < 0 else x[:cut]
    pub = _date(main, r'<pub-date pub-type="epub">')
    if pub is None or not (START <= pub <= END):
        return None
    doi = re.search(r'<article-id pub-id-type="doi">([^<]+)</article-id>', main)
    jr = re.search(r'<journal-id journal-id-type="pmc">([^<]+)</journal-id>', main)
    if not doi:
        return None
    doi = doi.group(1).strip().lower()
    art = dict(article_id=doi, corpus="plos", venue=jr.group(1).strip() if jr else "", pub_date=pub.isoformat(),
               authors=";".join(xml_authors(main)), has_history=0, country="", subjects="")
    # corresponding-author country and top-level subjects: the same rules as the PLOS study's parse_exposure.py
    cor = re.search(r'<contrib contrib-type="author"[^>]*corresp="yes"[^>]*>(.*?)</contrib>', main, re.S)
    who = cor or re.search(r'<contrib contrib-type="author"[^>]*>(.*?)</contrib>', main, re.S)
    if who:
        aff = re.search(r'<xref ref-type="aff" rid="([^"]+)"', who.group(1))
        if aff:
            am = re.search(r'<aff id="' + re.escape(aff.group(1)) + r'"[^>]*>(.*?)</aff>', main, re.S)
            if am:
                line = text_of(re.sub(r"<label>.*?</label>", "", am.group(1))).strip().rstrip(".")
                art["country"] = line.rsplit(",", 1)[-1].strip()
    art["subjects"] = "|".join(sorted(set(re.findall(
        r'<subj-group subj-group-type="Discipline-v3">\s*<subject>([^<]+)</subject>', main))))
    reports, methods = [], Counter()
    if cut >= 0 and "aggregated-review-documents" in x[cut:]:
        art["has_history"] = 1
        starts = [m.start() for m in re.finditer(r"<sub-article", x)] + [len(x)]
        for s, e in zip(starts, starts[1:]):
            seg = x[s:e]
            t = re.search(r'article-type="([^"]+)"', seg[:300])
            if not t or t.group(1) == "author-comment":
                continue
            title = re.search(r"<article-title>(.*?)</article-title>", seg, re.S)
            o = letter_order(text_of(title.group(1)) if title else "")
            if o is None:
                continue
            method, revs, names = plos_letter(text_of(seg))
            methods[method] += 1
            for n, body in revs.items():
                reports.append(dict(report_id=f"plos:{doi}:{o}:{n}", corpus="plos", venue=art["venue"],
                                    article_id=doi, pub_date=art["pub_date"], round=o, reviewer=str(n),
                                    signed_name=names.get(n, ""), method=method, text=body))
    return art, reports, dict(methods)


def run_plos(sample):
    h = hashlib.sha256()
    with open(ZIP, "rb") as fz:
        for chunk in iter(lambda: fz.read(1 << 24), b""):
            h.update(chunk)
    if h.hexdigest() != ZIP_SHA:
        sys.exit("allofplos.zip SHA-256 mismatch")
    names = [n for n in zipfile.ZipFile(ZIP).namelist() if n.endswith(".xml")]
    suffix = ""
    if sample:
        random.Random(20261206).shuffle(names)
        names, suffix = names[: int(len(names) * sample)], "_pilot"
    arts, n_rep, meth = [], 0, Counter()
    with Pool(30, initializer=_init) as pool, gzip.open(DATA / f"reports_plos{suffix}.jsonl.gz", "wt") as fh:
        for r in pool.imap_unordered(plos_parse, names, chunksize=200):
            if r is None:
                continue
            art, reps, m = r
            arts.append(art)
            meth.update(m)
            for rep in reps:
                fh.write(json.dumps(rep, ensure_ascii=False) + "\n")
            n_rep += len(reps)
    write_articles(arts, f"articles_plos{suffix}.tsv")
    summary = {"xml_files_read": len(names), "articles_in_window": len(arts),
               "with_history": sum(a["has_history"] for a in arts), "reports": n_rep,
               "letters_by_method": dict(meth)}
    (TAB / f"extract_plos{suffix}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


def write_articles(arts, fname):
    with open(DATA / fname, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["article_id", "corpus", "venue", "pub_date", "authors", "has_history",
                                           "country", "subjects"],
                           delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for a in sorted(arts, key=lambda a: a["article_id"]):
            w.writerow(a)


# ---------------------------------------------------------------- F1000
F1000_DROP = re.compile(r"Reviewer Expertise\s*:.*$|(?:I|We) confirm that (?:I|we) ha(?:ve|s) read this submission.*$",
                        re.S | re.I)


def f1000_body(body):
    """Report text without the trailing questionnaire: paragraphs up to "Reviewer Expertise" / "I confirm", then the
    trailing run of (question containing "?", answer of at most 12 words) paragraph pairs is removed, whatever the
    article type's question set (D2)."""
    ps = [text_of(p) for p in re.findall(r"<p>(.*?)</p>", body, re.S)]
    if not ps:
        return text_of(body)
    for k, p in enumerate(ps):
        if re.match(r"(Reviewer Expertise|(?:I|We) confirm that)", p):
            ps = ps[:k]
            break
    ps = [p for p in ps if p]
    while len(ps) >= 2 and "?" in ps[-2] and len(ps[-1].split()) <= 12:
        ps = ps[:-2]
    return " ".join(ps)


def run_f1000():
    rows = {r["doi"]: r for r in csv.DictReader(open(DATA / "f1000" / "versions.tsv"), delimiter="\t")}
    arts, seen, n_rep, missing = {}, set(), 0, 0
    with gzip.open(DATA / "reports_f1000.jsonl.gz", "wt") as fh:
        for doi, r in sorted(rows.items()):
            p = DATA / "f1000" / "xml" / (doi.replace("/", "_") + ".xml.gz")
            if not p.exists():
                missing += 1
                continue
            x = gzip.decompress(p.read_bytes()).decode("utf-8", "replace")
            base = re.sub(r"\.v?\d+$", "", doi)   # 10.12688/f1000research.12345.2 and old-style ...1-62.v2
            cut = x.find("<sub-article")
            main = x if cut < 0 else x[:cut]
            a = arts.setdefault(base, dict(article_id=base, corpus="f1000", venue=r["venue"], pub_date=r["published"],
                                           authors=set(), has_history=0))
            a["authors"].update(xml_authors(main))
            a["pub_date"] = min(a["pub_date"], r["published"]) if a["pub_date"] else r["published"]
            for m in re.finditer(r'<sub-article article-type="reviewer-report" id="([^"]+)">(.*?)</sub-article>',
                                 x, re.S):
                rid, seg = m.group(1), m.group(2)
                if (base, rid) in seen:
                    continue
                seen.add((base, rid))
                a["has_history"] = 1
                ver = re.search(r"Reviewer response for version\s*(\d+)", seg)
                body = re.search(r"<body>(.*?)</body>", seg, re.S)
                txt = F1000_DROP.sub("", f1000_body(body.group(1)) if body else "").strip()
                names = [text_of(n) for n in re.findall(r"<name>(.*?)</name>", seg, re.S)]
                d = _date(seg, r"<pub-date") or _date(seg, r"<date")
                fh.write(json.dumps(dict(report_id=f"f1000:{base}:{rid}", corpus="f1000", venue=r["venue"],
                                         article_id=base, pub_date=d.isoformat() if d else r["published"],
                                         round=int(ver.group(1)) if ver else 0, reviewer=rid,
                                         signed_name="; ".join(names)[:200], method="xml", text=txt),
                                    ensure_ascii=False) + "\n")
                n_rep += 1
    for a in arts.values():
        a["authors"] = ";".join(sorted(a["authors"]))
    write_articles(arts.values(), "articles_f1000.tsv")
    summary = {"versions_listed": len(rows), "versions_missing_xml": missing, "articles": len(arts),
               "with_reports": sum(a["has_history"] for a in arts.values()), "reports": n_rep}
    (TAB / "extract_f1000.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


# ---------------------------------------------------------------- eLife
def run_elife():
    rows = list(csv.DictReader(open(DATA / "elife" / "list.tsv"), delimiter="\t"))
    arts, seen, n_rep, missing = {}, set(), 0, 0
    with gzip.open(DATA / "reports_elife.jsonl.gz", "wt") as fh:
        for r in rows:
            for v in range(1, int(r["latest_version"]) + 1):
                p = DATA / "elife" / "json" / f"{r['id']}v{v}.json.gz"
                if not p.exists():
                    missing += 1
                    continue
                d = json.loads(gzip.decompress(p.read_bytes()))["article"]
                a = arts.setdefault(r["id"], dict(article_id=f"elife:{r['id']}", corpus="elife", venue="eLife",
                                                  pub_date=r["published"], authors=set(), has_history=0))
                for au in (d.get("article") or {}).get("authors") or []:
                    fam, giv = " ".join(au.get("familyNames") or []), " ".join(au.get("givenNames") or [])
                    k = author_key(fam, giv)
                    if k:
                        a["authors"].add(k)
                for rv in (d.get("peerReview") or {}).get("reviews") or []:
                    if rv.get("reviewType") != "review-article":
                        continue
                    key = rv.get("doi") or f"{r['id']}v{v}:{len(seen)}"
                    if key in seen:
                        continue
                    seen.add(key)
                    a["has_history"] = 1
                    txt = text_of(rv.get("text") or "")
                    txt = re.sub(r"^Reviewer\s*#\s*\d+\s*\(Public [Rr]eview\)\s*:\s*", "", txt)
                    names = [p.get("name", "") for p in rv.get("participants") or [] if p.get("name") != "anonymous"]
                    fh.write(json.dumps(dict(report_id=f"elife:{key}", corpus="elife", venue="eLife",
                                             article_id=f"elife:{r['id']}", pub_date=(rv.get("date") or "")[:10],
                                             round=v, reviewer=key, signed_name="; ".join(names)[:200],
                                             method="json", text=txt), ensure_ascii=False) + "\n")
                    n_rep += 1
    for a in arts.values():
        a["authors"] = ";".join(sorted(a["authors"]))
    write_articles(arts.values(), "articles_elife.tsv")
    summary = {"preprints_listed": len(rows), "versions_missing_json": missing, "articles": len(arts),
               "with_reports": sum(a["has_history"] for a in arts.values()), "reports": n_rep}
    (TAB / "extract_elife.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


if __name__ == "__main__":
    TAB.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1]
    if which == "plos":
        run_plos(float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--sample" else 0.0)
    elif which == "f1000":
        run_f1000()
    elif which == "elife":
        run_elife()
