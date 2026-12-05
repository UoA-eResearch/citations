"""Shared functions for the CRW outlook study (plan.md section 0). numpy / netCDF4 / scikit-learn."""
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
RAW = RUN / "data" / "raw"
STUDY = ["chesterfield_islands", "eastern_new_caledonia", "fiji", "papua_new_guinea", "solomon_islands", "vanuatu",
         "west_papua", "western_new_caledonia",
         "eastern_fsm", "gilbert_islands", "guam", "marshall_islands", "nauru", "northern_cnmi", "palau",
         "phoenix_islands", "western_fsm",
         "austral_islands", "easter_island", "marquesas_islands", "northern_cook_islands", "northern_line_islands",
         "northern_tonga", "pitcairn", "samoas", "society_archipelago", "southern_cook_islands",
         "southern_line_islands", "southern_tonga", "tuamotu_archipelago", "tuvalu", "wallis_futuna",
         "howland_baker", "johnston_atoll", "wake_atoll"]
HAWAII = ["hawaii", "nwhi"]
assert len(STUDY) == 35
LEVELS = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
D0 = date(1985, 1, 1)                     # day index origin for station arrays
PAT = re.compile(r"cfsv2_outlook-(\d{3})perc_4mon-and-wkly_v5_icwk(\d{8})_for_\d{8}to\d{8}\.nc")


# ---------------------------------------------------------------- stations
class Station:
    """Daily arrays indexed by days since 1985-01-01; NaN where a day is missing."""

    def __init__(self, name):
        self.name = name
        lines = (RAW / "stations" / f"{name}.txt").read_text().splitlines()
        hdr = {}
        k = 0
        while not lines[k].startswith("YYYY"):
            if lines[k].strip().endswith(":"):
                hdr[lines[k].strip()[:-1]] = lines[k + 1].strip()
                k += 2
            else:
                k += 1
        self.mmm = float(hdr["Averaged Maximum Monthly Mean"])
        self.lon = float(hdr["Polygon Middle Longitude"])
        self.lat = float(hdr["Polygon Middle Latitude"])
        rows = []
        for ln in lines[k + 1:]:
            f = ln.split()
            if len(f) < 9:
                continue
            rows.append(f)
        last = date(int(rows[-1][0]), int(rows[-1][1]), int(rows[-1][2]))
        n = (last - D0).days + 1
        self.last = last
        self.sst90 = np.full(n, np.nan)
        self.ssta90 = np.full(n, np.nan)
        self.hs90 = np.full(n, np.nan)
        self.dhw = np.full(n, np.nan)
        self.baa = np.full(n, np.nan)
        seen = set()
        for f in rows:
            i = (date(int(f[0]), int(f[1]), int(f[2])) - D0).days
            assert i not in seen, (name, f[:3])
            seen.add(i)
            vals = [float(x) for x in f[3:]]
            # columns: SST_MIN SST_MAX SST@90th_HS SSTA@90th_HS 90th_HS>0 DHW_from_90th_HS>1 [BAA_7day_max]
            self.sst90[i], self.ssta90[i], self.hs90[i], self.dhw[i] = vals[2], vals[3], vals[4], vals[5]
            if len(vals) >= 7:
                self.baa[i] = vals[6]
        self.n_rows = len(rows)
        # Values before the header's first valid DHW / BAA dates are written as 0, not missing: blank them.
        # The header writes these dates as "YYYY DD MM" (e.g. "1985 25 03" = 25 March 1985, 84 days after the start).
        def _first(key):
            y, dd, mm = (int(x) for x in hdr[key].split())
            return date(y, mm, dd)
        self.first_dhw, self.first_baa = _first("First Valid DHW Date"), _first("First Valid BAA Date")
        self.dhw[:max(0, self.idx(self.first_dhw))] = np.nan
        self.baa[:max(0, self.idx(self.first_baa))] = np.nan

    @staticmethod
    def idx(d):
        return (d - D0).days

    def event(self, start, stop, thr=3):
        """1/0 if BAA_7day_max >= thr on a day d with d-6 >= start and d < stop; None if any such day is missing."""
        a, b = self.idx(start) + 6, self.idx(stop)
        if b > len(self.baa) or a < 0:
            return None
        seg = self.baa[a:b]
        if np.isnan(seg).any():
            return None
        return int((seg >= thr).any())

    def features(self, t0):
        """Baseline features 1-5 at IC Sunday t0 (days up to and including t0). None if any input is missing."""
        i = self.idx(t0)
        if i - 27 < 0 or i >= len(self.dhw):
            return None
        f = [self.dhw[i], min(self.baa[i], 4.0), np.mean(self.hs90[i - 27:i + 1]), np.mean(self.ssta90[i - 6:i + 1]),
             np.mean(self.sst90[i - 6:i + 1]) - self.mmm]
        if any(np.isnan(x) for x in f):
            return None
        return f


