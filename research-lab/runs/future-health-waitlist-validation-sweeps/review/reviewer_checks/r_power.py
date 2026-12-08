"""(1) 15% rule: window vs 2022-23 rates within stock-size strata (L(t-1)) and a stock-standardised ratio.
(2) H1a/H1b power: inject sweeps (one-month removal of 30% of the cell's stock from t onward) into random flaggable
window cell-months until the injected volume reaches a target share of F, rerun the confirmatory detector and the
netting, and report A_net and RR. (3) Raw (plan) detector on district totals for H2."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

z = np.load(R.CACHE / "core.npz"); k = json.load(open(R.CACHE / "keys.json"))
cells = [tuple(c) for c in k["cells"]]; dists = k["dists"]
Lm, Li, e, thr, Ld, ed, thrd = (z[x] for x in ("Lm", "Li", "e", "thr", "Ld", "ed", "thrd"))
W = np.array(R.WIN)
b2223 = np.array([t for t in R.BASE if 2015 + t // 12 in (2022, 2023)])
out = {}
# (1) stock-stratified 15% rule
f15w, okw = R.detect(Lm, e, thr, list(W), use_pct=False)
f15b, okb = R.detect(Lm, e, thr, list(b2223), use_pct=False)
Pw, Pb = Lm[:, W - 1], Lm[:, b2223 - 1]
bins = [20, 50, 100, 200, 500, 1e9]
strata = []
exp_w = 0.0
for lo, hi in zip(bins[:-1], bins[1:]):
    sw = okw & (Pw >= lo) & (Pw < hi); sb = okb & (Pb >= lo) & (Pb < hi)
    rw, rb = f15w[sw].mean(), f15b[sb].mean()
    strata.append(dict(stock=f"{lo}-{hi:g}", n_win=int(sw.sum()), rate_win=round(float(rw), 4), n_base=int(sb.sum()), rate_base=round(float(rb), 4)))
    exp_w += sw.sum() * rb
out["rule15_strata"] = strata
out["rule15_window_observed"] = int(f15w.sum())
out["rule15_window_expected_at_2022_23_stratum_rates"] = round(float(exp_w), 1)
out["rule15_stock_standardised_ratio"] = round(float(f15w.sum() / exp_w), 3)
print(json.dumps(out, indent=1))

# (2) power of H1a/H1b
D = np.full_like(Lm, np.nan); D[:, 1:] = Lm[:, :-1] - Lm[:, 1:]
j24, j26 = R.mi("2024-06"), R.mi("2026-06")
fb0, okb0, _ = R.loo(Lm, e)
rb = fb0.sum() / okb0.sum()
okw0 = R.flaggable(Lm, e, thr, list(W))
cand = [(i, t) for i in range(Lm.shape[0]) for j, t in enumerate(W) if okw0[i, j] and t <= R.mi("2026-03")]
F0 = np.nansum(Li[:, j24] - Li[:, j26])
rng = np.random.default_rng(7)
pw = {}
for target in (0.25, 0.5, 1.0):
    res = []
    for rep in range(5):
        L2, Li2 = Lm.copy(), Li.copy()
        order = rng.permutation(len(cand)); used = set(); vol = 0.0; n = 0
        for o in order:
            i, t = cand[o]
            if i in used:
                continue
            cut = np.round(np.nan_to_num(L2[i, t:]) * 0.3)
            L2[i, t:] = L2[i, t:] - cut; Li2[i, t:] = Li2[i, t:] - cut
            vol += cut[0]; used.add(i); n += 1
            if vol >= target * F0:
                break
        e2, _ = R.excess(L2)
        f2, ok2 = R.detect(L2, e2, thr, list(W))           # thresholds fixed from the baseline (unchanged by injection)
        D2 = np.full_like(L2, np.nan); D2[:, 1:] = L2[:, :-1] - L2[:, 1:]
        F2 = np.nansum(Li2[:, j24] - Li2[:, j26])
        A2 = np.nansum(np.where(f2, D2[:, W], 0)) / F2
        rw2 = f2.sum() / ok2.sum()
        An2 = A2 * max(0, 1 - rb / rw2)
        res.append(dict(sweeps=n, injected=float(vol), F=float(F2), true_share=round(float(vol / F2), 3), flags=int(f2.sum()),
                        rate_w=round(float(rw2), 4), RR=round(float(rw2 / rb), 3), A=round(float(A2), 3), A_net=round(float(An2), 3)))
    pw[target] = res
    print("target share of F", target, res)
out["h1_power_injection"] = pw
out["rate_needed_for_nonzero_A_net"] = float(rb)
out["window_flags_needed_for_nonzero_A_net"] = float(rb * okw0.sum())
out["window_flags_needed_for_RR4"] = float(4 * rb * okw0.sum())

# (3) plan's raw detector on district totals (H2 under the preregistered rule)
Dd = np.full_like(Ld, np.nan); Dd[:, 1:] = Ld[:, :-1] - Ld[:, 1:]
q99, nb = R.pct_rows(Dd, R.BASE, 99.0, 36)
h2raw = {}
for dn in ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast", "Southern"]:
    i = dists.index(dn)
    h2raw[dn] = {m: dict(D=float(Dd[i, R.mi(m)]), rel=round(float(Dd[i, R.mi(m)] / Ld[i, R.mi(m) - 1]), 4), q99=float(q99[i]),
                         flag=bool(Dd[i, R.mi(m)] > 0.15 * Ld[i, R.mi(m) - 1] and Dd[i, R.mi(m)] > q99[i] and Ld[i, R.mi(m) - 1] >= 20))
                 for m in ("2025-12", "2026-01")}
out["h2_plan_raw_detector"] = h2raw
print(json.dumps(h2raw))
json.dump(out, open(R.HERE / "power_checks.json", "w"), indent=1, default=float)
