"""Synthetic check of the pass-through estimator and the week-block CI (plan.md section 3). Uses no real data.

Each replicate simulates 123 days plus 90 lead-in days shaped like the 2024 window:
- M(t): a level near 50 TJ/day with day-to-day noise and occasional trips, dropping to 0 on day 44 over a 2-day ramp;
- F(t): field production with AR(1) noise and occasional outages;
- G(t) = level - beta*M(t) + 0.6*F-noise + AR(1) noise + day-of-week effects.

The true beta is 0.8 (and 0.4 in a second setting). It checks the mean estimate, the bias, and the coverage of the
95% week-block CI. The noise levels span a range, because the real variance was not looked at before this was
written.

  venv/bin/python -I code/synthetic_checks.py   -> results/tables/synthetic_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402


def sim(rng, beta, g_sd, m_trip_p=0.05, n=213, step=90 + 44):
    idx = pd.date_range("2030-04-02", periods=n, freq="D")
    m = 50 + rng.normal(0, 3, n)
    trips = rng.random(n) < m_trip_p
    m[trips] *= rng.uniform(0.2, 0.7, trips.sum())
    m[step:] = 0.0
    m[step - 1] = 25.0
    f_noise = np.zeros(n)
    for t in range(1, n):
        f_noise[t] = 0.6 * f_noise[t - 1] + rng.normal(0, 8)
    out = rng.random(n) < 0.02
    f_noise[out] -= 40
    f = 300 + f_noise
    e = np.zeros(n)
    for t in range(1, n):
        e[t] = 0.5 * e[t - 1] + rng.normal(0, g_sd)
    dow = np.array([0, 2, 3, 3, 2, -4, -6])[idx.dayofweek]
    g = 120 - beta * m + 0.6 * f_noise + e + dow
    return pd.DataFrame({"M": m, "G": g, "F": f}, index=idx)


def main():
    rng = np.random.default_rng(L.SEED)
    res = {}
    for beta in (0.8, 0.4):
        for g_sd in (5.0, 12.0):
            ests, cover, widths = [], 0, []
            reps = 200
            for r in range(reps):
                p = sim(rng, beta, g_sd)
                X, y = L.design(p, p.index[90], p.index[-1])
                b = L.passthrough(X, y)
                lo, hi, _ = L.block_boot(X, y, L.passthrough, b=300, seed=L.SEED + r)
                ests.append(b)
                cover += lo <= beta <= hi
                widths.append(hi - lo)
                rel = L.release(p, p.index[90], p.index[-1], L.baseline_median(p, p.index[90])[0])[0]
            res[f"beta{beta}_gsd{g_sd}"] = dict(true=beta, mean_est=float(np.mean(ests)), bias=float(np.mean(ests) - beta),
                                               sd_est=float(np.std(ests)), ci_coverage=cover / reps,
                                               median_ci_width=float(np.median(widths)), reps=reps,
                                               example_release_pj=round(rel, 3))
            print(f"beta={beta} g_sd={g_sd}: mean {np.mean(ests):.3f} sd {np.std(ests):.3f} coverage {cover / reps:.2f} width {np.median(widths):.2f}")
    # release accounting check on a deterministic series
    p = pd.DataFrame({"M": [50.0] * 90 + [0.0] * 80, "G": 0.0, "F": 0.0}, index=pd.date_range("2031-01-01", periods=170, freq="D"))
    rel = L.release(p, p.index[90], p.index[-1], L.baseline_median(p, p.index[90])[0])
    res["release_check"] = dict(expected_pj=4.0, got_pj=rel[0], days=rel[1])
    (L.TAB / "synthetic_checks.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
