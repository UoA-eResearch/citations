"""C3: eLife reviewed preprints (plan section 1): list from the eLife API, then one EPP JSON per version.

  python3 -I code/fetch_elife.py list    -> data/elife/list.tsv (id, latest version, first published)
  python3 -I code/fetch_elife.py fetch   -> data/elife/json/<id>v<n>.json.gz (resumable), data/elife/fetch_log.tsv

Kept: reviewed preprints first published 2023-01-01..2025-12-31; every version 1..latest is fetched, because each
version carries its own public reviews. One stream, at least 0.5 s between requests, 6-hour cap (plan section 8).
A failed fetch is logged as an error with its status, never as an empty document.
"""
import csv
import gzip
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "elife"
UA = "research-lab (open-data study)"
CAP_S = 6 * 3600


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def listing():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, page = {}, 1
    while True:
        for attempt in range(5):
            try:
                _, body = get(f"https://api.elifesciences.org/reviewed-preprints?per-page=100&page={page}&order=asc")
                break
            except (urllib.error.URLError, TimeoutError) as e:
                print("list retry", attempt, e, file=sys.stderr)
                time.sleep(10 * (attempt + 1))
        else:
            sys.exit("eLife listing failed")
        d = json.loads(body)
        for it in d["items"]:
            rows[it["id"]] = (it["id"], int(it.get("version") or 1), (it.get("published") or "")[:10])
        print("page", page, len(rows), "of", d["total"], file=sys.stderr)
        if not d["items"] or len(rows) >= d["total"]:
            break
        page += 1
        time.sleep(0.5)
    keep = [r for r in rows.values() if "2023-01-01" <= r[2] <= "2025-12-31"]
    with open(OUT / "list.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["id", "latest_version", "published"])
        for r in sorted(keep):
            w.writerow(r)
    print(json.dumps({"listed": len(rows), "kept_2023_2025": len(keep),
                      "versions_to_fetch": sum(r[1] for r in keep)}))


def fetch():
    (OUT / "json").mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(OUT / "list.tsv"), delimiter="\t"))
    todo = [(r["id"], v) for r in rows for v in range(1, int(r["latest_version"]) + 1)]
    logp = OUT / "fetch_log.tsv"
    done = set()
    if logp.exists():
        done = {r["key"] for r in csv.DictReader(open(logp), delimiter="\t") if r["status"] in ("200", "404")}
    new = not logp.exists()
    log = open(logp, "a", newline="")
    w = csv.writer(log, delimiter="\t")
    if new:
        w.writerow(["key", "status", "bytes", "at"])
    todo = [(i, v) for i, v in todo if f"{i}v{v}" not in done]
    print(f"elife fetch: {len(todo)} to fetch ({len(done)} done)", file=sys.stderr)
    t0 = time.time()
    for k, (i, v) in enumerate(todo):
        if time.time() - t0 > CAP_S:
            print("cap reached", file=sys.stderr)
            break
        t, key = time.time(), f"{i}v{v}"
        status, n = "ERR", 0
        for attempt in range(3):
            try:
                st, body = get(f"https://prod--epp.elifesciences.org/api/preprints/{key}")
                (OUT / "json" / f"{key}.json.gz").write_bytes(gzip.compress(body))
                status, n = str(st), len(body)
                break
            except urllib.error.HTTPError as e:
                status = str(e.code)
                if e.code == 404:
                    break
                time.sleep(30 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                status = "ERR:" + type(e).__name__
                time.sleep(30 * (attempt + 1))
        w.writerow([key, status, n, time.strftime("%Y-%m-%dT%H:%M:%S")])
        log.flush()
        if k % 500 == 0:
            print(f"elife {k}/{len(todo)} {int(time.time() - t0)}s", file=sys.stderr, flush=True)
        time.sleep(max(0.0, 0.5 - (time.time() - t)))
    print("elife fetch finished", file=sys.stderr)


if __name__ == "__main__":
    {"list": listing, "fetch": fetch}[sys.argv[1]]()
