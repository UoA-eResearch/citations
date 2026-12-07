"""Synthetic check of the H1 estimator and bootstrap (plan section 4).

Uses only the t0 sizes by class of strata with >= 10 A and >= 10 B in-scope records in window T (counts, no
outcome). Baseline rates are drawn per stratum; the same stratum sizes are used in T, P1 and P2; an excess delta
is injected into class A in window T only. Reports coverage of the 95% interval for DDD and verdict frequencies.

Usage: python -I code/synthetic_check.py SIZES.json [--reps 300] [--boot 500]
SIZES.json: [[nA, nB], ...] written by the pipeline from the window-T t0 table.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyse import mh_arr  # noqa: E402


def one(rng, nA, nB, delta, mean, conc, boot):
    k = len(nA)
    base = rng.beta(mean * conc, (1 - mean) * conc, k)
    data = {}
    for w in ("T", "P1", "P2"):
        bw = np.clip(base * rng.lognormal(0, 0.3, k), 0, 0.95)  # window-to-window variation, shared by A and B
        pA = np.clip(bw + (delta if w == "T" else 0), 0, 1)
        data[w] = (nA, rng.binomial(nA.astype(int), pA).astype(float), nB, rng.binomial(nB.astype(int), bw).astype(float))
    def stat(idx):
        r = {w: mh_arr(*(x[idx] for x in data[w])) for w in data}
        return r["T"][0] - np.mean([r["P1"][0], r["P2"][0]]), r["T"][1]
    est = stat(np.arange(k))
    bs = np.array([stat(rng.integers(0, k, k)) for _ in range(boot)])
    lo, hi = np.percentile(bs[:, 0], [2.5, 97.5])
    rr_hi = np.percentile(bs[np.isfinite(bs[:, 1]), 1], 97.5)
    if est[0] >= 0.02 and lo > 0 and est[1] >= 3:
        v = "Supported"
    elif hi < 0.02 or rr_hi < 3:
        v = "Refuted"
    else:
        v = "Inconclusive"
    return lo <= delta <= hi, v, est[0], hi - lo


def main():
    sizes = np.array(json.load(open(sys.argv[1])), float)
    reps = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 300
    boot = int(sys.argv[sys.argv.index("--boot") + 1]) if "--boot" in sys.argv else 500
    nA, nB = sizes[:, 0], sizes[:, 1]
    rng = np.random.default_rng(20261208)
    out = {"n_strata": int(len(nA)), "nA_total": int(nA.sum()), "nB_total": int(nB.sum()), "reps": reps,
           "boot": boot, "scenarios": []}
    for mean, conc in ((0.03, 20), (0.10, 10)):
        for delta in (0.0, 0.02, 0.05):
            r = [one(rng, nA, nB, delta, mean, conc, boot) for _ in range(reps)]
            cov = float(np.mean([x[0] for x in r]))
            vs = [x[1] for x in r]
            out["scenarios"].append({"baseline_mean": mean, "baseline_conc": conc, "delta": delta, "coverage95": cov,
                                     "bias": float(np.mean([x[2] for x in r]) - delta),
                                     "mean_ci_width": float(np.mean([x[3] for x in r])),
                                     "verdicts": {k: vs.count(k) / reps for k in ("Supported", "Refuted", "Inconclusive")}})
            print(out["scenarios"][-1], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                                     "tables", "synthetic_check.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
