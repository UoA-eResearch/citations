"""Reviewer hand traces: print each selected name's matched elements and their name-tag versions.

Run from the run folder:  venv/bin/python -I review/reviewer_checks/hand_traces.py > review/reviewer_checks/hand_traces.txt
Prints timestamps, versions and name tags only (no user names, no changeset ids).
Also prints the 'other'-class elements at day 180 and the per-group element classes at day 180.
"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recompute import TAB, load, at, cls, eod_utc11, name_state  # reviewer's own functions

STREAM = ("stream", "river", "creek", "canal", "drain", "waterfall", "rapid")


def main():
    cohort = {r["name_id"]: r for r in csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8"))}
    els_of = defaultdict(list)
    for m in csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")):
        els_of[m["name_id"]].append((m["osm_type"], int(m["osm_id"]), m["route"]))
    H = {}
    for v in els_of.values():
        for t, i, _ in v:
            H[(t, i)] = load(t, i)
    R = [r for r in cohort.values() if r["cohort"] == "R"]

    def st(r, d):
        return name_state([(t, i) for t, i, _ in els_of[r["name_id"]]], H, r["name"], eod_utc11(d))

    picks = {}
    for r in R:
        d0 = date.fromisoformat(r["notice_date"])
        s180, c180 = st(r, d0 + timedelta(days=180))
        sm1, _ = st(r, d0 - timedelta(days=1))
        isst = any(w in r["feat_type"].lower() for w in STREAM)
        n = len(els_of[r["name_id"]])
        if isst and n >= 4 and s180 == "not" and "multi-stream-not" not in picks:
            picks["multi-stream-not"] = r
        if isst and n >= 2 and s180 == "exact" and "multi-stream-exact" not in picks:
            picks["multi-stream-exact"] = r
        if isst and n >= 2 and s180 == "exact" and c180.count("exact") * 2 == len(c180) and "half-rule" not in picks:
            picks["half-rule"] = r
        if isst and n > 0 and s180 is None and "late-stream" not in picks:
            picks["late-stream"] = r
        if not isst and sm1 == "not" and s180 == "exact" and "relief-adopted" not in picks and "Hill" in r["feat_type"]:
            picks["relief-adopted"] = r
        if s180 == "not" and not isst and "nonstream-not" not in picks:
            picks["nonstream-not"] = r
    for lab, r in picks.items():
        d0 = date.fromisoformat(r["notice_date"])
        print(f"== {lab}: {r['name']} ({r['feat_type']}, name_id {r['name_id']}, notice {r['notice']} {d0}, "
              f"day180 {d0 + timedelta(days=180)} end {eod_utc11(d0 + timedelta(days=180)).isoformat()})")
        for t, i, route in els_of[r["name_id"]]:
            print(f"  {t}{i} [{route}]")
            for v in H[(t, i)]:
                print(f"     v{v['v']} {v['t'].isoformat()} visible={v['vis']} name={v['name']!r} -> {cls(v['name'], r['name'])}")
        for tag, d in (("m1", d0 - timedelta(days=1)), ("d30", d0 + timedelta(days=30)), ("d180", d0 + timedelta(days=180))):
            print(f"  state {tag}: {st(r, d)}")
    print("\n== 'other'-class elements at day 180 (R, denominator names)")
    grp = defaultdict(Counter)
    for r in R:
        d0 = date.fromisoformat(r["notice_date"])
        when = eod_utc11(d0 + timedelta(days=180))
        isst = any(w in r["feat_type"].lower() for w in STREAM)
        for t, i, _ in els_of[r["name_id"]]:
            s = at(H[(t, i)], when)
            if s is None:
                continue
            c = cls(s["name"], r["name"])
            grp["streams" if isst else "other features"][c] += 1
            if c == "other":
                print(f"  ref={r['name']!r} osm={s['name']!r} ({r['feat_type']})")
    print("\n== element classes at day 180 by group:", {k: dict(v) for k, v in grp.items()})


if __name__ == "__main__":
    main()
