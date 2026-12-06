"""G3 hand trace of one scored row, re-implemented independently of code/score.py and code/truth.py.

  venv/bin/python -I code/hand_trace.py ISSUE "GROUP"    -> prints every step; compares with data/scored_rows_gpcp.csv

Steps, each from the raw inputs:
1. The frozen forecast row (data/outlooks_final.csv).
2. The group's points and the GPCP 2.5-degree cells that contain them (nearest centre, computed here with plain
   arithmetic on the file's coordinate arrays).
3. The three monthly values (mm/day) per cell from the raw GPCP files, days in month, the season total.
4. The 30 season totals for 1991-2020 (from the raw files again), the terciles (10th/11th and 20th/21st values),
   the observed category.
5. The ENSO baseline: training seasons (start months M-1, M, M+1; years 1979 to Y-1; ended at least two months
   before the issue month), Nino 3.4 two months before each season's start, a multinomial logit with an L2 penalty
   of 1.0 on the slopes fitted here by Newton's method (score.py uses BFGS), and the predicted probabilities.
6. RPS of the ICU, the baseline and climatology, written out term by term.
"""
import calendar
import csv
import glob
import re
import sys
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import points  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"


def gpcp_file(y, m):
    f = sorted(glob.glob(str(DATA / "gpcp" / f"gpcp_v02r03_monthly_d{y}{m:02d}_c*.nc")))
    return f[-1] if f else None


def shift(y, m, k):
    t = y * 12 + m - 1 + k
    return t // 12, t % 12 + 1


def cell_index(glat, glon, la, lo):
    i = min(range(len(glat)), key=lambda a: abs(glat[a] - la))
    j = min(range(len(glon)), key=lambda b: min(abs(glon[b] - lo % 360), 360 - abs(glon[b] - lo % 360)))
    return i, j


def season_total(cells, y, m, verbose=False):
    tot = 0.0
    for k in range(3):
        yy, mm = shift(y, m, k)
        f = gpcp_file(yy, mm)
        if f is None:
            return None
        with Dataset(f) as ds:
            pr = np.ma.filled(np.ma.asarray(ds["precip"][:], float), np.nan)
        pr = pr[0] if pr.ndim == 3 else pr
        vals = [pr[i, j] for i, j in cells]
        days = calendar.monthrange(yy, mm)[1]
        month = float(np.mean(vals)) * days
        if verbose:
            print(f"   {yy}-{mm:02d}: cells mm/day {[round(v, 3) for v in vals]} x {days} days = {month:.3f} mm")
        tot += month
    return tot


def newton_mlogit(x, y, lam=1.0, iters=100):
    """Multinomial logit, below = reference. theta = (a1, b1, a2, b2); penalty 0.5*lam*(b1^2 + b2^2)."""
    X = np.column_stack([np.ones_like(x), x])
    th = np.zeros(4)
    for _ in range(iters):
        z = np.column_stack([np.zeros(len(x)), X @ th[:2], X @ th[2:]])
        z -= z.max(axis=1, keepdims=True)
        P = np.exp(z)
        P /= P.sum(axis=1, keepdims=True)
        g = np.zeros(4)
        H = np.zeros((4, 4))
        for c, sl in ((1, slice(0, 2)), (2, slice(2, 4))):
            g[sl] = X.T @ ((y == c).astype(float) - P[:, c])
        for c1, s1 in ((1, slice(0, 2)), (2, slice(2, 4))):
            for c2, s2 in ((1, slice(0, 2)), (2, slice(2, 4))):
                w = P[:, c1] * ((c1 == c2) - P[:, c2])
                H[s1, s2] = -(X * w[:, None]).T @ X
        g[[1, 3]] -= lam * th[[1, 3]]
        H[1, 1] -= lam
        H[3, 3] -= lam
        step = np.linalg.solve(H, g)
        th -= step
        if np.abs(step).max() < 1e-10:
            break
    return th


def rps_terms(p, cat):
    o = [1.0 if k == cat else 0.0 for k in range(3)]
    F1, F2 = p[0], p[0] + p[1]
    O1, O2 = o[0], o[0] + o[1]
    return (F1 - O1) ** 2 + (F2 - O2) ** 2, f"({F1:.4f}-{O1:.0f})^2 + ({F2:.4f}-{O2:.0f})^2"


