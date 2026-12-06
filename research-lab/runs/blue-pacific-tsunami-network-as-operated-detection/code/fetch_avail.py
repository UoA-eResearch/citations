"""Fetch the real-time records (plan section 2.2) for the frozen inventory.

  python3 -I code/fetch_avail.py   -> data/ndbc/<id>t<year>.txt.gz, data/geonet/<STA>_<sensor>_<YYYY-MM>.json.gz,
                                      data/MANIFEST.tsv (path, bytes, sha256, status, fetched_utc)

NDBC files are those in the historical index for each inventory station: years 2015-2025, plus 2009 and 2021 for
the validation events. GeoNet files are the `water-height` `15m` stream for every inventory deployment, one month per
request, from its first to its last record (`15s` event data are fetched for the validation month, March 2021 only).
One request at a time, 1 s apart. A failure is retried 3 times and logged as ERROR (exit non-zero), never as empty.
Resumable: a path already in the manifest with status ok is skipped.
"""
import csv
import gzip
import hashlib
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
UA = {"User-Agent": "research-lab (open-data study)", "Accept-Encoding": "identity"}
NDBC = "https://www.ndbc.noaa.gov/data/historical/dart"
TILDE = "https://tilde.geonet.org.nz/v4/data/dart"
YEARS = set(range(2015, 2026)) | {2009, 2021}


def get(url):
    err = None
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (i + 1))
    print(f"ERROR {url}: {err}", flush=True)
    return None


def months(first, last):
    y, m = int(first[:4]), int(first[5:7])
    while (y, m) <= (int(last[:4]), int(last[5:7])):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    man = DATA / "MANIFEST.tsv"
    done = set()
    if man.exists():
        done = {l.split("\t")[0] for l in man.read_text().splitlines() if "\tok\t" in l}
    idx = (DATA / "ndbc_index.html").read_text()
    have = set(re.findall(r'href="(\d{5}t\d{4})\.txt\.gz"', idx))
    jobs = []
    for r in csv.DictReader(open(TAB / "inventory.csv")):
        if r["source"] == "ndbc":
            for y in sorted(YEARS):
                if f"{r['station']}t{y}" in have:
                    jobs.append((f"ndbc/{r['station']}t{y}.txt.gz", f"{NDBC}/{r['station']}t{y}.txt.gz", False))
        else:
            for y, m in months(r["first"], r["last"]):
                a = f"{y}-{m:02d}-01"
                b = f"{y + (m == 12)}-{(m % 12) + 1:02d}-01"
                for method in ("15m",) + (("15s",) if (y, m) == (2021, 3) else ()):
                    name = f"geonet/{r['station']}_{r['sensor']}_{method}_{y}-{m:02d}.json.gz"
                    url = f"{TILDE}/{r['station']}/water-height/{r['sensor']}/{method}/nil/{a}/{b}"
                    jobs.append((name, url, True))
    (DATA / "ndbc").mkdir(exist_ok=True)
    (DATA / "geonet").mkdir(exist_ok=True)
    errors = 0
    with open(man, "a") as mf:
        for name, url, gz in jobs:
            if name in done:
                continue
            time.sleep(1)
            b = get(url)
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if b is None:
                errors += 1
                mf.write(f"{name}\t0\t\terror\t{stamp}\n")
                continue
            if gz:
                b = gzip.compress(b)
            (DATA / name).write_bytes(b)
            mf.write(f"{name}\t{len(b)}\t{hashlib.sha256(b).hexdigest()}\tok\t{stamp}\n")
            mf.flush()
    print(f"done; jobs {len(jobs)}; errors {errors}", flush=True)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
