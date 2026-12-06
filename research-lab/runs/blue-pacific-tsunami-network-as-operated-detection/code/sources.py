"""Tsunami sources (plan section 2.3): 100 km trench segments from PB2002 plus the Hunga Tonga-Hunga Ha'apai vent.

  python3 -I code/sources.py   -> results/tables/sources.csv  (reads data/pb2002_boundaries.json)

Regions (PB2002 boundary names; duplicate features removed by name and coordinates):
  Tonga-Kermadec        TO/PA, plus KE/PA pieces lying wholly north of 37.2 S
  New Hebrides          NH/AU
  Solomon-Bougainville  NB/SS, PA/SS, PA/WL, PA/AU (the 156.3-166.2 E piece)
Pieces are chained end to end by nearest endpoints, starting from the region's northernmost end. The line is cut into
100 km pieces along great-circle distance. A remainder longer than 50 km is its own segment; a shorter one is joined
to the last segment. The source is the point halfway along each segment.
"""
import csv
import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
R_KM = 6371.0
REGIONS = {
    "Tonga-Kermadec": [("TO/PA", None), ("KE/PA", lambda lats: min(lats) >= -37.25)],
    "New Hebrides": [("NH/AU", None)],
    "Solomon-Bougainville": [("NB/SS", None), ("PA/SS", None), ("PA/WL", None),
                             ("PA/AU", lambda lats: max(lats) > -14.5 and min(lats) < -8.0)],
}
HUNGA = (-20.545, -175.393)


def gc_km(a, b):
    (la1, lo1), (la2, lo2) = [(math.radians(p[0]), math.radians(p[1])) for p in (a, b)]
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_KM * math.asin(min(1.0, math.sqrt(h)))


def interp(a, b, f):
    """Point a fraction f of the way from a to b (short segments, so linear in lat/lon with lon unwrapped)."""
    lob = a[1] + ((b[1] - a[1] + 180) % 360 - 180)
    return (a[0] + f * (b[0] - a[0]), a[1] + f * (lob - a[1]))


def pieces(features, name, keep):
    seen, out = set(), []
    for f in features:
        if f["properties"].get("Name") != name:
            continue
        g = f["geometry"]
        parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for cs in parts:
            pts = [(c[1], c[0]) for c in cs]
            key = tuple(round(x, 4) for p in pts for x in p)
            if key in seen or (keep and not keep([p[0] for p in pts])):
                continue
            seen.add(key)
            out.append(pts)
    return out


def chain(ps):
    """Join pieces end to end, starting from the northernmost endpoint."""
    ps = [p[:] for p in ps]
    start = max(ps, key=lambda p: max(p[0][0], p[-1][0]))
    if start[-1][0] > start[0][0]:
        start.reverse()
    line, ps = start, [p for p in ps if p is not start]
    while ps:
        end = line[-1]
        best = min(ps, key=lambda p: min(gc_km(end, p[0]), gc_km(end, p[-1])))
        if gc_km(end, best[-1]) < gc_km(end, best[0]):
            best.reverse()
        gap = gc_km(end, best[0])
        assert gap < 60, f"pieces do not join (gap {gap:.0f} km)"
        line += best[1:] if gap < 1e-6 else best
        ps.remove(best)
    return line


def cut(line, seg=100.0):
    cum = [0.0]
    for a, b in zip(line, line[1:]):
        cum.append(cum[-1] + gc_km(a, b))
    total = cum[-1]
    n = int(total // seg)
    bounds = [i * seg for i in range(n + 1)]
    if total - bounds[-1] > seg / 2:
        bounds.append(total)
    else:
        bounds[-1] = total
    mids = [(bounds[i] + bounds[i + 1]) / 2 for i in range(len(bounds) - 1)]
    lens = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]

    def at(d):
        for i in range(len(cum) - 1):
            if cum[i] <= d <= cum[i + 1]:
                f = (d - cum[i]) / (cum[i + 1] - cum[i]) if cum[i + 1] > cum[i] else 0.0
                return interp(line[i], line[i + 1], f)
        return line[-1]
    return [(at(m), L) for m, L in zip(mids, lens)], total


def main():
    feats = json.loads((RUN / "data" / "pb2002_boundaries.json").read_text())["features"]
    rows = []
    for region, spec in REGIONS.items():
        ps = [p for name, keep in spec for p in pieces(feats, name, keep)]
        line = chain(ps)
        segs, total = cut(line)
        for k, ((lat, lon), L) in enumerate(segs, 1):
            lon = (lon + 180) % 360 - 180
            rows.append({"source_id": f"{region.split('-')[0][:3].upper()}{k:02d}", "region": region,
                         "lat": round(lat, 4), "lon": round(lon, 4), "segment_km": round(L, 1)})
        print(region, f"{total:.0f} km", len(segs), "segments")
    rows.append({"source_id": "HTHH", "region": "Hunga Tonga-Hunga Ha'apai", "lat": HUNGA[0], "lon": HUNGA[1],
                 "segment_km": 0})
    out = RUN / "results" / "tables" / "sources.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "sources")


if __name__ == "__main__":
    main()
