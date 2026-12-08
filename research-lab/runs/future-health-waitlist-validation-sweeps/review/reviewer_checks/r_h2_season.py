"""H2 seasonality and list checks: Nov->Dec, Nov->Jan, Nov->Feb log changes of district FSA long-waiter totals by
season, named districts vs the other 16; and the same for elective long-waiter totals."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

named = ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast"]


def district_tot(path, impute=2):
    cells, Lm, U, T = R.load(path, impute=impute)
    dists = sorted(set(c[0] for c in cells))
    out = []
    for d in dists:
        rows = Lm[[i for i, c in enumerate(cells) if c[0] == d]]
        tot = np.where((~np.isnan(rows)).any(0), np.nansum(rows, 0), np.nan)
        out.append(tot)
    return dists, np.array(out)


res = {}
for name, path in (("FSA", R.CACHE / "fsa_q4.csv"), ("Elective", R.CACHE / "el_q4.csv")):
    dists, Ld = district_tot(path)
    tab = {}
    for y in range(2016, 2026):  # season Nov y -> Jan/Feb y+1
        nov = R.mi(f"{y}-11")
        row = {}
        for dn in dists:
            i = dists.index(dn)
            row[dn] = {k: float(np.log(Ld[i, nov + h] / Ld[i, nov])) if nov + h < R.NM else None for k, h in (("dec", 1), ("jan", 2), ("feb", 3), ("mar", 4))}
        tab[y] = row
    # summary: named mean, others mean, by season
    summ = {}
    for y, row in tab.items():
        s = {}
        for k in ("dec", "jan", "feb", "mar"):
            nv = [row[d][k] for d in named if row[d][k] is not None]
            ov = [row[d][k] for d in dists if d not in named + ["Southern"] and row[d][k] is not None]
            sv = row["Southern"][k]
            if nv:
                s[k] = dict(named_mean=round(float(np.mean(nv)), 4), others_median=round(float(np.median(ov)), 4),
                            southern=None if sv is None else round(sv, 4), canterbury=None if row["Canterbury"][k] is None else round(row["Canterbury"][k], 4),
                            west_coast=None if row["West Coast"][k] is None else round(row["West Coast"][k], 4))
        summ[y] = s
    res[name] = summ
    print("==", name)
    for y in summ:
        print(y, {k: (v["named_mean"], v["others_median"], v["southern"], v["canterbury"], v["west_coast"]) for k, v in summ[y].items()})
    if name == "Elective":
        for dn in named + ["Southern"]:
            i = dists.index(dn)
            print(dn, "elective L Oct25-Apr26", [float(Ld[i, t]) for t in range(R.mi("2025-10"), R.mi("2026-05"))])
json.dump(res, open(R.HERE / "h2_seasonal.json", "w"), indent=1)
