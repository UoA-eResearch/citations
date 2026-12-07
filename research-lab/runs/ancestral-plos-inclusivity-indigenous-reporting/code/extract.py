"""JATS to classifier texts and deterministic fields (plan 2.3).

  venv/bin/python -I code/extract.py [--pilot]   -> data/extract/<PMCID>.json (texts; git-ignored)
                                                   results/tables/articles[_pilot].tsv (ids and fields only, no text)

Journal identity and dates are masked in both texts. Supplementary-material elements and any sentence naming the
questionnaire are removed. The questionnaire flag and the affiliation flag are computed from the unmasked JATS.
"""
import gzip
import json
import re
import sys
from pathlib import Path

from lxml import etree

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"
TAB = RUN / "results" / "tables"

METHOD_RE = re.compile(r"method|material|participant|setting|design|procedure|\bdata\b|sampl|recruit|ethic", re.I)
OUTCOME_SEC_RE = re.compile(r"ethic|declaration|approval|consent|acknowledg|funding|contribution|statement|\bnote|"
                            r"positionality|reflexiv|governance", re.I)
KEY_RE = re.compile(r"ethic|approv|consent|permission|endorse|council|elder|community|governance|partner|consult|"
                    r"\biwi\b|\bhap[uū]\b|tribal|tribe|\bIRB\b|committee|protocol|sovereignty|\bCARE\b|\bOCAP|"
                    r"indigenous|aboriginal|m[aā]ori|first nations|inuit|m[eé]tis", re.I)
STRONG_RE = re.compile(r"ethic|approv|consent|permission|endorse|council|elder|governance|partner|consult|\bIRB\b|"
                       r"committee|protocol|sovereignty|\bCARE\b|\bOCAP|\biwi\b|\bhap[uū]\b|tribal", re.I)
QUEST_RE = re.compile(r"inclusivity[\s-]+in[\s-]+global[\s-]+(research|health)|plos questionnaire on inclusivity", re.I)
AFF_RE = re.compile(r"aboriginal|torres strait|indigenous|first nations|\binuit|m[eé]tis|m[aā]ori|\biwi\b|tribal|"
                    r"\btribe|native american|s[aá]mi\b|native hawaiian|community[\s-]+controlled", re.I)
MASK = [r"Public Library of Science", r"(?:PLoS|PLOS|Plos) (?:ONE|One|Medicine|Biology|Neglected Tropical Diseases|Global Public Health)", r"PLoS|PLOS|Plos", r"BioMed Central", r"\bBMC\b", r"British Medical Journal",
        r"\bBMJ\b", r"\bMDPI\b", r"\bIJERPH\b", r"International Journal of Environmental Research and Public Health",
        r"Frontiers Media", r"Frontiers in Public Health", r"\bFrontiers\b", r"Springer Nature", r"Springer",
        r"Scientific Reports", r"Nature Portfolio", r"International Journal for Equity in Health",
        r"BMC Health Services Research",
        r"\b10\.\d{4,9}/\S+", r"https?://\S+|www\.\S+", r"\b(19|20)\d{2}-\d{2}-\d{2}\b"]
MASK_RE = re.compile("|".join(f"(?:{m})" for m in MASK))
SKIP_SEC_RE = re.compile(r"publisher.?s note|supplementary|supporting information|additional file", re.I)


