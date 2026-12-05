"""Harvest article IDs from Europe PMC and fetch their full-text XML (plan section 0).

  python3 -I code/harvest.py ids      -> data/harvest/<key>.jsonl (one Europe PMC 'lite' record per line)
  python3 -I code/harvest.py select   -> data/harvest/selected.tsv (pmcid, group, repo, pub_year, doi, journal)
  python3 -I code/harvest.py xml      -> data/xml/<PMCID>.xml.gz
  python3 -I code/harvest.py pilot    -> data/harvest/pilot_<key>.jsonl (2014 articles; pilot only)

Europe PMC at <= 5 requests a second. Failed fetches are recorded as errors (never as empty results) in
data/harvest/xml_errors.tsv and retried on the next run.
"""
import gzip
import json
import re
import random
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
H = RUN / "data" / "harvest"
X = RUN / "data" / "xml"
UA = {"User-Agent": "research-lab (open-data study)"}
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
FILTER = " AND OPEN_ACCESS:y AND IN_EPMC:y AND PUB_YEAR:[2015 TO 2026]"
SEED = 20261206
N_DOI = 2000
QUERIES = {
    # reviewer-only (RO) queries
    "ro_osf": ('"osf.io" AND "view_only"', "RO", "osf"),
    "ro_figshare": ('"figshare.com/s/"', "RO", "figshare"),
    "ro_dryad": ('"datadryad.org" AND ("share" OR "reviewer" OR "review")', "RO", "dryad"),
    "ro_zenodo": ('"zenodo.org" AND ("token=" OR "preview=" OR "zenodo.org/deposit")', "RO", "zenodo"),
    "ro_mendeley": ('"data.mendeley.com/drafts"', "RO", "mendeley"),
    # DOI-prefix queries (comparison samples)
    "doi_zenodo": ('"10.5281/zenodo"', "DOI", "zenodo"),
    "doi_figshare": ('"10.6084/m9.figshare"', "DOI", "figshare"),
    "doi_dryad": ('"10.5061/dryad"', "DOI", "dryad"),
    "doi_osf": ('"10.17605/osf.io"', "DOI", "osf"),
    "doi_mendeley": ('"10.17632"', "DOI", "mendeley"),
}
_lock = threading.Lock()
_last = [0.0]


def throttle(rate=5.0):
    with _lock:
        wait = _last[0] + 1.0 / rate - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()


def get(url, tries=4):
    for k in range(tries):
        throttle()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return e.code, b""
            err = f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
        time.sleep(5 * 2 ** k)
    raise RuntimeError(err)


def search_all(query, out, limit=None):
    cursor, n, total = "*", 0, None
    with open(out, "w", encoding="utf-8") as fh:
        while True:
            u = BASE + "/search?" + urllib.parse.urlencode({"query": query, "format": "json", "pageSize": 1000,
                                                           "resultType": "lite", "cursorMark": cursor})
            s, b = get(u)
            if s != 200:
                raise RuntimeError(f"search HTTP {s}")
            j = json.loads(b)
            total = j.get("hitCount")
            res = j.get("resultList", {}).get("result", [])
            for r in res:
                fh.write(json.dumps(r) + "\n")
            n += len(res)
            nxt = j.get("nextCursorMark")
            if not res or not nxt or nxt == cursor or (limit and n >= limit):
                break
            cursor = nxt
    # D3: Europe PMC's cursor can return slightly fewer records than hitCount; tolerate up to 0.1% (recorded)
    if limit is None and total is not None and n < total * 0.999:
        raise RuntimeError(f"{out.name}: got {n} of {total}")
    return n, total


def ids():
    H.mkdir(parents=True, exist_ok=True)
    sf = H / "ids_summary.json"
    counts = json.loads(sf.read_text()) if sf.exists() else {}
    for key, (q, grp, repo) in QUERIES.items():
        if (H / f"{key}.done").exists():   # D3: resumable
            continue
        n, total = search_all(q + FILTER, H / f"{key}.jsonl")
        counts[key] = dict(n=n, hitCount=total, query=q + FILTER)
        (H / f"{key}.done").write_text(f"{n}\t{total}\n")
        sf.write_text(json.dumps(counts, indent=1))
        print(key, n, total, flush=True)
    counts["harvested_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    (H / "ids_summary.json").write_text(json.dumps(counts, indent=1))


def load(key):
    return [json.loads(l) for l in open(H / f"{key}.jsonl", encoding="utf-8")]


def select():
    probe = {l.split("\t")[1] for l in open(RUN / "data" / "probe" / "sample_links.tsv")}
    rows, ro = [], {}
    for key, (q, grp, repo) in QUERIES.items():
        if grp != "RO":
            continue
        for r in load(key):
            p = r.get("pmcid")
            if p and p not in probe:
                ro.setdefault(p, (r, set()))[1].add(repo)
    for p, (r, repos) in ro.items():
        rows.append((p, "RO", ",".join(sorted(repos)), r.get("pubYear", ""), r.get("doi", ""), r.get("journalTitle", "")))
    excluded = set(ro) | probe
    rng = random.Random(SEED)
    for key, (q, grp, repo) in QUERIES.items():
        if grp != "DOI":
            continue
        pool = sorted({r["pmcid"]: r for r in load(key) if r.get("pmcid") and r["pmcid"] not in excluded}.items())
        rng.shuffle(pool)
        for p, r in pool[:N_DOI]:
            rows.append((p, "DOI", repo, r.get("pubYear", ""), r.get("doi", ""), r.get("journalTitle", "")))
    # an article sampled for two DOI repositories keeps both rows (pointers are filtered by repository later)
    with open(H / "selected.tsv", "w", encoding="utf-8") as fh:
        fh.write("pmcid\tgroup\trepo\tpub_year\tdoi\tjournal\n")
        for r in rows:
            fh.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
    print("selected", len(rows), "rows;", len({r[0] for r in rows}), "articles;",
          sum(r[1] == "RO" for r in rows), "RO", flush=True)


S3 = "https://pmc-oa-opendata.s3.amazonaws.com"


def s3_get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return e.code, b""
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * 2 ** k)
    raise RuntimeError("s3 unreachable")


