"""H1 and the outcome-based secondaries (plan sections 3-4). Run once, after link_outcomes.py.

  venv/bin/python -I code/h1.py   -> results/tables/h1.json

Cohort: PLOS articles with a published review history (data/articles_plos.tsv, has_history = 1); articles with no
report of >= 100 words are unexposed (plan section 1). Model: Cox PH (statsmodels PHReg, Breslow ties) stratified by
journal x e-publication year; covariates: corresponding-author country (10 most frequent + other/missing) and six
top-level subject indicators; robust variance clustered by duplicate-graph component. Low-event rule: if fewer than
5 qualifying events fall among exposed articles, the primary estimate is the exact conditional rate ratio (observed /
expected from journal x year stratum rates among the unexposed) with a mid-p 95% interval.
Decision: Supported if HR >= 3 and lower bound > 1; Refuted if upper bound < 3; else Inconclusive.
"""
import csv
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats
from statsmodels.duration.hazard_regression import PHReg

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
SUBJECTS = ["Medicine and health sciences", "Biology and life sciences", "Engineering and technology",
            "Physical sciences", "Social sciences", "Computer and information sciences"]
Z = 1.959964


def load():
    a = pd.read_csv(DATA / "articles_plos.tsv", sep="\t", dtype=str, keep_default_na=False)
    a = a[a["has_history"] == "1"].copy()
    x = pd.read_csv(DATA / "exposure.tsv", sep="\t", dtype={"article_id": str}, keep_default_na=False)
    o = pd.read_csv(DATA / "outcomes.tsv", sep="\t", dtype={"article_id": str}, keep_default_na=False)
    df = a.merge(o, on="article_id", how="inner", validate="1:1")
    df = df.merge(x[["article_id", "exp040", "exp050", "exp060", "exp050_s5", "component"]], on="article_id",
                  how="left", validate="1:1")
    assert len(df) == len(a) == len(o), (len(df), len(a), len(o))
    for c in ("exp040", "exp050", "exp060", "exp050_s5"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    # unexposed articles (incl. those with no >= 100-word report) are their own cluster
    df["cluster"] = np.where(df["component"].astype(str).isin(["", "nan"]), "a:" + df["article_id"],
                             "c:" + df["component"].astype(str))
    single = df.groupby("cluster")["article_id"].transform("count") == 1
    df.loc[single, "cluster"] = "a:" + df.loc[single, "article_id"]
    df["stratum"] = df["venue"] + "_" + df["pub_date"].str[:4]
    c = df["country"].str.strip()
    top = c[c != ""].value_counts().index[:10]
    df["country_g"] = np.where(c.isin(top), c, "other")
    for s in SUBJECTS:
        df["subj_" + s] = df["subjects"].str.split("|").map(lambda l, s=s: int(s in l))
    return df


def cox(df, exp, t, e, covariates=True):
    X = df[[exp]].astype(float)
    if covariates:
        X = pd.concat([X, pd.get_dummies(df["country_g"], prefix="cty").drop(columns="cty_other", errors="ignore"),
                       df[["subj_" + s for s in SUBJECTS]]], axis=1).astype(float)
    X = X.loc[:, X.std() > 0]
    ev = df[e].values
    drop = [c for c in X.columns if c != exp and set(np.unique(X[c])) <= {0.0, 1.0}
            and ((X[c].values * ev).sum() == 0 or ((1 - X[c].values) * ev).sum() == 0)]
    X = X.drop(columns=drop)
    groups = pd.factorize(df["cluster"])[0]
    m = PHReg(df[t].values.astype(float), X.values, status=ev, strata=df["stratum"].values, ties="breslow")
    base = dict(n=int(len(df)), events=int(ev.sum()), events_exposed=int(df.loc[df[exp] == 1, e].sum()),
                exposed=int(df[exp].sum()), dropped_covariates=drop, robust_clusters=int(groups.max() + 1))
    try:
        params = fit_params(m)
        se_naive = float(math.sqrt(np.linalg.inv(-m.hessian(params))[0, 0]))
        se = robust_se(m, params, groups)
        b = float(params[0])
        if not (np.isfinite(b) and np.isfinite(se) and se > 0):
            raise np.linalg.LinAlgError("non-finite estimate")
    except np.linalg.LinAlgError as err:
        # e.g. no events among the exposed: the Cox estimate does not exist (the low-event rule then decides)
        return dict(HR=float("nan"), lo=float("nan"), hi=float("nan"), log_hr=float("nan"), se=float("nan"),
                    se_model=float("nan"), p=float("nan"), fit_failed=repr(err), **base)
    return dict(HR=math.exp(b), lo=math.exp(b - Z * se), hi=math.exp(b + Z * se), log_hr=b, se=se,
                se_model=se_naive, p=float(2 * stats.norm.sf(abs(b / se))), **base)


def fit_params(m):
    """Maximise the partial likelihood: BFGS, then a Newton polish from the BFGS solution (D5).

    Plain Newton-Raphson from zero failed with a singular Hessian in 42.5% of synthetic cohorts with a true HR of 8
    (code/synthetic_h1.py). The solution is accepted only if the largest absolute score is below 1e-4.
    """
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = m.fit(method="bfgs", maxiter=2000, disp=False)
        params = np.asarray(r.params, float)
        try:
            r2 = m.fit(method="newton", maxiter=50, start_params=params, disp=False)
            if np.all(np.isfinite(r2.params)) and m.loglike(r2.params) >= m.loglike(params) - 1e-9:
                params = np.asarray(r2.params, float)
        except np.linalg.LinAlgError:
            pass
    sc = np.max(np.abs(m.score(params)))
    if not np.isfinite(sc) or sc > 1e-4:
        raise np.linalg.LinAlgError(f"not converged (max |score| {sc:.2g})")
    return params


def robust_se(model, params, groups):
    """Cluster-robust (Lin-Wei sandwich) SE of the first coefficient.

    statsmodels' PHReg.robust_covariance returns NaN whenever any row is never in a risk set at an event time (rows
    in strata without events, or censored before their stratum's first event): score_residuals marks those rows NaN.
    Such rows contribute exactly zero to the partial-likelihood score, so they are set to 0 here before the group
    sums (found by code/synthetic_h1.py on 2026-12-07, before any outcome was linked).
    """
    sr = np.nan_to_num(model.score_residuals(params), nan=0.0)
    g = np.zeros((int(groups.max()) + 1, sr.shape[1]))
    np.add.at(g, groups, sr)
    hinv = np.linalg.inv(model.hessian(params))
    cov = hinv @ (g.T @ g) @ hinv
    return float(math.sqrt(cov[0, 0]))


def exact_rr(df, exp, t, e):
    """Observed vs expected exposed events, expected from stratum rates among the unexposed; mid-p interval."""
    O, E = 0, 0.0
    for _, g in df.groupby("stratum"):
        u, x = g[g[exp] == 0], g[g[exp] == 1]
        if len(x) == 0:
            continue
        O += int(x[e].sum())
        if u[t].sum() > 0:
            E += x[t].sum() * u[e].sum() / u[t].sum()

    def midp_upper_tail(mu):   # P(X > O) + 0.5 P(X = O)
        return stats.poisson.sf(O, mu) + 0.5 * stats.poisson.pmf(O, mu)
    lo_mu = 0.0 if O == 0 else optimize.brentq(lambda m: midp_upper_tail(m) - 0.025, 1e-9, 10 * O + 50)
    hi_mu = optimize.brentq(lambda m: (stats.poisson.cdf(O - 1, m) if O > 0 else 0) + 0.5 * stats.poisson.pmf(O, m)
                            - 0.025, 1e-9, 10 * O + 50)
    return dict(observed=O, expected=E, RR=(O / E if E > 0 else float("nan")), lo=lo_mu / E if E else float("nan"),
                hi=hi_mu / E if E else float("nan"))


def verdict(est, lo, hi):
    if est >= 3.0 and lo > 1.0:
        return "Supported"
    if hi < 3.0:
        return "Refuted"
    return "Inconclusive"


def km(df, exp, t, e, years=(1, 2, 3, 5)):
    out = {}
    for g, sub in df.groupby(exp):
        tt, ee = sub[t].values / 365.25, sub[e].values
        order = np.argsort(tt)
        tt, ee = tt[order], ee[order]
        s, at, res, k = 1.0, len(tt), {}, 0
        times = np.unique(tt[ee == 1])
        for y in years:
            while k < len(times) and times[k] <= y:
                d = int(((tt == times[k]) & (ee == 1)).sum())
                n = int((tt >= times[k]).sum())
                s *= 1 - d / n
                k += 1
            res[str(y)] = 1 - s
        out[str(g)] = res
    return out


def main():
    df = load()
    res = {"cohort": len(df), "exposed_050": int(df["exp050"].sum())}
    prim = cox(df, "exp050", "t_primary", "e_primary")
    res["primary_cox"] = prim
    if prim["events_exposed"] < 5:
        ex = exact_rr(df, "exp050", "t_primary", "e_primary")
        res["primary_rule"] = "low-event: exact conditional rate ratio"
        res["primary"] = dict(estimate=ex["RR"], lo=ex["lo"], hi=ex["hi"], **ex)
    else:
        res["primary_rule"] = "Cox"
        res["primary"] = dict(estimate=prim["HR"], lo=prim["lo"], hi=prim["hi"])
    p = res["primary"]
    res["H1_verdict"] = verdict(p["estimate"], p["lo"], p["hi"])
    sec = {}
    for name, exp in (("S2_t040", "exp040"), ("S2_t060", "exp060"), ("S5_no_self_reuse", "exp050_s5")):
        try:
            sec[name] = cox(df, exp, "t_primary", "e_primary")
        except Exception as err:   # recorded, never silent
            sec[name] = {"error": repr(err)}
    for name, (t, e) in (("S3_all_reason_retraction", ("t_S3", "e_S3")), ("S4_eoc", ("t_S4", "e_S4"))):
        try:
            sec[name] = cox(df, "exp050", t, e)
        except Exception as err:
            sec[name] = {"error": repr(err)}
    try:
        sec["S8_unadjusted_stratified"] = cox(df, "exp050", "t_primary", "e_primary", covariates=False)
    except Exception as err:
        sec["S8_unadjusted_stratified"] = {"error": repr(err)}
    sec["S8_km_cumulative_incidence"] = km(df, "exp050", "t_primary", "e_primary")
    sec["exact_rr_primary"] = exact_rr(df, "exp050", "t_primary", "e_primary")
    res["secondary"] = sec
    (TAB / "h1.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "secondary"}, indent=1, default=str))


if __name__ == "__main__":
    main()
