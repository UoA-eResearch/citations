"""Backtest machinery for plan.md sections 0-2: origins, window sums, ensembles E0/E1/E2, pinball loss, CRPS,
circular block bootstrap. Used by backtest.py (real series) and synthetic_check.py (synthetic histories)."""
from datetime import date, timedelta

import numpy as np

FIRST_MEMBER_YEAR = 1932
ORIGIN_YEARS = range(1976, 2025)                 # 1976..2024 -> 49 origin years
REF = date(2025, 1, 1)                           # a 365-day calendar year for the 52 origin month-days
ORIGIN_MD = [((REF + timedelta(7 * k)).month, (REF + timedelta(7 * k)).day) for k in range(52)]
TAUS = (0.01, 0.04, 0.10)


class Series:
    """A daily series on a contiguous date grid, with prefix sums for O(1) window sums (NaN = missing)."""

    def __init__(self, start, values):
        self.start = start
        v = np.asarray(values, dtype=float)
        self.n = len(v)
        self.cs = np.concatenate([[0.0], np.cumsum(np.nan_to_num(v))])
        self.cmiss = np.concatenate([[0], np.cumsum(np.isnan(v))])

    def window(self, d0, h):
        """Sum over the h days starting on d0, or NaN if any day is missing or outside the grid."""
        i = (d0 - self.start).days
        j = i + h
        if i < 0 or j > self.n or self.cmiss[j] - self.cmiss[i] > 0:
            return np.nan
        return self.cs[j] - self.cs[i]


def window_table(series, h, years, mds):
    """S[y][k] = window sum starting on (y, mds[k]) over h days."""
    return {y: np.array([series.window(date(y, m, d), h) for (m, d) in mds]) for y in years}


def theil_sen_slope(years, vals):
    """Median of pairwise slopes over all pairs i < j. years must be strictly increasing (asserted), so every pair
    has y_j > y_i and no pair is dropped."""
    y = np.asarray(years, dtype=float)
    v = np.asarray(vals, dtype=float)
    assert np.all(np.diff(y) > 0), "years must be strictly increasing"
    i, j = np.triu_indices(len(y), 1)
    return float(np.median((v[j] - v[i]) / (y[j] - y[i])))


def ensembles(member_years, member_vals, origin_year, recent=40, min_year=None):
    """Members for E0 (equal weight), E1 (most recent `recent` years), E2 (Theil-Sen shift to the origin year)."""
    y = np.asarray(member_years, dtype=float)
    v = np.asarray(member_vals, dtype=float)
    ok = ~np.isnan(v)
    if min_year is not None:
        ok &= y >= min_year
    y, v = y[ok], v[ok]
    e0 = v
    e1 = v[y >= origin_year - recent]
    b = theil_sen_slope(y, v)
    e2 = v + b * (origin_year - y)
    return e0, e1, e2, b


def q7(x, tau):
    """Type-7 sample quantile (linear interpolation at (N-1) tau)."""
    return float(np.quantile(x, tau, method="linear"))


def pinball(q, x, tau):
    u = x - q
    return max(tau * u, (tau - 1.0) * u)


def crps(ens, x):
    e = np.asarray(ens, dtype=float)
    return float(np.mean(np.abs(e - x)) - 0.5 * np.mean(np.abs(e[:, None] - e[None, :])))


def block_bootstrap_years(n_years, block, reps, seed):
    """Index arrays (reps x n_years) of a circular moving-block bootstrap over years."""
    rng = np.random.default_rng(seed)
    nb = -(-n_years // block)
    starts = rng.integers(0, n_years, size=(reps, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n_years
    return idx.reshape(reps, nb * block)[:, :n_years]


def ratio_ci(loss_a_by_year, loss_b_by_year, reps=9999, block=3, seed=20261205):
    """R = 1 - sum(b)/sum(a) with a percentile 95% CI from the circular block bootstrap over years.
    loss_*_by_year: arrays (n_years,) of per-year summed losses (a = reference E0, b = challenger)."""
    a = np.asarray(loss_a_by_year, dtype=float)
    b = np.asarray(loss_b_by_year, dtype=float)
    r = 1.0 - b.sum() / a.sum()
    idx = block_bootstrap_years(len(a), block, reps, seed)
    rb = 1.0 - b[idx].sum(axis=1) / a[idx].sum(axis=1)
    lo, hi = np.percentile(rb, [2.5, 97.5])
    return float(r), float(lo), float(hi)


def verdict_h1(r, lo, hi, bar=0.05):
    if r >= bar and lo > 0:
        return "Supported"
    if hi < bar:
        return "Refuted"
    return "Inconclusive"


def newey_west_dm(d, lag):
    """Diebold-Mariano statistic for mean(d) with a Bartlett-kernel (Newey-West) long-run variance."""
    d = np.asarray(d, dtype=float)
    n = len(d)
    u = d - d.mean()
    lrv = u @ u / n
    for k in range(1, lag + 1):
        lrv += 2 * (1 - k / (lag + 1)) * (u[k:] @ u[:-k]) / n
    return float(d.mean() / np.sqrt(lrv / n))
