"""Station-day availability (plan sections 2.1 and 2.2) from the fetched records.

  python3 -I code/avail.py   -> data/station_days.npz, results/tables/avail_summary.json, results/tables/coverage_detail.json

Per station (NDBC id, or GeoNet station NZx) and UTC day of 2016-01-01..2025-12-31:
  slots      number of the day's 96 15-minute slots with a real-time value. NDBC: type 1 rows with HEIGHT != 9999,
             plus any type 2 or 3 row. GeoNet: any `15m` record, or any `15s` record, from any sensor.
  installed  inside the station's installed span:
             - NDBC: first archived value in 2016-2025 (2016-01-01 if any value in 2015) to the last archived value
               (2025-12-31 if the station page lists 2026 data);
             - GeoNet: first record of its first deployment to the last record of its last deployment.
  not_arch   partner station-year with no file, or with fewer than 3 months holding any value (dropped from both
             networks in H1; outage in S3).
  deploy     index of the GeoNet deployment whose position is used that day: the one active that day, else the
             latest earlier one, else the first.
"""
import csv
import gzip
import json
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
D0, D1 = date(2016, 1, 1), date(2025, 12, 31)
NDAY = (D1 - D0).days + 1


def day_index(dt):
    return (dt.date() - D0).days


def slot_key(dt):
    return (dt.date(), dt.hour * 4 + dt.minute // 15)


def ndbc_slots(sid):
    slots, years_with, months_with = set(), set(), defaultdict(set)
    for f in sorted((DATA / "ndbc").glob(f"{sid}t*.txt.gz")):
        y = int(f.name[6:10])
        if y < 2015 or y > 2025:
            continue
        for line in gzip.decompress(f.read_bytes()).decode("ascii", "replace").splitlines():
            if line.startswith("#"):
                continue
            p = line.split()
            if len(p) < 8:
                continue
            t, h = p[6], p[7]
            if t == "1" and h.startswith("9999"):
                continue
            dt = datetime(int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), tzinfo=timezone.utc)
            slots.add(slot_key(dt))
            years_with.add(dt.year)
            months_with[dt.year].add(dt.month)
    return slots, years_with, months_with


def geonet_slots(sta):
    slots = set()
    for f in sorted((DATA / "geonet").glob(f"{sta}_*.json.gz")):
        for series in json.loads(gzip.decompress(f.read_bytes())):
            for rec in series.get("data", []):
                dt = datetime.strptime(rec["ts"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                slots.add(slot_key(dt))
    return slots


def has_2026(sid):
    t = (DATA / "ndbc_hist" / f"{sid}.html").read_text(errors="replace")
    return bool(re.search(r"data for 2026", t))


def counts(slots):
    c = np.zeros(NDAY, dtype=np.int16)
    for d, _ in slots:
        k = (d - D0).days
        if 0 <= k < NDAY:
            c[k] += 1
    return c


def main():
    inv = list(csv.DictReader(open(TAB / "inventory.csv")))
    keys, cls, slots_a, inst_a, notarch_a, deploy_a, deploy_keys = [], [], [], [], [], [], []
    cov = {"ndbc": {}, "geonet": {}}
    for r in [x for x in inv if x["source"] == "ndbc"]:
        sid = r["station"]
        s, yrs, mw = ndbc_slots(sid)
        c = counts(s)
        days = sorted({(d - D0).days for d, _ in s if D0 <= d <= D1})
        inst = np.zeros(NDAY, dtype=bool)
        if days or 2015 in yrs:
            a = 0 if 2015 in yrs else days[0]
            b = NDAY - 1 if has_2026(sid) else (days[-1] if days else -1)
            if b >= a:
                inst[a:b + 1] = True
        na = np.zeros(NDAY, dtype=bool)
        if r["owner_class"] == "partner":
            for y in range(2016, 2026):
                if len(mw.get(y, set())) < 3:
                    a, b = (date(y, 1, 1) - D0).days, (date(y, 12, 31) - D0).days
                    na[a:b + 1] = True
        keys.append(sid)
        cls.append(r["owner_class"])
        slots_a.append(c)
        inst_a.append(inst)
        notarch_a.append(na)
        deploy_a.append(np.zeros(NDAY, dtype=np.int16))
        deploy_keys.append([sid])
        cov["ndbc"][sid] = {"years_with_values": sorted(yrs), "slots_2016_2025": int(c.sum()),
                            "installed_days": int(inst.sum()), "not_archived_days": int(na.sum())}
    gn = defaultdict(list)
    for r in [x for x in inv if x["source"] == "geonet"]:
        gn[r["station"]].append(r)
    for sta, deps in sorted(gn.items()):
        deps.sort(key=lambda r: r["first"])
        c = counts(geonet_slots(sta))
        f0 = datetime.strptime(deps[0]["first"][:10], "%Y-%m-%d").date()
        f1 = datetime.strptime(deps[-1]["last"][:10], "%Y-%m-%d").date()
        inst = np.zeros(NDAY, dtype=bool)
        a, b = max(0, (f0 - D0).days), min(NDAY - 1, (f1 - D0).days)
        if b >= a:
            inst[a:b + 1] = True
        dep = np.zeros(NDAY, dtype=np.int16)
        for k, r in enumerate(deps):
            s0 = (datetime.strptime(r["first"][:10], "%Y-%m-%d").date() - D0).days
            dep[max(0, s0):] = k
        keys.append(sta)
        cls.append("GeoNet")
        slots_a.append(c)
        inst_a.append(inst)
        notarch_a.append(np.zeros(NDAY, dtype=bool))
        deploy_a.append(dep)
        deploy_keys.append([f"{sta}/{r['sensor']}" for r in deps])
        cov["geonet"][sta] = {"deployments": len(deps), "slots_2016_2025": int(c.sum()), "installed_days": int(inst.sum())}
    S = np.array(slots_a)
    np.savez_compressed(DATA / "station_days.npz", keys=np.array(keys), cls=np.array(cls), slots=S,
                        installed=np.array(inst_a), not_arch=np.array(notarch_a), deploy=np.array(deploy_a),
                        deploy_keys=np.array([json.dumps(k) for k in deploy_keys]))
    inst, na = np.array(inst_a), np.array(notarch_a)
    summ = {}
    years = np.array([(D0 + timedelta(days=i)).year for i in range(NDAY)])
    for c_ in ("NOAA", "partner", "GeoNet"):
        rows = np.array(cls) == c_
        for y in range(2016, 2026):
            m = (years == y)
            I = inst[rows][:, m] & ~na[rows][:, m]
            rep = (S[rows][:, m] >= 48) & I
            summ[f"{c_}/{y}"] = {"installed_station_days": int(I.sum()), "reporting_station_days": int(rep.sum()),
                                 "share": round(float(rep.sum() / I.sum()), 4) if I.sum() else None}
    (TAB / "avail_summary.json").write_text(json.dumps(summ, indent=1))
    (TAB / "coverage_detail.json").write_text(json.dumps(cov, indent=1))
    print("stations", len(keys), "installed station-days", int(inst.sum()),
          "reporting(48)", int(((S >= 48) & inst & ~na).sum()))


if __name__ == "__main__":
    main()
