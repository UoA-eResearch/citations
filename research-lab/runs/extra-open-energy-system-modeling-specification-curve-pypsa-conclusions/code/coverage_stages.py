"""G2 coverage accounting (METHODS.md G2) for the specification grid, from the scheduler log and the analysis tables.

  coverage_stages.py   (any Python with pandas) -> results/tables/coverage.json

Stages:
- builds: one network build per cell (weather year x cost year). A build that failed and was rebuilt after a logged
  deviation (D2: 2024 load; D4: 2009 load) counts as ok, because the rebuilt network is the one analysed.
- solves: one solve per planned run (15 per cell). A run whose analysed network came from the preregistered
  numeric-focus retry (plan.md section 0: looser feasibility and optimality tolerances) is recorded as a planned
  fallback with that reason (D6, after review), and the runs are named in the report.
- claim cells: one unit per cell x decision claim; a unit is dropped if any run it needs did not solve.
"""
import json
import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

ev = [json.loads(line) for line in open(RUN / "results/grid_log.jsonl")]
runs = pd.read_csv(RUN / "results/tables/runs.csv")
claims = pd.read_csv(RUN / "results/tables/claims.csv")
OUT = RUN / "results/tables/coverage.json"

cells = sorted({(e["year"], e["horizon"]) for e in ev if e["event"] in ("build_done", "build_adopted")})
cov = Coverage("builds", OUT)
for y, h in [(y, h) for y in range(2009, 2025) for h in (2030, 2040, 2050)
             if (y, h) in cells or any(e["event"] == "build_failed" and (e["year"], e["horizon"]) == (y, h) for e in ev)]:
    cov.attempt(f"w{y}_h{h}")
    if (y, h) in cells:
        cov.ok(f"w{y}_h{h}")
    else:
        cov.drop(f"w{y}_h{h}", "build failed, never rebuilt")
cov.save()

# the attempt that produced each analysed network: the last successful solve of each run (earlier attempts of the
# 2013/2030 runs were discarded under D1)
final = {}
for e in ev:
    if e["event"] == "solve_done" and e.get("solved"):
        final[(e["year"], e["variant"], e["horizon"])] = e.get("attempt", 1)
retries = sorted(k for k, a in final.items() if a > 1)
RETRY = "numeric-focus retry (planned, plan.md section 0)"

cov = Coverage("solves", OUT, allowed=(RETRY,))
solved = {(r.year, r.variant, r.horizon) for r in runs.itertuples()}
planned = {(int(p.stem.split("-")[0][1:]), p.stem.split("-", 1)[1].rsplit("_h", 1)[0], int(p.stem.rsplit("_h", 1)[1]))
           for p in (RUN / "configs").glob("w*-*_h*.yaml")}
for u in sorted(planned):
    cov.attempt(u)
    if u in solved and u in retries:
        cov.fallback(u, RETRY)
    elif u in solved:
        cov.ok(u)
    else:
        cov.drop(u, "not solved by the stopping time")
cov.save()

cov = Coverage("claim cells", OUT)
for c in ["C1", "C6", "C3", "C4", "C2"]:
    for y, h in sorted(cells):
        unit = (c, y, h)
        cov.attempt(unit)
        row = claims[(claims.claim == c) & (claims.year == y) & (claims.horizon == h)]
        if len(row):
            cov.ok(unit)
        else:
            cov.drop(unit, "a run the claim needs did not solve")
cov.save()

print("analysed solves that needed the numeric-focus retry:", len(retries), retries)
