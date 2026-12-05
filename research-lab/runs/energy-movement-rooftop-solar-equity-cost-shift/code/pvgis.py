"""PVGIS-ERA5 annual yield (kWh per kWp) at a representative point of every 2023 SA2.

  venv/bin/python -I code/pvgis.py   -> data/raw/pvgis/yields.csv (+ raw JSON per SA2)

Fixed settings (plan.md): 1 kWp, 14% system loss, 25 degree tilt, north-facing (PVGIS aspect 180), PVGIS-ERA5,
horizon from the DEM. About 4 requests a second. A failed call is recorded as an error, never as a yield.
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import geopandas as gpd
import pandas as pd

RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "data" / "raw"
OUT = RAW / "pvgis"
API = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"
UA = {"User-Agent": "research-lab (open-data study)"}
PARAMS = dict(peakpower=1, loss=14, angle=25, aspect=180, raddatabase="PVGIS-ERA5", outputformat="json")


def sa2_points():
    parts = [gpd.read_file(p) for p in sorted((RAW / "sa2").glob("sa2_2023_off*.geojson"))]
    g = pd.concat(parts, ignore_index=True).set_crs(2193, allow_override=True)
    g["geometry"] = g.geometry.make_valid().representative_point()
    g = g.to_crs(4326)
    return pd.DataFrame({"sa2": g["SA22023_V1_00"].astype(str), "lat": g.geometry.y.round(4),
                         "lon": g.geometry.x.round(4), "land_km2": g["LAND_AREA_SQ_KM"]})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pts = sa2_points()
    if "--reverse" in sys.argv:  # a second fetcher from the other end; a final plain run writes the full yields.csv
        pts = pts.iloc[::-1]
    rows = []
    for k, r in pts.iterrows():
        f = OUT / f"{r.sa2}.json"
        if not f.exists():
            q = urllib.parse.urlencode(dict(lat=r.lat, lon=r.lon if r.lon > 0 else r.lon + 360, **PARAMS))
            err = ""
            for t in range(3):
                try:
                    with urllib.request.urlopen(urllib.request.Request(f"{API}?{q}", headers=UA), timeout=60) as resp:
                        f.write_bytes(resp.read())
                    err = ""
                    break
                except Exception as e:  # noqa: BLE001
                    err = str(e)[:200]
                    time.sleep(3 * (t + 1))
            time.sleep(0.25)
            if err:
                rows.append(dict(sa2=r.sa2, lat=r.lat, lon=r.lon, land_km2=r.land_km2, e_y="", error=err))
                continue
        try:
            d = json.loads(f.read_text())
            rows.append(dict(sa2=r.sa2, lat=r.lat, lon=r.lon, land_km2=r.land_km2,
                             e_y=d["outputs"]["totals"]["fixed"]["E_y"], error=""))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(sa2=r.sa2, lat=r.lat, lon=r.lon, land_km2=r.land_km2, e_y="", error=f"parse: {e}"[:200]))
        if k % 200 == 0:
            print(k, len(pts), flush=True)
    with open(OUT / "yields.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    bad = sum(1 for r in rows if r["error"])
    print(f"yields: {len(rows)} SA2s, {bad} errors")


if __name__ == "__main__":
    main()
