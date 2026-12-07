"""Long-wave tsunami travel times by fast marching (plan section 2.4).

  venv/bin/python -I code/travel.py grid [--res 2]     -> data/grid_<res>m.npz (Mercator depth grid)
  venv/bin/python -I code/travel.py run [--res 2]      -> results/tables/travel_times[_<res>m].csv
                                                          (sources.csv x inventory.csv)
  venv/bin/python -I code/travel.py capitals [--res 2]   -> results/tables/travel_times_capitals.csv (S7; targets
                                                          snapped to the nearest cell >= 20 m deep)
  venv/bin/python -I code/travel.py points SRC.csv OUT.csv [--res 2]
                                                       -> travel times from arbitrary sources
                                                          (validation events) to the inventory

Grid:
  - ETOPO 2022 60 arc-second surface elevation, cut to 120E-70W and 60S-60N (unwrapped across 180), block-averaged
    to `res` arc-minutes, then resampled (linear in latitude) onto a Mercator grid with the same number of rows.
  - Cells shallower than 20 m (or land) are barriers.
  - Speed is sqrt(g h) / cos(latitude), in Mercator metres per second.
  - scikit-fmm second-order travel time.
Snapping:
  - a source cell that is a barrier moves to the nearest cell at least 20 m deep;
  - a station cell shallower than 500 m moves to the nearest cell at least 500 m deep.
  - Both moves are logged in the output.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import skfmm
import tifffile

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
TIF = DATA / "etopo" / "ETOPO_2022_v1_60s_N90W180_surface.tif"
G, R_E = 9.81, 6371000.0
LON0, LON1, LAT0, LAT1 = 120.0, 290.0, -60.0, 60.0
MIN_DEPTH, STATION_DEPTH = 20.0, 500.0


def merc_y(lat):
    return R_E * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))


def inv_merc(y):
    return np.degrees(2 * np.arctan(np.exp(y / R_E)) - np.pi / 2)


def load_etopo():
    with tifffile.TiffFile(TIF) as t:
        page = t.pages[0]
        tie = page.tags["ModelTiepointTag"].value
        scale = page.tags["ModelPixelScaleTag"].value
        geokeys = page.tags["GeoKeyDirectoryTag"].value
        z = page.asarray()
    # GTRasterTypeGeoKey (1025): 1 = PixelIsArea, 2 = PixelIsPoint
    keys = {geokeys[i]: geokeys[i + 3] for i in range(4, len(geokeys), 4)}
    area = keys.get(1025, 1) == 1
    dx, dy = scale[0], scale[1]
    x0, y0 = tie[3], tie[4]
    off = 0.5 if area else 0.0
    lons = x0 + (np.arange(z.shape[1]) + off) * dx
    lats = y0 - (np.arange(z.shape[0]) + off) * dy
    return z, lons, lats


def build_grid(res):
    z, lons, lats = load_etopo()
    lon360 = np.where(lons < 0, lons + 360, lons)
    order = np.argsort(lon360)
    lon360, z = lon360[order], z[:, order]
    cols = (lon360 >= LON0) & (lon360 < LON1)
    rows = (lats <= LAT1) & (lats >= LAT0)
    z, lon360, lats = z[np.ix_(rows, cols)], lon360[cols], lats[rows]
    k = int(res)
    nr, nc = (z.shape[0] // k) * k, (z.shape[1] // k) * k
    z = z[:nr, :nc].reshape(nr // k, k, nc // k, k).mean(axis=(1, 3))
    lon_c = lon360[:nc].reshape(-1, k).mean(axis=1)
    lat_c = lats[:nr].reshape(-1, k).mean(axis=1)              # north to south
    ym = np.linspace(merc_y(lat_c[0]), merc_y(lat_c[-1]), len(lat_c))
    lat_m = inv_merc(ym)
    fi = np.interp(lat_m, lat_c[::-1], np.arange(len(lat_c))[::-1])   # fractional row index in lat_c
    i0 = np.clip(np.floor(fi).astype(int), 0, len(lat_c) - 2)
    w = (fi - i0)[:, None]
    zm = (1 - w) * z[i0] + w * z[i0 + 1]
    np.savez_compressed(DATA / f"grid_{res}m.npz", elev=zm.astype(np.float32), lon=lon_c, lat=lat_m, ym=ym)
    print("grid", zm.shape, "lat", lat_m[0], lat_m[-1], "lon", lon_c[0], lon_c[-1])


def load_grid(res):
    g = np.load(DATA / f"grid_{res}m.npz")
    return g["elev"], g["lon"], g["lat"], g["ym"]


def cell(lon, lat, lons, lats):
    lon = lon + 360 if lon < 0 else lon
    return int(np.argmin(np.abs(lats - lat))), int(np.argmin(np.abs(lons - lon)))


def snap(i, j, depth, need, maxr=60):
    if depth[i, j] >= need:
        return i, j, 0
    for r in range(1, maxr + 1):
        a, b = max(0, i - r), min(depth.shape[0], i + r + 1)
        c, d = max(0, j - r), min(depth.shape[1], j + r + 1)
        win = depth[a:b, c:d]
        ii, jj = np.nonzero(win >= need)
        if len(ii):
            dd = (ii + a - i) ** 2 + (jj + c - j) ** 2
            k = int(np.argmin(dd))
            return int(ii[k] + a), int(jj[k] + c), r
    raise ValueError(f"no cell >= {need} m within {maxr} cells of ({i},{j})")


def stations():
    out = []
    for r in csv.DictReader(open(TAB / "inventory.csv")):
        key = r["station"] if r["source"] == "ndbc" else f"{r['station']}/{r['sensor']}"
        out.append((key, float(r["lat"]), float(r["lon"])))
    return out


def solve(srcs, res, out_path, targets=None, target_depth=STATION_DEPTH):
    elev, lons, lats, ym = load_grid(res)
    depth = np.where(elev < 0, -elev, 0.0)
    mask = depth < MIN_DEPTH
    speed = np.sqrt(G * np.maximum(depth, MIN_DEPTH)) / np.cos(np.radians(lats))[:, None]
    dx = [abs(ym[1] - ym[0]), R_E * math.radians(lons[1] - lons[0])]
    st = []
    for key, la, lo in (targets if targets is not None else stations()):
        i, j = cell(lo, la, lons, lats)
        si, sj, moved = snap(i, j, depth, target_depth)
        st.append((key, si, sj, moved))
    rows = []
    for sid, la, lo in srcs:
        i, j = cell(lo, la, lons, lats)
        si, sj, moved = snap(i, j, depth, MIN_DEPTH)
        phi = np.ones_like(depth)
        phi[si, sj] = -1
        tt = skfmm.travel_time(np.ma.MaskedArray(phi, mask), speed, dx=dx, order=2)
        for key, ti, tj, smoved in st:
            v = tt[ti, tj]
            if np.ma.is_masked(v) and targets is not None:
                # D8 (capitals only): a coastal point cut off from the ocean by the 20 m barrier (a lagoon behind
                # reefs) takes the travel time of the nearest connected water cell
                for r in range(1, 61):
                    win = tt[max(0, ti - r):ti + r + 1, max(0, tj - r):tj + r + 1]
                    if win.count():
                        ii, jj = np.nonzero(~np.ma.getmaskarray(win))
                        a0, c0 = max(0, ti - r), max(0, tj - r)
                        k = int(np.argmin((ii + a0 - ti) ** 2 + (jj + c0 - tj) ** 2))
                        v = tt[ii[k] + a0, jj[k] + c0]
                        smoved = f"{smoved}+{r}"
                        break
            minutes = None if np.ma.is_masked(v) else round(float(v) / 60.0, 3)
            rows.append({"source_id": sid, "station": key, "minutes": minutes, "source_snap_cells": moved,
                         "station_snap_cells": smoved})
        print(sid, "done", flush=True)
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    args = sys.argv[1:]
    res = int(args[args.index("--res") + 1]) if "--res" in args else 2
    if args[0] == "grid":
        build_grid(res)
    elif args[0] == "run":
        srcs = [(r["source_id"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(TAB / "sources.csv"))]
        solve(srcs, res, TAB / ("travel_times.csv" if res == 2 else f"travel_times_{res}m.csv"))
    elif args[0] == "capitals":
        srcs = [(r["source_id"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(TAB / "sources.csv"))]
        caps = [(r["capital"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(RUN / "code" / "capitals.csv"))]
        solve(srcs, res, TAB / "travel_times_capitals.csv", targets=caps, target_depth=MIN_DEPTH)
    elif args[0] == "points":
        srcs = [(r["source_id"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(args[1]))]
        solve(srcs, res, Path(args[2]))


if __name__ == "__main__":
    main()
