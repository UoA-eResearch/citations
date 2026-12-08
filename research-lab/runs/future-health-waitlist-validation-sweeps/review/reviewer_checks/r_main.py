"""Reviewer recomputation of H1a/H1b counts, F, the 15% rule, and H2 e values (independent of code/)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

cells, Lm, U, T = R.load()
_, Li, Ui, Ti = R.load(impute=2)
print("cells", len(cells))
e, r = R.excess(Lm)
thr, nb = R.pct_rows(e, R.BASE, 1.0, 36)
print("eligible", int((~np.isnan(thr)).sum()), "median thr", np.nanmedian(thr), "pct fall", (1 - np.exp(np.nanmedian(thr))) * 100)
f, ok = R.detect(Lm, e, thr, R.WIN)
fb, okb, _ = R.loo(Lm, e)
fw, okw, fbs, okbs = int(f.sum()), int(ok.sum()), int(fb.sum()), int(okb.sum())
print("window flags", fw, okw, fw / okw, "base", fbs, okbs, fbs / okbs, "RR", (fw / okw) / (fbs / okbs))
D = np.full_like(Lm, np.nan); D[:, 1:] = Lm[:, :-1] - Lm[:, 1:]
W = np.array(R.WIN)
vol = np.nansum(np.where(f, D[:, W], 0))
j24, j26 = R.mi("2024-06"), R.mi("2026-06")
Fc = Li[:, j24] - Li[:, j26]
F = np.nansum(Fc)
print("F", F, "flagged vol", vol, "A", vol / F, "national L jun24", np.nansum(Li[:, j24]), "jun26", np.nansum(Li[:, j26]))
# 15% rule
f15, ok15 = R.detect(Lm, e, thr, R.WIN, use_pct=False)
b2223 = [t for t in R.BASE if 2015 + t // 12 in (2022, 2023)]
fb15, okb15 = R.detect(Lm, e, thr, b2223, use_pct=False)
print("rule15 window", int(f15.sum()), int(ok15.sum()), f15.sum() / ok15.sum(), "2022-23", int(fb15.sum()), int(okb15.sum()), fb15.sum() / okb15.sum(),
      "RR", (f15.sum() / ok15.sum()) / (fb15.sum() / okb15.sum()))
# H2 district totals
dists = sorted(set(c[0] for c in cells))
Ld = np.array([np.nansum(np.where(np.isnan(Li[[i for i, c in enumerate(cells) if c[0] == d]]), 0, Li[[i for i, c in enumerate(cells) if c[0] == d]]), 0) for d in dists])
# min_count=1: a month with no defined cell -> NaN
anydef = np.array([(~np.isnan(Li[[i for i, c in enumerate(cells) if c[0] == d]])).any(0) for d in dists])
Ld = np.where(anydef, Ld, np.nan)
ed, rd = R.excess(Ld)
thrd, _ = R.pct_rows(ed, R.BASE, 1.0, 36)
fd, okd = R.detect(Ld, ed, thrd, R.WIN)
print("district flags in window", int(fd.sum()))
out = {}
for dn in ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast", "Southern"]:
    i = dists.index(dn)
    out[dn] = {R.lab(t): dict(L=float(Ld[i, t]), e=round(float(ed[i, t]), 4), r=round(float(rd[i, t]), 4)) for t in range(R.mi("2025-10"), R.mi("2026-03"))}
    out[dn]["thr"] = float(thrd[i])
    print(dn, json.dumps(out[dn]))
np.savez(R.CACHE / "core.npz", Lm=Lm, Li=Li, e=e, thr=thr, Ld=Ld, ed=ed, thrd=thrd)
json.dump(dict(cells=cells, dists=dists), open(R.CACHE / "keys.json", "w"))
