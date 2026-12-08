"""Reviewer: S8 incidence re-implemented, with the lab's scaling and with a zero-sum scaling
(paid and saved each sum to AR_e over the analysis-set units of EDB e).
Run: venv/bin/python -I review/reviewer_checks/s8_check.py
"""
import json
from pathlib import Path
import pandas as pd, numpy as np
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
U = pd.read_csv(OUT / "h1_units_reviewer.csv", dtype={"unit": str})
A = U[U.decile.notna() & (U.hh >= 1) & U.ta.notna() & U.ur.notna()].copy()
A["q"] = np.ceil(A.decile / 2)
e = pd.read_csv(RUN / "results/tables/edb.csv")
e = e[e[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy()
e["AR"] = 0.4 * e.r * e.K * e.Y
a = A.merge(e[["edb", "N", "S", "AR"]], on="edb")
res = {"units": len(a), "households": float(a.hh.sum()), "N_total": float(e.N.sum()), "S_total": float(e.S.sum()),
       "solar_mid_in_units": float(a.mid.sum()), "AR_total": float(e.AR.sum())}
a["paid"] = a.hh * a.AR / a.N; a["saved"] = a.mid * a.AR / a.S
res["lab_scaling_total_paid"] = float(a.paid.sum()); res["lab_scaling_total_saved"] = float(a.saved.sum())
g = a.groupby("q").agg(hh=("hh", "sum"), paid=("paid", "sum"), saved=("saved", "sum"))
res["lab_scaling_net_per_hh"] = ((g.paid - g.saved) / g.hh).round(2).to_dict()
res["lab_scaling_mean_net_per_hh_all"] = round(float((a.paid.sum() - a.saved.sum()) / a.hh.sum()), 2)
# zero-sum within each EDB
hh_e = a.groupby("edb").hh.transform("sum"); mid_e = a.groupby("edb").mid.transform("sum")
a["paid0"] = a.hh * a.AR / hh_e; a["saved0"] = a.mid * a.AR / mid_e
g0 = a.groupby("q").agg(hh=("hh", "sum"), paid=("paid0", "sum"), saved=("saved0", "sum"))
res["zero_sum_net_per_hh"] = ((g0.paid - g0.saved) / g0.hh).round(2).to_dict()
# zero-sum with the calibrated count (1.63 per suppressed row)
a["cal"] = a.known + 1.631435483321408 * a.nsup
cal_e = a.groupby("edb").cal.transform("sum")
a["saved1"] = a.cal * a.AR / cal_e
g1 = a.groupby("q").agg(hh=("hh", "sum"), paid=("paid0", "sum"), saved=("saved1", "sum"))
res["zero_sum_calibrated_net_per_hh"] = ((g1.paid - g1.saved) / g1.hh).round(2).to_dict()
# per non-solar household (paid side only) for context
json.dump(res, open(OUT / "s8_check.json", "w"), indent=1)
print(json.dumps(res, indent=1))
