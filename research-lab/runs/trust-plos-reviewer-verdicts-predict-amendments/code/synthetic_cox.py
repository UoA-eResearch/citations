"""Synthetic check of cox_analysis.py before it sees real outcomes: real cohort covariates and exposure, simulated
event times with a known exposure HR and a confounding country effect.

  venv/bin/python -I code/synthetic_cox.py   -> results/tables/synthetic_cox.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cox_analysis as C  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
CUTOFF = pd.Timestamp("2026-12-05")


def main():
    df = pd.read_csv(RUN / "data" / "cohort.csv", keep_default_na=False, dtype={"journal": str, "country": str, "subjects": str})
    df = df[df["final_round"].astype(int) >= 0].copy()
    df, keep = C.build(df)
    fu = (CUTOFF - pd.to_datetime(df["pub_date"])).dt.days.values.astype(float)
    conf = np.where(df["country_g"].values == "China", 0.6, 0.0) + 0.2 * (df["log_authors"].values - df["log_authors"].mean())
    rng = np.random.default_rng(20261205)
    out = []
    for true_hr in (1.0, 1.5):
        for rate_label, base in (("~2.5% events", 2.5e-5), ("~0.6% events", 6e-6)):
            for rep in range(12):
                lam = base * np.exp(np.log(true_hr) * df["exposure"].values + conf)
                t = rng.exponential(1 / lam)
                e = (t <= fu).astype(int)
                df["t_primary"] = np.minimum(t, fu) + 0.5
                df["e_primary"] = e
                adj = C.cox(df, "primary", ["exposure"], keep_subjects=keep)[0]["exposure"]
                raw = C.cox(df, "primary", ["exposure"], covariates=False)[0]["exposure"]
                out.append(dict(true_hr=true_hr, rate=rate_label, rep=rep, events=int(e.sum()), hr_adj=adj["HR"],
                                lo=adj["lo"], hi=adj["hi"], covers=int(adj["lo"] <= true_hr <= adj["hi"]),
                                verdict=C.verdict(adj["HR"], adj["lo"], adj["hi"]), hr_strata_only=raw["HR"]))
            s = [o for o in out if o["true_hr"] == true_hr and o["rate"] == rate_label]
            print(f"true HR {true_hr} {rate_label}: events ~{np.mean([o['events'] for o in s]):.0f}, mean adjusted HR "
                  f"{np.exp(np.mean(np.log([o['hr_adj'] for o in s]))):.3f}, strata-only {np.exp(np.mean(np.log([o['hr_strata_only'] for o in s]))):.3f}, "
                  f"CI coverage {np.mean([o['covers'] for o in s]):.2f}, verdicts "
                  f"{ {v: sum(o['verdict'] == v for o in s) for v in ('Supported', 'Refuted', 'Inconclusive')} }", flush=True)
    with open(RUN / "results" / "tables" / "synthetic_cox.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
