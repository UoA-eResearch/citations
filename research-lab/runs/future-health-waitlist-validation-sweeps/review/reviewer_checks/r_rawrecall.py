"""Injection recall of the plan's raw detector (S9) in real cells, same design as explore_checks' test but with the
reviewer's own code: remove c of the stock from window month t onward; flag if D > 0.15 L(t-1) and D > the cell's
baseline 99th percentile of D (type 7), L(t-1) >= 20, >= 36 baseline D values. Also the background (no-injection)
flag rate in the same sampled cell-months."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

z = np.load(R.CACHE / "core.npz")
Lm = z["Lm"]
D = np.full_like(Lm, np.nan); D[:, 1:] = Lm[:, :-1] - Lm[:, 1:]
q99, n = R.pct_rows(D, R.BASE, 99.0, 36)
W = R.WIN
cand = [(i, t) for i in range(Lm.shape[0]) for t in W
        if not np.isnan(q99[i]) and not np.isnan(Lm[i, t]) and not np.isnan(Lm[i, t - 1]) and Lm[i, t - 1] >= 20 and t <= R.mi("2026-03")]
rng = np.random.default_rng(20261205)
pick = [cand[k] for k in rng.choice(len(cand), 400, replace=False)]
out = {}
bg = np.mean([D[i, t] > 0.15 * Lm[i, t - 1] and D[i, t] > q99[i] for i, t in pick])
out["background_rate_sampled"] = float(bg)
for c in (0.2, 0.3, 0.4, 0.6):
    hits = 0
    for i, t in pick:
        prev, cur = Lm[i, t - 1], np.round(Lm[i, t] * (1 - c))
        d = prev - cur
        hits += bool(d > 0.15 * prev and d > q99[i])
    out[f"remove_{int(c*100)}pct"] = hits / len(pick)
print(out)
print("median q99 / median L(t-1) in sample:", float(np.median([q99[i] for i, t in pick])), float(np.median([Lm[i, t - 1] for i, t in pick])))
json.dump(out, open(R.HERE / "raw_recall.json", "w"), indent=1)
