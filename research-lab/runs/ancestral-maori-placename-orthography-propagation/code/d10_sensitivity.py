"""D10 (post-result, prompted by the independent review): the lab's own implementation of the denominator and
Kaplan-Meier risk-set sensitivities, and the stream split. Reads results/tables/name_states.csv; aggregates only.

  venv/bin/python -I code/d10_sensitivity.py   -> results/tables/d10_sensitivity.json

Uses analyse.py's cell bootstrap (25 km NZTM cells, 2,000 replicates) with the same seed for every statistic.
- primary: the plan's H1 (names with a matched element existing at day 180), reproduced;
- A: plus names whose matched elements all appeared after day 180, counted as not exact at day 180;
- A_all: plus the names the matcher never linked (every R name in the denominator);
- KM_plan: S2 as the plan words it: every matched R name not exact at day -1 (absent counts as not exact); no R name
  is censored before day 180, so adoption by day 180 is a plain share;
- KM_lab: the risk set the code used (an element existing at day -1, not exact).
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
rows = [r for r in csv.DictReader(open(RUN / "results" / "tables" / "name_states.csv")) if r["cohort"] == "R"]
matched = [r for r in rows if r["d180_state"] or r["snap_state"]]


def stat(units, label):
    rng = np.random.default_rng(A.SEED)
    k = sum(v for _, v in units); n = len(units)
    lo, hi, ncl = A.boot_share(units, rng)
    wl, wh = A.wilson(k, n)
    return dict(label=label, k=k, n=n, share=k / n, lo=lo, hi=hi, cells=ncl, wilson=[wl, wh], verdict=A.verdict(lo, hi))


out = {"R_names": len(rows), "matched": len(matched)}
den = [r for r in rows if r["d180_state"]]
out["primary"] = stat([(r["cell"], int(r["d180_state"] == "exact")) for r in den], "plan H1")
late = [r for r in rows if not r["d180_state"] and r["snap_state"]]
out["late_names"] = dict(n=len(late), feat_types=dict(Counter(r["feat_type"] for r in late)),
                         exact_at_snapshot=sum(r["snap_state"] == "exact" for r in late))
out["A"] = stat([(r["cell"], int(r["d180_state"] == "exact")) for r in den + late], "plus late-mapped names")
out["A_all"] = stat([(r["cell"], int(r["d180_state"] == "exact")) for r in rows], "every R name")
km_plan = [r for r in matched if r["m1_state"] != "exact"]
out["KM_plan"] = stat([(r["cell"], int(r["d180_state"] == "exact")) for r in km_plan], "S2 risk set as planned")
km_lab = [r for r in rows if r["m1_state"] == "not"]
out["KM_lab"] = stat([(r["cell"], int(r["d180_state"] == "exact")) for r in km_lab], "S2 risk set as coded")
out["KM_lab_check_vs_km_days"] = sum(1 for r in km_lab if r["km_event"] == "1" and int(r["km_days"]) <= 180)
st = [r for r in den if r["feat_type"] == "Stream"]; ot = [r for r in den if r["feat_type"] != "Stream"]
out["stream_split"] = dict(streams=[sum(r["d180_state"] == "exact" for r in st), len(st)],
                           other=[sum(r["d180_state"] == "exact" for r in ot), len(ot)])
wf = [r for r in den if r["group"] == "water-flow"]; nwf = [r for r in den if r["group"] != "water-flow"]
out["water_flow_split"] = dict(water_flow=[sum(r["d180_state"] == "exact" for r in wf), len(wf)],
                               other_groups=[sum(r["d180_state"] == "exact" for r in nwf), len(nwf)],
                               water_flow_types=dict(Counter(r["feat_type"] for r in wf)))
# G2 (finding 9): add the two stages coverage.json lacked; recorded in D10. Other stages are left as generated.
els = {(r["osm_type"], r["osm_id"]) for r in csv.DictReader(open(RUN / "results" / "tables" / "cohort_matches.csv"))}
have = {f.stem for f in (RUN / "data" / "raw" / "history").glob("*.json")}
missing = [e for e in els if f"{e[0]}{e[1]}" not in have]
errs = [l for l in open(RUN / "data" / "raw" / "history" / "errors.tsv") if l.strip()]
cov_p = RUN / "results" / "tables" / "coverage.json"; cov = json.loads(cov_p.read_text())
cov["element_histories"] = dict(attempted=len(els), ok=len(els) - len(missing), fallback=0, dropped=len(missing),
                                unresolved=len(errs), fallback_reasons={},
                                drop_reasons=({"history file missing": len(missing)} if missing else {}))
cov["h1_denominator_R"] = dict(attempted=len(matched), ok=len(den), fallback=0, dropped=len(late), unresolved=0,
                               fallback_reasons={}, drop_reasons={"no matched element existing at day 180 (plan's denominator; D10)": len(late)})
cov_p.write_text(json.dumps(cov, indent=1))
out["coverage_added"] = {k: cov[k] for k in ("element_histories", "h1_denominator_R")}
# D11 (after the confirmation pass): streams alone, and the largest changeset's names by feature type. Reads the
# git-ignored data/name_states_full.csv (changeset ids); writes counts only, never an id.
full = [r for r in csv.DictReader(open(RUN / "data" / "name_states_full.csv", encoding="utf-8")) if r["cohort"] == "R"]
ev = [r for r in full if r.get("km_event") == "1" and int(r["km_days"]) <= 180]
top = Counter(c for r in ev for c in r["exact_changesets"].split(";") if c).most_common(1)[0][0]
in_top = [r for r in ev if top in r["exact_changesets"].split(";")]
out["largest_changeset_names_by_feat_type"] = dict(Counter(r["feat_type"] for r in in_top))
out["largest_changeset_names_by_group"] = dict(Counter(r["group"] for r in in_top))
out["stream_only"] = {lab: [sum(r[f"{lab}_state"] == "exact" for r in rows if r["feat_type"] == "Stream" and r[f"{lab}_state"]),
                            sum(1 for r in rows if r["feat_type"] == "Stream" and r[f"{lab}_state"])]
                      for lab in ("m1", "d30", "d90", "d180", "snap")}
(RUN / "results" / "tables" / "d10_sensitivity.json").write_text(json.dumps(out, indent=1))
for k in ("primary", "A", "A_all", "KM_plan", "KM_lab"):
    s = out[k]; print(f"{k:8s} {s['k']}/{s['n']} = {s['share']:.3f} ({s['lo']:.3f} to {s['hi']:.3f}) {s['verdict']}")
print("late", out["late_names"], "stream split", out["stream_split"], "KM_lab events<=180", out["KM_lab_check_vs_km_days"])
