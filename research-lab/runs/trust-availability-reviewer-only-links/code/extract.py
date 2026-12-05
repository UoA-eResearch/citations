"""Extract repository pointers from full-text XML and classify their form (plan section 0).

  python3 -I code/extract.py [main|pilot]
    -> data/pointers_private.tsv  (holds raw URLs, including keys and tokens: never committed)
       data/pointers.tsv          (key and token replaced by a SHA-256 prefix; the analysis input)
       data/articles.tsv          (one row per article: group, sampled repositories, year, DOI, publisher, scope found)

Scope (primary): pointers inside a data/code-availability part (see in_scope_element); S6 uses every pointer
outside the reference list. Forms: RO (reviewer-only), DOI, LANDING. Run with python3 -I (reads downloaded XML).
"""
import csv
import gzip
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
XLINK = "{http://www.w3.org/1999/xlink}href"
REPOS = ("osf", "figshare", "dryad", "zenodo", "mendeley")

# --- scope ------------------------------------------------------------------------------------------------------
ATTR_RX = re.compile(r"availab|data-access|data-sharing", re.I)
# D1 (pilot, before the main checks): a heading is in scope if it names availability/accessibility/sharing/deposition
# /access together with data, code, software, materials, resources or datasets (covers "Availability of supporting
# data", "Data accessibility", "Data and software availability", "Ethics statement and data availability").
TITLE_A = re.compile(r"availab|accessib|\baccess\b|sharing|deposit|archiv", re.I)  # D1: + archiv ("Data archiving")
TITLE_B = re.compile(r"\bdata|\bcode\b|software|material|resource|dataset", re.I)


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def title_of(el):
    for c in el:
        if local(c.tag) == "title":
            return " ".join("".join(c.itertext()).split())
    return ""


def in_scope_element(el):
    t = local(el.tag)
    if t == "data-availability":
        return True
    if t in ("sec", "notes", "fn", "fn-group", "app", "boxed-text"):
        for a in ("sec-type", "notes-type", "fn-type", "specific-use", "content-type"):
            v = el.get(a) or ""
            if ATTR_RX.search(v):
                return True
        ti = title_of(el)
        if ti and len(ti) <= 120 and TITLE_A.search(ti) and TITLE_B.search(ti):
            return True
    if t == "custom-meta":
        for c in el:
            if local(c.tag) == "meta-name" and re.search(r"data\s+availab", "".join(c.itertext()), re.I):
                return True
    return False


# --- pointer patterns ------------------------------------------------------------------------------------------
U = r"[^\s\"'<>\]\[)(]*"
RO_PATS = [
    ("osf", re.compile(r"osf\.io/([a-z0-9]{5})(?:/" + U + r")?\?(?:" + U + r"&)?view_only=([0-9a-f]{16,40})", re.I)),
    ("figshare", re.compile(r"(?:[\w-]+\.)?figshare\.com/s/([0-9a-f]{12,40})", re.I)),
    ("dryad", re.compile(r"datadryad\.org/(?:stash/)?share/([A-Za-z0-9_\-]{8,})", re.I)),
    ("dryad", re.compile(r"datadryad\.org/(?:stash/)?review" + U + r"(10\.5061/dryad\.[0-9a-z]+)", re.I)),
    ("zenodo", re.compile(r"zenodo\.org/(?:records?|deposit|uploads)/(\d+)" + U + r"?(?:token|preview|access_token)=([A-Za-z0-9._\-]+)", re.I)),
    ("zenodo", re.compile(r"zenodo\.org/deposit/(\d+)()", re.I)),
    ("mendeley", re.compile(r"data\.mendeley\.com/drafts/([a-z0-9]{10})", re.I)),
]
DOI_PATS = [
    ("zenodo", re.compile(r"10\.5281/zenodo\.(\d+)", re.I)),
    ("figshare", re.compile(r"10\.6084/m9\.figshare\.(\d+)", re.I)),
    ("dryad", re.compile(r"10\.5061/dryad\.([0-9a-z]+)", re.I)),
    ("osf", re.compile(r"10\.17605/osf\.io/([a-z0-9]{5})", re.I)),
    ("mendeley", re.compile(r"10\.17632/([a-z0-9]{10})", re.I)),
]
OSF_STOP = {"about", "login", "files", "terms", "legal", "users", "store", "forum", "share", "guids", "nodes"}
LAND_PATS = [
    ("zenodo", re.compile(r"zenodo\.org/records?/(\d+)", re.I)),
    ("figshare", re.compile(r"figshare\.com/articles/(?:[^/\s\"'<>]+/)*?(\d{5,})(?![\d])", re.I)),
    ("dryad", re.compile(r"datadryad\.org/(?:stash/)?(?:dataset|resource)/doi:?(?:%3A)?(10\.5061/dryad\.[0-9a-z]+)", re.I)),
    ("osf", re.compile(r"(?<![\w.])osf\.io/([a-z0-9]{5})(?![a-z0-9])", re.I)),
    ("mendeley", re.compile(r"data\.mendeley\.com/datasets/([a-z0-9]{10})", re.I)),
]
URL_RX = re.compile(r"(?:https?://|www\.|(?<![\w.@])(?:[\w-]+\.)?(?:zenodo\.org|figshare\.com|datadryad\.org|osf\.io|"
                    r"data\.mendeley\.com|doi\.org|dx\.doi\.org)/)" + U, re.I)


