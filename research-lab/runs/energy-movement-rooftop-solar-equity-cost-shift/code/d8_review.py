"""D8 (after the results, from the independent review): re-run the H2 half of analyse.py on the corrected edb.csv
(build.py's classifier fix, D8 item 1), plus the review's checks. H1 does not use edb.csv and is not re-run.

  venv/bin/python -I code/d8_review.py

- H2, D5b, S6, S7, S9, S11, S8 and figure f2: the code of analyse.py, unchanged, on the corrected edb.csv; the values
  replace the first version in summary.json (first version kept in data/v1_pre_d8/), s11_edb_table.csv, s8_incidence.csv.
- S8 balanced (post-result): paid and saved each rescaled to AR_e within every EDB, midpoint and calibrated counts.
- H2 margin (post-result): counts at s = 0.30 and 0.35; the s = 0.25 leg with yield x 0.85 and with D6's Westpower
  figure (6.1 kW per installation, the national mean); the uniform rate cut that brings s = 0.25 to 25 EDBs.
- Energy shares of all 29 EDBs (DY2025, D5a rule) from build.edb_year.
Output: results/tables/d8_review.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402
import build as BLD  # noqa: E402
import model as M  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
SHARES, BAR, NEED = A.SHARES, A.BAR, A.NEED
out = json.loads((RUN / "results" / "summary.json").read_text())
d8 = {}

cov = pd.read_csv(TAB / "sa2_covariates_units.csv", dtype={"sa2": str})
sol = pd.read_csv(TAB / "solar_sa2.csv", dtype={"sa2": str})
t = cov.merge(sol, on="sa2", how="left")
for c in ("lower", "mid", "upper", "calib", "n_rows", "n_suppressed"):
    if c in t:
        t[c] = t[c].fillna(0.0)
a = M.analysis_set(t)

# ------------------------------------------------ analyse.py lines for H2, S6, S7, S9, S11, S8 (unchanged)
e = pd.read_csv(TAB / "edb.csv")
e = e[e[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy()


def c_e(rate, s, y=None, n=None, sS=None):
    y = e.Y if y is None else y
    n = e.N if n is None else n
    ar = s * rate * e.K * y
    return ar, ar / (n - e.S)


counts, tab = {}, e[["edb", "r", "r_dist", "K", "S", "N", "Y"]].copy()
for s in SHARES:
    ar, ce = c_e(e.r, s)
    tab[f"AR_{s}"] = ar
    tab[f"C_{s}"] = ce
    counts[s] = int((ce < BAR).sum())
tab.sort_values("C_0.4", ascending=False).to_csv(TAB / "s11_edb_table.csv", index=False)
out["H2"] = dict(n_edbs=int(len(e)), counts_under_10={str(k): v for k, v in counts.items()},
                 verdict=A.h2_verdict(counts), median_C={str(s): float(tab[f"C_{s}"].median()) for s in SHARES},
                 max_C={str(s): float(tab[f"C_{s}"].max()) for s in SHARES},
                 national_AR={str(s): float(tab[f"AR_{s}"].sum()) for s in SHARES},
                 national_C={str(s): float(tab[f"AR_{s}"].sum() / (e.N - e.S).sum()) for s in SHARES})
if "region_split" in e and e.region_split.any() and "S_unsplit" in e:
    f = e[e.edb != "Nelson Electricity"].copy()
    m = f.edb == "Network Tasman"
    f.loc[m, "S"], f.loc[m, "K"] = f.loc[m, "S_unsplit"], f.loc[m, "K_unsplit"]
    base_counts = {s: int(((s * f.r * f.K * f.Y) / (f.N - f.S) < BAR).sum()) for s in SHARES}
    alt = {"Nelson not under": {s: base_counts[s] for s in SHARES},
           "Nelson under": {s: base_counts[s] + 1 for s in SHARES}}
    alt_v = {k: A.h2_verdict(v) for k, v in alt.items()}
    out["H2"]["D5b_unsplit"] = dict(counts={k: {str(s): v[s] for s in SHARES} for k, v in alt.items()}, verdicts=alt_v,
                                    fragile=any(v != out["H2"]["verdict"] for v in alt_v.values()))
sens = {}
variants = {"DY2026 scaled rates": dict(rate=e.r_2026_scaled), "distribution-only rates": dict(rate=e.r_dist),
            "yield x 0.85": dict(rate=e.r, y=e.Y * 0.85),
            "strict residential classifier": dict(rate=e.r_strict, n=e.N_strict)}
for name, kw in variants.items():
    rate = kw.pop("rate")
    sens[name] = {str(s): int((c_e(rate, s, **kw)[1] < BAR).sum()) for s in SHARES}
out["S6"] = sens
ar22 = (0.40 * e.r_2022 * e.K * e.Y).sum()
ar25 = (0.40 * e.r * e.K * e.Y).sum()
ar26 = (0.40 * e.r_2026_scaled * e.K * e.Y).sum()
out["S7"] = dict(AR_DY2022=float(ar22), AR_DY2025=float(ar25), AR_DY2026_scaled=float(ar26),
                 ratio_2025_to_2022=float(ar25 / ar22))
out["S9"] = {str(s): float(tab[f"AR_{s}"].sum() / e.S.sum()) for s in SHARES}
a8 = a[a.edb.isin(e.edb)].merge(e[["edb", "N", "S"]], on="edb").merge(tab[["edb", "AR_0.4"]], on="edb")
a8["paid"] = a8.households * a8["AR_0.4"] / a8.N
a8["saved"] = a8.mid * a8["AR_0.4"] / a8.S
inc = a8.groupby("quintile").agg(households=("households", "sum"), paid=("paid", "sum"), saved=("saved", "sum"))
inc["net_per_household"] = (inc.paid - inc.saved) / inc.households

# ------------------------------------------------ S8 balanced (post-result, D8)
g = a8.groupby("edb")
hh_e, mid_e, cal_e = g.households.transform("sum"), g.mid.transform("sum"), g.calib.transform("sum")
a8["paid_bal"] = a8.households / hh_e * a8["AR_0.4"]
a8["saved_bal"] = a8.mid / mid_e * a8["AR_0.4"]
a8["saved_bal_calib"] = a8.calib / cal_e * a8["AR_0.4"]
agg = a8.groupby("quintile").agg(paid_bal=("paid_bal", "sum"), saved_bal=("saved_bal", "sum"),
                                 saved_bal_calib=("saved_bal_calib", "sum"))
inc = inc.join(agg)
inc["net_per_household_balanced"] = (inc.paid_bal - inc.saved_bal) / inc.households
inc["net_per_household_balanced_calib"] = (inc.paid_bal - inc.saved_bal_calib) / inc.households
inc.to_csv(TAB / "s8_incidence.csv")
out["S8_net_per_household"] = inc.net_per_household.round(2).to_dict()
d8["S8_preregistered_totals"] = dict(paid=float(a8.paid.sum()), saved=float(a8.saved.sum()),
                                     AR_of_edbs_in_set=float(tab.loc[tab.edb.isin(a8.edb), "AR_0.4"].sum()),
                                     households=float(a8.households.sum()), N_of_edbs=float(e.loc[e.edb.isin(a8.edb), "N"].sum()),
                                     mid=float(a8.mid.sum()), S_of_edbs=float(e.loc[e.edb.isin(a8.edb), "S"].sum()))
d8["S8_balanced"] = dict(midpoint=inc.net_per_household_balanced.round(2).to_dict(),
                         calibrated=inc.net_per_household_balanced_calib.round(2).to_dict(),
                         check_sum_paid_minus_saved=float((a8.paid_bal - a8.saved_bal).sum()))
out["S8_balanced_D8"] = d8["S8_balanced"]

# ------------------------------------------------ H2 margin (post-result, D8)
kw_per = float(e.K.sum() / e.S.sum())
wp = e.edb == "Westpower"
K_wp = e.K.where(~wp, e.S * kw_per)


def count(rate, s, K=None, y=None):
    K = e.K if K is None else K
    y = e.Y if y is None else y
    return int(((s * rate * K * y) / (e.N - e.S) < BAR).sum())


d8["national_kw_per_installation"] = kw_per
d8["westpower_C_at_mean_kw"] = {str(s): float((s * e.r * K_wp * e.Y / (e.N - e.S))[wp].iloc[0]) for s in SHARES}
d8["counts_by_share"] = {f"{s:.2f}": count(e.r, s) for s in (0.25, 0.30, 0.35, 0.40, 0.60)}
d8["counts_westpower_mean_kw"] = {str(s): count(e.r, s, K=K_wp) for s in SHARES}
d8["counts_yield085"] = {str(s): count(e.r, s, y=e.Y * 0.85) for s in SHARES}
d8["counts_yield085_westpower_mean_kw"] = {str(s): count(e.r, s, K=K_wp, y=e.Y * 0.85) for s in SHARES}
d8["verdict_yield085_westpower_mean_kw"] = A.h2_verdict({s: count(e.r, s, K=K_wp, y=e.Y * 0.85) for s in SHARES})


def cut_needed(K):
    for c in np.arange(0, 1.0001, 0.001):
        if count(e.r * (1 - c), 0.25, K=K) >= NEED:
            return round(float(c), 3)


d8["uniform_cut_to_25_at_s025"] = dict(as_published=cut_needed(e.K), westpower_mean_kw=cut_needed(K_wp))

# ------------------------------------------------ energy shares, DY2025 (D5a rule, corrected classifier)
df = BLD.load_s8([2025])
sh = {}
for edb in sorted(e.edb):
    o = BLD.edb_year(df, edb, 2025)
    sh[edb] = o.get("energy_share", np.nan)
shs = pd.Series(sh)
d8["energy_share"] = dict(median=float(shs.median()), min=float(shs.min()), max=float(shs.max()),
                          n_above_half=int((shs > 0.5).sum()), n=int(shs.notna().sum()),
                          waitaki=float(shs.get("Network Waitaki", np.nan)), min_edb=str(shs.idxmin()), max_edb=str(shs.idxmax()))
d8["waitaki"] = {k: float(e.loc[e.edb == "Network Waitaki", k].iloc[0]) for k in ("r", "r_dist", "r_2026_scaled")}
d8["waitaki"].update({f"C_{s}": float(tab.loc[tab.edb == "Network Waitaki", f"C_{s}"].iloc[0]) for s in SHARES})
d8["synthetic_rule_units"] = json.loads((TAB / "synthetic_summary.json").read_text())["rule"]

(RUN / "results" / "summary.json").write_text(json.dumps(out, indent=1, default=float))
(TAB / "d8_review.json").write_text(json.dumps(d8, indent=1, default=float))
A.figures(a.assign(decile=a.decile), pd.read_csv(TAB / "h1_rr.csv"), pd.read_csv(TAB / "s3_decile_rr.csv"), tab, e)
print(json.dumps({k: out[k] for k in ("H2", "S6", "S7", "S9", "S8_net_per_household")}, indent=1, default=float))
print(json.dumps(d8, indent=1, default=float))
