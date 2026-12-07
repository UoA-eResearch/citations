"""G2 coverage stages from the committed outputs and the raw files (no statistic is recomputed).

  venv/bin/python -I code/coverage_build.py   -> results/tables/coverage.json (stages; the per-station detail from
                                                 avail.py is in results/tables/coverage_detail.json)

Stages:
  inventory_ndbc      NDBC station ids in Pacific blocks with files in 2015-2025 (ok = in the inventory)
  ndbc_station_years  inventory station x year 2016-2025: ok = file with at least one valid value
  geonet_months       GeoNet month requests (15m) for every deployment: ok = fetched
  installed_span      stations: ok = at least one installed day in 2016-2025
  partner_years       partner station-years inside the installed span: ok = archived (3+ months with any value)
  sources             59 sources: ok = no snapping needed
  travel_times        source x station-position pairs: ok = finite
  capitals_s7         22 capitals: fallback = cut-off coastal point moved to the nearest connected water cell (D8)
  validation_picks    station-event candidates: ok = v2 code pick made
"""
import csv
import gzip
import json
import re
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
LAB = RUN.parents[1]
sys.path.insert(0, str(LAB / "tools"))
from coverage import Coverage  # noqa: E402

TAB, DATA = RUN / "results" / "tables", RUN / "data"
COV = TAB / "coverage.json"


def main():
    if COV.exists() and "ndbc" in json.loads(COV.read_text()):
        COV.rename(TAB / "coverage_detail.json")
    if COV.exists():
        COV.unlink()
    inv = list(csv.DictReader(open(TAB / "inventory.csv")))
    excl = list(csv.DictReader(open(TAB / "inventory_excluded.csv")))
    c = Coverage("inventory_ndbc", COV)
    for r in inv:
        if r["source"] == "ndbc":
            c.attempt(r["station"]); c.ok(r["station"])
    for r in excl:
        c.attempt(r["station"]); c.drop(r["station"], r["reason"].split(" (")[0])
    c.save()

    c = Coverage("ndbc_station_years", COV)
    for r in inv:
        if r["source"] != "ndbc":
            continue
        for y in range(2016, 2026):
            u = f"{r['station']}/{y}"
            c.attempt(u)
            f = DATA / "ndbc" / f"{r['station']}t{y}.txt.gz"
            if not f.exists():
                c.drop(u, "no file in the NDBC archive")
                continue
            valid = any(len(p) >= 8 and not p[7].startswith("9999")
                        for p in (l.split() for l in gzip.decompress(f.read_bytes()).decode("ascii", "replace").splitlines()
                                  if not l.startswith("#")))
            if valid:
                c.ok(u)
            else:
                c.drop(u, "file holds only missing values")
    c.save()

    man = [l.split("\t") for l in (DATA / "MANIFEST.tsv").read_text().splitlines()]
    c = Coverage("geonet_months", COV)
    for p in man:
        if not p[0].startswith("geonet/") or "_15m_" not in p[0]:
            continue
        c.attempt(p[0])
        if p[3] == "ok":
            c.ok(p[0])
        else:
            c.drop(p[0], "request error (December 2026: end date in the future; outside 2016-2025)"
                   if p[0].endswith("2026-12.json.gz") else "request error")
    c.save()

    z = np.load(DATA / "station_days.npz")
    c = Coverage("installed_span", COV)
    for k, key in enumerate(z["keys"]):
        c.attempt(str(key))
        if z["installed"][k].any():
            c.ok(str(key))
        else:
            c.drop(str(key), "no valid value in 2015-2025 (no installed span)")
    c.save()

    c = Coverage("partner_years", COV)
    days = np.arange(z["slots"].shape[1])
    from datetime import date, timedelta
    years = np.array([(date(2016, 1, 1) + timedelta(days=int(i))).year for i in days])
    for k, key in enumerate(z["keys"]):
        if str(z["cls"][k]) != "partner":
            continue
        for y in range(2016, 2026):
            m = (years == y) & z["installed"][k]
            if not m.any():
                continue
            u = f"{key}/{y}"
            c.attempt(u)
            if z["not_arch"][k][m].any():
                c.drop(u, "not archived (no file or under 3 months with values): out of both networks; outage in S3")
            else:
                c.ok(u)
    c.save()

    tt = list(csv.DictReader(open(TAB / "travel_times.csv")))
    c = Coverage("sources", COV)
    seen = {}
    for r in tt:
        seen[r["source_id"]] = r["source_snap_cells"]
    for s, snap in seen.items():
        c.attempt(s)
        if snap == "0":
            c.ok(s)
        else:
            c.drop(s, "snapped to a cell at least 20 m deep")
    c.save()

    c = Coverage("travel_times", COV, allowed=("station cell shallower than 500 m: nearest cell at least 500 m deep",))
    for r in tt:
        u = f"{r['source_id']}/{r['station']}"
        c.attempt(u)
        if r["minutes"] in ("", "None"):
            c.drop(u, "unreachable")
        elif r["station_snap_cells"] != "0":
            c.fallback(u, "station cell shallower than 500 m: nearest cell at least 500 m deep")
        else:
            c.ok(u)
    c.save()

    c = Coverage("capitals_s7", COV, allowed=("coastal point cut off by the 20 m barrier: nearest connected water cell (D8)",))
    caps = {}
    for r in csv.DictReader(open(TAB / "travel_times_capitals.csv")):
        caps.setdefault(r["station"], set()).add(r["station_snap_cells"])
    for cap, snaps in caps.items():
        c.attempt(cap)
        if any("+" in s for s in snaps):
            c.fallback(cap, "coastal point cut off by the 20 m barrier: nearest connected water cell (D8)")
        else:
            c.ok(cap)
    c.save()

    c = Coverage("validation_picks", COV)
    for r in csv.DictReader(open(TAB / "validation_picks.csv")):
        u = f"{r['event']}/{r['station']}"
        c.attempt(u)
        if r["status"] == "picked":
            c.ok(u)
        else:
            c.drop(u, r["status"])
    c.save()


if __name__ == "__main__":
    main()
