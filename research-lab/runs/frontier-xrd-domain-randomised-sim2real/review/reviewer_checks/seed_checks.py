"""Reviewer: seed-level robustness of H3 (and H2) on RRUFF-325. Independent code.
- ensemble gain per arm (3-seed ensemble Top-5 minus mean single-seed Top-5)
- mean single-seed Top-5 differences A - C_k, and paired per-seed differences
- two-level bootstrap: resample seed indices (paired across arms, as D2 pairs draws by seed) then patterns
"""
import json, sys
from itertools import combinations_with_replacement
from pathlib import Path
import numpy as np
RUN = Path(sys.argv[1]); z = np.load(RUN / "data/eval_probs_main.npz", allow_pickle=False)
y = z["labels__RRUFF-325"].astype(int); n = len(y); g = np.arange(1, 100)
arms = ["A", "B"] + [f"C{i}" for i in range(1, 11)]
P = {a: np.stack([z[f"{a}_s{s}__RRUFF-325"].astype(np.float64) for s in range(3)]) for a in arms}
def hits(prob, k=5):
    # rank desc; ties impossible here (checked in rescore.py), so argsort is fine
    top = np.argsort(-prob, axis=1)[:, :k] + 1
    return (top == y[:, None]).any(1)
out = {}
single = {a: [hits(P[a][s]).mean() for s in range(3)] for a in arms}
ens = {a: hits(P[a].mean(0)).mean() for a in arms}
out["ensemble_gain_top5"] = {a: round(float(ens[a] - np.mean(single[a])), 4) for a in arms}
out["mean_single_top5"] = {a: round(float(np.mean(single[a])), 4) for a in arms}
out["A_minus_C_mean_single"] = {a: round(float(np.mean(single["A"]) - np.mean(single[a])), 4) for a in arms[1:]}
# two-level bootstrap
ms = list(combinations_with_replacement(range(3), 3))
# multinomial probabilities of each multiset under iid uniform draws
from math import factorial
from collections import Counter
pm = np.array([factorial(3) / np.prod([factorial(c) for c in Counter(m).values()]) / 27 for m in ms])
H = {a: np.stack([hits(P[a][list(m)].mean(0)) for m in ms]).astype(float) for a in arms}   # 10 x n
rng = np.random.default_rng(424242); NB = 10000
mi = rng.choice(len(ms), NB, p=pm); mj = rng.choice(len(ms), NB, p=pm)
pidx = rng.integers(0, n, (NB, n))
res = {}
for c in arms[1:]:
    d_p = np.array([(H["A"][mi[b]] - H[c][mi[b]])[pidx[b]].mean() for b in range(NB)])        # paired seeds
    d_u = np.array([(H["A"][mi[b]] - H[c][mj[b]])[pidx[b]].mean() for b in range(NB)])        # unpaired seeds
    res[c] = {"paired_seeds_95": [round(float(x), 4) for x in np.percentile(d_p, [2.5, 97.5])],
              "paired_seeds_99.5": [round(float(x), 4) for x in np.percentile(d_p, [0.25, 99.75])],
              "unpaired_seeds_95": [round(float(x), 4) for x in np.percentile(d_u, [2.5, 97.5])],
              "unpaired_seeds_99.5": [round(float(x), 4) for x in np.percentile(d_u, [0.25, 99.75])]}
out["two_level_bootstrap_A_minus"] = res
# Top-1 per-seed for the descriptive reversals
s1 = {a: [float((np.argmax(P[a][s], 1) + 1 == y).mean()) for s in range(3)] for a in arms}
out["top1_paired_seed_A_minus"] = {c: [round(s1["A"][s] - s1[c][s], 4) for s in range(3)] for c in arms[2:]}
json.dump(out, open(RUN / "review/reviewer_checks/seed_checks.json", "w"), indent=1)
for k, v in out.items():
    print(k); [print("  ", a, b) for a, b in v.items()] if isinstance(v, dict) else print(v)
