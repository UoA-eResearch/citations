"""Exploratory checks, all written AFTER the confirmatory results were known (deviations.md D3). None changes a verdict.

E1. H2 without targets 2025-2026, whose realised value is the 2024-review field "Current peak load" (defined as the
    peak load "forecasted for the current year", not measured).
E2. H3 inside the S6 subset (firm capacity unchanged) and the S7 subset (no new substation in the EDB's window), where
    load moved to new or upgraded assets is less likely to explain a lower realised peak.
E3. Median r by forecast utilisation +5 band. The constraint flag largely means forecast load above firm capacity, so a
    rising profile is what selection on the forecast's own error (regression to the mean) would produce.
E4. Vintage era: network r at h = 1-4 for vintages 2013-2021 against 2022-2025.
E5. Width check: 98.5% intervals (1.5-98.5 percentiles) for H1-H3, since the synthetic check found ~93% coverage.
E6. The 1,832 substation pairs dropped for firm capacity +5: split into zero and missing.

  venv/bin/python -I code/explore_checks.py   -> results/tables/explore_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

NP = pd.read_csv(L.DATA / "network_pairs.csv", keep_default_na=False, na_values=[""])
SP = pd.read_csv(L.DATA / "substation_pairs.csv", keep_default_na=False, na_values=[""])
SP["new_sub_in_target"] = SP["new_sub_in_target"].astype(str).str.lower().eq("true")
h2 = SP[SP["status"] == "ok"]
out = {}


def g(df):
    return {e: x["r"].to_numpy() for e, x in df.groupby("edb")}


def boot_q(groups, q, b=L.B, seed=L.SEED):
    rng = np.random.default_rng(seed)
    keys = list(groups)
    arrs = [groups[k] for k in keys]
    v = [np.median(np.concatenate([arrs[j] for j in rng.integers(0, len(keys), len(keys))])) for _ in range(b)]
    return [float(np.percentile(v, q)), float(np.percentile(v, 100 - q))]


def med_ci(df):
    lo, hi = L.cluster_boot_median(g(df))
    return dict(n=int(len(df)), edbs=int(df["edb"].nunique()), median=float(np.median(df["r"])), ci=[lo, hi])


def h3(df):
    c, u = df[df["constraint"] == "constrained"], df[df["constraint"] == "unconstrained"]
    lo, hi, nb = L.cluster_boot_diff(g(c), g(u))
    return dict(n_constrained=int(len(c)), n_unconstrained=int(len(u)),
                diff=float(np.median(c["r"]) - np.median(u["r"])), ci=[lo, hi], boot_valid=nb)


out["E1_H2_targets_2018_2024"] = med_ci(h2[h2["t"] <= 2024])
out["E1_H3_targets_2018_2024"] = h3(h2[h2["t"] <= 2024])
out["E2_H3_S6_capacity_unchanged"] = h3(h2[np.isclose(h2["cap5"], h2["cap_now"])])
out["E2_H3_S7_no_new_substation"] = h3(h2[~h2["new_sub_in_target"]])
bands = [(0, 0.5), (0.5, 0.7), (0.7, 0.9), (0.9, 1.0), (1.0, 1.2), (1.2, 10)]
out["E3_by_util5_band"] = []
for a, b in bands:
    s = h2[(h2["util5_p"] >= a) & (h2["util5_p"] < b)]
    out["E3_by_util5_band"].append(dict(band=f"{a}-{b}", n=int(len(s)), median_r=float(np.median(s["r"])) if len(s) else None,
                                        share_constrained=float((s["constraint"] == "constrained").mean()) if len(s) else None))
for lab, m in (("util5_lt_1", h2["util5_p"] < 1.0), ("util5_ge_1", h2["util5_p"] >= 1.0)):
    out[f"E3_H3_within_{lab}"] = h3(h2[m])
ok = NP[NP["status"] == "ok"]
out["E4_vintage_era"] = {}
for h in (1, 2, 3, 4):
    a = ok[(ok["h"] == h) & ok["v"].between(2013, 2021)]
    b = ok[(ok["h"] == h) & ok["v"].between(2022, 2025) & (ok["v"] + h <= 2026)]
    out["E4_vintage_era"][f"h{h}"] = dict(v2013_2021=med_ci(a), v2022_plus=med_ci(b) if len(b) else None)
p1 = ok[(ok["h"] == 5) & ok["v"].between(2013, 2021)]
c, u = h2[h2["constraint"] == "constrained"], h2[h2["constraint"] == "unconstrained"]
rng = np.random.default_rng(L.SEED)
keys = sorted(set(c["edb"]) | set(u["edb"]))
gc, gu = g(c), g(u)
d = []
for _ in range(L.B):
    pick = [keys[j] for j in rng.integers(0, len(keys), len(keys))]
    a = [gc[k] for k in pick if k in gc]
    bb = [gu[k] for k in pick if k in gu]
    if a and bb:
        d.append(np.median(np.concatenate(a)) - np.median(np.concatenate(bb)))
out["E5_98.5pct_intervals"] = dict(H1=boot_q(g(p1), 0.75), H2=boot_q(g(h2), 0.75),
                                   H3=[float(np.percentile(d, 0.75)), float(np.percentile(d, 99.25))])
fc = SP[SP["status"] == "firm capacity +5 = 0 or missing"]
out["E6_firm_capacity_drop"] = dict(zero=int((fc["cap5"] == 0).sum()), missing=int(fc["cap5"].isna().sum()),
                                    edbs=int(fc["edb"].nunique()))
(L.TAB / "explore_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))

# E7 (added after E4 was seen): same target year, different vintages. If later vintages over-forecast the SAME year more,
# a shared target-year shock (weather, economy) cannot explain the E4 gap on its own.
out["E7_same_target_by_vintage"] = {}
for y in (2024, 2025, 2026):
    s = ok[(ok["y"] == y) & (ok["h"] >= 1)]
    out["E7_same_target_by_vintage"][str(y)] = {int(v): dict(h=int(y - v), n=int(len(x)), median=float(np.median(x["r"])))
                                                for v, x in s.groupby("v")}
(L.TAB / "explore_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out["E7_same_target_by_vintage"], indent=1))
