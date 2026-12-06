"""Synthetic check of h1.py's estimators with a known answer (lab lesson: test every estimator before real data).

  venv/bin/python -I code/synthetic_h1.py   -> results/tables/synthetic_h1.json

Simulates cohorts shaped like the real one (47,000 articles, 120 journal x year strata with differing baseline
hazards, ~1% exposed, ~100 events over ~3 years of follow-up, exposure clustered in components of 1-20 articles) with
true HR 1, 3 and 8. Reports, per scenario over 200 replicates: mean log-HR, coverage of the 95% interval for the
Cox model (robust, clustered) and for the exact conditional rate ratio, and how often each verdict comes out.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h1  # noqa: E402

RUN = Path(__file__).resolve().parents[1]


def simulate(hr, rng, n=47000, strata=120, prev=0.01):
    s = rng.integers(0, strata, n)
    base = np.exp(rng.normal(np.log(0.0007), 0.8, strata))      # per-year hazard per stratum
    # exposure in clusters: pick cluster sizes until ~prev*n exposed
    exp = np.zeros(n, int)
    comp = np.array([f"a{i}" for i in range(n)], dtype=object)
    idx = rng.permutation(n)
    k, c = 0, 0
    while k < prev * n:
        size = int(rng.integers(1, 21))
        sel = idx[k:k + size]
        exp[sel] = 1
        comp[sel] = f"c{c}"
        k += size
        c += 1
    frail = np.ones(n)
    for cid in set(comp[exp == 1]):     # shared cluster frailty (correlation within components)
        frail[comp == cid] = rng.gamma(2.0, 0.5)
    lam = base[s] * np.where(exp == 1, hr * frail, 1.0)
    t_event = rng.exponential(1 / lam) * 365.25
    t_cens = rng.uniform(0.5, 6.5, n) * 365.25
    t = np.minimum(t_event, t_cens)
    e = (t_event <= t_cens).astype(int)
    df = pd.DataFrame({"exp050": exp, "t_primary": t, "e_primary": e, "stratum": s.astype(str),
                       "cluster": comp, "country_g": rng.choice(["a", "b", "other"], n)})
    for sname in h1.SUBJECTS:
        df["subj_" + sname] = rng.integers(0, 2, n)
    return df


def main():
    rng = np.random.default_rng(20261209)
    out = {}
    for hr in (1.0, 3.0, 8.0):
        rows = []
        for _ in range(200):
            df = simulate(hr, rng)
            c = h1.cox(df, "exp050", "t_primary", "e_primary")
            x = h1.exact_rr(df, "exp050", "t_primary", "e_primary")
            use_exact = c["events_exposed"] < 5
            est, lo, hi = (x["RR"], x["lo"], x["hi"]) if use_exact else (c["HR"], c["lo"], c["hi"])
            rows.append(dict(cox_log=c["log_hr"], cox_cover=(c["lo"] <= hr <= c["hi"]) if "fit_failed" not in c
                             else np.nan, cox_failed="fit_failed" in c, ev=c["events"],
                             ev_exp=c["events_exposed"], ex_cover=x["lo"] <= hr <= x["hi"],
                             rule_cover=lo <= hr <= hi, verdict=h1.verdict(est, lo, hi), exact_used=use_exact))
        r = pd.DataFrame(rows)
        out[str(hr)] = dict(mean_cox_log_hr=float(r["cox_log"].mean()), median_cox_log_hr=float(r["cox_log"].median()),
                            true_log_hr=float(np.log(hr)), cox_fit_failed=float(r["cox_failed"].mean()),
                            cox_coverage=float(r["cox_cover"].astype(float).mean()), exact_coverage=float(r["ex_cover"].mean()),
                            rule_coverage=float(r["rule_cover"].mean()), mean_events=float(r["ev"].mean()),
                            mean_exposed_events=float(r["ev_exp"].mean()), exact_rule_used=float(r["exact_used"].mean()),
                            verdicts=r["verdict"].value_counts().to_dict())
        print(hr, json.dumps(out[str(hr)]), flush=True)
    (RUN / "results" / "tables" / "synthetic_h1.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
