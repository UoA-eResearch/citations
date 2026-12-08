"""Reviewer refit of H1 with an independent stratified Cox partial likelihood (Breslow ties, Newton-Raphson),
Lin-Wei cluster-robust variance, and an independent exact conditional rate ratio (mid-p). Also outcome-definition
sensitivities, leave-one-event-out and largest-component drops. Prints aggregates only.

  venv/bin/python -I review/reviewer_checks/cox_refit.py RUN_DIR
"""
import csv, json, math, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy import stats, optimize

RUN = Path(sys.argv[1]); D = RUN / "data"
SUBJ = ["Medicine and health sciences", "Biology and life sciences", "Engineering and technology",
        "Physical sciences", "Social sciences", "Computer and information sciences"]

def load():
    arts = [r for r in csv.DictReader(open(D / "articles_plos.tsv"), delimiter="\t") if r["has_history"] == "1"]
    ex = {r["article_id"]: r for r in csv.DictReader(open(D / "exposure.tsv"), delimiter="\t")}
    out = {r["article_id"]: r for r in csv.DictReader(open(D / "outcomes.tsv"), delimiter="\t")}
    return arts, ex, out

def design(arts, ex, drop_zero_event_countries, ev, countries=True):
    cty = [a["country"].strip() for a in arts]
    from collections import Counter
    top = [c for c, _ in Counter(c for c in cty if c).most_common(10)]
    cols, names = [], []
    if countries:
        for c in top:
            v = np.array([1.0 if x == c else 0.0 for x in cty])
            if drop_zero_event_countries and ((v * ev).sum() == 0 or ((1 - v) * ev).sum() == 0):
                continue
            cols.append(v); names.append("cty_" + c)
    for s in SUBJ:
        v = np.array([1.0 if s in a["subjects"].split("|") else 0.0 for a in arts])
        if v.std() > 0:
            cols.append(v); names.append("subj_" + s)
    return cols, names

class Cox:
    def __init__(self, T, E, X, strata):
        self.parts = []
        for s in np.unique(strata):
            idx = np.where(strata == s)[0]
            if E[idx].sum() == 0:
                continue   # strata without events contribute nothing to the likelihood or the score
            o = idx[np.argsort(-T[idx], kind="stable")]
            self.parts.append(o)
        self.T, self.E, self.X = T, E, X

    def loglik(self, b, need=True):
        T, E, X = self.T, self.E, self.X
        p = X.shape[1]
        ll, U, H = 0.0, np.zeros(p), np.zeros((p, p))
        for o in self.parts:
            t, e, x = T[o], E[o], X[o]
            eta = x @ b
            r = np.exp(eta - eta.max())
            S0 = np.cumsum(r); S1 = np.cumsum(r[:, None] * x, axis=0)
            S2 = np.cumsum(r[:, None, None] * x[:, :, None] * x[:, None, :], axis=0)
            # for ties: the risk set at time t is all rows with T >= t -> last index of each tie group in desc order
            last = np.searchsorted(-t, -t, side="right") - 1
            ev = np.where(e == 1)[0]
            s0, s1, s2 = S0[last[ev]], S1[last[ev]], S2[last[ev]]
            ll += (eta[ev] - eta.max()).sum() - np.log(s0).sum()
            xb = s1 / s0[:, None]
            U += (x[ev] - xb).sum(0)
            H -= (s2 / s0[:, None, None] - xb[:, :, None] * xb[:, None, :]).sum(0)
        return ll, U, H

    def fit(self):
        b = np.zeros(self.X.shape[1])
        ll, U, H = self.loglik(b)
        for it in range(200):
            step = np.linalg.solve(-H, U)
            lam = 1.0
            while True:
                nb = b + lam * step
                nll, nU, nH = self.loglik(nb)
                if nll >= ll - 1e-12 or lam < 1e-6:
                    break
                lam /= 2
            b, ll, U, H = nb, nll, nU, nH
            if np.max(np.abs(U)) < 1e-8:
                break
        self.b, self.H, self.U = b, H, U
        return b

    def score_resid(self, b):
        T, E, X = self.T, self.E, self.X
        W = np.zeros_like(X)
        for o in self.parts:
            t, e, x = T[o], E[o], X[o]
            eta = x @ b; r = np.exp(eta - eta.max())
            S0 = np.cumsum(r); S1 = np.cumsum(r[:, None] * x, axis=0)
            last = np.searchsorted(-t, -t, side="right") - 1
            s0 = S0[last]; xbar = S1[last] / s0[:, None]        # at each row's own time
            # ascending-time increments over distinct event times: d/S0 and d*xbar/S0
            asc = np.argsort(t, kind="stable")
            ut = np.unique(t[e == 1])
            dA = np.zeros(len(ut)); dB = np.zeros((len(ut), x.shape[1]))
            for k, tt in enumerate(ut):
                m = (t == tt)
                d = (e[m] == 1).sum()
                j = np.where(m)[0][0]
                dA[k] = d / s0[j]; dB[k] = d * xbar[j] / s0[j]
            cA = np.cumsum(dA); cB = np.cumsum(dB, axis=0)
            pos = np.searchsorted(ut, t, side="right") - 1      # last event time <= t_i
            A = np.where(pos >= 0, cA[np.clip(pos, 0, None)], 0.0)
            B = np.where(pos[:, None] >= 0, cB[np.clip(pos, 0, None)], 0.0)
            w = e[:, None] * (x - xbar) - r[:, None] * (x * A[:, None] - B)
            W[o] = w
        return W

