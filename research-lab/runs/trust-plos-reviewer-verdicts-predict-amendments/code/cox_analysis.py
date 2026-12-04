"""Cox models for H1 and the secondaries (plan.md sections 1-2).

  venv/bin/python -I code/cox_analysis.py [data/analysis.csv]   -> results/tables/cox_results.json, verdicts.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.duration.hazard_regression import PHReg

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
COUNTRY_MAP = {"usa": "United States of America", "united states": "United States of America", "us": "United States of America",
               "u.s.a.": "United States of America", "uk": "United Kingdom", "england": "United Kingdom",
               "scotland": "United Kingdom", "wales": "United Kingdom", "p.r. china": "China",
               "people's republic of china": "China", "pr china": "China", "p. r. china": "China",
               "the netherlands": "Netherlands", "korea": "Republic of Korea", "south korea": "Republic of Korea"}


def answers(s):
    out = {}
    for part in (s or "").split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k] = v
    return out


def build(df):
    """Exposures and covariates from the cohort columns."""
    q1 = df["final_q1"].fillna("").map(answers)
    q2 = df["final_q2"].fillna("").map(answers)
    q3 = df["final_q3"].fillna("").map(answers)
    df["x_q1"] = q1.map(lambda d: int(any(v in ("No", "Partly") for v in d.values())))
    df["x_q2"] = q2.map(lambda d: int(any(v == "No" for v in d.values())))
    df["x_q3"] = q3.map(lambda d: int(any(v == "No" for v in d.values())))
    df["n_obj"] = [sum(1 for k in set(a) | set(b) if a.get(k) in ("No", "Partly") or b.get(k) == "No")
                   for a, b in zip(q1, q2)]
    df["exposure"] = df["exposure"].astype(int)
    assert (df["exposure"] == ((df["x_q1"] + df["x_q2"]) > 0).astype(int)).all(), "exposure definition mismatch"
    c = df["country"].fillna("").str.strip()
    c = c.map(lambda s: COUNTRY_MAP.get(s.lower(), s))
    top = c[c != ""].value_counts().index[:15]
    df["country_g"] = np.where(c.isin(top), c, "other")
    df["year"] = df["pub_date"].str[:4]
    df["stratum"] = df["journal"] + "_" + df["year"]
    df["log_authors"] = np.log(df["n_authors"].clip(lower=1))
    rec = pd.to_datetime(df["received"], errors="coerce")
    acc = pd.to_datetime(df["accepted"], errors="coerce")
    days = (acc - rec).dt.days
    df["rev_missing"] = days.isna().astype(int) | (days < 0).astype(int)
    lg = np.log1p(days.clip(lower=0))
    df["log_review_days"] = lg.fillna(lg.median()).where(df["rev_missing"] == 0, lg.median())
    df["rounds"] = df["n_rounds_q"].astype(int).clip(upper=3)
    df["reviewers"] = df["final_n_reviewers"].astype(int).clip(upper=3)
    subj = df["subjects"].fillna("").str.split("|")
    allsub = pd.Series([s for l in subj for s in l if s]).value_counts()
    keep = [s for s, n in allsub.items() if n >= 0.01 * len(df)]
    for s in keep:
        df["subj_" + s] = subj.map(lambda l, s=s: int(s in l))
    return df, keep


def design(df, exposure_cols, covariates=True, keep_subjects=()):
    X = df[exposure_cols].astype(float)
    if covariates:
        cov = [pd.get_dummies(df["country_g"], prefix="cty").drop(columns="cty_other", errors="ignore"),
               pd.get_dummies(df["rounds"], prefix="rounds").drop(columns="rounds_1", errors="ignore"),
               pd.get_dummies(df["reviewers"], prefix="rev").drop(columns="rev_1", errors="ignore"),
               df[["log_authors", "log_review_days", "rev_missing"] + ["subj_" + s for s in keep_subjects]]]
        X = pd.concat([X] + cov, axis=1).astype(float)
    X = X.loc[:, X.std() > 0]
    return X


def cox(df, outcome, exposure_cols, covariates=True, keep_subjects=()):
    X = design(df, exposure_cols, covariates, keep_subjects)
    # D2: a binary covariate with no events among its carriers (or non-carriers) has no finite estimate; drop it.
    ev = df[f"e_{outcome}"].values
    dropped = [c for c in X.columns if c not in exposure_cols and set(np.unique(X[c])) <= {0.0, 1.0}
               and ((X[c].values * ev).sum() == 0 or ((1 - X[c].values) * ev).sum() == 0)]
    X = X.drop(columns=dropped)
    m = PHReg(df[f"t_{outcome}"].values, X.values, status=df[f"e_{outcome}"].values, strata=df["stratum"].values,
              ties="breslow")
    r = m.fit()
    out = {}
    for i, name in enumerate(X.columns):
        if name in exposure_cols:
            b, se = float(r.params[i]), float(r.bse[i])
            out[name] = dict(HR=math.exp(b), lo=math.exp(b - 1.959964 * se), hi=math.exp(b + 1.959964 * se),
                             log_hr=b, se=se, p=float(r.pvalues[i]))
    out["_dropped_covariates"] = dropped
    out["_n"] = int(len(df))
    out["_events"] = int(df[f"e_{outcome}"].sum())
    out["_events_exposed"] = int(df.loc[df["exposure"] == 1, f"e_{outcome}"].sum())
    return out, r, X


def km(t, e, at):
    order = np.argsort(t)
    t, e = t[order], e[order]
    s, n, out = 1.0, len(t), {}
    i = 0
    times = np.unique(t[e == 1])
    surv = []
    for u in times:
        at_risk = (t >= u).sum()
        d = ((t == u) & (e == 1)).sum()
        s *= 1 - d / at_risk
        surv.append((u, s))
    for a in at:
        v = [sv for u, sv in surv if u <= a]
        out[a] = 1 - (v[-1] if v else 1.0)
    return out


def e_value(hr):
    hr = hr if hr >= 1 else 1 / hr
    return hr + math.sqrt(hr * (hr - 1))


def verdict(hr, lo, hi):
    if hr >= 1.5 and lo > 1:
        return "Supported"
    if hi < 1.5:
        return "Refuted"
    return "Inconclusive"


def main(path):
    df = pd.read_csv(path, keep_default_na=False, dtype={"journal": str, "country": str, "subjects": str})
    df = df[df["final_round"].astype(int) >= 0].copy()
    df, keep = build(df)
    res = {"n_cohort": int(len(df)), "exposed": int(df["exposure"].sum()), "subjects_used": keep}
    prim, r_prim, X_prim = cox(df, "primary", ["exposure"], keep_subjects=keep)
    res["H1_primary"] = prim
    for o in ("S1_retraction_eoc", "S2_corr_substantive", "S3_negative_control_minor", "S8_unclear_as_substantive",
              "S9_paper_mill_censored"):
        res[o] = cox(df, o, ["exposure"], keep_subjects=keep)[0]
    df["obj1"] = (df["n_obj"] == 1).astype(int)
    df["obj2p"] = (df["n_obj"] >= 2).astype(int)
    res["S4_dose"] = cox(df, "primary", ["obj1", "obj2p"], keep_subjects=keep)[0]
    df["any_round"] = df["any_round_objection"].astype(int)
    res["S5_any_round"] = cox(df, "primary", ["any_round"], keep_subjects=keep)[0]
    res["S6_q1_only"] = cox(df, "primary", ["x_q1"], keep_subjects=keep)[0]
    res["S6_q2_only"] = cox(df, "primary", ["x_q2"], keep_subjects=keep)[0]
    res["S7_q3_data_no"] = cox(df, "primary", ["x_q3"], keep_subjects=keep)[0]
    one = df[df["journal"] == "plosone"].copy()
    res["S10_plosone_only"] = cox(one, "primary", ["exposure"], keep_subjects=keep)[0]
    res["S11_strata_only"] = cox(df, "primary", ["exposure"], covariates=False)[0]
    res["S12_km_cumulative_incidence"] = {
        g: {f"{int(a / 365.25)}y": v for a, v in km(df.loc[df["exposure"] == g, "t_primary"].values,
                                                     df.loc[df["exposure"] == g, "e_primary"].values,
                                                     (365.25, 3 * 365.25)).items()}
        for g in (0, 1)}
    h = prim["exposure"]
    res["S13_e_value"] = dict(point=e_value(h["HR"]), ci_bound=(e_value(h["lo"]) if h["lo"] > 1 else 1.0))
    try:
        sr = r_prim.schoenfeld_residuals[:, list(X_prim.columns).index("exposure")]
        ok = ~np.isnan(sr)
        tt = df["t_primary"].values[ok] if len(sr) == len(df) else None
        if tt is not None:
            from scipy.stats import pearsonr
            rr, pp = pearsonr(sr[ok], np.log(tt))
            res["S14_schoenfeld"] = dict(corr_with_log_time=float(rr), p=float(pp), n=int(ok.sum()))
    except Exception as e:  # noqa: BLE001
        res["S14_schoenfeld"] = dict(error=type(e).__name__)
    v = verdict(h["HR"], h["lo"], h["hi"])
    nc = res["S3_negative_control_minor"]["exposure"]
    guard = bool(nc["HR"] >= 1.25 and nc["lo"] > 1)
    final = "Inconclusive" if (v == "Supported" and guard) else v
    res["verdicts"] = dict(H1_rule=v, negative_control_guard_fired=guard, H1=final)
    (TAB / "cox_results.json").write_text(json.dumps(res, indent=1))
    (TAB / "verdicts.json").write_text(json.dumps(res["verdicts"], indent=1))
    print(json.dumps(res["verdicts"]), "| HR", round(h["HR"], 3), (round(h["lo"], 3), round(h["hi"], 3)),
          "| events", prim["_events"])
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(RUN / "data" / "analysis.csv"))
