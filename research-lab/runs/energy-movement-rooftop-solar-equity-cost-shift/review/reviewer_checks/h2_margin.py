"""Reviewer: recompute H2 from s11_edb_table.csv inputs and edb.csv, and probe how close the s = 0.25 leg is to 25.
Run: venv/bin/python -I review/reviewer_checks/h2_margin.py
"""
import json
from pathlib import Path
import pandas as pd, numpy as np
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
e = pd.read_csv(RUN / "results/tables/edb.csv")
e = e[e[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy()
res = {}
def C(s, r=None, K=None, Y=None):
    r = e.r if r is None else r; K = e.K if K is None else K; Y = e.Y if Y is None else Y
    return s * r * K * Y / (e.N - e.S)
for s in (0.25, 0.4, 0.6):
    res[f"count_{s}"] = int((C(s) < 10).sum())
res["national_C_0.4"] = float((0.4 * e.r * e.K * e.Y).sum() / (e.N - e.S).sum())
res["national_AR_0.4"] = float((0.4 * e.r * e.K * e.Y).sum())
res["S9_0.4"] = float((0.4 * e.r * e.K * e.Y).sum() / e.S.sum())
res["median_0.4"] = float(C(0.4).median())
# Westpower capped at national kW per installation (D6)
nat_kw = 547733.6 / 89366
Kc = e.K.where(e.edb != "Westpower", e.S * nat_kw)
res["kw_per_inst"] = (e.set_index("edb").K / e.set_index("edb").S).round(2).sort_values(ascending=False).head(8).to_dict()
res["westpower_capped_counts"] = {s: int((C(s, K=Kc) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["yield085_counts"] = {s: int((C(s, Y=e.Y * 0.85) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["yield085_plus_westpower_cap"] = {s: int((C(s, K=Kc, Y=e.Y * 0.85) < 10).sum()) for s in (0.25, 0.4, 0.6)}
res["distonly_plus_westpower_cap"] = {s: int((C(s, r=e.r_dist, K=Kc) < 10).sum()) for s in (0.25, 0.4, 0.6)}
# uniform scaling of the avoided rate needed for the 0.25 leg and the 0.40 leg to reach 25
for s in (0.25, 0.4):
    for k in np.arange(1.0, 0.0, -0.01):
        if (C(s) * k < 10).sum() >= 25:
            res[f"rate_scale_for_25_at_{s}"] = round(float(k), 2); break
    for k in np.arange(1.0, 0.0, -0.01):
        if (C(s, K=Kc) * k < 10).sum() >= 25:
            res[f"rate_scale_for_25_at_{s}_westpower_capped"] = round(float(k), 2); break
# kW per installation outliers across EDBs (Res segment contamination screen)
kpi = (e.K / e.S)
res["kw_per_inst_all"] = dict(zip(e.edb, kpi.round(2)))
json.dump(res, open(OUT / "h2_margin.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
