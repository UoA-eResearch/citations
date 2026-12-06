"""Synthetic check of the H1 block-bootstrap CI (plan section 4). Reads no truth data.

  venv/bin/python -I code/synthetic_check.py [--sims 500] [--boot 1000]   -> results/tables/synthetic_check.json

Structure: the real scored rows (issue, group, target season) from data/outlooks_final.csv and the real Nino 3.4
series (data/nino34.csv). Outcomes are synthetic: a monthly latent anomaly per group,
  z_g(t) = L_g * nino(t) + sqrt(0.5) * R_region(t) + sqrt(0.5) * e_g(t),   R and e AR(1) with phi = 0.5, unit variance,
  L_g ~ N(0, 0.6^2) per group and dataset. Season value = sum of three months (so consecutive issues overlap).
Categories use each group's synthetic 1991-2020 terciles for that season.
Forecasts (Gaussian, tercile probabilities from the conditional mean and sd):
  ENSO forecast: mean L_g * sum(nino over the season), sd = sd of the rest.
  ICU-like forecast: also sees a noisy signal of the rest, s = rho * rest/sd + sqrt(1 - rho^2) * noise/sd, where the
  noise is built exactly like the rest (regional + group AR(1), season sums) but independently, so s has the same
  overlap and correlation structure. corr(s, rest) = rho; conditional mean mu + rho * sd * s, sd * sqrt(1 - rho^2);
  then blended toward 1/3 by `shrink`. (A first version added rho x the realised rest itself, which leaks the whole
  residual; the timing run showed delta RPSS ~0.08-0.10 even at rho = 0.1. Fixed before the real run.)
Scenarios (D1): shrink 0, and the rho on a grid of 0.05-0.60 whose pooled delta RPSS is closest to 0.005, 0.02 (the
H1 decision boundary) and 0.04. (The first plan's scenario A, rho >= 0.2 shrunk until delta ~ 0, cannot be built:
shrinking toward 1/3 does not lower delta here.)
The population delta for each scenario is the pooled value over 200 extra datasets. Coverage = share of --sims
datasets whose 95% block-bootstrap CI contains it. If coverage < 0.90 in any scenario, the widening factor
(1.00-3.00 by 0.05) that restores 0.95 is written for code/score.py.
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
PHI = 0.5


def load_structure():
    rows = S.read_csv(DATA / "outlooks_final.csv")
    st = [(int(r["issue"]), r["group"], int(r["season_start"]), int(r["season_year_start"])) for r in rows]
    nino = S.load_index(DATA / "nino34.csv")
    return st, nino


def ar1(rng, n_series, n_t):
    x = np.empty((n_series, n_t))
    e = rng.normal(size=(n_series, n_t)) * math.sqrt(1 - PHI ** 2)
    x[:, 0] = rng.normal(size=n_series)
    for t in range(1, n_t):
        x[:, t] = PHI * x[:, t - 1] + e[:, t]
    return x


def simulate(rng, st, nino, months, groups, region_of):
    """Return per-row arrays: mu_e, resid, sd_rest, lo, hi, cat (season values standardised per group/season)."""
    T = len(months)
    tix = {m: i for i, m in enumerate(months)}
    nin = np.array([nino.get(m, 0.0) for m in months])
    regs = sorted(set(region_of.values()))
    R = ar1(rng, len(regs), T)
    E = ar1(rng, len(groups), T)
    L = rng.normal(0, 0.6, size=len(groups))
    gi = {g: i for i, g in enumerate(groups)}
    ri = {r: i for i, r in enumerate(regs)}
    rest = np.array([math.sqrt(0.5) * R[ri[region_of[g]]] + math.sqrt(0.5) * E[gi[g]] for g in groups])
    R2 = ar1(rng, len(regs), T)
    E2 = ar1(rng, len(groups), T)
    noise = np.array([math.sqrt(0.5) * R2[ri[region_of[g]]] + math.sqrt(0.5) * E2[gi[g]] for g in groups])
    ens = L[:, None] * nin[None, :]
    # season sums via cumulative sums
    def season(a, start_idx):
        return a[:, start_idx] + a[:, start_idx + 1] + a[:, start_idx + 2]
    # variance of a 3-month sum of the unit AR(1) rest: 3 + 2*(2*phi + phi^2)
    sd_rest = math.sqrt(3 + 2 * (2 * PHI + PHI ** 2))
    cache = {}
    out = defaultdict(list)
    for issue, g, sm, sy in st:
        if (sy, sm) not in tix or tix[(sy, sm)] + 2 >= T:
            continue
        key = (g, sm)
        if key not in cache:
            idx = [tix[(y, sm)] for y in range(1991, 2021)]
            vals = season(ens[[gi[g]]], np.array(idx))[0] + season(rest[[gi[g]]], np.array(idx))[0]
            cache[key] = S.terciles(vals)
        lo, hi = cache[key]
        t0 = tix[(sy, sm)]
        mu = float(ens[gi[g], t0:t0 + 3].sum())
        rr = float(rest[gi[g], t0:t0 + 3].sum())
        out["noise"].append(float(noise[gi[g], t0:t0 + 3].sum()))
        out["issue"].append(issue)
        out["mu"].append(mu)
        out["rest"].append(rr)
        out["lo"].append(lo)
        out["hi"].append(hi)
        out["cat"].append(S.category(mu + rr, lo, hi))
    o = {k: np.array(v) for k, v in out.items()}
    o["sd"] = sd_rest
    return o


def tprobs(mu, sd, lo, hi):
    a = norm.cdf((lo - mu) / sd)
    b = norm.cdf((hi - mu) / sd)
    return np.column_stack([a, b - a, 1 - b])


def rps_vec(P, cat):
    O = np.eye(3)[cat]
    F = np.cumsum(P, axis=1)[:, :2]
    OO = np.cumsum(O, axis=1)[:, :2]
    return ((F - OO) ** 2).sum(axis=1)


def scores(o, rho, shrink):
    pe = tprobs(o["mu"], o["sd"], o["lo"], o["hi"])
    sdi = o["sd"] * math.sqrt(max(1 - rho ** 2, 1e-6))
    sig = (rho * o["rest"] + math.sqrt(max(1 - rho ** 2, 0.0)) * o["noise"]) / o["sd"]
    pi = tprobs(o["mu"] + rho * o["sd"] * sig, sdi, o["lo"], o["hi"])
    pi = (1 - shrink) * pi + shrink / 3
    clim = np.array([S.RPS_CLIM[c] for c in o["cat"]])
    return rps_vec(pi, o["cat"]), rps_vec(pe, o["cat"]), clim


def per_issue(o, ri, re_, rc):
    issues = sorted(set(o["issue"].tolist()))
    pos = {i: k for k, i in enumerate(issues)}
    M = np.zeros((len(issues), 3))
    for k, i in enumerate(o["issue"]):
        M[pos[i]] += (ri[k], re_[k], rc[k])
    return M


def main():
    sims = int(sys.argv[sys.argv.index("--sims") + 1]) if "--sims" in sys.argv else 500
    nboot = int(sys.argv[sys.argv.index("--boot") + 1]) if "--boot" in sys.argv else 1000
    st, nino = load_structure()
    groups = sorted({g for _, g, _, _ in st})
    region_of = {g: S.REGION.get(g, "other") for g in groups}
    months = [(y, m) for y in range(1979, 2028) for m in range(1, 13)]
    rng = np.random.default_rng(S.SEED)

    def pooled(rho, shrink, n=40, seed=1):
        r2 = np.random.default_rng(seed)
        num = den = 0.0
        for _ in range(n):
            o = simulate(r2, st, nino, months, groups, region_of)
            ri, re_, rc = scores(o, rho, shrink)
            num += re_.sum() - ri.sum()
            den += rc.sum()
        return num / den

    grid = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6]
    curve = {r: pooled(r, 0.0) for r in grid}
    print("pooled delta by rho:", {r: round(v, 4) for r, v in curve.items()}, flush=True)
    pick = {t: min(grid, key=lambda r: abs(curve[r] - t)) for t in (0.005, 0.02, 0.04)}
    res = {}
    for name, (rho, shrink) in (("near_0.005", (pick[0.005], 0.0)), ("boundary_0.02", (pick[0.02], 0.0)),
                                ("near_0.04", (pick[0.04], 0.0))):
        truth = pooled(rho, shrink, n=200, seed=99)
        cover, half = [], []
        for k in range(sims):
            o = simulate(rng, st, nino, months, groups, region_of)
            ri, re_, rc = scores(o, rho, shrink)
            M = per_issue(o, ri, re_, rc)
            d = (M[:, 1].sum() - M[:, 0].sum()) / M[:, 2].sum()
            bs = S.block_bootstrap(M, lambda X: S.d_sums(X, 0, 1, 2), b=nboot, seed=k)
            lo, hi = S.ci(bs)
            cover.append((lo <= truth <= hi, d, lo, hi))
            half.append((hi - lo) / 2)
        c = float(np.mean([x[0] for x in cover]))
        widen = 1.0
        if c < 0.95:
            for f in np.arange(1.0, 3.0001, 0.05):
                ok = [(dd - f * (dd - lo) <= truth <= dd + f * (hi - dd)) for _, dd, lo, hi in cover]
                if np.mean(ok) >= 0.95:
                    widen = round(float(f), 2)
                    break
            else:
                widen = 3.0
        res[name] = dict(rho=rho, shrink=shrink, population_delta=truth, coverage=c, median_half_width=float(np.median(half)),
                         mean_estimate=float(np.mean([x[1] for x in cover])), widen_to_95=widen, sims=sims, boot=nboot)
        print(name, res[name], flush=True)
    worst = min(v["coverage"] for v in res.values())
    factor = max(v["widen_to_95"] for v in res.values()) if worst < 0.90 else 1.0
    out = dict(scenarios=res, worst_coverage=worst, widen_factor=factor, n_rows=len(st),
               rule="widen if any scenario's coverage < 0.90, by the largest factor restoring 0.95 (plan section 4)")
    (S.TAB).mkdir(parents=True, exist_ok=True)
    (S.TAB / "synthetic_check.json").write_text(json.dumps(out, indent=1))
    print("widen_factor", factor)


if __name__ == "__main__":
    main()