def fit_h1(arts, ex, T, E, expcol="exp050", drop=True, countries=True, rows=None):
    n = len(arts)
    if rows is None: rows = np.arange(n)
    a2 = [arts[i] for i in rows]
    x0 = np.array([float(ex.get(a["article_id"], {}).get(expcol, 0) or 0) for a in a2])
    Ti, Ei = T[rows], E[rows]
    cols, names = design(a2, ex, drop, Ei, countries)
    X = np.column_stack([x0] + cols)
    strata = np.array([a["venue"] + "_" + a["pub_date"][:4] for a in a2])
    comp = []
    for a in a2:
        c = ex.get(a["article_id"], {}).get("component", "")
        comp.append(c if c else "a:" + a["article_id"])
    from collections import Counter
    cnt = Counter(comp)
    comp = [c if cnt[c] > 1 else "a:" + a["article_id"] for c, a in zip(comp, a2)]
    g = np.unique(np.array(comp), return_inverse=True)[1]
    m = Cox(Ti, Ei, X, strata)
    b = m.fit()
    Hinv = np.linalg.inv(-m.H)
    W = m.score_resid(b)
    G = np.zeros((g.max() + 1, X.shape[1])); np.add.at(G, g, W)
    V = Hinv @ (G.T @ G) @ Hinv
    se, se_m = math.sqrt(V[0, 0]), math.sqrt(Hinv[0, 0])
    return dict(HR=math.exp(b[0]), lo=math.exp(b[0] - 1.959964 * se), hi=math.exp(b[0] + 1.959964 * se),
                se=se, se_model=se_m, lo_model=math.exp(b[0] - 1.959964 * se_m), hi_model=math.exp(b[0] + 1.959964 * se_m),
                ev_exp=int((x0 * Ei).sum()), ev=int(Ei.sum()), ncov=X.shape[1], maxscore=float(np.abs(m.U).max()),
                clusters=int(g.max() + 1))

def exact_rr(arts, ex, T, E, expcol="exp050"):
    by = defaultdict(lambda: [0.0, 0, 0.0, 0])   # exposed time, exposed events, unexposed time, unexposed events
    for a, t, e in zip(arts, T, E):
        s = a["venue"] + "_" + a["pub_date"][:4]
        x = int(ex.get(a["article_id"], {}).get(expcol, 0) or 0)
        k = 0 if x else 2
        by[s][k] += t; by[s][k + 1] += e
    O = sum(v[1] for v in by.values())
    Ex = sum(v[0] * v[3] / v[2] for v in by.values() if v[0] > 0 and v[2] > 0)
    f_lo = lambda mu: stats.poisson.sf(O, mu) + 0.5 * stats.poisson.pmf(O, mu) - 0.025
    f_hi = lambda mu: stats.poisson.cdf(O - 1, mu) + 0.5 * stats.poisson.pmf(O, mu) - 0.025 if O > 0 else 0.5 * stats.poisson.pmf(0, mu) - 0.025
    lo = optimize.brentq(f_lo, 1e-9, 200) if O > 0 else 0.0
    hi = optimize.brentq(f_hi, 1e-9, 200)
    return dict(O=O, E=Ex, RR=O / Ex, lo=lo / Ex, hi=hi / Ex)

