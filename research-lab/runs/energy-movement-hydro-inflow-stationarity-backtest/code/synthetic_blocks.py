"""D2: coverage of the population R by block length, on the synthetic histories of synthetic_check.py.

Regenerates the same 200 + 200 histories (same seed, same draw order), stores per-year E0/E2 pinball losses in
data/synthetic_year_losses.npz, and reports, for block lengths 3, 5, 8 and 12 years, how often the percentile 95% CI
covers the population R (mean R across histories). Synthetic data only.

  venv/bin/python -I code/synthetic_blocks.py   -> results/tables/synthetic_blocks.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bt_lib as bt  # noqa: E402
import synthetic_check as sc  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
BLOCKS, REPS = (3, 5, 8, 12), 999


def main():
    cache = RUN / "data" / "synthetic_year_losses.npz"
    if cache.exists():
        z = np.load(cache)
        losses = {s: (z[s + "_L0"], z[s + "_L2"]) for s in ("null", "trend")}
    else:
        by = sc.real_years()
        mean_annual = float(np.mean([sum(v.values()) for v in by.values()]))
        inc = 0.03 * mean_annual / 365.0
        rng = np.random.default_rng(sc.SEED)
        losses = {}
        for s, per in (("null", 0.0), ("trend", inc)):
            L = [sc.one(sc.history(by, rng, per)) for _ in range(sc.N_HIST)]
            losses[s] = (np.array([x[0] for x in L]), np.array([x[1] for x in L]))
            print(s, "histories done", flush=True)
        np.savez(cache, **{f"{s}_L{j}": losses[s][i] for s in losses for i, j in ((0, 0), (1, 2))})
    out = []
    for s, (L0, L2) in losses.items():
        R = 1 - L2.sum(axis=1) / L0.sum(axis=1)
        pop = float(R.mean())
        for blk in BLOCKS:
            cis = [bt.ratio_ci(L0[h], L2[h], reps=REPS, block=blk, seed=sc.SEED + h) for h in range(len(R))]
            cov = float(np.mean([lo <= pop <= hi for _, lo, hi in cis]))
            hw = float(np.mean([(hi - lo) / 2 for _, lo, hi in cis]))
            v = [bt.verdict_h1(*c) for c in cis]
            out.append(dict(setting=s, block=blk, population_R=pop, sd_R=float(R.std(ddof=1)), mean_halfwidth=hw,
                            coverage=cov, supported=v.count("Supported") / len(v), refuted=v.count("Refuted") / len(v)))
            print(s, blk, f"coverage {cov:.3f} half-width {hw:.4f} sd {R.std(ddof=1):.4f}", flush=True)
    with open(RUN / "results" / "tables" / "synthetic_blocks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    ok = [b for b in BLOCKS if all(o["coverage"] >= 0.93 for o in out if o["block"] == b)]
    pick = min(ok) if ok else max(BLOCKS, key=lambda b: min(o["coverage"] for o in out if o["block"] == b))
    print("chosen block length:", pick, "(meets 93% in both)" if ok else "(none meets 93%: highest minimum coverage)")


if __name__ == "__main__":
    main()
