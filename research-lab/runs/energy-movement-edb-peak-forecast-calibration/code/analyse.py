"""H1-H3 and S1-S9 (plan.md sections 1-2). Run after build_pairs.py (and weather.py for S5).

  venv/bin/python -I code/analyse.py   -> results/tables/analysis.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

NP = pd.read_csv(L.DATA / "network_pairs.csv", keep_default_na=False, na_values=[""])
SP = pd.read_csv(L.DATA / "substation_pairs.csv", keep_default_na=False, na_values=[""])
for df in (NP, SP):
    for c in ("boundary", "entry_error", "realised_disclosed", "util_pct_converted", "new_sub_in_target"):
        if c in df:
            df[c] = df[c].astype(str).str.lower().eq("true")
res = {}


def groups(df):
    return {e: g["r"].to_numpy() for e, g in df.groupby("edb")}


def summ(df, thr=None, seed=L.SEED):
    if df.empty:
        return dict(n=0)
    g = groups(df)
    pt = float(np.median(df["r"]))
    lo, hi = L.cluster_boot_median(g, seed=seed)
    out = dict(n=int(len(df)), edbs=len(g), median=pt, ci=[lo, hi], pct=math.expm1(pt) * 100,
               median_abs=float(np.median(df["r"].abs())),
               share_off_by_10pct=float(((df["r"] > math.log(1.1)) | (df["r"] < math.log(0.9))).mean()),
               share_over=float((df["r"] > 0).mean()))
    if thr is not None:
        out["verdict"] = L.verdict_ge(pt, lo, hi, thr)
    return out


# ---- H1 --------------------------------------------------------------------------------------------------------------
h1 = NP[(NP["h"] == 5) & NP["v"].between(2013, 2021) & (NP["status"] == "ok")]
res["H1"] = summ(h1, L.H1_THR)
# ---- H2 --------------------------------------------------------------------------------------------------------------
h2 = SP[SP["status"] == "ok"]
attempted = json.loads((L.TAB / "coverage_build.json").read_text())["12b substations, vintages 2013-2021 -> matched in v+5"]
match_rate = attempted["ok"] / attempted["attempted"]
res["H2"] = summ(h2, L.H2_THR)
res["H2"]["match_rate"] = match_rate
if match_rate < 0.60:
    res["H2"]["verdict"] = "Inconclusive (match rate below 60%, plan section 7)"
# ---- H3 --------------------------------------------------------------------------------------------------------------
con_ = h2[h2["constraint"] == "constrained"]
unc = h2[h2["constraint"] == "unconstrained"]
d = float(np.median(con_["r"]) - np.median(unc["r"])) if len(con_) and len(unc) else float("nan")
lo, hi, nb = L.cluster_boot_diff(groups(con_), groups(unc))
res["H3"] = dict(n_constrained=int(len(con_)), n_unconstrained=int(len(unc)), n_unknown=int((h2["constraint"] == "unknown").sum()),
                 median_constrained=float(np.median(con_["r"])) if len(con_) else None,
                 median_unconstrained=float(np.median(unc["r"])) if len(unc) else None,
                 diff=d, ci=[lo, hi], boot_valid=nb, verdict=L.verdict_ge(d, lo, hi, L.H3_THR))
if match_rate < 0.60:
    res["H3"]["verdict"] = "Inconclusive (match rate below 60%, plan section 7)"

# ---- S1 entry errors included ------------------------------------------------------------------------------------------
res["S1"] = dict(H1=summ(NP[(NP["h"] == 5) & NP["v"].between(2013, 2021) & NP["status"].isin(["ok", "entry error (|r| > ln 3)"])]),
                 H2=summ(SP[SP["status"].isin(["ok", "entry error (|r| > ln 3)"])]))
# ---- S2 horizon profile ----------------------------------------------------------------------------------------------
res["S2"] = {int(h): summ(NP[(NP["h"] == h) & (NP["status"] == "ok") & (NP["v"] <= 2026 - h)]) for h in range(0, 6)}
# ---- S3 by vintage / target year ---------------------------------------------------------------------------------------
res["S3"] = dict(by_vintage={int(v): float(np.median(g["r"])) for v, g in h1.groupby("v")},
                 by_target={int(y): float(np.median(g["r"])) for y, g in h1.groupby("y")},
                 n_by_vintage={int(v): int(len(g)) for v, g in h1.groupby("v")},
                 sub_by_target={int(t): float(np.median(g["r"])) for t, g in h2.groupby("t")},
                 H1_excl_2020_2021=summ(h1[~h1["y"].isin([2020, 2021])]))
# ---- S4 per EDB -----------------------------------------------------------------------------------------------------------
per = h1.groupby("edb")["r"].median()
npos, nneg = int((per > 0).sum()), int((per < 0).sum())
n = npos + nneg
p_two = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(npos, nneg) + 1)) / 2 ** n) if n else None
res["S4"] = dict(per_edb={k: float(v) for k, v in per.sort_values().items()}, n_over=npos, n_under=nneg, sign_test_p=p_two)
# ---- S5 weather ------------------------------------------------------------------------------------------------------------
hp = L.DATA / "hdd.csv"
if hp.exists():
    H = pd.read_csv(hp)
    H = H[H["dy"].between(2013, 2026)]
    H["anom"] = H["hdd"] - H.groupby("edb")["hdd"].transform("mean")
    m = h1.merge(H[["edb", "dy", "anom"]], left_on=["edb", "y"], right_on=["edb", "dy"], how="inner")

    def lad(x, y, it=300):
        X = np.column_stack([np.ones(len(x)), x])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(it):
            w = 1.0 / np.maximum(np.abs(y - X @ b), 1e-6)
            b = np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * y))
        return b

    b = lad(m["anom"].to_numpy() / 100.0, m["r"].to_numpy())
    rng = np.random.default_rng(L.SEED)
    edbs = m["edb"].unique()
    bs = []
    for _ in range(L.B):
        pick = rng.choice(edbs, len(edbs), replace=True)
        mm = pd.concat([m[m["edb"] == e] for e in pick])
        bs.append(lad(mm["anom"].to_numpy() / 100.0, mm["r"].to_numpy(), it=100))
    bs = np.array(bs)
    res["S5"] = dict(n=int(len(m)), intercept=float(b[0]), slope_per_100hdd=float(b[1]),
                     intercept_ci=[float(np.percentile(bs[:, 0], 2.5)), float(np.percentile(bs[:, 0], 97.5))],
                     slope_ci=[float(np.percentile(bs[:, 1], 2.5)), float(np.percentile(bs[:, 1], 97.5))])
else:
    res["S5"] = dict(note="hdd.csv missing")
# ---- S6, S7 --------------------------------------------------------------------------------------------------------------
res["S6"] = summ(h2[np.isclose(h2["cap5"], h2["cap_now"])])
res["S7"] = summ(h2[~h2["new_sub_in_target"]])
# ---- S8 prospective: realised horizons of 2022-2026 vintages (descriptive) ----------------------------------------------
pr = NP[NP["v"].between(2022, 2026) & (NP["status"] == "ok")]
res["S8"] = {f"h{int(h)}": dict(n=int(len(g)), median=float(np.median(g["r"]))) for h, g in pr.groupby("h")}
res["S8"]["seal"] = json.loads((L.TAB / "prospective_seal.json").read_text())
# ---- S9 is folded into each summary (median_abs, share_off_by_10pct) ------------------------------------------------------
(L.TAB / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
print(json.dumps({k: res[k].get("verdict") for k in ("H1", "H2", "H3")}))
