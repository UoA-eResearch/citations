"""D5: checks raised by the independent review (2026-12-08), computed in the study's own code. Exploratory; no verdict
depends on them.

  venv/bin/python -I code/review_checks.py   -> results/tables/review_checks.json

1. H3 (and H2) leaving out one distributor at a time (point estimates).
2. Utilisation +5 values above 3: the preregistered rule reads them all as percentages. Here each is re-read as a
   percentage or a proportion, whichever puts the implied +5 forecast closer (in log terms) to the substation's own
   current peak in the same plan. No realised value is used. H2, H3 and S1 are recomputed.
3. H2 and H3 without fuzzy matches decided by a tied score (a name with another candidate at the same score).
4. H2 and H3 without realised peaks that repeat the same substation's value in the previous year's disclosure.
5. The utilisation +5 denominator: where firm capacity +5 exceeds current firm capacity by more than 20%, the implied
   five-year growth in peak (median ln(forecast / current peak)) under each reading, and H2 under the current-capacity
   reading.
6. Base-year network peaks: the sum of 9e whole-network peaks, 2021-2026, over distributors present in every year.
"""
import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

SP = pd.read_csv(L.DATA / "substation_pairs.csv", keep_default_na=False, na_values=[""])
for c in ("entry_error", "util_pct_converted", "new_sub_in_target", "fuzzy_tied"):
    SP[c] = SP[c].astype(str).str.lower().eq("true")
out = {}


def groups(df):
    return {e: g["r"].to_numpy() for e, g in df.groupby("edb")}


def h2(df, boot=True):
    pt = float(np.median(df["r"]))
    res = dict(n=int(len(df)), median=pt)
    if boot:
        res["ci"] = list(L.cluster_boot_median(groups(df)))
    return res


def h3(df, boot=True):
    c, u = df[df["constraint"] == "constrained"], df[df["constraint"] == "unconstrained"]
    d = float(np.median(c["r"]) - np.median(u["r"]))
    res = dict(n_constrained=int(len(c)), n_unconstrained=int(len(u)), diff=d)
    if boot:
        lo, hi, nb = L.cluster_boot_diff(groups(c), groups(u))
        res.update(ci=[lo, hi], boot_valid=nb)
    return res


ok = SP[SP["status"] == "ok"]
out["base"] = dict(H2=h2(ok, boot=False), H3=h3(ok, boot=False))

# 1. leave one distributor out
loo = {}
for e in sorted(ok["edb"].unique()):
    s = ok[ok["edb"] != e]
    loo[e] = dict(H2=float(np.median(s["r"])), H3=h3(s, boot=False)["diff"])
out["leave_one_edb_out"] = dict(
    by_edb=loo,
    H3_min=min(v["H3"] for v in loo.values()), H3_max=max(v["H3"] for v in loo.values()),
    H3_below_bar=sorted(e for e, v in loo.items() if v["H3"] < L.H3_THR),
    H2_min=min(v["H2"] for v in loo.values()), H2_max=max(v["H2"] for v in loo.values()),
    H2_at_or_above_bar=sorted(e for e, v in loo.items() if v["H2"] >= L.H2_THR))

# 2. utilisation re-read
R = SP.copy()
conv = R["util_pct_converted"] & (R["peak_v"] > 0) & (R["cap5"] > 0)
f_pct = R["util5"] / 100.0 * R["cap5"]
f_prop = R["util5"] * R["cap5"]
prop_closer = (np.log(f_prop / R["peak_v"]).abs() < np.log(f_pct / R["peak_v"]).abs())
R["reread_as_proportion"] = conv & prop_closer
R.loc[R["reread_as_proportion"], "forecast"] = f_prop[R["reread_as_proportion"]]
base_ok = R["cap5"].fillna(0).gt(0) & R["forecast"].gt(0) & R["realised"].gt(0)
R["r"] = np.where(base_ok, np.log(R["forecast"] / R["realised"]), np.nan)
R["status2"] = np.where(~base_ok, "not ok", np.where(R["r"].abs() > L.LN3, "entry error", "ok"))
ok2 = R[R["status2"] == "ok"]
s1 = R[R["status2"].isin(["ok", "entry error"])]
by_edb = R[R["reread_as_proportion"]].groupby("edb").size().to_dict()
out["utilisation_reread"] = dict(
    converted_by_rule=int(SP["util_pct_converted"].sum()),
    reread_as_proportion=int(R["reread_as_proportion"].sum()), reread_by_edb={k: int(v) for k, v in by_edb.items()},
    reread_constrained=int((R["reread_as_proportion"] & (R["constraint"] == "constrained")).sum()),
    entry_errors_rule=int((SP["status"] == "entry error (|r| > ln 3)").sum()),
    entry_errors_reread=int((R["status2"] == "entry error").sum()),
    rule_entry_errors_that_reread_fixes=int(((SP["status"] == "entry error (|r| > ln 3)") & (R["status2"] == "ok")).sum()),
    H2=h2(ok2), H3=h3(ok2), S1_H2=h2(s1), S1_H3=h3(s1, boot=False))

