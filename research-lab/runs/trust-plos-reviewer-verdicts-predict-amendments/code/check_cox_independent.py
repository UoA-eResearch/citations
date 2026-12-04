"""Independent re-implementation of the primary model (G3/G4): exposure and design rebuilt from data/analysis.csv
without cox_analysis.py, and a hand-written stratified Breslow Cox fit by Newton-Raphson (numpy only).

  venv/bin/python -I code/check_cox_independent.py   -> results/tables/cox_independent_check.json
"""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
ALIAS = {"usa": "United States of America", "united states": "United States of America", "us": "United States of America",
         "u.s.a.": "United States of America", "uk": "United Kingdom", "england": "United Kingdom", "scotland": "United Kingdom",
         "wales": "United Kingdom", "p.r. china": "China", "people's republic of china": "China", "pr china": "China",
         "p. r. china": "China", "the netherlands": "Netherlands", "korea": "Republic of Korea", "south korea": "Republic of Korea"}

rows = [r for r in csv.DictReader(open(RUN / "data" / "analysis.csv")) if int(r["final_round"]) >= 0]
n = len(rows)


def objects(r):
    a1 = [p.split(":", 1)[1] for p in r["final_q1"].split("|") if ":" in p]
    a2 = [p.split(":", 1)[1] for p in r["final_q2"].split("|") if ":" in p]
    return int(any(a in ("No", "Partly") for a in a1) or any(a == "No" for a in a2))


expo = np.array([objects(r) for r in rows], float)
assert (expo == np.array([int(r["exposure"]) for r in rows])).all()
cty = [ALIAS.get(r["country"].strip().lower(), r["country"].strip()) for r in rows]
top = [c for c, _ in Counter(c for c in cty if c).most_common(15)]
subs = Counter(s for r in rows for s in set(r["subjects"].split("|")) if s)
keep = sorted(s for s, k in subs.items() if k >= 0.01 * n)
cols, X = ["exposure"], [expo]
for c in top:
    cols.append("cty_" + c); X.append(np.array([x == c for x in cty], float))
for k in (2, 3):
    cols.append(f"rounds_{k}"); X.append(np.array([min(int(r["n_rounds_q"]), 3) == k for r in rows], float))
    cols.append(f"rev_{k}"); X.append(np.array([min(int(r["final_n_reviewers"]), 3) == k for r in rows], float))
cols.append("log_authors"); X.append(np.log(np.maximum([int(r["n_authors"]) for r in rows], 1)))
from datetime import date
days = []
for r in rows:
    try:
        d = (date.fromisoformat(r["accepted"]) - date.fromisoformat(r["received"])).days
        days.append(d if d >= 0 else None)
    except ValueError:
        days.append(None)
med = float(np.median([math.log1p(d) for d in days if d is not None]))
cols.append("log_review_days"); X.append(np.array([math.log1p(d) if d is not None else med for d in days]))
cols.append("rev_missing"); X.append(np.array([d is None for d in days], float))
for s in keep:
    cols.append("subj_" + s); X.append(np.array([s in r["subjects"].split("|") for r in rows], float))
X = np.column_stack(X)
X = X[:, X.std(0) > 0]
t = np.array([float(r["t_primary"]) for r in rows]); e = np.array([int(r["e_primary"]) for r in rows])
strata = defaultdict(list)
for i, r in enumerate(rows):
    strata[(r["journal"], r["pub_date"][:4])].append(i)


def loglik_grad_hess(b):
    ll, g, H = 0.0, np.zeros(len(b)), np.zeros((len(b), len(b)))
    for idx in strata.values():
        idx = np.array(idx)
        ts, es, xs = t[idx], e[idx], X[idx]
        o = np.argsort(-ts, kind="stable")      # descending time: cumulative sums give risk sets
        ts, es, xs = ts[o], es[o], xs[o]
        eta = xs @ b; w = np.exp(eta)
        S0 = np.cumsum(w); S1 = np.cumsum(w[:, None] * xs, 0)
        S2 = np.cumsum(w[:, None, None] * xs[:, :, None] * xs[:, None, :], 0)
        for u in np.unique(ts[es == 1]):
            last = np.nonzero(ts >= u)[0].max()   # risk set = all with time >= u
            d = (ts == u) & (es == 1)
            nd = d.sum()
            ll += eta[d].sum() - nd * math.log(S0[last])
            m = S1[last] / S0[last]
            g += xs[d].sum(0) - nd * m
            H -= nd * (S2[last] / S0[last] - np.outer(m, m))
    return ll, g, H


b = np.zeros(X.shape[1])
for it in range(30):
    ll, g, H = loglik_grad_hess(b)
    step = np.linalg.solve(H, g)
    b = b - step
    if np.abs(step).max() < 1e-9:
        break
ll, g, H = loglik_grad_hess(b)
se = np.sqrt(np.diag(np.linalg.inv(-H)))
hr = math.exp(b[0]); lo = math.exp(b[0] - 1.959964 * se[0]); hi = math.exp(b[0] + 1.959964 * se[0])
stats = json.load(open(RUN / "results" / "tables" / "cox_results.json"))["H1_primary"]["exposure"]
out = dict(columns=int(X.shape[1]), iterations=it + 1, HR=hr, lo=lo, hi=hi,
           statsmodels=dict(HR=stats["HR"], lo=stats["lo"], hi=stats["hi"]),
           abs_diff_log_hr=abs(b[0] - stats["log_hr"]), abs_diff_se=abs(se[0] - stats["se"]))
(RUN / "results" / "tables" / "cox_independent_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
