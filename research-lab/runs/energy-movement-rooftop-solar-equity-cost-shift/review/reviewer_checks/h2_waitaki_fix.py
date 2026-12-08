"""Reviewer: H2 with Network Waitaki's energy share corrected. Its residential daily fixed charge rows read
'Daily fixed charge - $/day | Distribution line charge revenue after discount'; the D2 rule sends any unit text
containing 'discount' to 'unclassified', so $10.86 M of fixed revenue left the share (energy share 1.000).
Run: venv/bin/python -I review/reviewer_checks/h2_waitaki_fix.py
"""
import json
from pathlib import Path
import pandas as pd, numpy as np
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
e = pd.read_csv(RUN / "results/tables/edb.csv")
e = e[e[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy().set_index("edb")
# Waitaki DY2025 residential plain D+T component revenue ($000), from unclassified_scan.py
energy, fixed = 5037.968, 10860.037
dist_energy = 124.771237 + 2937.646745 + 39.862945 + 1005.127081; dist_fixed = 8636.454390
sh = energy / (energy + fixed); shd = dist_energy / (dist_energy + dist_fixed)
w = "Network Waitaki"
res = {"waitaki_energy_share_lab": 1.0, "waitaki_energy_share_fixed": sh, "waitaki_r_lab": float(e.loc[w, "r"])}
f = e.copy()
f.loc[w, "r"] = e.loc[w, "r"] * sh            # lab r = 1.0 * tot / kWh
f.loc[w, "r_dist"] = e.loc[w, "r_dist"] * shd
f.loc[w, "r_2026_scaled"] = e.loc[w, "r_2026_scaled"] * sh
res["waitaki_r_fixed"] = float(f.loc[w, "r"])
def C(d, s, r="r", Y=None, K=None):
    Y = d.Y if Y is None else Y; K = d.K if K is None else K
    return s * d[r] * K * Y / (d.N - d.S)
res["waitaki_C_lab"] = {s: round(float(C(e, s)[w]), 2) for s in (0.25, 0.4, 0.6)}
res["waitaki_C_fixed"] = {s: round(float(C(f, s)[w]), 2) for s in (0.25, 0.4, 0.6)}
Kc = f.K.where(f.index != "Westpower", f.S * 547733.6 / 89366)
for tag, d in (("lab", e), ("fixed", f)):
    res[f"{tag}_counts"] = {s: int((C(d, s) < 10).sum()) for s in (0.25, 0.4, 0.6)}
    res[f"{tag}_median_C_0.4"] = round(float(C(d, 0.4).median()), 2)
    res[f"{tag}_national_C_0.4"] = round(float((0.4 * d.r * d.K * d.Y).sum() / (d.N - d.S).sum()), 3)
    res[f"{tag}_national_AR_0.4"] = round(float((0.4 * d.r * d.K * d.Y).sum()), 0)
    res[f"{tag}_S9_0.4"] = round(float((0.4 * d.r * d.K * d.Y).sum() / d.S.sum()), 1)
    res[f"{tag}_S6_distonly"] = {s: int((C(d, s, r="r_dist") < 10).sum()) for s in (0.25, 0.4, 0.6)}
    res[f"{tag}_S6_dy2026"] = {s: int((C(d, s, r="r_2026_scaled") < 10).sum()) for s in (0.25, 0.4, 0.6)}
    res[f"{tag}_S6_yield085"] = {s: int((C(d, s, Y=d.Y * 0.85) < 10).sum()) for s in (0.25, 0.4, 0.6)}
    KK = d.K.where(d.index != "Westpower", d.S * 547733.6 / 89366)
    res[f"{tag}_westpower_cap"] = {s: int((C(d, s, K=KK) < 10).sum()) for s in (0.25, 0.4, 0.6)}
    res[f"{tag}_yield085_westpower_cap"] = {s: int((C(d, s, Y=d.Y * 0.85, K=KK) < 10).sum()) for s in (0.25, 0.4, 0.6)}
    res[f"{tag}_S7_ratio"] = round(float((0.4 * d.r * d.K * d.Y).sum() / (0.4 * d.r_2022 * d.K * d.Y).sum()), 3)
    for s in (0.25, 0.4):
        for k in np.arange(1.0, 0.0, -0.01):
            if (C(d, s) * k < 10).sum() >= 25:
                res[f"{tag}_rate_scale_for_25_at_{s}"] = round(float(k), 2); break
        for k in np.arange(1.0, 0.0, -0.01):
            if (C(d, s, K=KK) * k < 10).sum() >= 25:
                res[f"{tag}_rate_scale_for_25_at_{s}_westpower_capped"] = round(float(k), 2); break
# S8 effect is small; report energy-share range after the fix
json.dump(res, open(OUT / "h2_waitaki_fix.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
