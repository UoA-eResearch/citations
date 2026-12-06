"""C2: F1000-platform article versions (plan section 1), enumerated from Crossref, version XML fetched once each.

  python3 -I code/fetch_f1000.py enumerate   -> data/f1000/versions.tsv (DOI, venue, published date, XML URL)
  python3 -I code/fetch_f1000.py fetch       -> data/f1000/xml/<doi>.xml.gz (resumable), data/f1000/fetch_log.tsv

Venues: F1000Research, Wellcome Open Research, Gates Open Research, HRB Open Research, Open Research Europe;
published 2013-01-01..2025-12-31. One stream, at least 0.5 s between requests, 12-hour cap (plan section 8).
A failed fetch is logged as an error with its HTTP status, never as an empty document.
"""
import csv
import gzip
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "f1000"
UA = "research-lab (open-data study)"
VENUES = {"f1000research": "F1000Research", "wellcomeopenres": "Wellcome Open Research",
          "gatesopenres": "Gates Open Research", "hrbopenres": "HRB Open Research",
          "openreseurope": "Open Research Europe"}
CAP_S = 12 * 3600


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def enumerate_versions():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = {}
    base = "https://api.crossref.org/prefixes/10.12688/works"
    filt = "from-pub-date:2013-01-01,until-pub-date:2025-12-31,type:journal-article"
    # Open Research Europe is deposited by another Crossref member, so the prefix route misses it: use its ISSN.
    queries = [(base, filt), ("https://api.crossref.org/works", filt + ",issn:2732-5121")]
    for url0, f in queries:
        cursor = "*"
        while True:
            q = urllib.parse.urlencode({"filter": f, "rows": 1000, "cursor": cursor,
                                        "select": "DOI,container-title,link,issued,published-online"})
            for attempt in range(5):
                try:
                    st, body = get(f"{url0}?{q}")
                    break
                except (urllib.error.URLError, TimeoutError) as e:
                    print("crossref retry", attempt, e, file=sys.stderr)
                    time.sleep(10 * (attempt + 1))
            else:
                sys.exit("crossref enumeration failed")
            m = json.loads(body)["message"]
            for it in m["items"]:
                doi = it["DOI"].lower()
                key = doi.split("/", 1)[1].split(".")[0]
                if key not in VENUES:
                    continue
                xml = next((l["URL"] for l in it.get("link", []) if l.get("content-type") == "application/xml"), "")
                d = (it.get("published-online") or it.get("issued") or {}).get("date-parts", [[None]])[0]
                rows[doi] = (doi, VENUES[key], "-".join(f"{x:02d}" if i else str(x) for i, x in enumerate(d) if x), xml)
            print(url0.split("/")[-2], len(rows), file=sys.stderr)
            if not m["items"]:
                break
            cursor = m["next-cursor"]
            time.sleep(1)
    with open(OUT / "versions.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["doi", "venue", "published", "xml_url"])
        for r in sorted(rows.values()):
            w.writerow(r)
    print(json.dumps({"versions": len(rows), "without_xml_url": sum(1 for r in rows.values() if not r[3])}))


def fetch():
    (OUT / "xml").mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(OUT / "versions.tsv"), delimiter="\t"))
    logp = OUT / "fetch_log.tsv"
    done = set()
    if logp.exists():
        done = {r["doi"] for r in csv.DictReader(open(logp), delimiter="\t") if r["status"] in ("200", "404", "410")}
    new = not logp.exists()
    log = open(logp, "a", newline="")
    w = csv.writer(log, delimiter="\t")
    if new:
        w.writerow(["doi", "status", "bytes", "at"])
    t0 = time.time()
    # D6: venues refused by their server are skipped (--skip-venue NAME, repeatable), and a resumed run stops at the
    # original cap end (--until YYYY-MM-DDTHH:MM, local time).
    args = sys.argv[2:]
    skip = {args[i + 1] for i, a in enumerate(args) if a == "--skip-venue"}
    until = next((time.mktime(time.strptime(args[i + 1], "%Y-%m-%dT%H:%M")) for i, a in enumerate(args) if a == "--until"), None)
    todo = [r for r in rows if r["doi"] not in done and r["xml_url"] and r["venue"] not in skip]
    print(f"f1000 fetch: {len(todo)} to fetch ({len(done)} done)", file=sys.stderr)
    for i, r in enumerate(todo):
        if time.time() - t0 > CAP_S or (until is not None and time.time() > until):
            print("cap reached", file=sys.stderr)
            break
        t = time.time()
        status, n = "ERR", 0
        for attempt in range(3):
            try:
                st, body = get(r["xml_url"])
                (OUT / "xml" / (r["doi"].replace("/", "_") + ".xml.gz")).write_bytes(gzip.compress(body))
                status, n = str(st), len(body)
                break
            except urllib.error.HTTPError as e:
                status = str(e.code)
                if e.code in (404, 410):
                    break
                time.sleep(30 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                status = "ERR:" + type(e).__name__
                time.sleep(30 * (attempt + 1))
        w.writerow([r["doi"], status, n, time.strftime("%Y-%m-%dT%H:%M:%S")])
        log.flush()
        if i % 500 == 0:
            print(f"f1000 {i}/{len(todo)} {int(time.time() - t0)}s", file=sys.stderr, flush=True)
        time.sleep(max(0.0, 0.5 - (time.time() - t)))
    print("f1000 fetch finished", file=sys.stderr)


if __name__ == "__main__":
    {"enumerate": enumerate_versions, "fetch": fetch}[sys.argv[1]]()
