"""Reviewer's independent core: builds L from the cached tidy CSV (r_read.py) and implements the D1 detector,
LOO baseline, 15% rule, F and district totals from scratch. Does not import the study's code."""
import csv
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"


def ym(s):  # '2015-01-31T00:00:00' -> month index from 2015-01
    y, m = int(s[:4]), int(s[5:7])
    return (y - 2015) * 12 + (m - 1)


def lab(i):
    return f"{2015 + i // 12}-{i % 12 + 1:02d}"


def mi(s):
    y, m = s.split("-")
    return (int(y) - 2015) * 12 + int(m) - 1


NM = mi("2026-06") + 1
WIN = list(range(mi("2024-07"), mi("2026-06") + 1))
COVID = set(range(mi("2020-03"), mi("2021-12") + 1))
BASE = [t for t in range(mi("2015-02"), mi("2023-12") + 1) if t not in COVID]
BASE_YEARS = [2015, 2016, 2017, 2018, 2019, 2022, 2023]
LOG85 = np.log(0.85)


def load(path=CACHE / "fsa_q4.csv", impute=None, ucol="Waiting under 120 days", tcol="Total Waiting", extra_key=None):
    """Returns cells (list of keys), L matrix (cells x NM) with NaN for absent/masked, plus U and T matrices."""
    acc = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            k = (r["District"], r["Specialty"])
            t = ym(r["Month End Date"])
            u, tt = r[ucol], r[tcol]
            um, tm = u == "<5", tt == "<5"
            if impute is None and (um or tm):
                uv = tv = np.nan
            else:
                uv = impute if um else float(u)
                tv = impute if tm else float(tt)
            a = acc.setdefault(k, {})
            pu, pt = a.get(t, (0.0, 0.0))
            a[t] = (pu + uv, pt + tv)   # sums over ethnicity rows when present (elective); NaN propagates
    cells = sorted(acc)
    U = np.full((len(cells), NM), np.nan); T = U.copy()
    for i, k in enumerate(cells):
        for t, (u, tt) in acc[k].items():
            U[i, t], T[i, t] = u, tt
    Lm = T - U
    if impute is not None:
        Lm = np.where(np.isnan(Lm), np.nan, np.maximum(Lm, 0))
    return cells, Lm, U, T


def excess(Lm, half=6, min_local=6):
    r = np.full_like(Lm, np.nan)
    r[:, 1:] = np.log((Lm[:, 1:] + 1) / (Lm[:, :-1] + 1))
    e = np.full_like(Lm, np.nan)
    n = Lm.shape[1]
    for t in range(n):
        idx = [s for s in range(t - half, t + half + 1) if 0 <= s < n and s != t]
        nb = r[:, idx]
        cnt = (~np.isnan(nb)).sum(1)
        med = np.array([np.median(row[~np.isnan(row)]) if c >= min_local else np.nan for row, c in zip(nb, cnt)])
        e[:, t] = r[:, t] - med
    return e, r


def pct_rows(X, cols, q, min_n):
    out = np.full(X.shape[0], np.nan)
    n = np.zeros(X.shape[0], int)
    for i in range(X.shape[0]):
        v = X[i, cols]
        v = v[~np.isnan(v)]
        n[i] = len(v)
        if len(v) >= min_n and len(v) > 0:
            out[i] = np.percentile(v, q)   # numpy default = type 7 linear
    return out, n


def flaggable(Lm, e, thr, cols, min_stock=20):
    cols = np.array(cols)
    Lp = Lm[:, cols - 1]
    ok = (~np.isnan(e[:, cols])) & (~np.isnan(Lp)) & (Lp >= min_stock) & (~np.isnan(Lm[:, cols])) & (~np.isnan(thr))[:, None]
    return ok


def detect(Lm, e, thr, cols, use_pct=True, min_stock=20):
    ok = flaggable(Lm, e, thr, cols, min_stock)
    ec = e[:, np.array(cols)]
    with np.errstate(invalid="ignore"):
        f = ok & (ec < LOG85)
        if use_pct:
            f &= ec < thr[:, None]
    return f, ok


def loo(Lm, e, q=1.0, use_pct=True, min_base=36, years=BASE_YEARS, base=BASE, min_stock=20):
    _, nfull = pct_rows(e, base, q, 0)
    F, OK, C = [], [], []
    for y in years:
        yc = [t for t in base if 2015 + t // 12 == y]
        oc = [t for t in base if 2015 + t // 12 != y]
        thr, _ = pct_rows(e, oc, q, 1)
        thr[nfull < min_base] = np.nan
        f, ok = detect(Lm, e, thr, yc, use_pct, min_stock)
        F.append(f); OK.append(ok); C += yc
    return np.concatenate(F, 1), np.concatenate(OK, 1), C