def txt(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def mask(s):
    s = " ".join(x for x in re.split(r"(?<=[.!?])\s+", s) if not QUEST_RE.search(x))
    return MASK_RE.sub("[MASKED]", s)


def strip_supp(root):
    for el in root.iter("{*}supplementary-material", "supplementary-material"):
        el.getparent().remove(el)


def sec_paras(sec, path):
    """Yield (section path, paragraph text) for a <sec>, recursing into subsections."""
    title = txt(sec.find("title"))
    stype = sec.get("sec-type", "")
    p2 = path + [f"{title} {stype}".strip()]
    for ch in sec:
        tag = etree.QName(ch).localname if isinstance(ch.tag, str) else ""
        if tag == "sec":
            yield from sec_paras(ch, p2)
        elif tag in ("p", "list", "disp-quote", "boxed-text", "statement"):
            yield p2, txt(ch)


def parse(xml):
    root = etree.fromstring(xml, parser=etree.XMLParser(recover=True, huge_tree=True))
    art = root if etree.QName(root).localname == "article" else root.find(".//{*}article")
    if art is None:
        art = root
    atype = art.get("article-type", "")
    meta = art.find(".//{*}article-meta")
    title = txt(meta.find(".//{*}article-title")) if meta is not None else ""
    supp_text = " ".join(txt(s) for s in art.iter("{*}supplementary-material"))
    full_unmasked = txt(art)
    quest = bool(QUEST_RE.search(supp_text) or QUEST_RE.search(full_unmasked))
    affs = [txt(a) for a in art.iter("{*}aff")]
    indig_aff = any(AFF_RE.search(a) for a in affs)
    strip_supp(art)
    abstract = " ".join(txt(a) for a in (meta.findall(".//{*}abstract") if meta is not None else []))
    kw = "; ".join(txt(k) for k in (meta.findall(".//{*}kwd") if meta is not None else []))
    body = art.find("{*}body")
    paras = []
    if body is not None:
        for ch in body:
            tag = etree.QName(ch).localname if isinstance(ch.tag, str) else ""
            if tag == "sec":
                paras += list(sec_paras(ch, []))
            elif tag == "p":
                paras.append(([""], txt(ch)))
    back_paras = []
    back = art.find("{*}back")
    if back is not None:
        for ch in back:
            tag = etree.QName(ch).localname if isinstance(ch.tag, str) else ""
            if tag in ("ref-list",):
                continue
            head = txt(ch.find("{*}title")) or tag
            if SKIP_SEC_RE.search(head):
                continue
            for p in ch.iter("{*}p"):
                back_paras.append(([head], txt(p)))
    return {"article_type": atype, "title": title, "abstract": abstract, "keywords": kw, "paras": paras,
            "back": back_paras, "questionnaire": quest, "indig_aff": indig_aff, "n_affs": len(affs)}


def words(s):
    return len(s.split())


def build_texts(a):
    meth = [t for path, t in a["paras"] if any(METHOD_RE.search(x) for x in path)]
    elig = [f"Title: {a['title']}", f"Abstract: {a['abstract']}", f"Keywords: {a['keywords']}", "Methods:"]
    budget, mtxt = 1500, []
    for t in meth:
        if budget <= 0:
            break
        w = t.split()[:budget]
        mtxt.append(" ".join(w)); budget -= len(w)
    elig_text = mask("\n".join(elig + mtxt))
    seen, order = set(), []
    for path, t in a["paras"]:                                         # 1. ethics-type sections in the body
        if any(OUTCOME_SEC_RE.search(x) for x in path):
            order.append(t)
    for path, t in a["back"]:                                          # 2. back matter
        order.append(f"[{path[0]}] {t}")
    for path, t in a["paras"]:                                         # 3. approval-type keyword paragraphs
        if STRONG_RE.search(t):
            order.append(t)
    for t in meth:                                                     # 4. remaining methods paragraphs
        order.append(t)
    for path, t in a["paras"]:                                         # 5. other keyword paragraphs
        if KEY_RE.search(t):
            order.append(t)
    out, n = [], 0
    truncated = False
    for t in order:
        if t in seen or not t:
            continue
        seen.add(t)
        w = words(t)
        if n + w > 6000:
            truncated = True
            rest = 6000 - n
            if rest > 0:
                out.append(" ".join(t.split()[:rest]))
            break
        out.append(t); n += w
    return elig_text, mask("\n\n".join(out)), truncated


def main():
    pilot = "--pilot" in sys.argv
    cand = DATA / ("pilot_candidates.tsv" if pilot else "candidates.tsv")
    lines = cand.read_text(encoding="utf-8").splitlines()
    cols = lines[0].split("\t")
    rows = [dict(zip(cols, l.split("\t"))) for l in lines[1:]]
    (DATA / "extract").mkdir(parents=True, exist_ok=True)
    out_rows = []
    for r in rows:
        f = DATA / "jats" / f"{r['pmcid']}.xml.gz"
        if not f.exists():
            out_rows.append({**r, "status": "no_jats"}); continue
        try:
            a = parse(gzip.decompress(f.read_bytes()))
        except Exception as e:  # noqa: BLE001
            out_rows.append({**r, "status": f"parse_error {type(e).__name__}"}); continue
        protocol = bool(re.search(r"\bprotocol\b", a["title"], re.I))
        status = "ok" if a["article_type"] == "research-article" and not protocol else (
            "protocol" if protocol else f"type:{a['article_type'] or 'none'}")
        e_text, o_text, trunc = build_texts(a)
        (DATA / "extract" / f"{r['pmcid']}.json").write_text(json.dumps(
            {"pmcid": r["pmcid"], "eligibility_text": e_text, "outcome_text": o_text}))
        out_rows.append({**r, "status": status, "article_type": a["article_type"], "questionnaire": int(a["questionnaire"]),
                         "indig_aff": int(a["indig_aff"]), "outcome_words": words(o_text), "truncated": int(trunc)})
    oc = ["pmcid", "journal", "group", "year", "status", "article_type", "questionnaire", "indig_aff", "outcome_words",
          "truncated"]
    TAB.mkdir(parents=True, exist_ok=True)
    with open(TAB / ("articles_pilot.tsv" if pilot else "articles.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join(oc) + "\n")
        for r in out_rows:
            fh.write("\t".join(str(r.get(c, "")) for c in oc) + "\n")
    from collections import Counter
    print(Counter(r["status"] for r in out_rows))


if __name__ == "__main__":
    main()