# 3. tied fuzzy matches
nt = ok[~ok["fuzzy_tied"]]
out["without_tied_fuzzy"] = dict(
    fuzzy_rows_all=int((SP["match"] == "fuzzy").sum()), tied_rows_all=int(SP["fuzzy_tied"].sum()),
    tied_rows_in_H2=int(ok["fuzzy_tied"].sum()),
    H2=h2(nt), H3=h3(nt))

# 4. repeated realised peaks
con = duckdb.connect()
pk = con.execute(f"""SELECT edb, CAST(disc_yr AS INT) v, sub_category AS name, value FROM '{L.PARQUET}'
  WHERE schedule ILIKE 'SCHEDULE 12b%' AND section ILIKE '12b(i)%' AND category = 'Existing Zone Substation'
    AND description IN ('Current Peak Load (MVA)', 'Current peak load (MVA)')""").df()
pk["norm"] = pk["name"].map(L.norm_name)
pk = pk.drop_duplicates(["edb", "v", "norm"], keep=False)
prior = {(e, v, n): x for e, v, n, x in zip(pk["edb"], pk["v"], pk["norm"], pk["value"])}
ok = ok.copy()
ok["prev"] = [prior.get((e, t - 1, L.norm_name(n))) for e, t, n in zip(ok["edb"], ok["t"], ok["name_t"])]
ok["repeat"] = [p is not None and not (isinstance(p, float) and math.isnan(p)) and abs(p - x) < 1e-9
                for p, x in zip(ok["prev"], ok["realised"])]
nr = ok[~ok["repeat"]]
out["without_repeated_realised"] = dict(
    with_prior_value=int(ok["prev"].notna().sum()), repeats=int(ok["repeat"].sum()),
    repeat_share=float(ok["repeat"].mean()),
    repeat_share_by_target_year={int(k): float(v) for k, v in ok.groupby("t")["repeat"].mean().items()},
    H2=h2(nr), H3=h3(nr))

# 5. denominator
D = SP[(SP["status"] == "ok") & (SP["cap_now"] > 0) & (SP["peak_v"] > 0)].copy()
up = D[D["cap5"] > 1.2 * D["cap_now"]]
same = D[D["cap5"] == D["cap_now"]]
g_plus5 = np.log(up["forecast"] / up["peak_v"])
g_now = np.log(up["util5_p"] * up["cap_now"] / up["peak_v"])
by_e = up.assign(a=g_plus5, b=g_now, ref=np.nan).groupby("edb")
ref_e = same.assign(g=np.log(same["forecast"] / same["peak_v"])).groupby("edb")["g"].median()
fits = {e: bool(abs(g["a"].median() - ref_e.get(e, np.nan)) < abs(g["b"].median() - ref_e.get(e, np.nan)))
        for e, g in by_e if e in ref_e.index}
Cn = SP[(SP["cap_now"] > 0) & SP["util5_p"].gt(0) & SP["realised"].gt(0) & SP["cap5"].fillna(0).gt(0)].copy()
Cn["r"] = np.log(Cn["util5_p"] * Cn["cap_now"] / Cn["realised"])
Cn = Cn[Cn["r"].abs() <= L.LN3]
out["denominator"] = dict(
    n_upgraded=int(len(up)), edbs_upgraded=int(up["edb"].nunique()),
    growth_cap5_reading=float(np.median(g_plus5)), growth_current_reading=float(np.median(g_now)),
    growth_unchanged_capacity=float(np.median(np.log(same["forecast"] / same["peak_v"]))),
    edbs_closer_to_cap5_reading=int(sum(fits.values())), edbs_compared=len(fits),
    edbs_closer_to_current_reading=sorted(e for e, f in fits.items() if not f),
    H2_current_capacity_reading=h2(Cn, boot=False))

# 6. base-year peaks
nw = con.execute(f"""SELECT edb, CAST(disc_yr AS INT) y, value FROM '{L.PARQUET}'
  WHERE schedule ILIKE 'SCHEDULE 9e%' AND network = 'All' AND description = 'Maximum coincident system demand'
    AND CAST(disc_yr AS INT) BETWEEN 2021 AND 2026""").df()
full = nw.groupby("edb")["y"].nunique()
keep = full[full == 6].index
out["base_year_peaks"] = dict(edbs=int(len(keep)), missing=sorted(set(nw["edb"]) - set(keep)),
                              sum_mw={int(y): float(v) for y, v in nw[nw["edb"].isin(keep)].groupby("y")["value"].sum().items()})

(L.TAB / "review_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("by_edb", "reread_by_edb")} for k, v in out.items()},
                 indent=1))
