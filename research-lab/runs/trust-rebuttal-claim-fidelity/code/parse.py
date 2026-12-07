"""Parse one F1000-platform version XML into the structures the verifier compares (plan section 2.4).

Standard library only. Article content is the XML before the first <sub-article> (reviews and responses excluded).
"""
import gzip
import hashlib
import html
import os
import re
import unicodedata

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1000 = os.path.join(RUN, "data", "f1000")

TAG = re.compile(r"<[^>]+>")
WS = re.compile(r"\s+")


def text(fragment):
    """XML fragment -> plain text."""
    return WS.sub(" ", html.unescape(TAG.sub(" ", fragment or ""))).strip()


def norm(s):
    """Lower-case, accents folded, punctuation dropped, single spaces."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return WS.sub(" ", re.sub(r"[^a-z0-9 ]+", " ", s)).strip()


def base_doi(doi):
    return re.sub(r"[.]v?\d+$", "", doi)


def version_no(doi):
    return int(re.search(r"[.]v?(\d+)$", doi).group(1))


def is_pilot(doi):
    """Plan section 2.2: base DOI sha256 = 0 mod 10."""
    return int(hashlib.sha256(base_doi(doi).encode()).hexdigest(), 16) % 10 == 0


def xml_path(doi):
    return os.path.join(F1000, "xml", doi.replace("/", "_") + ".xml.gz")


def read_xml(doi):
    p = xml_path(doi)
    if not os.path.exists(p):
        return None
    return gzip.open(p, "rt", encoding="utf-8", errors="replace").read()


def content_part(x):
    i = x.find("<sub-article")
    return x if i < 0 else x[:i]


def amendments(x):
    """Text of the 'Amendments from Version N' section, or None."""
    m = re.search(r'<sec sec-type="version-changes">(.*?)</sec>', content_part(x), re.S)
    if not m:
        return None
    body = re.sub(r"<label>.*?</label>|<title>.*?</title>", " ", m.group(1), flags=re.S)
    return body  # keep the XML so list items and paragraphs can be split


PLATFORM_HOST = re.compile(r"f1000(research)?(-files)?\.(com|f1000\.com)|wellcomeopenresearch\.org|"
                           r"gatesopenresearch\.org|hrbopenresearch\.org|open-research-europe\.ec\.europa\.eu|"
                           r"creativecommons\.org|^mailto:|orcid\.org|crossmark|doi\.org/10\.12688/|^doi:10\.12688/", re.I)
# D2: _norm_link rewrites doi.org URLs to "doi:..." before this filter runs, so the plan's platform-DOI exclusion
# (doi.org/10.12688/) also has to match the normalised form; image files of <graphic> elements are not links.
URL_IN_TEXT = re.compile(r"https?://[^\s<>\"')\]]+")
DOI_IN_TEXT = re.compile(r"\b10\.\d{4,9}/[^\s<>\"')\]]+")


def _norm_link(u):
    u = html.unescape(u).strip().rstrip(".,;")
    u = re.sub(r"^https?://(dx\.)?doi\.org/", "doi:", u, flags=re.I)
    u = re.sub(r"^https?://(www\.)?", "", u, flags=re.I)
    return u.rstrip("/").lower()


def structure(x):
    """Dict of the comparable structures of one version's article content."""
    c = content_part(x)
    front_end = c.find("<body")
    front = c[:front_end] if front_end > 0 else c
    meta = re.search(r"<article-meta>(.*?)</article-meta>", front, re.S)
    meta = meta.group(1) if meta else front
    tg = re.search(r"<title-group>(.*?)</title-group>", meta, re.S)
    title = ""
    if tg:
        t = re.search(r"<article-title>(.*?)</article-title>", tg.group(1), re.S)
        title = text(t.group(1)) if t else ""
    authors = []
    for cb in re.findall(r'<contrib contrib-type="author"[^>]*>(.*?)</contrib>', meta, re.S):
        sn = re.search(r"<surname>(.*?)</surname>", cb, re.S)
        gn = re.search(r"<given-names>(.*?)</given-names>", cb, re.S)
        coll = re.search(r"<collab>(.*?)</collab>", cb, re.S)
        if sn:
            authors.append((norm(text(sn.group(1))), (norm(text(gn.group(1))) or " ")[0] if gn else ""))
        elif coll:
            authors.append((norm(text(coll.group(1))), ""))
    def floats(tagname):
        out = []
        for blk in re.findall(rf"<{tagname}\b[^>]*>(.*?)</{tagname}>", c, re.S):
            lab = re.search(r"<label>(.*?)</label>", blk, re.S)
            cap = re.search(r"<caption>(.*?)</caption>", blk, re.S)
            out.append({"label": text(lab.group(1)) if lab else "", "caption": text(cap.group(1)) if cap else ""})
        return out
    figs = floats("fig")
    tables = floats("table-wrap")
    refs = []
    for r in re.findall(r"<ref\b[^>]*>(.*?)</ref>", c, re.S):
        doi = re.search(r'<pub-id pub-id-type="doi">(.*?)</pub-id>', r, re.S)
        at = re.search(r"<article-title>(.*?)</article-title>", r, re.S) or \
            re.search(r"<chapter-title>(.*?)</chapter-title>", r, re.S)
        src = re.search(r"<source>(.*?)</source>", r, re.S)
        refs.append({"doi": text(doi.group(1)).lower() if doi else "",
                     "title": norm(text(at.group(1))) if at else "",
                     "source": norm(text(src.group(1))) if src else "",
                     "text": norm(text(r))[:300]})
    links = set()
    for tag, u in re.findall(r'<([\w:-]+)\b[^>]*?xlink:href="([^"]+)"', c):
        if tag in ("graphic", "inline-graphic"):
            continue   # D2: image files in the article package
        links.add(_norm_link(u))
    plain = text(c)
    for u in URL_IN_TEXT.findall(plain):
        links.add(_norm_link(u))
    for d in DOI_IN_TEXT.findall(plain):
        links.add("doi:" + d.rstrip(".,;").lower())
    for d in re.findall(r'<pub-id pub-id-type="doi">(.*?)</pub-id>', c, re.S):
        pass  # reference DOIs are compared as references, not links
    ref_dois = {"doi:" + r["doi"] for r in refs if r["doi"]}
    links = {u for u in links if u and not PLATFORM_HOST.search(u) and u not in ref_dois}
    body = c[front_end:] if front_end > 0 else ""
    headings = [norm(text(t)) for t in re.findall(r"<sec\b[^>]*>\s*(?:<label>[^<]*</label>\s*)?<title>(.*?)</title>",
                                                     body, re.S)]
    return {"title": title, "authors": authors, "figs": figs, "tables": tables, "refs": refs,
            "links": sorted(links), "headings": headings}
