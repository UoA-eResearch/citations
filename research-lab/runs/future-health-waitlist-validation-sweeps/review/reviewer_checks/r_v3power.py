"""V3 (15% rule): district bootstrap of the stock-standardised ratio, and how far injected sweeps move the V3 ratio."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

z = np.load(R.CACHE / "core.npz"); k = json.load(open(R.CACHE / "keys.json"))
cells = [tuple(c) for c in k["cells"]]; dists = k["dists"]
Lm, Li, e, thr = (z[x] for x in ("Lm", "Li", "e", "thr"))
W = np.array(R.WIN); b = np.array([t for t in R.BASE if 2015 + t // 12 in (2022, 2023)])
dix = np.array([dists.index(c[0]) for c in cells])
bins = [20, 50, 100, 200, 500, 1e9]


def parts(Lx, ex):
    fw, okw = R.detect(Lx, ex, thr, list(W), use_pct=False)
    fb, okb = R.detect(Lx, ex, thr, list(b), use_pct=False)
    Pw, Pb = Lx[:, W - 1], Lx[:, b - 1]
    # per district x stratum counts
    nd, ns = len(dists), len(bins) - 1
    A = np.zeros((nd, ns, 4))
    for s, (lo, hi) in enumerate(zip(bins[:-1], bins[1:])):
        sw = okw & (Pw >= lo) & (Pw < hi); sb = okb & (Pb >= lo) & (Pb < hi)
        for d in range(nd):
            m = dix == d
            A[d, s] = [(fw & sw)[m].sum(), sw[m].sum(), (fb & sb)[m].sum(), sb[m].sum()]
    return A, fw.sum() / okw.sum() / (fb.sum() / okb.sum())


def std_ratio(A):
    t = A.sum(0)
    rb = np.divide(t[:, 2], t[:, 3], out=np.zeros(len(t)), where=t[:, 3] > 0)
    return t[:, 0].sum() / (t[:, 1] * rb).sum()


A, crude = parts(Lm, e)
rng = np.random.default_rng(20261205)
bs = [std_ratio(A[rng.integers(0, len(dists), len(dists))]) for _ in range(2000)]
out = dict(crude=round(float(crude), 3), standardised=round(float(std_ratio(A)), 3),
           standardised_ci=[round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)])
print(out)
# injected sweeps vs the crude V3 ratio
okw0 = R.flaggable(Lm, e, thr, list(W))
cand = [(i, t) for i in range(Lm.shape[0]) for j, t in enumerate(W) if okw0[i, j] and t <= R.mi("2026-03")]
j24, j26 = R.mi("2024-06"), R.mi("2026-06")
F0 = np.nansum(Li[:, j24] - Li[:, j26])
r2 = np.random.default_rng(11)
inj = {}
for target in (0.25, 1.0):
    vals = []
    for rep in range(3):
        L2 = Lm.copy(); used = set(); vol = 0
        for o in r2.permutation(len(cand)):
            i, t = cand[o]
            if i in used:
                continue
            cut = np.round(np.nan_to_num(L2[i, t:]) * 0.3); L2[i, t:] -= cut; vol += cut[0]; used.add(i)
            if vol >= target * F0:
                break
        e2, _ = R.excess(L2)
        A2, c2 = parts(L2, e2)
        vals.append(dict(n_sweeps=len(used), injected=float(vol), crude=round(float(c2), 3), standardised=round(float(std_ratio(A2)), 3)))
    inj[target] = vals
    print(target, vals)
out["injection"] = inj
json.dump(out, open(R.HERE / "v3_power.json", "w"), indent=1)
