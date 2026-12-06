"""Download truth and predictors, and build group x season totals (plan section 2). Run only after plan.md and
the frozen forecast table are committed.

  venv/bin/python -I code/truth.py enso     -> data/nino34.csv, data/roni.csv        (CPC indices)
  venv/bin/python -I code/truth.py gpcp     -> data/truth_gpcp.csv, data/gpcp/*.nc   (NCEI GPCP v2.3 monthly)
  venv/bin/python -I code/truth.py cmap     -> data/truth_cmap.csv, data/cmap/*.nc   (NOAA PSL CMAP standard)

Each group's monthly value is the mean over the unique 2.5-degree cells containing any of its points (cell found
from the file's own coordinate arrays: the centre within half a grid step in lat and lon). Monthly totals are
mm/day x days in month; a season total is the sum of three months. Seasons with any missing month are omitted.
All downloaded files are hashed into data/truth_manifest.tsv.
"""
import calendar
import csv
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import COMPOSITE, GROUPS, points  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
UA = "research-lab (open-data study)"
GPCP = "https://www.ncei.noaa.gov/data/global-precipitation-climatology-project-gpcp-monthly/access/"
CMAP = "https://downloads.psl.noaa.gov/Datasets/cmap/std/precip.mon.mean.nc"
NINO = "https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii"
RONI = "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt"
SEAS_END = {"DJF": 2, "JFM": 3, "FMA": 4, "MAM": 5, "AMJ": 6, "MJJ": 7, "JJA": 8, "JAS": 9, "ASO": 10, "SON": 11,
            "OND": 12, "NDJ": 1}


def get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                if r.status == 200:
                    return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"failed {url}: {err!r}")


def record(path, url, body):
    man = DATA / "truth_manifest.tsv"
    new = not man.exists()
    with man.open("a") as f:
        if new:
            f.write("path\turl\tbytes\tsha256\tfetched_utc\n")
        f.write(f"{path.relative_to(RUN)}\t{url}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t"
                f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")


def enso():
    body = get(NINO)
    p = DATA / "raw_nino34.txt"
    p.write_bytes(body)
    record(p, NINO, body)
    rows = []
    for line in body.decode().splitlines()[1:]:
        f = line.split()
        if len(f) >= 10 and f[0].isdigit():
            rows.append((int(f[0]), int(f[1]), float(f[9])))  # NINO3.4 ANOM is the last column
    with (DATA / "nino34.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "value"])
        w.writerows(rows)
    body = get(RONI)
    p = DATA / "raw_roni.txt"
    p.write_bytes(body)
    record(p, RONI, body)
    out = []
    for line in body.decode().splitlines():
        f = line.split()
        if len(f) == 3 and f[0] in SEAS_END and f[1].isdigit():
            y, m = int(f[1]), SEAS_END[f[0]]
            if f[0] == "NDJ":
                y += 1  # NDJ of year Y ends in January of Y+1
            out.append((y, m, float(f[2])))
    with (DATA / "roni.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "value"])  # value of the 3-month season ENDING in this month
        w.writerows(out)
    print("nino34", len(rows), "roni", len(out))


def cells_for(lat, lon, glat, glon):
    dlat = abs(glat[1] - glat[0])
    dlon = abs(glon[1] - glon[0])
    lon360 = lon % 360
    i = int(np.argmin(np.abs(glat - lat)))
    j = int(np.argmin(np.minimum(np.abs(glon % 360 - lon360), 360 - np.abs(glon % 360 - lon360))))
    assert abs(glat[i] - lat) <= dlat / 2 + 1e-6, (lat, glat[i])
    return i, j


def group_cells(glat, glon):
    out = {}
    for g in list(GROUPS) + list(COMPOSITE):
        out[g] = sorted({cells_for(la, lo, glat, glon) for _, la, lo in points(g)})
    return out


def write_truth(name, monthly):
    """monthly: {group: {(year, month): total_mm}} -> data/truth_<name>.csv of 3-month totals."""
    rows = []
    for g, ser in monthly.items():
        ys = sorted({y for y, _ in ser})
        for y in ys:
            for m in range(1, 13):
                ms = []
                for k in range(3):
                    t = y * 12 + (m - 1) + k
                    ms.append(ser.get((t // 12, t % 12 + 1)))
                if all(v is not None and np.isfinite(v) for v in ms):
                    rows.append((g, y, m, round(float(sum(ms)), 3)))
    with (DATA / f"truth_{name}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "year", "start_month", "total"])
        w.writerows(rows)
    print(name, "rows", len(rows))


def gpcp():
    d = DATA / "gpcp"
    d.mkdir(parents=True, exist_ok=True)
    files = []
    # 1979-2023: the last scored season (issue 264, Sep-Nov 2022) ends in 2022; 2023 is a margin. A missing year
    # listing is an error (never treated as an empty year).
    for y in range(1979, 2024):
        idx = get(f"{GPCP}{y}/").decode()
        names = sorted(set(re.findall(r'href="(gpcp_v02r03_monthly_d\d{6}_c\d{8}\.nc)"', idx)))
        months = {re.search(r"_d\d{4}(\d{2})_", n).group(1) for n in names}
        if len(months) != 12:
            raise RuntimeError(f"GPCP {y}: {len(months)} months listed")
        for n in names:
            p = d / n
            if not p.exists():
                body = get(f"{GPCP}{y}/{n}")
                p.write_bytes(body)
                record(p, f"{GPCP}{y}/{n}", body)
                time.sleep(0.3)
            files.append(p)
        time.sleep(0.3)
    monthly, cells = {}, None
    for p in files:
        m = re.search(r"_d(\d{4})(\d{2})_", p.name)
        y, mo = int(m.group(1)), int(m.group(2))
        with Dataset(p) as ds:
            glat = np.asarray(ds.variables["latitude"][:], float)
            glon = np.asarray(ds.variables["longitude"][:], float)
            pr = np.ma.filled(np.ma.asarray(ds.variables["precip"][:], float), np.nan)
        pr = pr[0] if pr.ndim == 3 else pr
        if cells is None:
            cells = group_cells(glat, glon)
        days = calendar.monthrange(y, mo)[1]
        for g, cs in cells.items():
            v = np.nanmean([pr[i, j] for i, j in cs]) if all(np.isfinite(pr[i, j]) for i, j in cs) else np.nan
            monthly.setdefault(g, {})[(y, mo)] = v * days
    write_truth("gpcp", monthly)


def cmap():
    d = DATA / "cmap"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "precip.mon.mean.nc"
    if not p.exists():
        body = get(CMAP)
        p.write_bytes(body)
        record(p, CMAP, body)
    with Dataset(p) as ds:
        glat = np.asarray(ds.variables["lat"][:], float)
        glon = np.asarray(ds.variables["lon"][:], float)
        tv = ds.variables["time"]
        from netCDF4 import num2date
        dates = num2date(tv[:], tv.units)
        pr = np.ma.filled(np.ma.asarray(ds.variables["precip"][:], float), np.nan)
    cells = group_cells(glat, glon)
    monthly = {}
    for t, dt in enumerate(dates):
        days = calendar.monthrange(dt.year, dt.month)[1]
        for g, cs in cells.items():
            vals = [pr[t, i, j] for i, j in cs]
            v = np.nanmean(vals) if all(np.isfinite(vals)) and all(x > -1 for x in vals) else np.nan
            monthly.setdefault(g, {})[(dt.year, dt.month)] = v * days
    write_truth("cmap", monthly)


if __name__ == "__main__":
    {"enso": enso, "gpcp": gpcp, "cmap": cmap}[sys.argv[1]]()
