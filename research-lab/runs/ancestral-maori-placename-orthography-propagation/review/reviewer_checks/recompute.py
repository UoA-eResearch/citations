"""Reviewer re-implementation of the day-d OSM states, P180, S2 and sensitivities.

Independent of code/analyse.py and code/names.py (does not import them).
Run from the run folder:  venv/bin/python -I review/reviewer_checks/recompute.py
Writes review/reviewer_checks/recompute.json (aggregates only; no user names, no changeset ids).
"""
import csv
import json
import random
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

RUN = Path(__file__).resolve().parents[2]
TAB = RUN / "results" / "tables"
HIST = RUN / "data" / "raw" / "history"
OUT = Path(__file__).resolve().parent / "recompute.json"
NZ = ZoneInfo("Pacific/Auckland")
SNAP = date(2026, 12, 4)


def N(s):
    return unicodedata.normalize("NFC", s or "").strip()


def demacron(s):
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if c != "̄"))


def cls(name, ref):
    if name is None or str(name).strip() == "":
        return "absent"
    n, r = N(name), N(ref)
    if n == r:
        return "exact"
    if n == demacron(r):
        return "unmacronised"
    # double-vowel: macron vowel -> vowel twice
    dv = []
    for ch in unicodedata.normalize("NFD", r):
        if ch == "̄" and dv:
            dv.append(dv[-1].lower())
        else:
            dv.append(ch)
    if n == unicodedata.normalize("NFC", "".join(dv)):
        return "double-vowel"
    return "other"


def parse_ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def load(t, i):
    d = json.loads((HIST / f"{t}{i}.json").read_text(encoding="utf-8"))
    vs = []
    for v in d["elements"]:
        vs.append(dict(v=v["version"], t=parse_ts(v["timestamp"]), vis=v.get("visible", True),
                       name=(v.get("tags") or {}).get("name"), cs=v.get("changeset")))
    vs.sort(key=lambda x: x["v"])
    return vs


def at(vs, when):
    cur = None
    for v in vs:
        if v["t"] <= when:
            cur = v
    if cur is None or not cur["vis"]:
        return None
    return cur


def eod_utc11(d):
    return datetime(d.year, d.month, d.day, 11, 0, tzinfo=timezone.utc)


def eod_nz(d):
    # true end of the NZ calendar day d (handles NZST/NZDT)
    nxt = datetime(d.year, d.month, d.day, tzinfo=NZ) + timedelta(days=1)
    return nxt.astimezone(timezone.utc) - timedelta(seconds=1)


def name_state(els, H, ref, when, drop_absent=False):
    c = []
    for k in els:
        s = at(H[k], when)
        if s is None:
            continue
        x = cls(s["name"], ref)
        if drop_absent and x == "absent":
            continue
        c.append(x)
    if not c:
        return None, c
    ex = sum(1 for x in c if x == "exact")
    return ("exact" if 2 * ex >= len(c) else "not"), c


def boot(units, B=2000, seed=1):
    by = defaultdict(list)
    for c, v in units:
        by[c].append(v)
    cl = list(by)
    rng = random.Random(seed)
    st = []
    for _ in range(B):
        s = n = 0
        for _ in cl:
            g = by[cl[rng.randrange(len(cl))]]
            s += sum(g)
            n += len(g)
        st.append(s / n)
    st.sort()
    return round(st[int(0.025 * B)], 4), round(st[int(0.975 * B) - 1], 4), len(cl)


