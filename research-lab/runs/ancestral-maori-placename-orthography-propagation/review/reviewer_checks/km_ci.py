"""Reviewer check 5: day-180 adoption among names not exact at day -1, two risk sets, with Wilson and
25 km cell-bootstrap CIs (no censoring before day 180 in cohort R, so KM by day 180 = events/n).
Run: venv/bin/python -I review/reviewer_checks/km_ci.py"""
import csv, json, math, sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from recompute import TAB, SNAP, load, name_state, eod_utc11, boot
cell = {r["name_id"]: r["cell"] for r in csv.DictReader(open(TAB / "name_states.csv", encoding="utf-8"))}
els_of = defaultdict(list)
for m in csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")):
    els_of[m["name_id"]].append((m["osm_type"], int(m["osm_id"])))
H = {k: load(*k) for v in els_of.values() for k in v}
lab, full = [], []
min_follow = 10**6
for r in csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")):
    if r["cohort"] != "R" or not els_of.get(r["name_id"]):
        continue
    d0 = date.fromisoformat(r["notice_date"]); els = els_of[r["name_id"]]
    min_follow = min(min_follow, (SNAP - d0).days)
    sm1 = name_state(els, H, r["name"], eod_utc11(d0 - timedelta(days=1)))[0]
    if sm1 == "exact":
        continue
    ev = 0
    for t in sorted({v["t"] for k in els for v in H[k] if eod_utc11(d0 - timedelta(days=1)) < v["t"] <= eod_utc11(d0 + timedelta(days=180))}):
        if name_state(els, H, r["name"], t)[0] == "exact":
            ev = 1; break
    full.append((cell[r["name_id"]], ev))
    if sm1 == "not":
        lab.append((cell[r["name_id"]], ev))
def wil(k, n, z=1.959964):
    p = k / n; c = (p + z*z/(2*n)) / (1 + z*z/n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return [round(c-h, 4), round(c+h, 4)]
out = {"min_followup_days_R": min_follow}
for nm, u in (("lab_riskset_element_exists_at_m1", lab), ("plan_riskset_all_not_exact_at_m1", full)):
    k = sum(v for _, v in u); n = len(u)
    out[nm] = dict(n=n, adopted_by_180=k, share=round(k/n, 4), wilson=wil(k, n), cell_boot=boot(u))
(Path(__file__).parent / "km_ci.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