def main():
    issue, group = int(sys.argv[1]), sys.argv[2]
    row = [r for r in csv.DictReader(open(DATA / "outlooks_final.csv")) if int(r["issue"]) == issue
           and r["group"] == group][0]
    sm, sy = int(row["season_start"]), int(row["season_year_start"])
    p = np.array([float(row["p_below"]), float(row["p_normal"]), float(row["p_above"])])
    print(f"1. Issue {issue} ({row['issue_year']}-{int(row['issue_month']):02d}), {group} (printed '{row['group_raw']}'),"
          f" format {row['fmt']}: {p.round(4).tolist()}, target season starts {sy}-{sm:02d}")
    with Dataset(gpcp_file(2000, 1)) as ds:
        glat = np.asarray(ds["latitude"][:], float)
        glon = np.asarray(ds["longitude"][:], float)
    cells = sorted({cell_index(glat, glon, la, lo) for _, la, lo in points(group)})
    print(f"2. {len(points(group))} points -> cells (lat, lon centres): {[(glat[i], glon[j]) for i, j in cells]}")
    print("3. Target season:")
    obs = season_total(cells, sy, sm, verbose=True)
    print(f"   season total {obs:.3f} mm")
    base = [season_total(cells, y, sm) for y in range(1991, 2021)]
    v = sorted(base)
    lo, hi = (v[9] + v[10]) / 2, (v[19] + v[20]) / 2
    cat = 0 if obs <= lo else (2 if obs >= hi else 1)
    print(f"4. 1991-2020 totals sorted: {[round(x, 1) for x in v]}")
    print(f"   terciles {lo:.3f}, {hi:.3f} -> category {['below', 'normal', 'above'][cat]}")
    nino = {}
    for r in csv.DictReader(open(DATA / "nino34.csv")):
        nino[(int(r["year"]), int(r["month"]))] = float(r["value"])
    tx, ty = [], []
    wy, wm = shift(sy, sm, -1)
    for dm in (-1, 0, 1):
        m2 = (sm - 1 + dm) % 12 + 1
        b2 = sorted(season_total(cells, y, m2) for y in range(1991, 2021))
        l2, h2 = (b2[9] + b2[10]) / 2, (b2[19] + b2[20]) / 2
        for y in range(1979, sy):
            if shift(y, m2, 2) >= (wy, wm):
                continue
            t = season_total(cells, y, m2)
            xv = nino.get(shift(y, m2, -2))
            if t is None or xv is None:
                continue
            tx.append(xv)
            ty.append(0 if t <= l2 else (2 if t >= h2 else 1))
    tx, ty = np.array(tx), np.array(ty)
    mu, sd = tx.mean(), tx.std()
    th = newton_mlogit((tx - mu) / sd, ty)
    x0 = nino[shift(sy, sm, -2)]
    z0 = (x0 - mu) / sd
    zz = np.array([0.0, th[0] + th[1] * z0, th[2] + th[3] * z0])
    pe = np.exp(zz - zz.max())
    pe /= pe.sum()
    print(f"5. Baseline: {len(tx)} training seasons (categories {np.bincount(ty, minlength=3).tolist()}),"
          f" Nino3.4 at {shift(sy, sm, -2)} = {x0}, z = {z0:.3f}; probabilities {pe.round(4).tolist()}")
    ri, ti = rps_terms(p, cat)
    re_, te = rps_terms(pe, cat)
    rc, tc = rps_terms(np.array([1 / 3] * 3), cat)
    print(f"6. RPS ICU {ri:.4f} = {ti}\n   RPS ENSO {re_:.4f} = {te}\n   RPS clim {rc:.4f} = {tc}")
    sr = [r for r in csv.DictReader(open(DATA / "scored_rows_gpcp.csv")) if int(r["issue"]) == issue
          and r["group"] == group]
    if sr:
        s = sr[0]
        print(f"   score.py: cat {s['cat']}, rps_icu {float(s['rps_icu']):.4f}, rps_enso {float(s['rps_enso']):.4f},"
              f" rps_clim {float(s['rps_clim']):.4f}")
        ok = int(s["cat"]) == cat and abs(float(s["rps_icu"]) - ri) < 1e-6 and abs(float(s["rps_enso"]) - re_) < 2e-3
        print("   MATCH" if ok else "   MISMATCH")


if __name__ == "__main__":
    main()
