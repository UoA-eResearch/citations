"""Post-review checks for D4 (prompted by the Fable review of 2026-12-05; AFTER the results).

Re-derives, with the study's own data and helpers (not the reviewer's scripts), every number the D4 edits use:
  1. one-sided misses of the D2 synthetic intervals (block 3) and the effect of symmetric widening;
  2. H1/H3 per-year losses: R, R without the three worst years, bootstrap share of R* >= 0.05, the losing years;
  3. why E2 "wins" most years: share of origins where E2's quantile is higher and the outcome lands above it;
  4. H2 by period: South Island winter share by decade, sub-period contrasts, May-Sep and Oct-Apr energy;
  5. H2's period difference lake by lake (the trend metric is in lake_trends.csv).

  venv/bin/python -I code/postreview_checks.py   -> results/tables/postreview_checks.json
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import bt_lib as bt  # noqa: E402
from backtest import period_diff_ci, h2_shares, load  # noqa: E402

TAB = RUN / "results" / "tables"
SEED, REPS, BLOCK = 20261205, 9999, 3
out = {"note": "post-result, reviewer-prompted (D4); no verdict rule is changed"}

# 1. synthetic calibration, one side at a time
rows = list(csv.DictReader(open(TAB / "synthetic_check.csv")))
for setting in sorted({r["setting"] for r in rows}):
    sub = [r for r in rows if r["setting"] == setting]
    r_ = np.array([float(x["R"]) for x in sub])
    lo = np.array([float(x["lo"]) for x in sub])
    hi = np.array([float(x["hi"]) for x in sub])
    truth = float(r_.mean())
    d = {"histories": len(sub), "population_R_mean_across_histories": truth,
         "coverage": float(((lo <= truth) & (truth <= hi)).mean()),
         "truth_above_upper_bound": float((hi < truth).mean()),
         "truth_below_lower_bound": float((lo > truth).mean())}
    for k in (1.2, 1.38):
        wlo, whi = r_ + k * (lo - r_), r_ + k * (hi - r_)
        d[f"coverage_widened_x{k}"] = float(((wlo <= truth) & (truth <= whi)).mean())
        d[f"truth_above_upper_widened_x{k}"] = float((whi < truth).mean())
    out[f"synthetic_{setting}"] = d

# 2. real backtest, per origin year (NZ, 52 weeks)
orig = [r for r in csv.DictReader(open(TAB / "backtest_origins.csv"))
        if r["region"] == "NZ" and r["h"] == "364" and not r["dropped"]]
years = sorted({int(r["Y"]) for r in orig})
assert len(years) == 49, len(years)
per = {}
for tau in ("0.1", "0.04"):
    L0 = np.array([sum(float(r[f"L_E0_{tau}"]) for r in orig if int(r["Y"]) == y) for y in years])
    L2 = np.array([sum(float(r[f"L_E2_{tau}"]) for r in orig if int(r["Y"]) == y) for y in years])
    n_orig = sum(1 for r in orig if r[f"L_E0_{tau}"] != "")
    r, rlo, rhi = bt.ratio_ci(L0, L2, reps=REPS, block=BLOCK, seed=SEED)
    idx = bt.block_bootstrap_years(len(L0), BLOCK, REPS, SEED)
    rb = 1.0 - L2[idx].sum(axis=1) / L0[idx].sum(axis=1)
    keep = np.array([y not in (1991, 2005, 2011) for y in years])
    saved = L0 - L2
    order = np.argsort(saved)
    per[tau] = {"origins": n_orig, "R": r, "ci95": [rlo, rhi],
                "bootstrap_share_R_at_or_above_0.05": float((rb >= 0.05).mean()),
                "bootstrap_share_R_above_0": float((rb > 0).mean()),
                "R_without_1991_2005_2011": float(1 - L2[keep].sum() / L0[keep].sum()),
                "years_E2_better": int((saved > 0).sum()),
                "seven_largest_losses_by_E2": [[years[i], round(float(saved[i]), 1)] for i in order[:7]]}
out["real_backtest_NZ_52w"] = per

# 3. mechanics of the win count (tau = 0.10)
qe2 = np.array([float(r["q_E2_0.1"]) for r in orig])
qe0 = np.array([float(r["q_E0_0.1"]) for r in orig])
yv = np.array([float(r["x"]) for r in orig])
slope = np.array([float(r["slope"]) for r in orig])
up = qe2 > qe0
out["win_mechanics_tau_0.10"] = {
    "origins": int(len(orig)),
    "share_with_E2_quantile_above_E0": float(up.mean()),
    "share_with_positive_slope": float((slope > 0).mean()),
    "share_of_those_where_outcome_is_above_E2_quantile": float((yv[up] >= qe2[up]).mean()),
    "first_origin_year_after_which_every_year_has_mean_slope_above_0":
        min(y for y in years if all(np.mean([float(r["slope"]) for r in orig if int(r["Y"]) == z]) > 0
                                     for z in years if z >= y)),
}

# 4. H2 by period
sh = list(csv.DictReader(open(TAB / "h2_shares.csv")))
share = {int(r["year"]): float(r["share"]) for r in sh}
winter = {int(r["year"]): float(r["winter"]) for r in sh}
annual = {int(r["year"]): float(r["annual"]) for r in sh}
def m(d, a, b):
    return float(np.mean([d[y] for y in range(a, b + 1)]))
periods = [(1932, 1941), (1942, 1951), (1952, 1961), (1962, 1971), (1972, 1981), (1982, 1991), (1992, 2001),
           (2002, 2011), (2012, 2025)]
out["H2_SI_winter_share_by_period"] = {f"{a}-{b}": round(m(share, a, b), 2) for a, b in periods}
contrasts = {}
for (a1, b1), (a2, b2) in [((1932, 1976), (1981, 2025)), ((1952, 1976), (1981, 2001)), ((1932, 1951), (1952, 1976)),
                           ((1981, 2001), (2002, 2025)), ((1952, 2001), (2002, 2025))]:
    e = [share[y] for y in range(a1, b1 + 1)]
    l_ = [share[y] for y in range(a2, b2 + 1)]
    dlt, lo, hi = period_diff_ci(e, l_)
    contrasts[f"{a2}-{b2} minus {a1}-{b1}"] = {"delta_points": dlt, "ci95": [lo, hi]}
out["H2_contrasts"] = contrasts
out["H2_SI_energy_gwh"] = {
    "may_sep_1932_1976": m(winter, 1932, 1976), "may_sep_1981_2025": m(winter, 1981, 2025),
    "oct_apr_1932_1976": m(annual, 1932, 1976) - m(winter, 1932, 1976),
    "oct_apr_1981_2025": m(annual, 1981, 2025) - m(winter, 1981, 2025)}
g = out["H2_SI_energy_gwh"]
g["may_sep_change_pct"] = 100 * (g["may_sep_1981_2025"] / g["may_sep_1932_1976"] - 1)
g["oct_apr_change_pct"] = 100 * (g["oct_apr_1981_2025"] / g["oct_apr_1932_1976"] - 1)

# 5. H2's period difference, lake by lake
start, cols, _bad = load()
lakes = {}
for k in ("TEK", "PKI", "OHU", "HWE", "WAN", "TAU", "MAN"):
    s = h2_shares(cols[k], start)
    e = [r["share"] for r in s if 1932 <= r["year"] <= 1976]
    l_ = [r["share"] for r in s if 1981 <= r["year"] <= 2025]
    dlt, lo, hi = period_diff_ci(e, l_)
    lakes[k] = {"delta_points": dlt, "ci95": [lo, hi]}
out["H2_period_difference_by_lake"] = lakes

(TAB / "postreview_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
