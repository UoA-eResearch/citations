"""Exploratory, post hoc (labelled as such in the report): which covariate group moves the exposure HR from the
strata-only model to the full model? Also exposure prevalence and primary-event rate by country group.

  venv/bin/python -I code/exploratory_adjustment.py   -> results/tables/exploratory_adjustment.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.duration.hazard_regression import PHReg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cox_analysis as C  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
df = pd.read_csv(RUN / "data" / "analysis.csv", keep_default_na=False, dtype={"journal": str, "country": str, "subjects": str})
df = df[df["final_round"].astype(int) >= 0].copy()
df, keep = C.build(df)
groups = {
    "country": lambda d: pd.get_dummies(d["country_g"], prefix="cty").drop(columns="cty_other", errors="ignore"),
    "subjects": lambda d: d[["subj_" + s for s in keep]],
    "authors": lambda d: d[["log_authors"]],
    "rounds+reviewers": lambda d: pd.concat([pd.get_dummies(d["rounds"], prefix="rounds").drop(columns="rounds_1"),
                                             pd.get_dummies(d["reviewers"], prefix="rev").drop(columns="rev_1")], axis=1),
    "review time": lambda d: d[["log_review_days", "rev_missing"]],
}


def fit(cols):
    X = pd.concat([df[["exposure"]]] + [groups[g](df) for g in cols], axis=1).astype(float)
    X = X.loc[:, X.std() > 0]
    r = PHReg(df["t_primary"].values, X.values, status=df["e_primary"].values, strata=df["stratum"].values, ties="breslow").fit()
    b, se = r.params[0], r.bse[0]
    return dict(HR=math.exp(b), lo=math.exp(b - 1.959964 * se), hi=math.exp(b + 1.959964 * se))


out = {"strata_only": fit([])}
for g in groups:
    out["strata+" + g] = fit([g])
for g in groups:
    out["full_minus_" + g] = fit([x for x in groups if x != g])
out["full"] = fit(list(groups))
tab = df.groupby("country_g").agg(n=("exposure", "size"), exposed_pct=("exposure", lambda x: 100 * x.mean()),
                                  primary_pct=("e_primary", lambda x: 100 * x.mean())).sort_values("n", ascending=False)
out["by_country"] = tab.round(2).reset_index().to_dict(orient="records")
(RUN / "results" / "tables" / "exploratory_adjustment.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k != "by_country":
        print(f"{k:28s} {v['HR']:.3f} ({v['lo']:.3f}-{v['hi']:.3f})")
print(tab.round(2).to_string())