def fetch_s3(p):
    """D4: latest version of the article in PMC's open-access S3 bucket; None if absent."""
    s, b = s3_get(f"{S3}/?list-type=2&delimiter=/&prefix={p}.")
    vers = [int(v) for v in re.findall(r"<Prefix>%s\.(\d+)/</Prefix>" % p, b.decode())] if s == 200 else []
    if not vers:
        return None, None
    v = max(vers)
    s, b = s3_get(f"{S3}/{p}.{v}/{p}.{v}.xml")
    return (b, v) if s == 200 and b else (None, None)


def fetch_one_s3(p, outdir=None):
    out = (outdir or X) / f"{p}.xml.gz"
    if out.exists():
        return p, "cached"
    try:
        b, v = fetch_s3(p)
    except RuntimeError as e:
        return p, f"error {e}"
    src = f"s3 v{v}"
    if b is None:   # not in the bucket: Europe PMC
        if outdir:
            return p, "absent"
        return fetch_one(p)
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wb") as fh:
        fh.write(b)
    tmp.rename(out)
    return p, "ok " + src


def fetch_one(p):
    out = X / f"{p}.xml.gz"
    if out.exists():
        return p, "cached"
    try:
        s, b = get(f"{BASE}/{p}/fullTextXML")
    except RuntimeError as e:
        return p, f"error {e}"
    if s != 200 or not b:
        return p, f"error HTTP {s}"
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wb") as fh:
        fh.write(b)
    tmp.rename(out)
    return p, "ok"


def xml(pilot=False):
    X.mkdir(parents=True, exist_ok=True)
    if pilot:
        ps = sorted({json.loads(l)["pmcid"] for f in H.glob("pilot_*.jsonl") for l in open(f) if json.loads(l).get("pmcid")})
        ps += sorted({l.split("\t")[1] for l in open(RUN / "data" / "probe" / "sample_links.tsv")})
    else:
        ps = sorted({l.split("\t")[0] for l in list(open(H / "selected.tsv"))[1:]})
    errs, n = [], 0
    src = Counter()
    with ThreadPoolExecutor(16) as ex:   # D4: S3 first
        for p, st in ex.map(fetch_one_s3, ps):
            n += 1
            src[st.split(" v")[0]] += 1
            if st.startswith("error"):
                errs.append((p, st))
            if n % 1000 == 0:
                print(f"xml {n}/{len(ps)} errors {len(errs)} {dict(src)}", flush=True)
    with open(H / ("pilot_xml_errors.tsv" if pilot else "xml_errors.tsv"), "w") as fh:
        for p, st in errs:
            fh.write(f"{p}\t{st}\n")
    print(f"xml done {n} articles, {len(errs)} errors", flush=True)


def xml_ro():
    """D3: fetch RO-group XML while the DOI queries are still being harvested (same fetcher; cached files skipped)."""
    X.mkdir(parents=True, exist_ok=True)
    probe = {l.split("\t")[1] for l in open(RUN / "data" / "probe" / "sample_links.tsv")}
    ps = sorted({json.loads(l)["pmcid"] for k, v in QUERIES.items() if v[1] == "RO"
                 for l in open(H / f"{k}.jsonl") if json.loads(l).get("pmcid")} - probe)
    errs, n = [], 0
    src = Counter()
    with ThreadPoolExecutor(16) as ex:   # D4: S3 first
        for p, st in ex.map(fetch_one_s3, ps):
            n += 1
            src[st.split(" v")[0]] += 1
            if st.startswith("error"):
                errs.append((p, st))
            if n % 1000 == 0:
                print(f"xml_ro {n}/{len(ps)} errors {len(errs)} {dict(src)}", flush=True)
    print(f"xml_ro done {n} articles, {len(errs)} errors", flush=True)


def pilot():
    H.mkdir(parents=True, exist_ok=True)
    for key, (q, grp, repo) in QUERIES.items():
        n, total = search_all(q + " AND OPEN_ACCESS:y AND IN_EPMC:y AND PUB_YEAR:2014", H / f"pilot_{key}.jsonl", limit=20)
        print("pilot", key, n, total, flush=True)


if __name__ == "__main__":
    {"ids": ids, "select": select, "xml": xml, "pilot": pilot, "xml_ro": xml_ro,
     "pilot_xml": lambda: xml(pilot=True)}[sys.argv[1]]()
