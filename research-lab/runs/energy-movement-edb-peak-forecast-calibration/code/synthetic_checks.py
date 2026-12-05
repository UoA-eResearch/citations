"""Synthetic check of the EDB-clustered bootstrap for a pooled median and for a difference of medians (plan.md
section 3). Uses no real data.

Each world has 29 EDBs, each with an EDB-level bias u_e ~ N(mu, 0.06) and 9 vintages, plus errors that are AR(1)
across vintages within an EDB (rho 0.6, sd 0.05). For substations it also has 25 substations per EDB-vintage, a
constraint flag, and an extra bias delta for constrained substations. The check is how often the 95% interval covers
the true population median.

  venv/bin/python -I code/synthetic_checks.py   -> results/tables/synthetic_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

rng = np.random.default_rng(L.SEED)
res = {}

# 1. pooled median, network-like
mu, cover, widths, reps = 0.05, 0, [], 300
# true population median: simulate a huge number of EDBs
big = []
for _ in range(4000):
    u = rng.normal(mu, 0.06)
    e = np.zeros(9)
    for t in range(9):
        e[t] = (0.6 * e[t - 1] if t else 0) + rng.normal(0, 0.05)
    big.append(u + e)
true_med = float(np.median(np.concatenate(big)))
for r in range(reps):
    g = {}
    for k in range(29):
        u = rng.normal(mu, 0.06)
        e = np.zeros(9)
        for t in range(9):
            e[t] = (0.6 * e[t - 1] if t else 0) + rng.normal(0, 0.05)
        g[k] = u + e
    lo, hi = L.cluster_boot_median(g, b=500, seed=L.SEED + r)
    cover += lo <= true_med <= hi
    widths.append(hi - lo)
res["pooled_median"] = dict(true_median=true_med, coverage=cover / reps, median_width=float(np.median(widths)), reps=reps)
print("pooled median coverage", cover / reps)

# 2. difference of medians, substation-like
delta, cover, reps = 0.05, 0, 200


def world(n_edb):
    ga, gb = {}, {}
    for k in range(n_edb):
        u = rng.normal(0.05, 0.06)
        flags = rng.random(9 * 25) < 0.3
        x = u + rng.normal(0, 0.15, 9 * 25) + np.repeat(rng.normal(0, 0.04, 9), 25) + delta * flags
        ga[k], gb[k] = x[flags], x[~flags]
    return ga, gb


ga, gb = world(3000)
true_diff = float(np.median(np.concatenate(list(ga.values()))) - np.median(np.concatenate(list(gb.values()))))
for r in range(reps):
    ga, gb = world(29)
    lo, hi, _ = L.cluster_boot_diff(ga, gb, b=400, seed=L.SEED + r)
    cover += lo <= true_diff <= hi
res["diff_of_medians"] = dict(true_diff=true_diff, coverage=cover / reps, reps=reps)
print("difference coverage", cover / reps)
res["norm_name_examples"] = {s: L.norm_name(s) for s in ["8 Ira St", "8 Ira Street", "Mt Albert Zone Substation", "Nth Rd (ZS)"]}
(L.TAB / "synthetic_checks.json").write_text(json.dumps(res, indent=1))