def main():
    cohort = list(csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")))
    matches = list(csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")))
    els_of = defaultdict(list)
    route_of = defaultdict(set)
    for m in matches:
        els_of[m["name_id"]].append((m["osm_type"], int(m["osm_id"])))
        route_of[m["name_id"]].add(m["route"])
    H = {k: load(*k) for v in els_of.values() for k in v}
    lab_rows = list(csv.DictReader(open(TAB / "name_states.csv", encoding="utf-8")))
    lab = {r["name_id"]: r for r in lab_rows}
    # cell as labelled by the lab (25 km NZTM); reviewer recomputes cells separately below if pyproj available
    try:
        from pyproj import Transformer
        tr = Transformer.from_crs(4326, 2193, always_xy=True)

        def cell(lat, lon):
            x, y = tr.transform(float(lon), float(lat))
            return f"{int(x // 25000)}_{int(y // 25000)}"
    except Exception:  # noqa: BLE001
        cell = None
    out = {}
    R = [r for r in cohort if r["cohort"] == "R"]
    P = [r for r in cohort if r["cohort"] == "P"]
    rows = []
    mism = Counter()
    for r in cohort:
        d0 = date.fromisoformat(r["notice_date"])
        els = els_of.get(r["name_id"], [])
        rec = dict(name_id=r["name_id"], cohort=r["cohort"], notice=r["notice"], ft=r["feat_type"],
                   cell=cell(r["lat"], r["lon"]) if cell else lab[r["name_id"]]["cell"], n_el=len(els),
                   routes=route_of.get(r["name_id"], set()))
        for tag, d in (("m1", d0 - timedelta(days=1)), ("d30", d0 + timedelta(days=30)),
                       ("d90", d0 + timedelta(days=90)), ("d180", d0 + timedelta(days=180)), ("snap", SNAP)):
            st, c = name_state(els, H, r["name"], eod_utc11(d))
            rec[tag] = st
            rec[tag + "_c"] = c
            if (st or "") != lab[r["name_id"]][f"{tag}_state"]:
                mism[tag] += 1
            rec[tag + "_nz"] = name_state(els, H, r["name"], eod_nz(d))[0]
            rec[tag + "_na"] = name_state(els, H, r["name"], eod_utc11(d), drop_absent=True)[0]
        if cell and rec["cell"] != lab[r["name_id"]]["cell"]:
            mism["cell"] += 1
        # first creation time of any matched element, and the d180 instant
        rec["first_created"] = min((H[k][0]["t"] for k in els), default=None)
        rec["d180_t"] = eod_utc11(d0 + timedelta(days=180))
        rows.append(rec)
    out["mismatches_vs_lab_name_states"] = dict(mism)

    def share(g, col):
        g2 = [x for x in g if x[col]]
        k = sum(1 for x in g2 if x[col] == "exact")
        return dict(n=len(g2), exact=k, share=round(k / len(g2), 4) if g2 else None)

    Rr = [x for x in rows if x["cohort"] == "R"]
    Pr = [x for x in rows if x["cohort"] == "P"]
    out["S2_reviewer"] = {t: share(Rr, t) for t in ("m1", "d30", "d90", "d180", "snap")}
    out["S2_true_NZ_day"] = {t: share(Rr, t + "_nz") for t in ("m1", "d30", "d90", "d180", "snap")}
    den = [x for x in Rr if x["d180"]]
    units = [(x["cell"], 1 if x["d180"] == "exact" else 0) for x in den]
    out["H1_reviewer"] = dict(n=len(units), exact=sum(v for _, v in units),
                              p180=round(sum(v for _, v in units) / len(units), 4),
                              ci_cells=boot(units))
    # element classes at day 180
    out["H1_element_classes_d180"] = dict(Counter(c for x in den for c in x["d180_c"]))
    # ---- sensitivity A: names whose matched elements all postdate day 180 counted as not exact
    late = [x for x in Rr if x["n_el"] > 0 and not x["d180"]]
    out["A_names_matched_but_no_element_at_d180"] = dict(
        n=len(late), by_feat_type=dict(Counter(x["ft"] for x in late)),
        created_after_d180=sum(1 for x in late if x["first_created"] > x["d180_t"]),
        exact_at_snap=sum(1 for x in late if x["snap"] == "exact"))
    unitsA = units + [(x["cell"], 0) for x in late]
    out["A_p180_with_late_as_not_exact"] = dict(n=len(unitsA), exact=sum(v for _, v in unitsA),
                                                p180=round(sum(v for _, v in unitsA) / len(unitsA), 4),
                                                ci_cells=boot(unitsA))
    # plus the 5 unmatched names
    unm = [x for x in Rr if x["n_el"] == 0]
    unitsA2 = unitsA + [(x["cell"], 0) for x in unm]
    out["A2_also_unmatched_as_not_exact"] = dict(n=len(unitsA2), exact=sum(v for _, v in unitsA2),
                                                 p180=round(sum(v for _, v in unitsA2) / len(unitsA2), 4),
                                                 ci_cells=boot(unitsA2))
    # ---- sensitivity B: absent elements dropped from the element rule
    denB = [x for x in Rr if x["d180_na"]]
    unitsB = [(x["cell"], 1 if x["d180_na"] == "exact" else 0) for x in denB]
    out["B_p180_absent_elements_dropped"] = dict(n=len(unitsB), exact=sum(v for _, v in unitsB),
                                                 p180=round(sum(v for _, v in unitsB) / len(unitsB), 4),
                                                 ci_cells=boot(unitsB))
    # ---- sensitivity C: all elements must be exact (strict) / any element exact (lenient)
    strict = sum(1 for x in den if all(c == "exact" for c in x["d180_c"]))
    lenient = sum(1 for x in den if any(c == "exact" for c in x["d180_c"]))
    out["C_rule_variants_d180"] = dict(n=len(den), all_exact=strict, any_exact=lenient)
    # ---- sensitivity D: notice-level cluster bootstrap
    unitsD = [(x["notice"], 1 if x["d180"] == "exact" else 0) for x in den]
    out["D_notice_bootstrap"] = dict(ci=boot(unitsD), by_notice={
        nt: dict(n=sum(1 for c, _ in unitsD if c == nt), exact=sum(v for c, v in unitsD if c == nt))
        for nt in sorted({c for c, _ in unitsD})})
    # ---- by group, streams
    stream_words = ("stream", "river", "creek", "canal", "drain", "waterfall", "rapid")
    isst = lambda x: any(w in x["ft"].lower() for w in stream_words)  # noqa: E731
    out["streams_d180"] = share([x for x in Rr if isst(x)], "d180")
    out["other_d180"] = share([x for x in Rr if not isst(x)], "d180")
    out["streams_late_matched"] = sum(1 for x in late if isst(x))
    # ---- P baseline
    out["P_snap"] = share(Pr, "snap")
    out["P_m1"] = share(Pr, "m1")
    out["P_streams_snap"] = share([x for x in Pr if isst(x)], "snap")
    OUT.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
