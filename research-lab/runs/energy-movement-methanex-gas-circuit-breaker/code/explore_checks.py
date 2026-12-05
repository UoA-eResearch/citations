"""Exploratory checks quoted in report.md (D3, after the results).

1. The share of the H1 window's sum of squared day-to-day changes in Methanex offtake carried by the largest four days.
2. An independent least-squares re-fit of every pass-through estimate: plain numpy normal equations, with day-of-week
   dummies built by hand and no pandas design code from lib.py.

  venv/bin/python -I code/explore_checks.py   -> results/tables/explore_checks.json
"""
import csv
import datetime as dt
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(RUN / "data" / "panel.csv")))
d = {dt.date.fromisoformat(r["date"][:10]): (float(r["M"]), float(r["G"]), float(r["F"])) for r in rows}
A = json.loads((RUN / "results" / "tables" / "analysis.json").read_text())


def fit(s, e):
    X, y, t = [], [], s
    while t <= e:
        p = t - dt.timedelta(days=1)
        if p in d:
            X.append([1.0, d[t][0] - d[p][0], d[t][2] - d[p][2]] + [1.0 if t.weekday() == k else 0.0 for k in range(1, 7)])
            y.append(d[t][1] - d[p][1])
        t += dt.timedelta(days=1)
    X, y = np.array(X), np.array(y)
    return float(-np.linalg.solve(X.T @ X, X.T @ y)[1])


refits = {"H1": dict(independent=fit(dt.date(2024, 7, 1), dt.date(2024, 10, 31)), lib=A["H1"]["beta"])}
for e in A["H2"]["episodes"]:
    refits[e["label"]] = dict(independent=fit(dt.date.fromisoformat(e["start"]), dt.date.fromisoformat(e["end"])), lib=e["beta"])
for v in refits.values():
    v["agree_6dp"] = round(v["independent"], 6) == round(v["lib"], 6)
dm = []
t = dt.date(2024, 7, 1)
while t <= dt.date(2024, 10, 31):
    p = t - dt.timedelta(days=1)
    dm.append((str(t), d[t][0] - d[p][0], d[t][1] - d[p][1]))
    t += dt.timedelta(days=1)
sq = sorted(dm, key=lambda r: -abs(r[1]))
top4 = sum(r[1] ** 2 for r in sq[:4]) / sum(r[1] ** 2 for r in dm)
out = dict(h1_top4_dM_days=[dict(date=r[0], dM=round(r[1], 3), dG=round(r[2], 3)) for r in sq[:4]],
           h1_top4_share_of_sum_dM_sq=top4, refits=refits)
(RUN / "results" / "tables" / "explore_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