def kh(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16] if s else ""


def classify_url(u):
    """Return a list of (repo, form, target, key) for one URL string."""
    out = []
    for repo, rx in RO_PATS:
        m = rx.search(u)
        if m:
            g = m.groups()
            if repo == "osf":
                out.append((repo, "RO", "osf:" + g[0].lower(), g[1]))
            elif repo == "figshare":
                out.append((repo, "RO", "figshare_s:" + kh(g[0].lower()), g[0].lower()))
            elif repo == "dryad" and g[0].lower().startswith("10.5061"):
                out.append((repo, "RO", "dryad:" + g[0].lower(), ""))
            elif repo == "dryad":
                out.append((repo, "RO", "dryad_share:" + kh(g[0]), g[0]))
            elif repo == "zenodo":
                out.append((repo, "RO", "zenodo:" + g[0], g[1] if len(g) > 1 else ""))
            elif repo == "mendeley":
                out.append((repo, "RO", "mendeley:" + g[0].lower(), ""))
            return out
    host = re.sub(r"^(?:https?://)?(?:www\.)?", "", u.lower()).split("/")[0]
    if host in ("doi.org", "dx.doi.org") or host.endswith(".doi.org"):
        for repo, rx in DOI_PATS:
            m = rx.search(u)
            if m:
                return [(repo, "DOI", norm_doi_target(repo, m.group(1)), "")]
        return []
    for repo, rx in LAND_PATS:
        m = rx.search(u)
        if m:
            g = m.group(1)
            if repo == "osf" and g.lower() in OSF_STOP:
                return []
            if repo == "dryad":
                return [(repo, "LANDING", "dryad:" + g.lower(), "")]
            return [(repo, "LANDING", f"{repo}:{g.lower()}", "")]
    return []


def norm_doi_target(repo, g):
    return f"{repo}:" + ("10.5061/dryad." + g.lower() if repo == "dryad" else g.lower())


def pointers_in(text):
    """All (repo, form, target, key, raw) in a text blob (hrefs and text joined)."""
    found = []
    spans = []
    for m in URL_RX.finditer(text):
        u = m.group(0).rstrip(".,;:")
        for r in classify_url(u):
            found.append(r + (u,))
        spans.append(m.span())
    # bare DOIs outside URLs
    rest = list(text)
    for a, b in spans:
        rest[a:b] = " " * (b - a)
    rest = "".join(rest)
    for repo, rx in DOI_PATS:
        for m in rx.finditer(rest):
            found.append((repo, "DOI", norm_doi_target(repo, m.group(1)), "", m.group(0)))
    return found


def blob(el):
    parts = []
    for e in el.iter():
        h = e.get(XLINK)
        if h:
            parts.append(" " + h + " ")
        if e.text:
            parts.append(e.text)
        if e.tail and e is not el:
            parts.append(e.tail)
    # D2: a space at every element boundary, so text of adjacent elements never runs together
    return " ".join(parts) if parts else ""


def parse_article(path):
    root = ET.fromstring(gzip.open(path).read())
    meta = dict(doi="", publisher="")
    for e in root.iter():
        t = local(e.tag)
        if t == "article-id" and e.get("pub-id-type") == "doi" and not meta["doi"]:
            meta["doi"] = (e.text or "").strip().lower()
        elif t == "publisher-name" and not meta["publisher"]:
            meta["publisher"] = " ".join("".join(e.itertext()).split())
    scope_els = [e for e in root.iter() if in_scope_element(e)]
    # drop nested duplicates: keep outermost scope elements only
    inner = {id(c) for e in scope_els for c in e.iter() if c is not e}
    scope_els = [e for e in scope_els if id(e) not in inner]
    scoped = []
    for e in scope_els:
        scoped += pointers_in(blob(e))
    refs = [e for e in root.iter() if local(e.tag) == "ref-list"]
    ref_ids = {id(c) for r in refs for c in r.iter()}
    # everything outside ref-list (S6): blank out ref-list subtrees by collecting text of other leaves
    allp = []
    for top in root:
        allp += pointers_in(blob_excluding(top, ref_ids))
    return meta, len(scope_els), scoped, allp


