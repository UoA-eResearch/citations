"""Reviewer check 2: the names whose matched elements did not exist at day 180, and the KM risk set.

Run from the run folder:  venv/bin/python -I review/reviewer_checks/late_and_km.py
Writes review/reviewer_checks/late_and_km.json (counts only; no user names or changeset ids).
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recompute import TAB, SNAP, load, at, cls, eod_utc11, name_state  # reviewer's own functions

OUT = Path(__file__).resolve().parent / "late_and_km.json"
STREAM = ("stream", "river", "creek", "canal", "drain", "waterfall", "rapid")


def km(te, horizon):
    te = sorted(te)
    n = len(te)
    s = 1.0
    i = 0
    res = None
    while i < len(te):
        t = te[i][0]
        grp = [x for x in te if x[0] == t]
        d = sum(e for _, e in grp)
        if d:
            s *= 1 - d / n
        if t <= horizon:
            res = 1 - s
        n -= len(grp)
        i += len(grp)
    return res


def main():
    cohort = [r for r in csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")) if r["cohort"] == "R"]
    els_of = defaultdict(list)
    for m in csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")):
        els_of[m["name_id"]].append((m["osm_type"], int(m["osm_id"])))
    H = {k: load(*k) for v in els_of.values() for k in v}
    out = {}
    late_v1 = Counter()
    late_cs = set()
    late_months = Counter()
    late_els = 0
    te_lab, te_all = [], []
    stream_adopt = Counter()
    for r in cohort:
        els = els_of.get(r["name_id"], [])
        if not els:
            continue
        d0 = date.fromisoformat(r["notice_date"])
        is_stream = any(w in r["feat_type"].lower() for w in STREAM)
        st180, _ = name_state(els, H, r["name"], eod_utc11(d0 + timedelta(days=180)))
        stm1, _ = name_state(els, H, r["name"], eod_utc11(d0 - timedelta(days=1)))
        if st180 is None:
            for k in els:
                v1 = H[k][0]
                late_els += 1
                late_v1[cls(v1["name"], r["name"])] += 1
                late_cs.add(v1["cs"])
                late_months[v1["t"].strftime("%Y-%m")] += 1
        # first exact time after day -1 (event times = version timestamps)
        if stm1 == "exact":
            continue
        t_m1 = eod_utc11(d0 - timedelta(days=1))
        times = sorted({v["t"] for k in els for v in H[k] if v["t"] > t_m1 and v["t"] <= eod_utc11(SNAP)})
        first = None
        for t in times:
            if name_state(els, H, r["name"], t)[0] == "exact":
                first = t
                break
        # day count in NZ days: ceil relative to the end-of-day boundary
        if first:
            dd = (first - t_m1).total_seconds() / 86400.0
            day = int(dd) if dd == int(dd) else int(dd) + 0  # days elapsed since end of day -1 (0 = on day 0)
            ev = (day, 1)
        else:
            ev = ((SNAP - d0).days, 0)
        te_all.append(ev)
        if stm1 == "not":
            te_lab.append(ev)
        if is_stream and first:
            stream_adopt["after_d180" if ev[0] > 180 else "by_d180"] += 1
    out["late_names_elements"] = late_els
    out["late_elements_v1_name_class"] = dict(late_v1)
    out["late_elements_distinct_creating_changesets"] = len(late_cs)
    out["late_elements_created_by_month"] = dict(sorted(late_months.items()))
    out["KM_lab_risk_set"] = dict(n=len(te_lab), events=sum(e for _, e in te_lab), adopted_by_180=km(te_lab, 180))
    out["KM_all_not_exact_at_m1_incl_no_element"] = dict(n=len(te_all), events=sum(e for _, e in te_all),
                                                         adopted_by_180=km(te_all, 180))
    out["stream_names_adopted_to_snapshot"] = dict(stream_adopt)
    OUT.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
