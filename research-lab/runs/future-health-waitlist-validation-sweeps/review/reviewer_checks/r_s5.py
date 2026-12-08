"""S5 flag survival with and without normalising the district spelling ("Hawkes Bay" in the two earliest vintages)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

z = np.load(R.CACHE / "core.npz"); k = json.load(open(R.CACHE / "keys.json"))
cells = [tuple(c) for c in k["cells"]]
Lm, e, thr = z["Lm"], z["e"], z["thr"]
D = np.full_like(Lm, np.nan); D[:, 1:] = Lm[:, :-1] - Lm[:, 1:]
f4, _ = R.detect(Lm, e, thr, R.WIN)
q4flags = {(cells[i], R.WIN[j]): D[i, R.WIN[j]] for i, j in zip(*np.nonzero(f4))}
out = {}
for name, fn in (("to Mar 2025", "fsa_q3_2425.csv"), ("Q1 2025/26", "fsa_q1_2526.csv"), ("Q2 2025/26", "fsa_q2.csv"), ("Q3 2025/26", "fsa_q3.csv")):
    cv, Lv, _, _ = R.load(R.CACHE / fn)
    last = max(t for t in range(R.NM) if (~np.isnan(Lv[:, t])).any())
    ev, _ = R.excess(Lv)
    tv, _ = R.pct_rows(ev, R.BASE, 1.0, 36)
    mv = [t for t in R.WIN if t <= last]
    fv, _ = R.detect(Lv, ev, tv, mv)
    res = {}
    for norm in (False, True):
        nm = (lambda c: (c[0].replace("Hawkes Bay", "Hawke's Bay"), c[1])) if norm else (lambda c: c)
        vflags = {(nm(cv[i]), mv[j]) for i, j in zip(*np.nonzero(fv))}
        vol = sum(v for (c, t), v in q4flags.items() if t <= last)
        both = sum(v for (c, t), v in q4flags.items() if t <= last and (c, t) in vflags)
        res["normalised" if norm else "as_is"] = round(both / vol, 4)
    out[name] = res
    print(name, res)
json.dump(out, open(R.HERE / "s5_survival.json", "w"), indent=1)
