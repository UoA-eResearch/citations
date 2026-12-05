"""Scoping probe: per-repository public-state checks on the sampled links (no output of keys or tokens)."""
import json, re, sys, time, urllib.request, urllib.error
from pathlib import Path
UA = {"User-Agent": "research-lab (open-data study)", "Accept": "application/json"}
D = Path(__file__).resolve().parent.parent / "data" / "probe"
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]
    except Exception as e:
        return -1, str(e).encode()
rows = [l.rstrip("\n").split("\t") for l in open(D / "sample_links.tsv")]
for k, pmcid, y, link in rows:
    out = ""
    if k == "osf_view_only":
        m = re.search(r"osf\.io/([a-z0-9]{5})/?.*view_only=([0-9a-f]+)", link)
        if not m: out = "unparsed"
        else:
            nid, key = m.groups()
            s0, b0 = get(f"https://api.osf.io/v2/nodes/{nid}/")
            s1, b1 = get(f"https://api.osf.io/v2/nodes/{nid}/?view_only={key}")
            pub = json.loads(b1)["data"]["attributes"].get("public") if s1 == 200 else None
            s2, b2 = get(f"https://api.osf.io/v2/nodes/{nid}/files/osfstorage/?view_only={key}")
            nf = len(json.loads(b2).get("data", [])) if s2 == 200 else None
            out = f"node_nokey={s0} node_key={s1} public={pub} files_top={nf}"
    elif k == "zenodo_token":
        rid = re.search(r"records?/(\d+)", link).group(1)
        s, b = get(f"https://zenodo.org/api/records/{rid}")
        out = f"api_public={s}" + (f" files={len(json.loads(b).get('files', []))} access={json.loads(b).get('access',{}).get('record')}" if s == 200 else "")
    elif k == "mendeley_draft":
        did = re.search(r"drafts/([a-z0-9]+)", link).group(1)
        s, b = get(f"https://data.mendeley.com/public-api/datasets/{did}")
        s2, _ = get(f"https://data.mendeley.com/datasets/{did}")
        out = f"public_api={s} datasets_page={s2}"
    elif k == "figshare_s":
        h = re.search(r"/s/([0-9a-f]+)", link).group(1)
        s, b = get(f"https://api.figshare.com/v2/articles/private_links/{h}")
        s2, b2 = get(f"https://api.figshare.com/v2/private_links/{h}")
        out = f"api_a={s} api_b={s2} {b[:80]!r} {b2[:80]!r}"
    elif k == "dryad_share":
        out = "see curl"
    print(k, pmcid, y, out, flush=True)
    time.sleep(0.7)
