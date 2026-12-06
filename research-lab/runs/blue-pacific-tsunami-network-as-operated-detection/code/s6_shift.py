"""S6: every trench source moved 50 km towards the arc side (plan section 3). Hunga Tonga is not moved.

  python3 -I code/s6_shift.py build    -> results/tables/sources_s6.csv
  venv/bin/python -I code/travel.py points results/tables/sources_s6.csv results/tables/travel_times_s6.csv
  venv/bin/python -I code/s6_shift.py score  -> results/tables/s6.json

The direction is the trench normal at the source (from the chained PB2002 line), taking the sign that points
towards the region's arc side:
  - Tonga-Kermadec: west-south-west (the arc lies west of the trench, and south of its east-west northern end);
  - New Hebrides: east-north-east;
  - Solomon-Bougainville: north-east.
"""
import csv
import json
import math
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import sources as S  # noqa: E402

ARC = {"Tonga-Kermadec": (-0.9, -0.44), "New Hebrides": (0.9, 0.44), "Solomon-Bougainville": (0.707, 0.707)}
SHIFT_KM = 50.0


def local_xy(p, q):
    """East and north km from p to q (small distances)."""
    dlon = ((q[1] - p[1] + 180) % 360) - 180
    return (math.radians(dlon) * 6371.0 * math.cos(math.radians(p[0])), math.radians(q[0] - p[0]) * 6371.0)


def build():
    feats = json.loads((RUN / "data" / "pb2002_boundaries.json").read_text())["features"]
    src = list(csv.DictReader(open(RUN / "results" / "tables" / "sources.csv")))
    lines = {region: S.chain([p for name, keep in spec for p in S.pieces(feats, name, keep)])
             for region, spec in S.REGIONS.items()}
    out = []
    for s in src:
        if s["region"] not in lines:
            out.append({"source_id": s["source_id"], "lat": s["lat"], "lon": s["lon"], "shift_km": 0})
            continue
        line = lines[s["region"]]
        p = (float(s["lat"]), float(s["lon"]))
        k = min(range(len(line) - 1), key=lambda i: S.gc_km(p, line[i]) + S.gc_km(p, line[i + 1]))
        tx, ty = local_xy(line[k], line[k + 1])
        n = math.hypot(tx, ty)
        nx, ny = -ty / n, tx / n
        ax, ay = ARC[s["region"]]
        if nx * ax + ny * ay < 0:
            nx, ny = -nx, -ny
        lat = p[0] + math.degrees(SHIFT_KM * ny / 6371.0)
        lon = p[1] + math.degrees(SHIFT_KM * nx / (6371.0 * math.cos(math.radians(p[0]))))
        lon = (lon + 180) % 360 - 180
        out.append({"source_id": s["source_id"], "lat": round(lat, 4), "lon": round(lon, 4), "shift_km": SHIFT_KM})
    with open(RUN / "results" / "tables" / "sources_s6.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "sources written")


def score():
    """H1's statistic with the S6 travel times (analysis.load reads TAB/travel_times.csv and TAB/sources.csv)."""
    from datetime import timedelta
    import numpy as np
    import analysis as A
    tab = A.TAB
    tmp = RUN / "data" / "s6_tab"
    tmp.mkdir(exist_ok=True)
    (tmp / "travel_times.csv").write_bytes((tab / "travel_times_s6.csv").read_bytes())
    (tmp / "sources.csv").write_bytes((tab / "sources.csv").read_bytes())
    A.TAB = tmp
    z, src, TT = A.load()
    A.TAB = tab
    nday = z["slots"].shape[1]
    days = [A.D0 + timedelta(days=i) for i in range(nday)]
    months = np.array([d.year * 12 + d.month for d in days])
    des = z["installed"] & ~z["not_arch"]
    op = des & (z["slots"] >= 48)
    res = A.block(TT, des, op, months)
    (tab / "s6.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"build": build, "score": score}[sys.argv[1]]()