# ---------------------------------------------------------------- RONI
def load_roni():
    seas = {"DJF": 2, "JFM": 3, "FMA": 4, "MAM": 5, "AMJ": 6, "MJJ": 7, "JJA": 8, "JAS": 9, "ASO": 10, "SON": 11,
            "OND": 12, "NDJ": 1}
    out = {}
    for ln in (RAW / "meta" / "RONI.ascii.txt").read_text().splitlines()[1:]:
        f = ln.split()
        if len(f) != 3:
            continue
        end_month = seas[f[0]]
        yr = int(f[1]) + (1 if f[0] == "NDJ" else 0)     # NDJ YYYY ends in January YYYY+1
        out[(yr, end_month)] = float(f[2])
    return out


def roni_at(roni, t0):
    """RONI for the season ending two calendar months before t0's month (plan.md section 0)."""
    m = t0.month - 2
    y = t0.year
    while m <= 0:
        m += 12
        y -= 1
    return roni.get((y, m))


# ---------------------------------------------------------------- polygons and cells
def station_polygons():
    d = json.loads((RAW / "meta" / "vs_polygons.json").read_text())
    polys = {}
    for f in d["features"]:
        key = f["properties"]["gauge_page"].replace(".php", "")
        g = f["geometry"]
        rings = []
        if g["type"] == "Polygon":
            rings = [g["coordinates"][0]]
        elif g["type"] == "MultiPolygon":
            rings = [p[0] for p in g["coordinates"]]
        polys.setdefault(key, []).extend(rings)
    return polys


def _inside(px, py, ring):
    """Ray casting; ring is a list of [lon, lat] with lon already in 0-360."""
    inside = False
    n = len(ring)
    j = n - 1
    for k in range(n):
        xi, yi = ring[k]
        xj, yj = ring[j]
        if (yi > py) != (yj > py):
            x_at = (xj - xi) * (py - yi) / (yj - yi) + xi
            if px < x_at:
                inside = not inside
        j = k
    return inside


def station_cells(rings, lat, lon, valid):
    """Indices (iy, ix) of valid-water 0.5 deg cells whose centres fall inside any ring; fallback: nearest valid cell
    to the centroid (mean of all vertices). Returns (cells, used_fallback, centroid_cell)."""
    cells = set()
    allx, ally = [], []
    for ring in rings:
        r = [[(x + 360) % 360, y] for x, y in ring]
        # unwrap rings that cross 0/360 so ray casting works
        xs = [p[0] for p in r]
        if max(xs) - min(xs) > 180:
            r = [[x + 360 if x < 180 else x, y] for x, y in r]
        allx += [p[0] for p in r]
        ally += [p[1] for p in r]
        x0, x1 = min(p[0] for p in r), max(p[0] for p in r)
        y0, y1 = min(p[1] for p in r), max(p[1] for p in r)
        iy = np.where((lat >= y0) & (lat <= y1))[0]
        for ixx in range(len(lon)):
            for cand in (lon[ixx], lon[ixx] + 360):
                if x0 <= cand <= x1:
                    for j in iy:
                        if valid[j, ixx] and _inside(cand, lat[j], r):
                            cells.add((int(j), int(ixx)))
    cx, cy = float(np.mean(allx)) % 360, float(np.mean(ally))
    dlon = np.abs(((lon[None, :] - cx) + 180) % 360 - 180) * np.cos(np.radians(cy))
    dist = np.hypot(dlon, lat[:, None] - cy)
    dist = np.where(valid, dist, np.inf)
    jc, ic = np.unravel_index(np.argmin(dist), dist.shape)
    centroid_cell = (int(jc), int(ic))
    if not cells:
        return [centroid_cell], True, centroid_cell
    return sorted(cells), False, centroid_cell


# ---------------------------------------------------------------- outlook files
def issue_files(year_dir_glob):
    """{icwk: {perc: path}} from file names."""
    out = {}
    for p in sorted(RAW.glob(year_dir_glob)):
        m = PAT.fullmatch(p.name)
        if m:
            out.setdefault(m.group(2), {})[int(m.group(1))] = p
    return out


