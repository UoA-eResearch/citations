"""Reviewer check 3: D3/D4 effects, route wording, S6/E2 counts (counts only), stream adoption wording.

Run from the run folder:  venv/bin/python -I review/reviewer_checks/checks3.py
Writes review/reviewer_checks/checks3.json. No user names or changeset ids are written.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recompute import TAB, RUN, load, name_state, eod_utc11  # reviewer's own functions

OUT = Path(__file__).resolve().parent / "checks3.json"
STREAM = ("stream", "river", "creek", "canal", "drain", "waterfall", "rapid")


def p180(cohort, matches):
    els_of = defaultdict(list)
    for m in matches:
        els_of[m["name_id"]].append((m["osm_type"], int(m["osm_id"])))
    H = {}
    n = k = 0
    for r in cohort:
        if r["cohort"] != "R":
            continue
        els = els_of.get(r["name_id"], [])
        for e in els:
            if e not in H:
                H[e] = load(*e)
        st, _ = name_state(els, H, r["name"], eod_utc11(date.fromisoformat(r["notice_date"]) + timedelta(days=180)))
        if st:
            n += 1
            k += st == "exact"
    return dict(n=n, exact=k, p180=round(k / n, 4))


def main():
    out = {}
    cohort = list(csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")))
    m2 = list(csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")))
    m1 = list(csv.DictReader(open(RUN / "data" / "cohort_matches_v1.csv", encoding="utf-8")))
    k2 = {(m["name_id"], m["osm_type"], m["osm_id"]) for m in m2}
    k1 = {(m["name_id"], m["osm_type"], m["osm_id"]) for m in m1}
    out["D4_removed_rows"] = len(k1 - k2)
    out["D4_added_rows"] = len(k2 - k1)
    out["D4_removed_names_cohort"] = Counter(next(r["cohort"] for r in cohort if r["name_id"] == n) for n, _, _ in k1 - k2)
    out["P180_with_v1_matches"] = p180(cohort, m1)
    out["P180_with_final_matches"] = p180(cohort, m2)
    # D3 diagnosis on the pilot: ref:linz:place_id vs name_id / feat_id, distances
    cand = {}
    for line in open(RUN / "data" / "osm_candidates.jsonl", encoding="utf-8"):
        e = json.loads(line)
        ref = e["tags"].get("ref:linz:place_id")
        if ref:
            cand.setdefault(ref.strip(), []).append(e)
    from recompute import N  # noqa: F401
    import math

    def km(a, b, c, d):
        p = math.pi / 180
        x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
        return 12742 * math.asin(math.sqrt(x))

    for setname, path in (("pilot", TAB / "pilot_names.csv"), ("cohort", TAB / "cohort.csv")):
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        res = Counter()
        for r in rows:
            lat, lon = float(r["lat"]), float(r["lon"])
            for key in ("name_id", "feat_id"):
                for e in cand.get(r[key], []):
                    if not e["pts"]:
                        continue
                    d = min(km(lat, lon, p[0], p[1]) for p in e["pts"])
                    res[f"{key}_{'le50km' if d <= 50 else 'gt50km'}"] += 1
        out[f"D3_ref_hits_{setname}"] = dict(res)
    # routes: names whose only route is name+place
    routes = defaultdict(set)
    for m in m2:
        routes[m["name_id"]].add(m["route"])
    ns = {r["name_id"]: r for r in csv.DictReader(open(TAB / "name_states.csv", encoding="utf-8"))}
    den = [n for n, r in ns.items() if r["cohort"] == "R" and r["d180_state"]]
    only_np = [n for n in den if routes[n] == {"name+place"}]
    out["names_route_only_name_place_d180"] = dict(n=len(only_np), exact=sum(ns[n]["d180_state"] == "exact" for n in only_np))
    out["names_route_includes_name_place_d180"] = dict(
        n=sum("name+place" in routes[n] for n in den),
        exact=sum("name+place" in routes[n] and ns[n]["d180_state"] == "exact" for n in den))
    # S6 / E2 from name_states_full (counts only)
    full = list(csv.DictReader(open(RUN / "data" / "name_states_full.csv", encoding="utf-8")))
    R = [r for r in full if r["cohort"] == "R"]
    ev = [r for r in R if r.get("km_event") == "1" and int(r["km_days"]) <= 180]
    cs = Counter(c for r in ev for c in r["exact_changesets"].split(";") if c)
    top = cs.most_common(1)[0][0]
    out["S6_adopted_by_180"] = len(ev)
    out["S6_changesets"] = len(cs)
    out["S6_users"] = len({u for r in ev for u in r["exact_users"].split(";") if u})
    out["S6_top_changeset_names"] = cs[top]
    out["S6_names_with_more_than_one_changeset"] = sum(1 for r in ev if len([c for c in r["exact_changesets"].split(";") if c]) > 1)
    topnames = [r for r in ev if top in r["exact_changesets"].split(";")]
    out["E2_top_by_group"] = dict(Counter(r["group"] for r in topnames))
    out["E2_top_by_notice"] = dict(Counter(r["notice"] for r in topnames))
    d180ex = [r for r in R if r["d180_state"] == "exact"]
    out["E2_exact_d180_not_top"] = sum(1 for r in d180ex if top not in r.get("exact_changesets", "").split(";"))
    out["E2_exact_d180_not_top_already_exact_m1"] = sum(1 for r in d180ex if r["m1_state"] == "exact")
    out["E2_share_excluding_top_names"] = dict(n=sum(1 for r in R if r["d180_state"] and top not in r.get("exact_changesets", "").split(";")),
                                               exact=out["E2_exact_d180_not_top"])
    # stream adoption wording (lab risk set: element existing and not exact at day -1)
    st = [r for r in R if any(w in r["feat_type"].lower() for w in STREAM)]
    lab_set = [r for r in st if r["m1_state"] == "not"]
    out["streams_lab_riskset"] = dict(n=len(lab_set), adopted=sum(r["km_event"] == "1" for r in lab_set),
                                      adopted_after_180=sum(r["km_event"] == "1" and int(r["km_days"]) > 180 for r in lab_set))
    out["streams_no_element_at_m1"] = sum(1 for r in st if not r["m1_state"] and int(r["n_elements"]) > 0)
    # changesets behind stream adoptions after day 180 (lab definition)
    late_cs = {c for r in lab_set if r["km_event"] == "1" and int(r["km_days"]) > 180 for c in r["exact_changesets"].split(";") if c}
    out["streams_after180_changesets_lab_riskset"] = len(late_cs)
    OUT.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
