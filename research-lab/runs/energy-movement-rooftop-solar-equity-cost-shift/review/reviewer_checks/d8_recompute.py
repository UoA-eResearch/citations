"""Confirmation: recompute D8's H2-side numbers from the corrected edb.csv with reviewer code (no lab imports),
and the balanced S8 from the reviewer's own unit table. Run: venv/bin/python -I review/reviewer_checks/d8_recompute.py
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
e0 = pd.read_csv(RUN / "results/tables/edb.csv")
e = e0[e0[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy()
C = lambda d, s, r="r", Y=None, K=None, N=None: s * d[r] * (d.K if K is None else K) * (d.Y if Y is None else Y) / ((d.N if N is None else N) - d.S)
res = {"n": len(e)}
res["counts"] = {s: int((C(e, s) < 10).sum()) for s in (0.25, 0.3, 0.35, 0.4, 0.6)}
res["median"] = {s: round(float(C(e, s).median()), 2) for s in (0.25, 0.4, 0.6)}
res["national_AR"] = {s: round(float((s * e.r * e.K * e.Y).sum()), 0) for s in (0.25, 0.4, 0.6)}
res["national_C"] = {s: round(float((s * e.r * e.K * e.Y).sum() / (e.N - e.S).sum()), 3) for s in (0.25, 0.4, 0.6)}
res["S9"] = {s: round(float((s * e.r * e.K * e.Y).sum() / e.S.sum()), 1) for s in (0.25, 0.4, 0.6)}
res["S7_ratio"] = round(float((e.r * e.K * e.Y).sum() / (e.r_2022 * e.K * e.Y).sum()), 4)
res["S6_dy2026"] = {s: int((C(e, s, "r_2026_scaled") < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["S6_dist"] = {s: int((C(e, s, "r_dist") < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["S6_yield085"] = {s: int((C(e, s, Y=e.Y * 0.85) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["S6_strict"] = {s: int((C(e, s, "r_strict", N=e.N_strict) < 10).sum()) for s in (0.25, 0.4, 0.6)}
f = e[e.edb != "Nelson Electricity"].copy(); m = f.edb == "Network Tasman"
f.loc[m, "S"], f.loc[m, "K"] = f.loc[m, "S_unsplit"], f.loc[m, "K_unsplit"]
base = {s: int((C(f, s) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["D5b_nelson_not_under"] = base; res["D5b_nelson_under"] = {s: v + 1 for s, v in base.items()}
kw = 547733.6 / 89366; Kc = e.K.where(e.edb != "Westpower", e.S * kw)
res["westpower_C_mean_kw"] = {s: round(float(C(e, s, K=Kc)[e.edb == "Westpower"].iloc[0]), 2) for s in (0.25, 0.4, 0.6)}
res["westpower_cap_counts"] = {s: int((C(e, s, K=Kc) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["yield085_westpower_cap"] = {s: int((C(e, s, Y=e.Y * 0.85, K=Kc) < 10).sum()) for s in (0.25, 0.4, 0.6)}
for tag, K in (("as_published", e.K), ("westpower_mean_kw", Kc)):
    for k in np.arange(0, 1.0, 0.0005):
        if (C(e, 0.25, K=K) * (1 - k) < 10).sum() >= 25:
            res[f"uniform_cut_to_25_s025_{tag}"] = round(float(k), 4); break
t = pd.read_csv(RUN / "results/tables/s11_edb_table.csv").set_index("edb")
mine = C(e, 0.4).set_axis(e.edb)
res["s11_C04_max_abs_diff"] = float((t["C_0.4"] - mine.reindex(t.index)).abs().max())
# balanced S8 from the reviewer's unit table
U = pd.read_csv(OUT / "h1_units_reviewer.csv", dtype={"unit": str})
A = U[U.decile.notna() & (U.hh >= 1) & U.ta.notna() & U.ur.notna()].copy(); A["q"] = np.ceil(A.decile / 2)
e["AR"] = 0.4 * e.r * e.K * e.Y
a = A.merge(e[["edb", "N", "S", "AR"]], on="edb")
a["paid_p"] = a.hh * a.AR / a.N; a["saved_p"] = a.mid * a.AR / a.S
a["paid"] = a.hh * a.AR / a.groupby("edb").hh.transform("sum")
a["saved"] = a.mid * a.AR / a.groupby("edb").mid.transform("sum")
a["cal"] = a.known + 1.631435483321408 * a.nsup
a["saved_c"] = a.cal * a.AR / a.groupby("edb").cal.transform("sum")
g = a.groupby("q").agg(hh=("hh", "sum"), paid=("paid", "sum"), saved=("saved", "sum"), saved_c=("saved_c", "sum"), pp=("paid_p", "sum"), sp=("saved_p", "sum"))
res["S8_balanced_mid"] = ((g.paid - g.saved) / g.hh).round(2).to_dict()
res["S8_balanced_calib"] = ((g.paid - g.saved_c) / g.hh).round(2).to_dict()
res["S8_prereg"] = ((g.pp - g.sp) / g.hh).round(2).to_dict()
res["S8_prereg_totals"] = dict(paid=round(float(a.paid_p.sum())), saved=round(float(a.saved_p.sum())), AR=round(float(a.AR.drop_duplicates().sum())))
json.dump(res, open(OUT / "d8_recompute.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