def read_issue(files, layers=("CRW_BAA_FourMonth",)):
    """Read the ten percentile files of one issue. Returns dict with lat, lon, valid mask, levels[layer] as
    int array (10, ny, nx) ordered by LEVELS, start/stop dates, date_issued, and a monotonicity-violation count."""
    import netCDF4
    out = {"levels": {}}
    stack = {ly: [] for ly in layers}
    meta = None
    for p in LEVELS:
        with netCDF4.Dataset(files[p]) as d:
            if meta is None:
                meta = dict(lat=np.array(d["lat"][:]), lon=np.array(d["lon"][:]),
                            valid=np.array(d["surface_flag"][:]) == 0,
                            start=datetime.strptime(d.getncattr("start_time")[:8], "%Y%m%d").date(),
                            stop=datetime.strptime(d.getncattr("stop_time")[:8], "%Y%m%d").date(),
                            date_issued=d.getncattr("date_issued"),
                            source=d.getncattr("source"), product_version=d.getncattr("product_version"))
                for ly in layers:
                    if ly.startswith("CRW_BAA_Week"):
                        v = d[ly]
                        meta.setdefault("week_windows", {})[ly] = (v.getncattr("start_time")[:8],
                                                                     v.getncattr("stop_time")[:8])
            for ly in layers:
                a = np.ma.filled(d[ly][0, :, :], -5).astype(np.int8)
                stack[ly].append(a)
    out.update(meta)
    viol = 0
    for ly in layers:
        arr = np.stack(stack[ly])                     # (10, ny, nx), LEVELS ascending
        viol += int((np.diff(np.where(arr < 0, 0, arr).astype(int), axis=0) > 0).sum())
        out["levels"][ly] = arr
    out["monotonicity_violations"] = viol
    return out


def cell_prob(levels_stack, thr=3):
    """p_c = max p in LEVELS/100 with level >= thr; 0 if none. levels_stack: (10, ...) int."""
    hit = levels_stack >= thr
    p = np.zeros(levels_stack.shape[1:])
    for k, lv in enumerate(LEVELS):
        p = np.where(hit[k], lv / 100.0, p)
    return p


def station_prob(pgrid, cells, how="p90"):
    v = np.array([pgrid[j, i] for j, i in cells])
    if how == "p90":
        return float(np.percentile(v, 90, method="higher"))
    if how == "max":
        return float(v.max())
    raise ValueError(how)


def nbhd_max(pgrid, cell):
    j, i = cell
    ny, nx = pgrid.shape
    return float(max(pgrid[jj, ii % nx] for jj in range(max(0, j - 1), min(ny, j + 2)) for ii in (i - 1, i, i + 1)))


# ---------------------------------------------------------------- baseline
def crw_window(t0):
    """The Four-Month Outlook composite window for IC Sunday t0 (found in the pilot, D4): it starts 8 days after t0
    (the Monday that begins weekly layer 2) and ends on the last Sunday of the fourth calendar month, counting from
    the month that holds the Sunday ending the first composite week. Returns (start, stop) with stop exclusive."""
    import calendar
    start = t0 + timedelta(8)
    m0 = start + timedelta(6)
    y, m = m0.year, m0.month + 3
    if m > 12:
        y, m = y + 1, m - 12
    last = date(y, m, calendar.monthrange(y, m)[1])
    last_sun = last - timedelta((last.weekday() - 6) % 7)
    return start, last_sun + timedelta(1)


def sundays(first, last):
    d = first + timedelta((6 - first.weekday()) % 7)
    while d <= last:
        yield d
        d += timedelta(7)


def season_counts(train_rows):
    """{station: (k[12], n[12])}: events and pseudo-issues by window-start month (index 0 = January)."""
    out = {}
    for r in train_rows:
        k, n = out.setdefault(r["station"], (np.zeros(12), np.zeros(12)))
        m = r["start"].month - 1
        n[m] += 1
        k[m] += r["e"]
    return out


def season_base_rate(counts, station, start_month):
    """Plan feature 9: logit((k + 0.5) / (n + 1)) over this station's training rows whose window-start month is
    within +-1 calendar month of start_month. Returns (logit, probability)."""
    k = n = 0.0
    if station in counts:
        kk, nn = counts[station]
        for dm in (-1, 0, 1):
            m = (start_month - 1 + dm) % 12
            k += kk[m]
            n += nn[m]
    p = (k + 0.5) / (n + 1)
    return float(np.log(p / (1 - p))), float(p)


def bootstrap_index(n, block, reps, seed):
    rng = np.random.default_rng(seed)
    nb = -(-n // block)
    st = rng.integers(0, n, size=(reps, nb))
    return ((st[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(reps, nb * block)[:, :n]


def bss_ci(se_a_by_week, se_b_by_week, block, reps=9999, seed=20261206):
    """BSS = 1 - sum(se_a)/sum(se_b) with weekly-block bootstrap. Inputs: per-issue sums of squared errors
    (issues in time order, all stations of an issue together)."""
    a = np.asarray(se_a_by_week, float)
    b = np.asarray(se_b_by_week, float)
    bss = 1 - a.sum() / b.sum()
    idx = bootstrap_index(len(a), block, reps, seed)
    bb = 1 - a[idx].sum(1) / b[idx].sum(1)
    lo, hi = np.percentile(bb, [2.5, 97.5])
    return float(bss), float(lo), float(hi), bb
