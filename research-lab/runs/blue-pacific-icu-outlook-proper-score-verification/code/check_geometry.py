"""Check every geometry point against Natural Earth 10m admin-0 map subunits (G6 for the coordinates).

  venv/bin/python -I code/check_geometry.py   -> results/tables/geometry_check.csv; exit 1 if any point fails

A point passes if it lies within 25 km of a polygon whose ADM0_A3 (or SU_A3 / GU_A3) equals the group's code, or,
for atolls too small for that layer, within 25 km of a Natural Earth 10m minor-islands polygon and within 400 km of
the group's admin-0 polygon.
Distances use a local equirectangular approximation, adequate at 25 km.
"""
import csv
import json
import math
import sys
from pathlib import Path

from shapely.geometry import Point, shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import GROUPS  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
NE = RUN / "data" / "ne" / "ne_10m_admin_0_map_subunits.geojson"
MINOR = RUN / "data" / "ne" / "ne_10m_minor_islands.geojson"
TOL_KM = 25.0


def main():
    feats = json.loads(NE.read_text())["features"]
    by = {}
    for f in feats:
        p = f["properties"]
        codes = {p.get(k) for k in ("ADM0_A3", "SU_A3", "GU_A3", "ISO_A3", "ADM0_A3_US") if p.get(k)}
        g = shape(f["geometry"])
        for c in codes:
            by.setdefault(c, []).append(g)
    minor = [shape(f["geometry"]) for f in json.loads(MINOR.read_text())["features"]]

    def km(geoms, lat, lon):
        best = math.inf
        for g in geoms:
            for lon2 in (lon, lon + 360, lon - 360):
                d = g.distance(Point(lon2, lat))
                if d == 0:
                    return 0.0
                best = min(best, d * 111.32 * max(math.cos(math.radians(lat)), 0.2))
        return best

    rows, bad = [], 0
    for grp, (code, pts) in GROUPS.items():
        polys = by.get(code, [])
        for name, lat, lon in pts:
            best = math.inf
            for g in polys:
                for lon2 in (lon, lon + 360, lon - 360):
                    d_deg = g.distance(Point(lon2, lat))
                    if d_deg == 0:
                        best = 0.0
                        break
                    # convert degrees to km conservatively (the smaller of the lat/lon scale)
                    best = min(best, d_deg * 111.32 * max(math.cos(math.radians(lat)), 0.2))
                if best == 0:
                    break
            ok, via = best <= TOL_KM, "admin0"
            km_minor = ""
            if not ok:
                km_minor = km(minor, lat, lon)
                ok, via = (km_minor <= TOL_KM and best <= 400), "minor_islands"
                km_minor = round(km_minor, 2)
            bad += not ok
            rows.append(dict(group=grp, code=code, point=name, lat=lat, lon=lon, polygons=len(polys),
                             km_to_admin0=round(best, 2) if best < math.inf else "", km_to_minor_island=km_minor,
                             via=via if ok else "", ok=int(ok)))
    out = RUN / "results" / "tables" / "geometry_check.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} points, {bad} fail")
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
