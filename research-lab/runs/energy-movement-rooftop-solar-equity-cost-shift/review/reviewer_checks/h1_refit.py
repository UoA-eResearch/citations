"""Reviewer: independent rebuild of H1 unit counts and covariates from raw files, and NB2 refit.
Uses only the lab's concordance (code -> unit) and the lab's per-SA2 urban-rural class (both checked separately).
Run: venv/bin/python -I review/reviewer_checks/h1_refit.py
"""
import csv, json, sys, os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np, pandas as pd, openpyxl
import statsmodels.api as sm
import warnings; warnings.filterwarnings("ignore")
RUN = Path(__file__).resolve().parents[2]
RAW = RUN / "data/raw"; TAB = RUN / "results/tables"; OUT = Path(__file__).resolve().parent
res = {}
conc = pd.read_csv(TAB / "sa2_unit_concordance.csv", dtype=str, keep_default_na=False)
unit_of = dict(zip(conc.code, conc.unit))
# --- counts from the street file
rows = list(csv.DictReader(open(RAW / "snapshots/SolarInstallationsByStreet_20261205T1841Z.csv", encoding="utf-8-sig")))
res_rows = [r for r in rows if r["MarketSegment"] == "Res"]
known = {}; sup = {}; miss = 0
for r in res_rows:
    u = unit_of.get(r["StatisticalArea2Code"].strip())
    if u is None:
        miss += 1; continue
    v = r["ICPs"].strip()
    if v == "3 or less": sup[u] = sup.get(u, 0) + 1
    else: known[u] = known.get(u, 0) + float(v)
units = sorted(set(known) | set(sup))
cnt = pd.DataFrame({"known": pd.Series(known), "nsup": pd.Series(sup)}).fillna(0)
cnt["mid"] = cnt.known + 2 * cnt.nsup; cnt["lower"] = cnt.known + cnt.nsup; cnt["upper"] = cnt.known + 3 * cnt.nsup
res["street_res_rows"] = len(res_rows); res["unmapped_rows"] = miss
lab = pd.read_csv(TAB / "solar_sa2.csv", dtype={"sa2": str}).set_index("sa2")
j = cnt.join(lab[["mid", "lower", "upper"]], rsuffix="_lab", how="outer").fillna(0)
res["count_mismatch_units"] = int(((j.mid - j.mid_lab).abs() > 1e-9).sum() + ((j.lower - j.lower_lab).abs() > 1e-9).sum())
# --- covariates from raw
def xl(p):
    ws = openpyxl.load_workbook(p, read_only=True).worksheets[0]; it = ws.iter_rows(values_only=True); h = next(it)
    return pd.DataFrame([r for r in it if r and r[0] is not None], columns=h)
dep = xl(RAW / "nzdep/NZDep2023_WgtAvSA2.xlsx")
dep = pd.DataFrame({"sa2": dep.SA22023_code.astype(str), "decile": pd.to_numeric(dep.SA2_average_NZDep2023, errors="coerce"),
                    "score": pd.to_numeric(dep.SA2_average_NZDep2023_score, errors="coerce")}).set_index("sa2")
sa1 = xl(RAW / "nzdep/NZDep2023_SA1_withHigherGeo.xlsx")
sa1 = pd.DataFrame({"sa2": sa1.SA22023_code.astype(str), "pop": pd.to_numeric(sa1.URPopnSA1_2023, errors="coerce").fillna(0), "ta": sa1.TA2023_name.astype(str)})
pop = sa1.groupby("sa2")["pop"].sum()
def props(stem, keys):
    out = []
    for f in sorted((RAW / "census").glob(f"{stem}_off*.geojson")):
        for ft in json.load(open(f))["features"]:
            p = ft["properties"]; out.append({k: p[k] for k in ["SA22023_V1_00"] + keys})
    d = pd.DataFrame(out).set_index("SA22023_V1_00")
    return d.where(d >= 0)
hh = props("households_sa2", ["VAR_4_3"]).VAR_4_3.rename("hh")
ten = props("tenure_sa2", ["VAR_1_17", "VAR_1_21"]); dw = props("dwelling_type_sa2", ["VAR_3_80", "VAR_3_82"])
labsa2 = pd.read_csv(TAB / "sa2_covariates.csv", dtype={"sa2": str}).set_index("sa2")
s = dep.join(pop.rename("pop")).join(hh).join(ten).join(dw).join(labsa2[["ur_class", "edb"]])
s.index = s.index.astype(str)
# TA: TA with the most SA1 population in each SA2
tapop = sa1.groupby(["sa2", "ta"])["pop"].sum().reset_index().sort_values("pop", ascending=False).drop_duplicates("sa2").set_index("sa2").ta
s = s.join(tapop.rename("ta"))
s["unit"] = [unit_of.get(c) for c in s.index]
# unit covariates; decile of merged units from pop-weighted score via the lab's rule AND alternatives
cuts = s.dropna(subset=["decile", "score"]).groupby("decile").score.min().sort_index()
def dec_of(x):
    return float(cuts[cuts <= x].index.max()) if (cuts <= x).any() else 1.0
