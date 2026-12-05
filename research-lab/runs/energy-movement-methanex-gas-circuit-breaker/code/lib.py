"""Shared estimators for the Methanex circuit-breaker study (plan.md sections 0-2). Standard numpy/pandas only.

Used by code/analyse.py and code/synthetic_checks.py, so the synthetic check exercises the same functions.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
SEED, B = 20261205, 2000

M_COLS = ["Methanex Motunui", "Methanex Waitara Valley"]
G_COLS = ["Huntly Power Station", "TCC", "Stratford peaker", "Junction Road", "Te Rapa"]
F_COLS = ["Pohokura", "Maui", "McKee/Mangahewa", "Turangi and Kowhai", "Kupe", "Kapuni", "Kaimiro", "Mokoia", "Cheal",
          "Sidewinder"]


def load_panel():
    p = pd.read_csv(DATA / "panel.csv", parse_dates=["date"], keep_default_na=False, na_values=[""])
    return p.set_index("date").sort_index()


def baseline_median(panel, start, days=90):
    """Median M over the `days` days before `start` (plan: primary baseline)."""
    s = pd.Timestamp(start)
    w = panel.loc[s - pd.Timedelta(days=days): s - pd.Timedelta(days=1), "M"].dropna()
    return float(w.median()), int(len(w))


def release(panel, start, end, base):
    """Net release R = sum over W of (base - M(t)), in PJ; base is a number or a Series indexed like panel."""
    w = panel.loc[pd.Timestamp(start): pd.Timestamp(end)]
    m = w["M"]
    b = base.loc[w.index] if isinstance(base, pd.Series) else base
    d = (b - m).dropna()
    return float(d.sum()) / 1000.0, int(len(d)), int(len(w))


def design(panel, start, end, lags=(0,), extra_fe=None):
    """Rows for dG(t) = a + sum_k b_k dM(t-k) + c dF(t) + day-of-week dummies [+ fixed effects], t in [start, end]."""
    d = panel[["M", "G", "F"]].diff()
    idx = panel.loc[pd.Timestamp(start): pd.Timestamp(end)].index
    cols = {}
    for k in lags:
        cols[f"dM{k}"] = d["M"].shift(k).reindex(idx)
    cols["dF"] = d["F"].reindex(idx)
    X = pd.DataFrame(cols, index=idx)
    y = d["G"].reindex(idx)
    dow = pd.get_dummies(idx.dayofweek, prefix="dow", drop_first=True).astype(float)
    dow.index = idx
    X = pd.concat([X, dow], axis=1)
    if extra_fe is not None:
        X = pd.concat([X, extra_fe.reindex(idx)], axis=1)
    X.insert(0, "const", 1.0)
    ok = X.notna().all(axis=1) & y.notna()
    return X[ok], y[ok]


def ols(X, y):
    coef, *_ = np.linalg.lstsq(X.values.astype(float), y.values.astype(float), rcond=None)
    return dict(zip(X.columns, coef))


def passthrough(X, y, lags=(0,)):
    c = ols(X, y)
    return -sum(c[f"dM{k}"] for k in lags)


def block_ids(index, groups=None, size=7):
    """Consecutive non-overlapping blocks of `size` rows (within each group if given)."""
    if groups is None:
        return np.arange(len(index)) // size
    out, nxt = np.empty(len(index), dtype=int), 0
    g = np.asarray(groups)
    for val in pd.unique(g):
        pos = np.where(g == val)[0]
        out[pos] = nxt + np.arange(len(pos)) // size
        nxt = out[pos].max() + 1
    return out


def block_boot(X, y, stat, groups=None, size=7, b=B, seed=SEED):
    """Week-block bootstrap: resample blocks with replacement (within groups if given) to the original length."""
    rng = np.random.default_rng(seed)
    bid = block_ids(X.index, groups, size)
    g = np.zeros(len(bid), dtype=int) if groups is None else pd.factorize(np.asarray(groups))[0]
    blocks_by_group = {}
    for gi in np.unique(g):
        bl = np.unique(bid[g == gi])
        blocks_by_group[gi] = [np.where(bid == k)[0] for k in bl]
    vals = []
    for _ in range(b):
        rows = []
        for gi, bl in blocks_by_group.items():
            n_target = sum(len(x) for x in bl)
            got = 0
            while got < n_target:
                pick = bl[rng.integers(len(bl))]
                rows.append(pick)
                got += len(pick)
        r = np.concatenate(rows)
        try:
            vals.append(stat(X.iloc[r], y.iloc[r]))
        except np.linalg.LinAlgError:
            continue
    vals = np.array(vals, dtype=float)
    vals = vals[np.isfinite(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)), int(len(vals))


def three_way_ge(lo, hi, thr):
    if lo >= thr:
        return "Supported"
    if hi < thr:
        return "Refuted"
    return "Inconclusive"