def verdict(h, lo, hi):
    return "Supported" if h >= 3 and lo > 1 else ("Refuted" if hi < 3 else "Inconclusive")

def show(name, r):
    print(f"{name:55s} HR {r['HR']:.3f} ({r['lo']:.2f} to {r['hi']:.2f}) model-SE CI ({r['lo_model']:.2f} to {r['hi_model']:.2f}) "
          f"ev {r['ev_exp']}/{r['ev']} -> {verdict(r['HR'], r['lo'], r['hi'])}")

if __name__ == "__main__":
    arts, ex, out = load()
    T = np.array([float(out[a["article_id"]]["t_primary"]) for a in arts])
    E = np.array([int(out[a["article_id"]]["e_primary"]) for a in arts], dtype=float)
    res = {}
    r = fit_h1(arts, ex, T, E); show("primary (own code, study's drop rule)", r); res["primary"] = r
    print("  clusters", r["clusters"], "ncov", r["ncov"], "max|score|", r["maxscore"])
    rr = exact_rr(arts, ex, T, E); print("exact conditional RR", rr); res["exact"] = rr
    r = fit_h1(arts, ex, T, E, countries=False); show("no country adjustment", r); res["no_country"] = r
    # outcome-definition sensitivities from the reviewer's notice classification
    rows = {x["doi"]: x for x in json.load(open(D / "review_notes/outcome_rederive.json"))}
    def alt(rule):
        T2, E2 = T.copy(), E.copy()
        for i, a in enumerate(arts):
            x = rows.get(a["article_id"].lower())
            if x and x["qualifies"] and rule(x):
                E2[i] = 0   # becomes a competing event: censored at the same date
        return T2, E2
    for nm, rule in (("A: notice mentions peer review/reviewer -> competing", lambda x: x["cls"] == "review_text"),
                     ("B: A + 'manipulation of the publication process' -> competing", lambda x: x["cls"] != "other")):
        T2, E2 = alt(rule)
        r = fit_h1(arts, ex, T2, E2); show(nm, r); res[nm] = r
        print("   exact", {k: round(v, 3) for k, v in exact_rr(arts, ex, T2, E2).items()})
    # leave one exposed event out (event -> censored at that date)
    idx_ev = [i for i, a in enumerate(arts) if E[i] == 1 and int(ex.get(a["article_id"], {}).get("exp050", 0) or 0)]
    loo = []
    for i in idx_ev:
        E2 = E.copy(); E2[i] = 0
        r = fit_h1(arts, ex, T, E2); loo.append((r["HR"], r["lo"], r["hi"], verdict(r["HR"], r["lo"], r["hi"])))
    print("leave-one-exposed-event-out:", [(round(h, 2), round(l, 2), round(u, 2), v) for h, l, u, v in loo])
    res["loo"] = loo
    # drop the largest component (all its PLOS articles), and drop each event's component in turn
    comp_of = {a["article_id"]: ex.get(a["article_id"], {}).get("component", "") for a in arts}
    from collections import Counter
    plos_comp = Counter(comp_of[a["article_id"]] for a in arts if int(ex.get(a["article_id"], {}).get("exp050", 0) or 0))
    big = plos_comp.most_common(1)[0]
    keep = np.array([i for i, a in enumerate(arts) if comp_of[a["article_id"]] != big[0]])
    r = fit_h1(arts, ex, T, E, rows=keep); show(f"drop largest component ({big[1]} exposed PLOS articles)", r); res["drop_big"] = r
    evcomps = sorted({comp_of[arts[i]["article_id"]] for i in idx_ev})
    for c in evcomps:
        keep = np.array([i for i, a in enumerate(arts) if comp_of[a["article_id"]] != c])
        r = fit_h1(arts, ex, T, E, rows=keep)
        print(f"  drop an event component (size {plos_comp[c]} exposed PLOS): HR {r['HR']:.2f} ({r['lo']:.2f}-{r['hi']:.2f}) {verdict(r['HR'], r['lo'], r['hi'])}")
    json.dump(res, open(RUN / "review/reviewer_checks/cox_refit.json", "w"), indent=1, default=str)
