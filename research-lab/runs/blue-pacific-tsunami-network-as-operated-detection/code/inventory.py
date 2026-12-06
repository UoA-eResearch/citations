"""Station inventory (plan section 2.1), frozen as D1 before any availability series is built.

  python3 -I code/inventory.py fetch   -> data/ndbc_index.html, data/ndbc_hist/<id>.html, data/geonet_dart_summary.json
  python3 -I code/inventory.py build   -> results/tables/inventory.csv

One request at a time, at least 2 s apart, User-Agent "research-lab (open-data study)". A failed request is retried
3 times and then logged as an error (exit non-zero), never treated as an absent station.

Rows: one per NDBC station (single position from its station page) and one per GeoNet sensor deployment.
  - The universe is the Pacific basin, 120E to 70W and 60S to 60N.
  - Blocks 41, 42 and 44 (Atlantic, Caribbean, Gulf of Mexico) and 23, 53 and 56 (Indian Ocean) are excluded.
  - NDBC duplicates of the GeoNet buoys (7-digit ids, and the regional files 54010 and 55010) are excluded.
"""
import csv
import json
import re
import sys
import time
import urllib.request
from html import unescape
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
UA = {"User-Agent": "research-lab (open-data study)"}
NDBC = "https://www.ndbc.noaa.gov"
YEARS = range(2015, 2026)
EXCL_BLOCKS = {"41", "42", "44", "23", "53", "56"}
GEONET_DUPES = {"54010", "55010"}


def get(url, binary=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read()
                return b if binary else b.decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (i + 1))
    print(f"ERROR {url}: {err}", flush=True)
    return None


def index_years():
    html = (DATA / "ndbc_index.html").read_text()
    out = {}
    for sid, y in re.findall(r'href="(\d{5})t(\d{4})\.txt\.gz"', html):
        if int(y) in YEARS and sid[:2] not in EXCL_BLOCKS and sid not in GEONET_DUPES:
            out.setdefault(sid, []).append(int(y))
    return {k: sorted(v) for k, v in out.items()}


def fetch():
    DATA.mkdir(exist_ok=True)
    (DATA / "ndbc_hist").mkdir(exist_ok=True)
    errors = 0
    b = get(f"{NDBC}/data/historical/dart/")
    if b is None:
        sys.exit(1)
    (DATA / "ndbc_index.html").write_text(b)
    for sid in index_years():
        f = DATA / "ndbc_hist" / f"{sid}.html"
        if f.exists():
            continue
        time.sleep(2)
        h = get(f"{NDBC}/station_history.php?station={sid}")
        if h is None:
            errors += 1
            continue
        f.write_text(h)
    time.sleep(2)
    g = get("https://tilde.geonet.org.nz/v4/dataSummary/dart")
    if g is None:
        errors += 1
    else:
        (DATA / "geonet_dart_summary.json").write_text(g)
    print("fetch done; errors", errors)
    sys.exit(1 if errors else 0)


def parse_hist(sid):
    t = unescape(re.sub(r"<[^>]+>", " ", (DATA / "ndbc_hist" / f"{sid}.html").read_text()))
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"([\d.]+) ([NS]) ([\d.]+) ([EW]) \(", t)
    own = re.search(r"Owned and maintained by (.+?) (?:[\d.]+ [NS] )", t)
    name = re.search(rf"Station {sid} - (.+?) Owned", t)
    if not m:
        return None
    lat = float(m[1]) * (1 if m[2] == "N" else -1)
    lon = float(m[3]) * (1 if m[4] == "E" else -1)
    return lat, lon, (own[1].strip() if own else ""), (name[1].strip() if name else "")


def in_basin(lat, lon):
    return -60 <= lat <= 60 and (lon >= 120 or lon <= -70)


def build():
    rows, excluded = [], []
    for sid, yrs in sorted(index_years().items()):
        if not (DATA / "ndbc_hist" / f"{sid}.html").exists():
            excluded.append({"station": sid, "reason": "no NDBC station page (fetch error logged)", "years": " ".join(map(str, yrs))})
            continue
        p = parse_hist(sid)
        if p is None:
            excluded.append({"station": sid, "reason": "no position on station page", "years": " ".join(map(str, yrs))})
            continue
        lat, lon, owner, name = p
        if not in_basin(lat, lon):
            excluded.append({"station": sid, "reason": f"outside basin ({lat}, {lon})", "years": " ".join(map(str, yrs))})
            continue
        noaa = "National Data Buoy Center" in owner or owner.startswith("NOAA")
        rows.append({"station": sid, "source": "ndbc", "sensor": "", "owner": owner,
                     "owner_class": "NOAA" if noaa else "partner", "name": name, "lat": lat, "lon": lon,
                     "first": "", "last": "", "years_archived": " ".join(map(str, yrs))})
    g = json.loads((DATA / "geonet_dart_summary.json").read_text())["domain"]["dart"]["stations"]
    for st, d in sorted(g.items()):
        for sc, s in sorted(d["sensorCodes"].items()):
            m = s["names"].get("water-height", {}).get("methods", {}).get("15m")
            if not m:
                continue
            a = m["aspects"]["nil"]
            rows.append({"station": st, "source": "geonet", "sensor": sc, "owner": "GeoNet (Earth Sciences New Zealand)",
                         "owner_class": "GeoNet", "name": d.get("stationLocality", ""),
                         "lat": s["metadata"]["latitude"], "lon": s["metadata"]["longitude"],
                         "first": a["earliestRecord"], "last": a["latestRecord"], "years_archived": ""})
    TAB.mkdir(parents=True, exist_ok=True)
    with open(TAB / "inventory.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(TAB / "inventory_excluded.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["station", "reason", "years"])
        w.writeheader()
        w.writerows(excluded)
    print(len(excluded), "NDBC stations excluded")
    print(len(rows), "rows;", sum(r["source"] == "ndbc" for r in rows), "NDBC stations;",
          sum(r["source"] == "geonet" for r in rows), "GeoNet deployments")


if __name__ == "__main__":
    {"fetch": fetch, "build": build}[sys.argv[1]]()