def blob_excluding(el, skip):
    parts = []
    def walk(e):
        if id(e) in skip:
            if e.tail:
                parts.append(e.tail)
            return
        h = e.get(XLINK)
        if h:
            parts.append(" " + h + " ")
        if e.text:
            parts.append(e.text)
        for c in e:
            walk(c)
        if e.tail:
            parts.append(e.tail)
    walk(el)
    return " ".join(parts)   # D2: element-boundary separator


def main(mode="main"):
    if mode == "pilot":
        sel = []
        for f in sorted((D / "harvest").glob("pilot_*.jsonl")):
            key = f.stem.replace("pilot_", "")
            grp, repo = ("RO", key[3:]) if key.startswith("ro_") else ("DOI", key[4:])
            import json
            for l in open(f):
                r = json.loads(l)
                if r.get("pmcid"):
                    sel.append(dict(pmcid=r["pmcid"], group=grp, repo=repo, pub_year=r.get("pubYear", ""),
                                    doi=r.get("doi", ""), journal=r.get("journalTitle", "")))
        for l in open(D / "probe" / "sample_links.tsv"):
            k, p, y, _ = l.rstrip("\n").split("\t")
            sel.append(dict(pmcid=p, group="RO", repo=k.split("_")[0], pub_year=y, doi="", journal=""))
        suffix = "_pilot"
    else:
        sel = list(csv.DictReader(open(D / "harvest" / "selected.tsv", encoding="utf-8"), delimiter="\t"))
        suffix = ""
    by = {}
    for r in sel:
        a = by.setdefault(r["pmcid"], dict(r, repos=set()))
        a["repos"] |= set(r["repo"].split(","))
        if r["group"] == "RO":
            a["group"] = "RO"
    cov = dict(attempted=0, ok=0, missing_xml=0, parse_error=0)
    arts, ptrs = [], []
    for p, a in sorted(by.items()):
        cov["attempted"] += 1
        f = D / "xml" / f"{p}.xml.gz"
        if not f.exists():
            cov["missing_xml"] += 1
            arts.append((p, a["group"], ",".join(sorted(a["repos"])), a["pub_year"], a.get("doi", ""), "", a.get("journal", ""), "", "missing_xml"))
            continue
        try:
            meta, nscope, scoped, allp = parse_article(f)
        except Exception as e:  # noqa: BLE001
            cov["parse_error"] += 1
            arts.append((p, a["group"], ",".join(sorted(a["repos"])), a["pub_year"], a.get("doi", ""), "", a.get("journal", ""), "", f"parse_error {type(e).__name__}"))
            continue
        cov["ok"] += 1
        arts.append((p, a["group"], ",".join(sorted(a["repos"])), a["pub_year"], meta["doi"] or a.get("doi", "").lower(),
                     meta["publisher"], a.get("journal", ""), nscope, "ok"))
        seen = {}
        own = meta["doi"] or a.get("doi", "").lower()
        for scope, lst in (("1", scoped), ("0", allp)):
            for repo, form, target, key, raw in lst:
                if form == "DOI" and own and own.endswith(target.split(":", 1)[1].lower()) and \
                        re.search(re.escape(target.split(":", 1)[1].lower()) + r"$", own):
                    continue   # D2: the article's own DOI is not a data pointer
                k = (repo, form, target, kh(key))
                if k in seen:
                    continue
                seen[k] = 1
                ptrs.append((p, a["group"], repo, form, target, kh(key), scope, raw, key))
    # a pointer found in scope is also found in the S6 pass; keep scope=1 rows plus scope=0 rows not in scope
    with open(D / f"pointers_private{suffix}.tsv", "w", encoding="utf-8") as fh, \
         open(D / f"pointers{suffix}.tsv", "w", encoding="utf-8") as fp:
        fh.write("pmcid\tgroup\trepo\tform\ttarget\tkey_sha\tin_scope\traw_url\tkey\n")
        fp.write("pmcid\tgroup\trepo\tform\ttarget\tkey_sha\tin_scope\n")
        for r in ptrs:
            fh.write("\t".join(r) + "\n")
            fp.write("\t".join(r[:7]) + "\n")
    with open(D / f"articles{suffix}.tsv", "w", encoding="utf-8") as fh:
        fh.write("pmcid\tgroup\trepos\tpub_year\tarticle_doi\tpublisher\tjournal\tn_scope_elements\tstatus\n")
        for r in arts:
            fh.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
    print(cov, "pointers", len(ptrs), "in scope", sum(r[6] == "1" for r in ptrs), flush=True)
    return cov


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
