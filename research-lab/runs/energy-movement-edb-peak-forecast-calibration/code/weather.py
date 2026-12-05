"""S5 weather: winter heating degree days at each EDB's zone-substation centroid (plan.md S5).

The Commission's 2026 substation points (NZTM, EPSG:2193) give a centroid per EDB, and Open-Meteo ERA5 daily mean
temperature gives winter (June-August) HDD at base 18 °C. A disclosure year y ends on 31 March y, so its winter peak
falls in June-August of calendar year y-1.

  venv/bin/python -I code/weather.py   -> data/hdd.csv, results/tables/edb_centroids.json
"""
import json
import sqlite3
import struct
import sys
import time
import urllib.request
from pathlib import Path

import duckdb
import pandas as pd
from pyproj import Transformer
from rapidfuzz import fuzz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

c = sqlite3.connect(f"file:{L.RAW / 'zone_substations_2026.gpkg'}?mode=ro", uri=True)
tr = Transformer.from_crs(2193, 4326, always_xy=True)


def gp_point(blob):
    flags = blob[3]
    env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(flags >> 1) & 7]
    wkb = blob[8 + env:]
    bo = "<" if wkb[0] == 1 else ">"
    x, y = struct.unpack(bo + "dd", wkb[5:21])
    return x, y


pts = []
for edb, g in c.execute("SELECT edb, geom FROM substation_points WHERE geom IS NOT NULL"):
    x, y = gp_point(g)
    lon, lat = tr.transform(x, y)
    pts.append((edb, lon, lat))
P = pd.DataFrame(pts, columns=["edb_geo", "lon", "lat"])
P = P[P["lat"].between(-48, -34) & P["lon"].between(166, 179)]
names = [r[0] for r in duckdb.connect().execute(f"SELECT DISTINCT edb FROM '{L.PARQUET}' WHERE schedule ILIKE 'SCHEDULE 9e%'").fetchall()]
cent = {}
for geo, g in P.groupby("edb_geo"):
    best = max(names, key=lambda n: fuzz.token_set_ratio(L.norm_name(n), L.norm_name(geo)))
    sc = fuzz.token_set_ratio(L.norm_name(best), L.norm_name(geo))
    if sc >= 80:
        cent.setdefault(best, []).append((geo, float(g["lon"].mean()), float(g["lat"].mean()), len(g), sc))
out, rows = {}, []
for edb, lst in cent.items():
    n = sum(x[3] for x in lst)
    lon = sum(x[1] * x[3] for x in lst) / n
    lat = sum(x[2] * x[3] for x in lst) / n
    out[edb] = dict(lon=lon, lat=lat, points=n, geo_names=[x[0] for x in lst], scores=[x[4] for x in lst])
out["_unmatched_parquet_edbs"] = sorted(set(names) - set(cent))
(L.TAB / "edb_centroids.json").write_text(json.dumps(out, indent=1))
for edb, o in out.items():
    if edb.startswith("_"):
        continue
    url = (f"https://archive-api.open-meteo.com/v1/archive?latitude={o['lat']:.4f}&longitude={o['lon']:.4f}"
           "&start_date=2012-06-01&end_date=2025-08-31&daily=temperature_2m_mean&timezone=Pacific%2FAuckland")
    req = urllib.request.Request(url, headers={"User-Agent": "research-lab (open-data study)"})
    for attempt in range(4):
        try:
            js = json.load(urllib.request.urlopen(req, timeout=60))
            break
        except Exception as ex:  # noqa: BLE001
            print("retry", edb, ex); time.sleep(10 * (attempt + 1))
    else:
        raise SystemExit(f"Open-Meteo failed for {edb}")
    d = pd.DataFrame({"date": pd.to_datetime(js["daily"]["time"]), "t": js["daily"]["temperature_2m_mean"]})
    w = d[d["date"].dt.month.isin([6, 7, 8])].copy()
    w["hdd"] = (18.0 - w["t"]).clip(lower=0)
    for yr, g in w.groupby(w["date"].dt.year):
        rows.append(dict(edb=edb, dy=int(yr) + 1, hdd=float(g["hdd"].sum()), days=int(g["t"].notna().sum())))
    time.sleep(1.0)
pd.DataFrame(rows).to_csv(L.DATA / "hdd.csv", index=False)
print(len(out) - 1, "EDBs with centroids; unmatched:", out["_unmatched_parquet_edbs"])
