"""Synthetic checks with known answers (lab lesson: test every estimator before it meets real data).
1. g7_metrics.metrics recovers stratum-weighted precision and recall.
2. analyse.cluster_boot gives near-nominal coverage for the median and the >90-day share on clustered lags.

  venv/bin/python -I code/synthetic_checks.py   -> results/tables/synthetic_checks.json
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402
import g7_metrics as G  # noqa: E402

out = {}
pop = {"s1_rule_link": 500, "s2_llm_link": 1500, "s3_band_not_linked": 8000, "s4_below_band_P30": 50000, "s5_other_blocked": 150000}
rate = {"s1_rule_link": 0.95, "s2_llm_link": 0.85, "s3_band_not_linked": 0.05, "s4_below_band_P30": 0.004, "s5_other_blocked": 0.0005}
key, lab, rng, n = {}, {}, random.Random(3), 0
for s in pop:
    for _ in range(4000):
        n += 1
        key[f"p{n}"] = dict(stratum=s, link=int(s in G.LINKED))
        lab[f"p{n}"] = "SAME" if rng.random() < rate[s] else "DIFFERENT"
m = G.metrics(key, lab, pop)
out["g7_weighting"] = dict(precision=m["precision"], true_precision=(500 * .95 + 1500 * .85) / 2000, recall=m["recall"],
                           true_recall=(500 * .95 + 1500 * .85) / sum(pop[s] * rate[s] for s in pop), per_stratum_sample=4000)
nrng = np.random.default_rng(5)


def population(n_clusters):
    units, cl = [], []
    for c in range(n_clusters):
        eff = nrng.normal(0, 25)
        for _ in range(nrng.geometric(0.08)):
            units.append(float(np.clip(nrng.normal(20 + eff, 40), -365, 365)))
            cl.append(c)
    return units, cl


big = [u for _ in range(40) for u in population(300)[0]]
tm, ts = float(np.median(big)), float(np.mean(np.array(big) > 90))
R, cm, cs = 80, 0, 0
for r in range(R):
    u, cl = population(150)
    lo, hi, _ = A.cluster_boot(u, A.med, cl, b=400, seed=r)
    cm += lo <= tm <= hi
    lo, hi, _ = A.cluster_boot(u, A.share_over, cl, b=400, seed=r)
    cs += lo <= ts <= hi
out["cluster_boot_coverage"] = dict(true_median=tm, true_share_over_90=ts, coverage_median=cm / R, coverage_share=cs / R,
                                    reps=R, boot=400, clusters=150, note="nominal 0.95; MC standard error about 0.025")
(Path(__file__).resolve().parents[1] / "results" / "tables" / "synthetic_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
