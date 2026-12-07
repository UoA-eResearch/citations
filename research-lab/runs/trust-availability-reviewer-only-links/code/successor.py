"""Successor-deposit search for pointers in a FAIL_* or OK_KEY_ONLY state, both groups alike (plan section 0).

  python3 -I code/successor.py [main|pilot]   -> data/successors[_pilot].jsonl (one line per article DOI searched)

For each article DOI with at least one such pointer: DataCite relatedIdentifiers (records under the five repositories'
prefixes), Zenodo search, figshare search (resource_doi) and Dryad search. Every candidate is checked with the same
repository checker as the pointers (code/check.py); a candidate in state OK_PUBLIC is a successor.
"""
import csv
import json
import re
import sys
import time
import random
import threading
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as C  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
PREFIX = {"10.5281": "zenodo", "10.6084": "figshare", "10.5061": "dryad", "10.17605": "osf", "10.17632": "mendeley"}
C.RATE["api.datacite.org"] = 5.0
DEADLINE = 1796695200  # D7: 2026-12-08 15:00 NZDT (UTC+13)


def cand_from_doi(doi):
    doi = doi.lower()
    m = re.match(r"10\.5281/zenodo\.(\d+)$", doi)
    if m:
        return dict(repo="zenodo", form="DOI", target="zenodo:" + m.group(1))
    m = re.match(r"10\.6084/m9\.figshare\.(\d+)(?:\.v\d+)?$", doi)
    if m:
        return dict(repo="figshare", form="DOI", target="figshare:" + m.group(1))
    m = re.match(r"(10\.5061/dryad\.[0-9a-z]+)$", doi)
    if m:
        return dict(repo="dryad", form="DOI", target="dryad:" + m.group(1))
    m = re.match(r"10\.17605/osf\.io/([a-z0-9]{5})$", doi)
    if m:
        return dict(repo="osf", form="DOI", target="osf:" + m.group(1))
    m = re.match(r"10\.17632/([a-z0-9]{10})(?:\.\d+)?$", doi)
    if m:
        return dict(repo="mendeley", form="DOI", target="mendeley:" + m.group(1))
    return None


def search(adoi):
    cands, ev = [], {}
    q = urllib.parse.urlencode({"query": f'relatedIdentifiers.relatedIdentifier:"{adoi}"', "page[size]": 50})
    s, j, _ = C.jget("https://api.datacite.org/dois?" + q)
    ev["datacite_status"] = s
    if s != 200:
        raise C.Transient(f"datacite {s}")
    for d in (j or {}).get("data", []):
        c = cand_from_doi(d["id"])
        if c:
            cands.append(c)
    ev["datacite_hits"] = len((j or {}).get("data", []))
    s, j, _ = C.jget("https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": f'"{adoi}"', "size": 25}))
    ev["zenodo_status"] = s
    if s == 200 and j:
        for h in (j.get("hits") or {}).get("hits", []):
            cands.append(dict(repo="zenodo", form="DOI", target=f"zenodo:{h['id']}"))
    s, b, _ = C.fetch("https://api.figshare.com/v2/articles/search", method="POST",
                      body=json.dumps({"resource_doi": adoi, "page_size": 25}).encode())
    ev["figshare_status"] = s
    if s == 200:
        for h in json.loads(b or b"[]"):
            cands.append(dict(repo="figshare", form="DOI", target=f"figshare:{h['id']}"))
    s, j, _ = C.jget("https://datadryad.org/api/v2/search?" + urllib.parse.urlencode({"q": adoi, "per_page": 20}))
    ev["dryad_status"] = s
    if s == 200 and j:
        for h in ((j.get("_embedded") or {}).get("stash:datasets") or []):
            if adoi in json.dumps(h.get("relatedWorks") or []).lower():
                cands.append(dict(repo="dryad", form="DOI", target="dryad:" + h["identifier"].replace("doi:", "").lower()))
    uniq = {(c["repo"], c["target"]): c for c in cands}
    return list(uniq.values()), ev


def main(mode="main"):
    sfx = "_pilot" if mode == "pilot" else ""
    arts = {r["pmcid"]: r for r in csv.DictReader(open(D / f"articles{sfx}.tsv", encoding="utf-8"), delimiter="\t")}
    states = {}
    for f in sorted((D / f"checks{sfx}").glob("*.jsonl")):
        if f.name.endswith("_v1.jsonl"):  # D7: first-version rows kept under D5 are never read
            continue
        for l in open(f):
            r = json.loads(l)
            states[(r["repo"], r["form"], r["target"], r["key_sha"])] = r["state"]
    need = set()
    for r in csv.DictReader(open(D / f"pointers{sfx}.tsv", encoding="utf-8"), delimiter="\t"):
        st = states.get((r["repo"], r["form"], r["target"], r["key_sha"]))
        if st and (st.startswith("FAIL") or st == "OK_KEY_ONLY"):
            d = arts.get(r["pmcid"], {}).get("article_doi", "").lower()
            if d:
                need.add(d)
    out = D / f"successors{sfx}.jsonl"
    done = {json.loads(l)["article_doi"] for l in open(out)} if out.exists() else set()
    todo = sorted(need - done)
    random.Random(20261208).shuffle(todo)  # D7: random order, so a stop at the deadline leaves a random remainder
    print(f"successor {mode}: {len(todo)} article DOIs to search ({len(done)} done)", flush=True)
    t0 = time.time()
    wlock, count = threading.Lock(), [0]

    def one(d):
        if time.time() > DEADLINE:
            return
        def run(_t):
            cands, ev = search(d)
            res = []
            for c in cands[:10]:
                t = dict(c, key="", key_sha="", raw_url="")
                rec = C.attempt(C.CHECK["figshare_api" if c["repo"] == "figshare" else c["repo"]], t)
                res.append(dict(repo=c["repo"], target=c["target"], state=rec["state"]))
            ev["candidates"] = res
            return ("FOUND" if any(x["state"] == "OK_PUBLIC" for x in res) else "NONE"), ev
        rec = C.attempt(run, dict(repo="successor", form="", target=d, key_sha="", key=""))
        rec["article_doi"] = d
        with wlock:
            with open(out, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            count[0] += 1
            if count[0] % 200 == 0:
                print(f"successor {count[0]}/{len(todo)} {time.time() - t0:.0f}s", flush=True)

    # D7: 12 threads; per-host rate limits are global (check.throttle holds one lock per host), so rates are unchanged
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(one, todo))
    left = len(todo) - count[0]
    print(f"successor {'DONE' if left == 0 else 'STOPPED AT DEADLINE'} {count[0]} searched, {left} not reached", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