U = []
for u, g in s.groupby("unit"):
    r = {"unit": u, "n": len(g), "hh": g.hh.sum(min_count=1), "pop": g["pop"].sum(), "owned": g.VAR_1_17.sum(min_count=1),
         "stated": g.VAR_1_21.sum(min_count=1), "pdw": g.VAR_3_80.sum(min_count=1), "sep": g.VAR_3_82.sum(min_count=1)}
    d = g.dropna(subset=["score"])
    if len(g) == 1:
        r["decile"] = g.decile.iloc[0]; r["dec_hh"] = r["decile"]; r["score"] = g.score.iloc[0]
    elif len(d):
        r["score"] = np.average(d.score, weights=d["pop"] + 1e-9); r["decile"] = dec_of(r["score"])
        r["dec_hh"] = dec_of(np.average(d.score, weights=d.hh.fillna(0) + 1e-9))
        r["dec_hhmode"] = d.loc[d.hh.fillna(0).idxmax(), "decile"]
    else:
        r["decile"] = np.nan; r["dec_hh"] = np.nan; r["score"] = np.nan
    r["ta"] = g.assign(w=g["pop"] + 1e-9).groupby("ta").w.sum().idxmax()
    i = g.hh.fillna(0).idxmax(); r["ur"] = g.ur_class.loc[i]; r["edb"] = g.edb.loc[i]
    U.append(r)
U = pd.DataFrame(U).set_index("unit").join(cnt[["mid", "lower", "upper", "known", "nsup"]]).fillna({"mid": 0, "lower": 0, "upper": 0, "known": 0, "nsup": 0})
U["dec_hhmode"] = U.dec_hhmode.fillna(U.decile)
labu = pd.read_csv(TAB / "sa2_covariates_units.csv", dtype={"sa2": str}).set_index("sa2")
cmp = U.join(labu[["households", "decile", "ta", "ur_class"]].add_suffix("_lab"), how="inner")
res["cov_mismatch_vs_lab"] = dict(units_compared=len(cmp),
    hh=int((~np.isclose(cmp.hh.fillna(-1), cmp.households_lab.fillna(-1))).sum()),
    decile=int((~np.isclose(cmp.decile.fillna(-1), cmp.decile_lab.fillna(-1))).sum()),
    ta=int((cmp.ta.astype(str) != cmp.ta_lab.astype(str)).sum()),
    ur=int((cmp.ur.astype(str) != cmp.ur_class_lab.astype(str)).sum()))
A = U[U.decile.notna() & (U.hh >= 1) & U.ta.notna() & U.ur.notna()].copy()
res["analysis_units"] = len(A); res["households"] = float(A.hh.sum()); res["tas"] = int(A.ta.nunique())
res["multi_member_in_set"] = int((A.n > 1).sum())
res["n_decile_changed_hh_weight"] = int((A.dec_hh != A.decile).sum())
def X_of(a, q="q", extra=()):
    cols = [pd.Series(1.0, index=a.index, name="c")]
    for v in [1, 2, 3, 4]:
        cols.append((a[q] == v).astype(float).rename(f"q{v}"))
    for c in extra: cols.append(a[c].astype(float))
    cols.append(pd.get_dummies(a.ta, prefix="ta", drop_first=True, dtype=float))
    cols.append(pd.get_dummies(a.ur, prefix="ur", drop_first=True, dtype=float))
    return pd.concat(cols, axis=1)
def nb(a, y, q="q", extra=()):
    X = X_of(a, q, extra); g = pd.factorize(a.ta)[0]
    m = sm.NegativeBinomial(np.asarray(y, float), X, loglike_method="nb2", offset=np.log(a.hh.values))
    r = m.fit(method="bfgs", maxiter=3000, disp=0, cov_type="cluster", cov_kwds={"groups": g})
    if not r.mle_retvals.get("converged"):
        r = m.fit(method="newton", start_params=r.params, maxiter=300, disp=0, cov_type="cluster", cov_kwds={"groups": g})
    b, se = r.params["q1"], r.bse["q1"]
    return dict(rr=float(np.exp(b)), wlo=float(np.exp(b - 1.96 * se)), whi=float(np.exp(b + 1.96 * se)),
                alpha=float(r.params["alpha"]), conv=bool(r.mle_retvals.get("converged")), n=len(a))
A["q"] = np.ceil(A.decile / 2)
for tr in ["mid", "lower", "upper"]:
    res[f"nb2_{tr}"] = nb(A, A[tr])
A["calib"] = A.known + 1.631435483321408 * A.nsup
res["nb2_calib"] = nb(A, A.calib)
# sensitivities on unit definition / deprivation assignment
S = A[A.n == 1]
res["sens_single_member_only_mid"] = nb(S, S.mid)
B = A.copy(); B["q"] = np.ceil(B.dec_hh / 2); res["sens_hh_weighted_score_mid"] = nb(B, B.mid)
B = A.copy(); B["q"] = np.ceil(B.dec_hhmode / 2); res["sens_largest_member_decile_mid"] = nb(B, B.mid)
# raw ratios
raw = A.groupby("q").agg(hh=("hh", "sum"), mid=("mid", "sum"), units=("mid", "size"))
raw["per100"] = 100 * raw.mid / raw.hh
res["raw_by_q"] = raw.round(3).reset_index().to_dict(orient="records")
# share of units that are multi-member by quintile
res["multi_share_by_q"] = A.groupby("q").apply(lambda g: round(float((g.n > 1).mean()), 3), include_groups=False).to_dict()
# suppression share of rows by quintile (sup rows / all rows) and suppressed share of midpoint installations
res["sup_share_mid_by_q"] = A.groupby("q").apply(lambda g: round(float(2 * g.nsup.sum() / g.mid.sum()), 3), include_groups=False).to_dict()
U.to_csv(OUT / "h1_units_reviewer.csv")
json.dump(res, open(OUT / "h1_refit.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
