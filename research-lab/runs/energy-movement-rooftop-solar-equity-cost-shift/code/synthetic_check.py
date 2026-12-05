"""Synthetic check of the H1 pipeline (plan.md section 3): known RR, real SA2 structure, synthetic counts.

  venv/bin/python -I code/synthetic_check.py wald        -> results/tables/synthetic_wald.csv, synthetic_summary.json
  venv/bin/python -I code/synthetic_check.py bootstrap   -> only if Wald coverage at RR = 2.0 (midpoint) < 0.93

Uses only results/tables/sa2_covariates_units.csv (harmonised units, D4; no solar counts).
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model as M  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
SEED = 20261206
RRS = (1.5, 2.0, 2.5)
REPS = 200
TOTAL = 89_000
ALPHA = 0.5

A = M.analysis_set(pd.read_csv(TAB / "sa2_covariates_units.csv", dtype={"sa2": str}))  # D4: harmonised units
HH = A.households.to_numpy(float)
Q = A.quintile.to_numpy(int)
TA_CODES, TA_IDX = np.unique(A.ta.to_numpy(), return_inverse=True)
UR_CODES, UR_IDX = np.unique(A.ur_class.to_numpy(), return_inverse=True)
STREETS = np.maximum(1, np.round(HH / 30).astype(int))


def simulate(rr, rng):
    eta = np.log(rr) * (5 - Q) / 4 + rng.normal(0, 0.3, len(TA_CODES))[TA_IDX] + rng.normal(0, 0.2, len(UR_CODES))[UR_IDX]
    mu = HH * np.exp(eta)
    mu *= TOTAL / mu.sum()  # sets a so the expected national total is 89,000
    # NB2 with variance mu + alpha mu^2: gamma-Poisson mixture
    lam = rng.gamma(shape=1 / ALPHA, scale=ALPHA * mu)
    y = rng.poisson(lam)
    lower = np.zeros(len(y))
    upper = np.zeros(len(y))
    mid = np.zeros(len(y))
    n_sup = 0
    for i in range(len(y)):
        if y[i] == 0:
            continue
        p = rng.dirichlet(np.full(STREETS[i], 0.5))
        s = rng.multinomial(y[i], p)
        s = s[s > 0]
        sup = s <= 3
        n_sup += int(sup.sum())
        k = s[~sup].sum()
        lower[i] = k + sup.sum() * 1
        mid[i] = k + sup.sum() * 2
        upper[i] = k + sup.sum() * 3
    return y.astype(float), lower, mid, upper, n_sup


def one(args):
    k, rep = args
    rr = RRS[k]
    rng = np.random.default_rng([SEED, k, rep])
    y, lo, mid, up, n_sup = simulate(rr, rng)
    out = dict(rr_true=rr, rep=rep, total=float(y.sum()), suppressed_rows=n_sup, mid_total=float(mid.sum()))
    for name, v in (("true", y), ("mid", mid), ("lower", lo), ("upper", up)):
        try:
            p, c, method, conv, _, _ = M.h1(A, v)
            r = M.rr(p, c, "quintile_1")
            out.update({f"{name}_rr": r["rr"], f"{name}_lo": r["lo"], f"{name}_hi": r["hi"], f"{name}_method": method})
        except Exception as e:  # noqa: BLE001
            out.update({f"{name}_rr": np.nan, f"{name}_lo": np.nan, f"{name}_hi": np.nan, f"{name}_method": f"error {e}"[:80]})
    return out


def boot_one(args):
    rep, = args
    k = RRS.index(2.0)
    rng = np.random.default_rng([SEED, k, rep])
    _, _, mid, _, _ = simulate(2.0, rng)
    b = M.cluster_bootstrap(A, mid, B=999, seed=SEED + rep)
    return dict(rep=rep, lo=b["lo"], hi=b["hi"], n_ok=b["n_ok"])


def wald():
    jobs = [(k, r) for k in range(len(RRS)) for r in range(REPS)]
    with Pool(8) as pool:
        rows = []
        for n, row in enumerate(pool.imap_unordered(one, jobs, chunksize=2)):
            rows.append(row)
            if n % 50 == 0:
                print(n, len(jobs), flush=True)
    d = pd.DataFrame(rows).sort_values(["rr_true", "rep"])
    d.to_csv(TAB / "synthetic_wald.csv", index=False)
    summ = {}
    for rr, g in d.groupby("rr_true"):
        s = {"reps": int(len(g)), "mean_total": float(g.total.mean()), "mean_suppressed_rows": float(g.suppressed_rows.mean())}
        for name in ("true", "mid", "lower", "upper"):
            ok = g[f"{name}_rr"].notna()
            est = g.loc[ok, f"{name}_rr"]
            cover = ((g.loc[ok, f"{name}_lo"] <= rr) & (g.loc[ok, f"{name}_hi"] >= rr)).mean()
            s[name] = dict(n_ok=int(ok.sum()), mean_rr=float(est.mean()), median_rr=float(est.median()),
                           rel_bias=float(est.mean() / rr - 1), rel_bias_median=float(est.median() / rr - 1),
                           wald_coverage=float(cover),
                           methods=g[f"{name}_method"].value_counts().to_dict())
        summ[str(rr)] = s
    c20 = summ["2.0"]["mid"]["wald_coverage"]
    summ["rule"] = dict(wald_coverage_rr2_mid=c20, switch_to_bootstrap=bool(c20 < 0.93),
                        rel_bias_rr2_mid=summ["2.0"]["mid"]["rel_bias"],
                        bias_flag=bool(abs(summ["2.0"]["mid"]["rel_bias"]) > 0.10))
    (TAB / "synthetic_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


def bootstrap():
    with Pool(12) as pool:
        rows = []
        for n, row in enumerate(pool.imap_unordered(boot_one, [(r,) for r in range(100)])):
            rows.append(row)
            print(n, row, flush=True)
    d = pd.DataFrame(rows).sort_values("rep")
    d.to_csv(TAB / "synthetic_bootstrap.csv", index=False)
    cover = float(((d.lo <= 2.0) & (d.hi >= 2.0)).mean())
    s = json.loads((TAB / "synthetic_summary.json").read_text())
    s["bootstrap_rr2_mid"] = dict(reps=int(len(d)), coverage=cover, mean_n_ok=float(d.n_ok.mean()))
    (TAB / "synthetic_summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s["bootstrap_rr2_mid"], indent=1))


if __name__ == "__main__":
    {"wald": wald, "bootstrap": bootstrap}[sys.argv[1]]()
