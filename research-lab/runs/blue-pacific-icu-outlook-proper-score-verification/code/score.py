"""Score the ICU outlooks against GPCP (or CMAP) terciles and the ENSO baseline (plan sections 1-4).

  venv/bin/python -I code/score.py [--truth gpcp|cmap] [--tag NAME]
      -> results/tables/scores_<truth>.json, data/scored_rows_<truth>.csv

Inputs: data/outlooks_final.csv (frozen forecasts), data/truth_<truth>.csv (group x year x start month 3-month
totals, from code/truth.py), data/nino34.csv and data/roni.csv (from code/truth.py enso).
Functions here are also used by code/synthetic_check.py.
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
TAB = RUN / "results" / "tables"
SEED = 20261207
B = 10000
BLOCK = 12
LAM = 1.0
FIRST_TRAIN_YEAR = 1979

REGION = {
    "Papua New Guinea": "Melanesia", "Solomon Islands": "Melanesia", "Vanuatu": "Melanesia",
    "Vanuatu (North)": "Melanesia", "Vanuatu (South)": "Melanesia", "New Caledonia": "Melanesia", "Fiji": "Melanesia",
    "Federated States of Micronesia": "Micronesia", "Palau": "Micronesia", "Marshall Islands": "Micronesia",
    "Nauru": "Micronesia", "Guam": "Micronesia", "Northern Marianas": "Micronesia",
    "Kiribati (Gilbert Islands)": "Micronesia", "Kiribati (Western)": "Micronesia",
    "Tonga": "W Polynesia", "Niue": "W Polynesia", "Samoa": "W Polynesia", "American Samoa": "W Polynesia",
    "Wallis & Futuna": "W Polynesia", "Tuvalu": "W Polynesia", "Tokelau": "W Polynesia",
    "Cook Islands (Northern)": "E Polynesia", "Cook Islands (Southern)": "E Polynesia",
    "Society Islands": "E Polynesia", "Tuamotu Islands": "E Polynesia", "Marquesas": "E Polynesia",
    "Austral Islands": "E Polynesia", "Pitcairn Islands": "E Polynesia", "Society & Tuamotu Islands": "E Polynesia", "Kiribati (Phoenix Islands)": "E Polynesia",
    "Kiribati (Line Islands)": "E Polynesia", "Kiribati (Eastern)": "E Polynesia",
}


# ---------------------------------------------------------------- scores
def rps(p, cat):
    """RPS for 3 categories. p = (below, normal, above) summing to 1; cat in {0, 1, 2}."""
    o = np.zeros(3)
    o[cat] = 1.0
    F = np.cumsum(p)[:2]
    O = np.cumsum(o)[:2]
    return float(((F - O) ** 2).sum())


RPS_CLIM = {c: rps(np.array([1 / 3, 1 / 3, 1 / 3]), c) for c in range(3)}


# ---------------------------------------------------------------- terciles
def terciles(values):
    """Lower/upper boundaries: mean of the 10th/11th and 20th/21st smallest of 30 values (plan section 2).
    For other n (expanding window, S7) the same rule at positions n/3 and 2n/3 (linear interpolation)."""
    v = np.sort(np.asarray(values, float))
    n = len(v)
    if n == 30:
        return (v[9] + v[10]) / 2, (v[19] + v[20]) / 2
    return float(np.quantile(v, 1 / 3)), float(np.quantile(v, 2 / 3))


def category(x, lo, hi):
    if x <= lo:
        return 0
    if x >= hi:
        return 2
    return 1


# ---------------------------------------------------------------- baselines
def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def fit_multinomial(x, y, lam=LAM):
    """Multinomial logit, below = reference; params (a1, a2, b1, b2); objective NLL + 0.5*lam*(b1^2 + b2^2).
    x standardised by the caller. Returns a predict function."""
    x = np.asarray(x, float)
    y = np.asarray(y, int)
    Y = np.eye(3)[y]

    def obj(th):
        a1, a2, b1, b2 = th
        z = np.column_stack([np.zeros_like(x), a1 + b1 * x, a2 + b2 * x])
        P = _softmax(z)
        nll = -(Y * np.log(np.clip(P, 1e-12, 1))).sum()
        return nll + 0.5 * lam * (b1 ** 2 + b2 ** 2)

    res = minimize(obj, np.zeros(4), method="BFGS")
    a1, a2, b1, b2 = res.x

    def predict(x0):
        z = np.array([[0.0, a1 + b1 * x0, a2 + b2 * x0]])
        return _softmax(z)[0]
    return predict


def fit_ordinal(x, y, lam=LAM):
    """Proportional-odds logit: P(Y <= k) = sigmoid(c_k - b x), c2 = c1 + exp(d); objective NLL + 0.5*lam*b^2."""
    x = np.asarray(x, float)
    y = np.asarray(y, int)

    def probs(th, xx):
        c1, d, b = th
        c2 = c1 + math.exp(d)
        s1 = 1 / (1 + np.exp(-(c1 - b * xx)))
        s2 = 1 / (1 + np.exp(-(c2 - b * xx)))
        return np.column_stack([s1, s2 - s1, 1 - s2])

    def obj(th):
        P = probs(th, x)
        return -np.log(np.clip(P[np.arange(len(y)), y], 1e-12, 1)).sum() + 0.5 * lam * th[2] ** 2

    res = minimize(obj, np.array([-0.7, 0.3, 0.0]), method="BFGS")
    return lambda x0: probs(res.x, np.array([x0]))[0]


def baseline_probs(train_x, train_y, x0, kind="multinomial"):
    """Standardise the predictor on the training set, fit, predict at x0."""
    tx = np.asarray(train_x, float)
    mu, sd = tx.mean(), tx.std() or 1.0
    f = fit_multinomial((tx - mu) / sd, train_y) if kind == "multinomial" else fit_ordinal((tx - mu) / sd, train_y)
    p = f((x0 - mu) / sd)
    return p / p.sum()


# ---------------------------------------------------------------- bootstrap
def block_sums(per_issue, b=B, block=BLOCK, seed=SEED):
    """Circular moving-block bootstrap over issues (rows of per_issue, in issue order).
    Returns a (b x columns) array of column sums per replicate; every statistic is a ratio of these sums."""
    rng = np.random.default_rng(seed)
    n = len(per_issue)
    k = math.ceil(n / block)
    out = np.empty((b, per_issue.shape[1]))
    step = max(1, 2_000_000 // max(n, 1))
    for s0 in range(0, b, step):
        bb = min(step, b - s0)
        starts = rng.integers(0, n, size=(bb, k))
        idx = ((starts[:, :, None] + np.arange(block)[None, None, :]).reshape(bb, -1) % n)[:, :n]
        out[s0:s0 + bb] = per_issue[idx].sum(axis=1)
    return out


def block_bootstrap(per_issue, stat, b=B, block=BLOCK, seed=SEED):
    """stat takes a (1 x columns) or (b x columns) array of sums and returns a value per row."""
    S = block_sums(per_issue, b=b, block=block, seed=seed)
    return np.asarray(stat(S), float)


def ci(vals):
    vals = vals[np.isfinite(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def verdict(lo, hi, bar, direction="below"):
    """direction 'below': Supported if hi < bar, Refuted if lo > bar. 'above': Supported if lo > bar, Refuted if hi < bar."""
    if direction == "below":
        return "Supported" if hi < bar else ("Refuted" if lo > bar else "Inconclusive")
    return "Supported" if lo > bar else ("Refuted" if hi < bar else "Inconclusive")


# ---------------------------------------------------------------- data
def read_csv(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f, ))


def load_index(path):
    """Monthly index: {(year, month): value}."""
    out = {}
    for r in read_csv(path):
        out[(int(r["year"]), int(r["month"]))] = float(r["value"])
    return out


def add_months(y, m, k):
    t = y * 12 + (m - 1) + k
    return t // 12, t % 12 + 1


def main():
    truth_name = sys.argv[sys.argv.index("--truth") + 1] if "--truth" in sys.argv else "gpcp"
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else truth_name
    rows = read_csv(DATA / "outlooks_final.csv")
    truth = defaultdict(dict)  # (group, start_month) -> {year: total}
    for r in read_csv(DATA / f"truth_{truth_name}.csv"):
        truth[(r["group"], int(r["start_month"]))][int(r["year"])] = float(r["total"])
    nino = load_index(DATA / "nino34.csv")
    roni = load_index(DATA / "roni.csv") if (DATA / "roni.csv").exists() else {}
    nmme = {}  # S9: (issue, group, kind) -> probabilities, from code/nmme.py
    if (DATA / "nmme_probs.csv").exists():
        for r in read_csv(DATA / "nmme_probs.csv"):
            nmme[(int(r["issue"]), r["group"], r["kind"])] = np.array(
                [float(r["p_below"]), float(r["p_normal"]), float(r["p_above"])])

    def pred(idx, y, m, lag):
        return idx.get(add_months(y, m, -lag))

    scored, excluded = [], defaultdict(int)
    fit_cache = {}
    for r in rows:
        g, sm, sy = r["group"], int(r["season_start"]), int(r["season_year_start"])
        series = truth.get((g, sm))
        if not series or sy not in series:
            excluded["truth not available"] += 1
            continue
        base = [series[y] for y in range(1991, 2021) if y in series]
        if len(base) != 30:
            excluded["incomplete 1991-2020 base"] += 1
            continue
        lo, hi = terciles(base)
        cat = category(series[sy], lo, hi)
        prior = [y for y in range(FIRST_TRAIN_YEAR, sy) if y in series]
        lo_e, hi_e = terciles([series[y] for y in prior])
        cat_e = category(series[sy], lo_e, hi_e)
        x0 = pred(nino, sy, sm, 2)
        if x0 is None:
            excluded["predictor missing"] += 1
            continue
        out = {}
        for kind, idx, lag, tc in (("multinomial", nino, 2, "fixed"), ("ordinal", nino, 2, "fixed"),
                                   ("roni", roni, 2, "fixed"), ("m1", nino, 1, "fixed"),
                                   ("multinomial_exp", nino, 2, "expanding")):
            key = (g, sm, sy, kind)
            if key not in fit_cache:
                tx, ty = [], []
                for dm in (-1, 0, 1):
                    m2 = (sm - 1 + dm) % 12 + 1
                    s2 = truth.get((g, m2), {})
                    b2 = [s2[y] for y in range(1991, 2021) if y in s2]
                    if len(b2) != 30:
                        continue
                    l2, h2 = terciles(b2)
                    for y in range(FIRST_TRAIN_YEAR, sy):
                        # season (y, m2) must have ended before the bulletin was written (month sm-1 of year sy)
                        ey, em = add_months(y, m2, 2)
                        wy, wm = add_months(sy, sm, -1)
                        if (ey, em) >= (wy, wm) or y not in s2:
                            continue
                        xv = pred(idx, y, m2, lag)
                        if xv is None:
                            continue
                        if tc == "expanding":
                            pr = [s2[t] for t in range(FIRST_TRAIN_YEAR, y) if t in s2]
                            if len(pr) < 15:
                                continue
                            l2e, h2e = terciles(pr)
                            ty.append(category(s2[y], l2e, h2e))
                        else:
                            ty.append(category(s2[y], l2, h2))
                        tx.append(xv)
                xq = pred(idx, sy, sm, lag)
                if len(tx) < 30 or xq is None:
                    fit_cache[key] = None
                else:
                    fit_cache[key] = baseline_probs(tx, ty, xq, "ordinal" if kind == "ordinal" else "multinomial")
            out[kind] = fit_cache[key]
        if out["multinomial"] is None:
            excluded["baseline not fitted"] += 1
            continue
        p = np.array([float(r["p_below"]), float(r["p_normal"]), float(r["p_above"])])
        rec = dict(issue=int(r["issue"]), group=g, region=REGION.get(g, "other"), fmt=r["fmt"],
                   season_start=sm, season_year=sy, nino=x0, cat=cat, cat_exp=cat_e,
                   climatology_label=int(r.get("climatology_label", "0") or 0),
                   p_below=p[0], p_normal=p[1], p_above=p[2],
                   rps_icu=rps(p, cat), rps_clim=RPS_CLIM[cat], rps_enso=rps(out["multinomial"], cat),
                   rps_icu_exp=rps(p, cat_e), rps_clim_exp=RPS_CLIM[cat_e],
                   rps_enso_exp=rps(out["multinomial_exp"], cat_e) if out["multinomial_exp"] is not None else np.nan,
                   rps_ord=rps(out["ordinal"], cat) if out["ordinal"] is not None else np.nan,
                   rps_roni=rps(out["roni"], cat) if out["roni"] is not None else np.nan,
                   rps_m1=rps(out["m1"], cat) if out["m1"] is not None else np.nan,
                   rps_nmme=rps(nmme[(int(r["issue"]), g, "raw")], cat) if (int(r["issue"]), g, "raw") in nmme else np.nan,
                   rps_nmme_adj=rps(nmme[(int(r["issue"]), g, "adj")], cat) if (int(r["issue"]), g, "adj") in nmme else np.nan,
                   model_era=int(r.get("model_era", "0") or 0),
                   season_conflict=int(r.get("season_conflict", "0") or 0))
        scored.append(rec)
    res = summarise(scored, dict(excluded))
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / f"scores_{tag}.json").write_text(json.dumps(res, indent=1))
    with (DATA / f"scored_rows_{tag}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(scored[0]))
        w.writeheader()
        w.writerows(scored)
    print(json.dumps({k: res[k] for k in ("n_rows", "n_issues", "H1", "H2", "H3")}, indent=1))


def per_issue_matrix(scored, cols):
    by = defaultdict(lambda: np.zeros(len(cols) + 1))
    for s in scored:
        v = by[s["issue"]]
        for j, c in enumerate(cols):
            v[j] += s[c] if not (isinstance(s[c], float) and math.isnan(s[c])) else 0.0
        v[-1] += 1
    issues = sorted(by)
    return issues, np.array([by[i] for i in issues])


def delta_stat(M, a=0, b=1, c=2):
    """RPSS_a - RPSS_b with reference c = (sum RPS_b - sum RPS_a) / sum RPS_c.
    M is a per-issue matrix (summed over rows) or a (replicates x columns) array of sums (one value per row)."""
    S = M.sum(axis=0, keepdims=True) if M.ndim == 2 else M[None, :]
    return float(((S[:, b] - S[:, a]) / S[:, c])[0])


def d_sums(S, a=0, b=1, c=2):
    return (S[:, b] - S[:, a]) / S[:, c]


def summarise(scored, excluded, b=B):
    out = dict(n_rows=len(scored), n_issues=len({s["issue"] for s in scored}), excluded=excluded)
    if not scored:
        return out
    cols = ["rps_icu", "rps_enso", "rps_clim", "p_normal", "obs_normal"]
    for s in scored:
        s["obs_normal"] = 1.0 if s["cat"] == 1 else 0.0
    issues, M = per_issue_matrix(scored, cols)
    d = delta_stat(M, 0, 1, 2)
    bd = block_bootstrap(M, lambda S: d_sums(S, 0, 1, 2), b=b)
    lo, hi = ci(bd)
    widen = 1.0
    sc = TAB / "synthetic_check.json"
    if sc.exists():
        widen = float(json.loads(sc.read_text()).get("widen_factor", 1.0))
    raw = [lo, hi]
    if widen > 1.0:  # plan section 4: widen around the estimate on the delta scale
        lo, hi = d - widen * (d - lo), d + widen * (hi - d)
    out["H1"] = dict(delta_rpss=d, ci=[lo, hi], ci_unwidened=raw, widen_factor=widen,
                     verdict=verdict(lo, hi, 0.02, "below"),
                     rpss_icu=1 - M[:, 0].sum() / M[:, 2].sum(), rpss_enso=1 - M[:, 1].sum() / M[:, 2].sum())
    h2 = (M[:, 3].sum() - M[:, 4].sum()) / M[:, 5].sum()
    b2 = block_bootstrap(M, lambda S: (S[:, 3] - S[:, 4]) / S[:, 5], b=b)
    l2, u2 = ci(b2)
    out["H2"] = dict(near_normal_excess=h2, mean_p_normal=M[:, 3].sum() / M[:, 5].sum(),
                     obs_normal_freq=M[:, 4].sum() / M[:, 5].sum(), ci=[l2, u2], verdict=verdict(l2, u2, 0.03, "above"))
    r3 = 1 - M[:, 0].sum() / M[:, 2].sum()
    b3 = block_bootstrap(M, lambda S: 1 - S[:, 0] / S[:, 2], b=b)
    l3, u3 = ci(b3)
    out["H3"] = dict(rpss_icu=r3, ci=[l3, u3], verdict=verdict(l3, u3, 0.0, "above"))
    b1 = block_bootstrap(M, lambda S: 1 - S[:, 1] / S[:, 2], b=b)
    out["S1_rpss_enso"] = dict(value=out["H1"]["rpss_enso"], ci=list(ci(b1)))

    def sub(filt, name, bb=2000):
        ss = [s for s in scored if filt(s)]
        if len({s["issue"] for s in ss}) < 12:
            return dict(n_rows=len(ss), note="fewer than 12 issues")
        _, MM = per_issue_matrix(ss, cols)
        dd = block_bootstrap(MM, lambda S: d_sums(S, 0, 1, 2), b=bb)
        rr = block_bootstrap(MM, lambda S: 1 - S[:, 0] / S[:, 2], b=bb)
        return dict(n_rows=len(ss), n_issues=len({s["issue"] for s in ss}),
                    delta_rpss=delta_stat(MM, 0, 1, 2), delta_ci=list(ci(dd)),
                    rpss_icu=1 - MM[:, 0].sum() / MM[:, 2].sum(), rpss_icu_ci=list(ci(rr)),
                    rpss_enso=1 - MM[:, 1].sum() / MM[:, 2].sum(),
                    near_normal_excess=(MM[:, 3].sum() - MM[:, 4].sum()) / MM[:, 5].sum())

    strata = {}
    for f in sorted({s["fmt"] for s in scored}):
        strata[f"fmt={f}"] = sub(lambda s, f=f: s["fmt"] == f, f)
    strata["model_era=0"] = sub(lambda s: s["model_era"] == 0, "pre")
    strata["model_era=1"] = sub(lambda s: s["model_era"] == 1, "post")
    strata["enso=El Nino"] = sub(lambda s: s["nino"] >= 0.5, "en")
    strata["enso=La Nina"] = sub(lambda s: s["nino"] <= -0.5, "ln")
    strata["enso=neutral"] = sub(lambda s: -0.5 < s["nino"] < 0.5, "neu")
    for name, months in (("DJF", (12, 1, 2)), ("MAM", (3, 4, 5)), ("JJA", (6, 7, 8)), ("SON", (9, 10, 11))):
        strata[f"season={name}"] = sub(lambda s, m=months: s["season_start"] in m, name)
    for reg in sorted({s["region"] for s in scored}):
        strata[f"region={reg}"] = sub(lambda s, r=reg: s["region"] == r, reg)
    out["S3_strata"] = strata
    pg = {}
    for g in sorted({s["group"] for s in scored}):
        ss = [s for s in scored if s["group"] == g]
        c = sum(s["rps_clim"] for s in ss)
        pg[g] = dict(n=len(ss), rpss_icu=1 - sum(s["rps_icu"] for s in ss) / c, rpss_enso=1 - sum(s["rps_enso"] for s in ss) / c)
    out["S4_per_group"] = pg
    s6 = [s for s in scored if not s["climatology_label"]]
    _, M6 = per_issue_matrix(s6, cols)
    out["S6_no_climatology_rows"] = dict(n_rows=len(s6), delta_rpss=delta_stat(M6, 0, 1, 2),
                                         ci=list(ci(block_bootstrap(M6, lambda S: d_sums(S, 0, 1, 2), b=2000))))
    s7 = [s for s in scored if not math.isnan(s["rps_enso_exp"])]
    _, M7 = per_issue_matrix(s7, ["rps_icu_exp", "rps_enso_exp", "rps_clim_exp", "p_normal", "obs_normal"])
    out["S7_expanding_terciles"] = dict(n_rows=len(s7), delta_rpss=delta_stat(M7, 0, 1, 2),
                                        ci=list(ci(block_bootstrap(M7, lambda S: d_sums(S, 0, 1, 2), b=2000))))
    s11 = [s for s in scored if not s["season_conflict"]]
    _, M11 = per_issue_matrix(s11, cols)
    out["S11_no_season_conflict"] = dict(n_rows=len(s11), delta_rpss=delta_stat(M11, 0, 1, 2),
                                         ci=list(ci(block_bootstrap(M11, lambda S: d_sums(S, 0, 1, 2), b=2000))))
    for col, name in (("rps_ord", "S8_ordinal"), ("rps_roni", "S8_roni"), ("rps_m1", "S8_m1_upper")):
        ss = [s for s in scored if not math.isnan(s[col])]
        _, MM = per_issue_matrix(ss, ["rps_icu", col, "rps_clim", "p_normal", "obs_normal"])
        out[name] = dict(n_rows=len(ss), delta_rpss=delta_stat(MM, 0, 1, 2),
                         rpss_baseline=1 - MM[:, 1].sum() / MM[:, 2].sum(),
                         ci=list(ci(block_bootstrap(MM, lambda S: d_sums(S, 0, 1, 2), b=2000))))
    # S9 NMME comparator (only if at least 24 issues have NMME probabilities): ICU against NMME and NMME against
    # the ENSO baseline, on the same rows
    for col, name in (("rps_nmme", "S9_nmme_raw"), ("rps_nmme_adj", "S9_nmme_adj")):
        ss = [s for s in scored if not math.isnan(s[col])]
        if len({s["issue"] for s in ss}) < 24:
            out[name] = dict(n_rows=len(ss), n_issues=len({s["issue"] for s in ss}), note="fewer than 24 issues; not run")
            continue
        _, MM = per_issue_matrix(ss, ["rps_icu", col, "rps_clim", "rps_enso"])
        out[name] = dict(n_rows=len(ss), n_issues=len({s["issue"] for s in ss}),
                         rpss_icu=1 - MM[:, 0].sum() / MM[:, 2].sum(), rpss_nmme=1 - MM[:, 1].sum() / MM[:, 2].sum(),
                         rpss_enso=1 - MM[:, 3].sum() / MM[:, 2].sum(),
                         delta_icu_minus_nmme=delta_stat(MM, 0, 1, 2),
                         ci_icu_minus_nmme=list(ci(block_bootstrap(MM, lambda S: d_sums(S, 0, 1, 2), b=2000))),
                         delta_nmme_minus_enso=delta_stat(MM, 1, 3, 2),
                         ci_nmme_minus_enso=list(ci(block_bootstrap(MM, lambda S: d_sums(S, 1, 3, 2), b=2000))))
    # S2 reliability: per category, binned forecast probability against observed frequency
    rel = {}
    edges = [0, 0.2, 0.3, 0.4, 0.5, 1.0001]
    for k, name in enumerate(("below", "normal", "above")):
        pk = np.array([[s["p_below"], s["p_normal"], s["p_above"]][k] for s in scored])
        ok = np.array([1.0 if s["cat"] == k else 0.0 for s in scored])
        bins = []
        for a, bnd in zip(edges[:-1], edges[1:]):
            m = (pk >= a) & (pk < bnd)
            if m.sum():
                bins.append(dict(lo=a, hi=min(bnd, 1.0), n=int(m.sum()), mean_p=float(pk[m].mean()), obs=float(ok[m].mean())))
        bs = float(((pk - ok) ** 2).mean())
        obar = ok.mean()
        relc = sum(bb["n"] * (bb["mean_p"] - bb["obs"]) ** 2 for bb in bins) / len(pk)
        resc = sum(bb["n"] * (bb["obs"] - obar) ** 2 for bb in bins) / len(pk)
        rel[name] = dict(bins=bins, brier=bs, reliability=relc, resolution=resc, uncertainty=float(obar * (1 - obar)),
                         mean_p=float(pk.mean()), obs_freq=float(obar))
    out["S2_reliability"] = rel
    return out


if __name__ == "__main__":
    main()
