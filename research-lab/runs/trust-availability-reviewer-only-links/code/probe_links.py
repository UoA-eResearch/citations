"""Scoping probe: pull a few OA articles per reviewer-only pattern from Europe PMC, extract the matching links from
their full-text XML. Writes data/probe/sample_links.tsv. Not part of the deciding pipeline."""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
UA = {"User-Agent": "research-lab (open-data study)"}
OUT = Path(__file__).resolve().parent.parent / "data" / "probe"
PAT = {
    "osf_view_only": ('"osf.io" AND "view_only"', r"https?://(?:www\.)?osf\.io/[^\s<\"']*view_only=[0-9a-f]+"),
    "figshare_s": ('"figshare.com/s/"', r"https?://(?:[\w.-]+\.)?figshare\.com/s/[0-9a-f]+"),
    "dryad_share": ('"datadryad.org" AND ("share" OR "reviewer")', r"https?://(?:www\.)?datadryad\.org/(?:stash/share|share|review)[^\s<\"']*"),
    "zenodo_token": ('"zenodo.org" AND "token="', r"https?://(?:www\.)?zenodo\.org/[^\s<\"']*token=[^\s<\"'&]+"),
    "mendeley_draft": ('"data.mendeley.com/drafts"', r"https?://data\.mendeley\.com/drafts/[^\s<\"']+"),
}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8", "replace")
rows = []
for key, (q, rx) in PAT.items():
    u = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" +
         urllib.parse.urlencode({"query": q + " AND OPEN_ACCESS:y AND IN_EPMC:y", "format": "json", "pageSize": 8, "resultType": "lite"}))
    hits = json.loads(get(u))["resultList"]["result"]
    for h in hits:
        pmcid = h.get("pmcid")
        if not pmcid:
            continue
        try:
            x = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML")
        except Exception as e:
            print("ERR", pmcid, e, file=sys.stderr); continue
        links = sorted(set(m.rstrip(".,;)]") for m in re.findall(rx, x)))
        for l in links:
            rows.append((key, pmcid, h.get("pubYear", ""), l))
        time.sleep(0.5)
    print(key, len([r for r in rows if r[0] == key]), flush=True)
with open(OUT / "sample_links.tsv", "w") as fh:
    for r in rows:
        fh.write("\t".join(r) + "\n")
