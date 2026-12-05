"""Reviewer: how often does the preregistered Refuted rule (95% CI upper bound < 0.05, 3-year circular blocks) fire
when the population R is near or above the 5% bar?  Own generator and backtest (no study code).
Settings: iid whole-year resampling + level trend of 1.0 / 1.5 % of mean annual energy per decade (population R
brackets 0.05), and a no-trend world built from 10-year blocks of consecutive real years (keeps multi-year persistence).
  venv/bin/python -I code/postreview_rc3_refuted_error_rate.py <setting>   (trend1.0 | trend1.5 | block10)

Written by the Fable reviewer (2026-12-05, review/review.md finding 1); copied here unchanged except this
header and the RUN path, so D4's numbers can be reproduced from committed code. Outputs from the lab's rerun:
results/tables/postreview_simulations.txt"""
import csv, os, sys
from datetime import date, timedelta
import numpy as np
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
setting = sys.argv[1]; NH = 200
by = {}
for r in csv.DictReader(open(RUN + "/data/energy_daily.csv")):
    y = int(r["date"][:4])
    if y >= 1932 and r["date"][5:] != "02-29": by.setdefault(y, []).append(float(r["NZ"]))
SRC = np.array([by[y] for y in range(1932, 2026)]); assert SRC.shape == (94, 365)
mean_annual = SRC.sum(1).mean()
T0 = date(1932, 1, 1); ND = (date(2025, 12, 31) - T0).days + 1
tyear = np.empty(ND, int); tdoy = np.empty(ND, int)
ref = {(d.month, d.day): i for i, d in enumerate(date(2023, 1, 1) + timedelta(k) for k in range(365))}
for i in range(ND):
    d = T0 + timedelta(i); tyear[i] = d.year - 1932; tdoy[i] = ref[(d.month, d.day)] if (d.month, d.day) != (2, 29) else ref[(2, 28)]
MD = [date(2023, 1, 1) + timedelta(7 * k) for k in range(52)]
START = np.array([[(date(Y, m.month, m.day) - T0).days for m in MD] for Y in range(1932, 2025)])   # 93 x 52
TRI = {N: np.triu_indices(N, 1) for N in range(44, 93)}
YR = np.arange(1932, 2025, dtype=float)
def one(rng):
    if setting.startswith("trend"):
        picks = rng.integers(0, 94, 94); inc = float(setting[5:]) / 100 * mean_annual / 365.0
    else:                                  # circular blocks of 10 consecutive real years, no injected trend
        blk = int(setting[5:]); st = rng.integers(0, 94, -(-94 // blk)); picks = ((st[:, None] + np.arange(blk)) % 94).ravel()[:94]; inc = 0.0
    v = SRC[picks[tyear], tdoy] + inc * tyear / 10.0
    cs = np.concatenate([[0], np.cumsum(v)]); S = cs[START + 364] - cs[START]
    L0 = np.zeros(49); L2 = np.zeros(49)
    for yi in range(49):
        N = 44 + yi; i, j = TRI[N]; yy = YR[:N]; x = S[N]
        for k in range(52):
            m = S[:N, k]; b = np.median((m[j] - m[i]) / (yy[j] - yy[i])); m2 = m + b * (1932 + N - yy)
            for arr, L in ((m, L0), (m2, L2)):
                q = np.quantile(arr, 0.10); u = x[k] - q; L[yi] += 0.1 * u if u >= 0 else -0.9 * u
    return L0, L2
def boot(a, b, rng, reps=1999, block=3):
    N = 49; nb = 17; s = rng.integers(0, N, (reps, nb)); idx = ((s[:, :, None] + np.arange(block)) % N).reshape(reps, -1)[:, :N]
    return np.percentile(1 - b[idx].sum(1) / a[idx].sum(1), [2.5, 97.5])
rng = np.random.default_rng(987654 + sum(map(ord, setting)))
A = []; B = []
for h in range(NH):
    a, b = one(rng); A.append(a); B.append(b)
A = np.array(A); B = np.array(B); np.savez(RUN + f"/review/reviewer_checks/cache/sim_{setting}.npz", L0=A, L2=B)
R = 1 - B.sum(1) / A.sum(1); pop = R.mean(); ci = np.array([boot(A[h], B[h], rng) for h in range(NH)])
print(f"{setting}: population R (mean) {pop:.4f}, pooled {1 - B.sum() / A.sum():.4f}, sd {R.std(ddof=1):.4f}; mean CI half-width {np.mean(ci[:,1]-ci[:,0])/2:.4f}")
print(f"  coverage {np.mean((ci[:,0] <= pop) & (pop <= ci[:,1])):.3f}; truth above upper bound {np.mean(pop > ci[:,1]):.3f}; truth below lower bound {np.mean(pop < ci[:,0]):.3f}")
print(f"  rule: Refuted (upper<0.05) {np.mean(ci[:,1] < 0.05):.3f}; Supported (R>=0.05 & lo>0) {np.mean((R >= 0.05) & (ci[:,0] > 0)):.3f}; R <= -0.0409: {np.mean(R <= -0.0409):.3f}")
