"""Deciding run: H1, the H2 baseline and S1-S6 (plan.md sections 1-2).

  venv/bin/python -I code/analyse.py              -> results/summary.json, results/tables/*.csv, results/figures/*
  venv/bin/python -I code/analyse.py prospective  -> H2 scoring (after 2027-05-16; same rules)
"""
import csv
import json
import sys
import zipfile
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from match import group_of, km  # noqa: E402
from names import classify, fold, has_macron  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
FIG = RUN / "results" / "figures"
HIST = RUN / "data" / "raw" / "history"
SNAP = date(2026, 12, 4)   # extract date (retrospective); in prospective mode states use each day180
B = 2000
SEED = 20261206
CELL = 25_000.0
TO_NZTM = Transformer.from_crs(4326, 2193, always_xy=True)


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def end_of(d):
    """State 'on day d' = latest version with timestamp before the end of day d in NZ (UTC+13 approximated as UTC 11:00)."""
    return datetime(d.year, d.month, d.day, 11, 0, tzinfo=timezone.utc)


def load_histories(keys):
    h, missing = {}, []
    for t, i in keys:
        f = HIST / f"{t}{i}.json"
        if not f.exists():
            missing.append((t, i))
            continue
        vs = json.loads(f.read_text())["elements"]
        h[(t, i)] = sorted(({"v": v["version"], "t": ts(v["timestamp"]), "visible": v.get("visible", True),
                             "name": (v.get("tags") or {}).get("name"), "changeset": v.get("changeset"),
                             "user": v.get("user")} for v in vs), key=lambda x: x["v"])
    return h, missing


def state(versions, when):
    cur = None
    for v in versions:
        if v["t"] <= when:
            cur = v
        else:
            break
    if cur is None or not cur["visible"]:
        return None
    return cur


def name_state(els, hist, ref, when):
    """('exact'|'not'|None, n existing, classes): exact if >= half of existing matched elements are exact."""
    classes = []
    for k in els:
        if k not in hist:
            continue
        s = state(hist[k], when)
        if s is None:
            continue
        classes.append(classify(s["name"], ref))
    if not classes:
        return None, 0, classes
    ex = sum(c == "exact" for c in classes)
    return ("exact" if ex * 2 >= len(classes) else "not"), len(classes), classes


def cell(lat, lon):
    x, y = TO_NZTM.transform(float(lon), float(lat))
    return f"{int(x // CELL)}_{int(y // CELL)}"


def boot_share(units, rng):
    """units: list of (cluster, 0/1). Percentile CI of the share, resampling clusters."""
    by = {}
    for c, v in units:
        by.setdefault(c, []).append(v)
    cl = list(by)
    sums = np.array([sum(by[c]) for c in cl], float)
    ns = np.array([len(by[c]) for c in cl], float)
    stats = []
    for _ in range(B):
        idx = rng.integers(0, len(cl), len(cl))
        stats.append(sums[idx].sum() / ns[idx].sum())
    return float(np.quantile(stats, 0.025)), float(np.quantile(stats, 0.975)), len(cl)


def verdict(lo, hi):
    if hi < 0.5:
        return "Supported"
    if lo >= 0.5:
        return "Refuted"
    return "Inconclusive"


def km_curve(times_events, horizon):
    """Kaplan-Meier: list of (days, event 1/0). Returns [(t, S(t))] at event times and the estimate at `horizon`."""
    te = sorted(times_events)
    n = len(te)
    s, out, at_h = 1.0, [(0, 1.0)], None
    i = 0
    while i < len(te):
        t = te[i][0]
        d = sum(1 for x in te[i:] if x[0] == t and x[1] == 1)
        c = sum(1 for x in te[i:] if x[0] == t)
        if d:
            s *= 1 - d / n
            out.append((t, s))
        n -= c
        i += c
    for t, v in out:
        if t <= horizon:
            at_h = v
    return out, at_h


def main(mode="retrospective"):
    FIG.mkdir(parents=True, exist_ok=True)
    cohort = list(csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")))
    matches = list(csv.DictReader(open(TAB / "cohort_matches.csv", encoding="utf-8")))
    if mode == "prospective":   # plan 1 H2: baseline matches plus matches on the fresh extract (cohort_matches_2027.csv)
        matches += list(csv.DictReader(open(TAB / "cohort_matches_2027.csv", encoding="utf-8")))
        matches = list({(m["name_id"], m["osm_type"], m["osm_id"]): m for m in matches}.values())
    els_of = {}
    for m in matches:
        els_of.setdefault(m["name_id"], []).append((m["osm_type"], int(m["osm_id"])))
    route_of = {}
    for m in matches:
        route_of.setdefault(m["name_id"], set()).add(m["route"])
    hist, missing = load_histories({k for v in els_of.values() for k in v})
    out = dict(missing_histories=len(missing))
    rng = np.random.default_rng(SEED)
    rows = []
    for r in cohort:
        d0 = date.fromisoformat(r["notice_date"])
        els = els_of.get(r["name_id"], [])
        rec = dict(name_id=r["name_id"], name=r["name"], cohort=r["cohort"], feat_type=r["feat_type"],
                   group=group_of(r["feat_type"])[0], notice=r["notice"], notice_date=r["notice_date"],
                   n_elements=len(els), routes=";".join(sorted(route_of.get(r["name_id"], []))),
                   cell=cell(r["lat"], r["lon"]))
        for lab, d in (("m1", d0 - timedelta(days=1)), ("d30", d0 + timedelta(days=30)),
                       ("d90", d0 + timedelta(days=90)), ("d180", d0 + timedelta(days=180)), ("snap", SNAP)):
            st, n, cls = name_state(els, hist, r["name"], end_of(d))
            rec[f"{lab}_state"] = st or ""
            rec[f"{lab}_n"] = n
            rec[f"{lab}_classes"] = ";".join(sorted(Counter(cls).elements())) if cls else ""
        # first time exact after day -1 (for KM), using every version timestamp of the name's elements
        if rec["m1_state"] == "not":
            times = sorted({v["t"] for k in els if k in hist for v in hist[k] if v["t"] > end_of(d0 - timedelta(days=1))})
            first = None
            for t in times:
                if t > end_of(SNAP):
                    break
                if name_state(els, hist, r["name"], t)[0] == "exact":
                    first = t
                    break
            rec["km_days"] = (first.date() - d0).days if first else (SNAP - d0).days
            rec["km_event"] = 1 if first else 0
            if first:
                chg = set()
                for k in els:
                    if k in hist:
                        s = state(hist[k], first)
                        if s and classify(s["name"], r["name"]) == "exact":
                            chg.add((s["changeset"], s["user"]))
                rec["exact_changesets"] = ";".join(str(c) for c, _ in sorted(chg, key=str))
                rec["exact_users"] = ";".join(sorted({u or "" for _, u in chg}))
        rows.append(rec)
    keys = list(rows[0].keys() | set().union(*[x.keys() for x in rows]))
    order = [k for k in rows[0]] + [k for k in keys if k not in rows[0]]
    # mapper user names and changeset ids identify individuals: kept in data/ (git-ignored), never in results/ (D5)
    with open(RUN / "data" / "name_states_full.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=order)
        w.writeheader()
        w.writerows(rows)
    pub = [k for k in order if k not in ("exact_users", "exact_changesets")]
    with open(TAB / "name_states.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=pub, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    R = [x for x in rows if x["cohort"] == "R"]
    P = [x for x in rows if x["cohort"] == "P"]
    if mode == "prospective":
        last = max(date.fromisoformat(x["notice_date"]) for x in P) + timedelta(days=180)
        assert date.today() > last, f"H2 cannot be scored before {last}"
        den = [x for x in P if x["d180_state"]]
        units = [(x["cell"], 1 if x["d180_state"] == "exact" else 0) for x in den]
        lo, hi, ncl = boot_share(units, rng)
        out["H2"] = dict(n=len(units), exact=sum(v for _, v in units), p180=sum(v for _, v in units) / len(units),
                         lo=lo, hi=hi, clusters=ncl, verdict=verdict(lo, hi))
        (RUN / "results" / "summary_prospective.json").write_text(json.dumps(out, indent=1, default=str))
        print(json.dumps(out, indent=1, default=str))
        return
    out["match_rates"] = {c: dict(names=len(g), matched=sum(1 for x in g if x["n_elements"] > 0))
                          for c, g in (("R", R), ("P", P))}
    # ---- H1
    den = [x for x in R if x["d180_state"]]
    units = [(x["cell"], 1 if x["d180_state"] == "exact" else 0) for x in den]
    p180 = sum(v for _, v in units) / len(units)
    lo, hi, ncl = boot_share(units, rng)
    out["H1"] = dict(n=len(units), exact=sum(v for _, v in units), p180=p180, lo=lo, hi=hi, clusters=ncl,
                     verdict=verdict(lo, hi),
                     wilson=wilson(sum(v for _, v in units), len(units)),
                     exact_before_day0=sum(1 for x in den if x["m1_state"] == "exact"),
                     existing_before_day0=sum(1 for x in den if x["m1_state"]),
                     by_route={rt: share([x for x in den if rt in x["routes"].split(";")], "d180_state")
                               for rt in ("ref:linz:place_id", "wikidata", "name+place")},
                     classes_d180=dict(Counter(c for x in den for c in x["d180_classes"].split(";") if c)))
    # ---- S2 time course and KM
    out["S2"] = {lab: share([x for x in R if x[f"{lab}_state"]], f"{lab}_state") for lab in ("m1", "d30", "d90", "d180", "snap")}
    kmr = [(int(x["km_days"]), int(x["km_event"])) for x in R if x.get("km_event") != "" and "km_event" in x]
    curve, s180 = km_curve(kmr, 180)
    out["S2"]["km_n"] = len(kmr)
    out["S2"]["km_adopted_by_180"] = None if s180 is None else 1 - s180
    out["S2"]["km_events"] = sum(e for _, e in kmr)
    # ---- S3 by group
    out["S3"] = {g: share([x for x in den if x["group"] == g], "d180_state") for g in sorted({x["group"] for x in den})}
    # ---- S6 who made the change
    ch = Counter(c for x in R if x.get("km_event") == 1 and int(x.get("km_days", 999)) <= 180
                 for c in x.get("exact_changesets", "").split(";") if c)
    us = Counter(u for x in R if x.get("km_event") == 1 and int(x.get("km_days", 999)) <= 180
                 for u in x.get("exact_users", "").split(";") if u)
    out["S6"] = dict(names_adopted_by_180=sum(1 for x in R if x.get("km_event") == 1 and int(x["km_days"]) <= 180),
                     changesets=len(ch), users=len(us), top_changeset_names=ch.most_common(1)[0][1] if ch else 0)
    # ---- H2 baseline (P cohort, state on the snapshot date and at day -1)
    out["H2_baseline"] = dict(snap=share([x for x in P if x["snap_state"]], "snap_state"),
                              day_minus1=share([x for x in P if x["m1_state"]], "m1_state"),
                              matched=sum(1 for x in P if x["n_elements"] > 0), names=len(P))
    # ---- S1 other platforms at the snapshot date
    out["S1"] = other_platforms(cohort)
    (RUN / "results" / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    figure(R, curve)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(c - h), float(c + h)]


def share(group, col):
    n = len(group)
    k = sum(1 for x in group if x[col] == "exact")
    return dict(n=n, exact=k, share=(k / n if n else None))


def overture_index():
    """fold(names.primary) -> [(name, lat, lon)] over Overture places, divisions and division points (plan S1)."""
    import duckdb
    idx = {}
    for f in ("places", "divisions", "divisions_points"):
        p = RUN / "data" / "raw" / "overture" / f"{f}.parquet"
        if not p.exists():
            continue
        for nm, la, lo in duckdb.sql(f"SELECT name, lat, lon FROM '{p}' WHERE name IS NOT NULL").fetchall():
            idx.setdefault(fold(nm), []).append((nm, la, lo))
    return idx


def all_official_macronised():
    """S1's third group: every official Gazetteer name with a macron (3,031 on the 2026-12-06 extract)."""
    gz = RUN / "data" / "raw" / "gazetteer" / "gaz_20261206.csv"
    rows = list(csv.DictReader(open(gz, encoding="utf-8-sig")))
    return [dict(name_id=r["name_id"], name=r["name"], lat=r["crd_latitude"], lon=r["crd_longitude"], cohort="ALL")
            for r in rows if r["status"].startswith("Official") and has_macron(r["name"]) and r["crd_latitude"]]


def other_platforms(cohort):
    cohort = list(cohort) + all_official_macronised()
    ov = overture_index()
    wd = {}
    for row in json.loads((RUN / "data" / "wikidata_p5104.json").read_text()):
        wd.setdefault(row["name_id"], []).append(row)
    gn = []
    with zipfile.ZipFile(RUN / "data" / "raw" / "geonames" / "NZ.zip") as z:
        for line in z.read("NZ.txt").decode("utf-8").splitlines():
            f = line.split("\t")
            gn.append((f[1], [a for a in f[3].split(",") if a], float(f[4]), float(f[5])))
    gidx = {}
    for k, (nm, alts, la, lo) in enumerate(gn):
        for v in [nm] + alts:
            gidx.setdefault(fold(v), set()).add(k)
    res = {}
    for c in ("R", "P", "ALL"):
        g = [r for r in cohort if r["cohort"] == c]
        ovc = Counter()
        en = Counter()
        mi = Counter()
        gname = Counter()
        galt = Counter()
        for r in g:
            items = wd.get(r["name_id"], [])
            if items:
                en[classify(items[0]["label_en"], r["name"])] += 1
                mi[classify(items[0]["label_mi"], r["name"])] += 1
            else:
                en["no item"] += 1
                mi["no item"] += 1
            cands = [gn[k] for k in gidx.get(fold(r["name"]), ())
                     if km(float(r["lat"]), float(r["lon"]), gn[k][2], gn[k][3]) <= 5.0]
            if cands:
                nm, alts, _, _ = min(cands, key=lambda q: km(float(r["lat"]), float(r["lon"]), q[2], q[3]))
                gname[classify(nm, r["name"])] += 1
                galt["exact in name or alternates" if any(classify(a, r["name"]) == "exact" for a in [nm] + alts)
                     else "not exact anywhere"] += 1
            else:
                gname["no match"] += 1
            oc = [q for q in ov.get(fold(r["name"]), ()) if km(float(r["lat"]), float(r["lon"]), q[1], q[2]) <= 5.0]
            if oc:
                q = min(oc, key=lambda q: km(float(r["lat"]), float(r["lon"]), q[1], q[2]))
                ovc[classify(q[0], r["name"])] += 1
            else:
                ovc["no match"] += 1
        res[c] = dict(n=len(g), wikidata_en=dict(en), wikidata_mi=dict(mi), geonames_name=dict(gname),
                      geonames_any=dict(galt), overture=dict(ovc))
    return res


def figure(R, curve):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.5, 4))
    labs = [("m1", "day −1"), ("d30", "day 30"), ("d90", "day 90"), ("d180", "day 180"), ("snap", "4 Dec 2026")]
    vals = []
    for k, _ in labs:
        g = [x for x in R if x[f"{k}_state"]]
        vals.append(100 * sum(1 for x in g if x[f"{k}_state"] == "exact") / len(g) if g else np.nan)
    ax.bar(range(len(labs)), vals, color="#2f6f73", width=0.6)
    ax.axhline(50, color="#a4473a", ls="--", lw=0.8)
    ax.set_xticks(range(len(labs)))
    ax.set_xticklabels([b for _, b in labs])
    ax.set_ylabel("Names exact in OSM (%)")
    ax.set_ylim(0, 100)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "f1_osm_exact_over_time.png", dpi=150)
    plt.close(fig)
    (FIG / "f1_osm_exact_over_time.txt").write_text(
        "Share of retrospective-cohort names (official macronised Māori place names gazetted 2025 to 7 June 2026) whose\n"
        "matched OpenStreetMap elements carry the exact official form, by days after the Gazette notice. Denominator:\n"
        "names with at least one matched element existing on that day. Dashed line: H1's 50% threshold.\n")


if __name__ == "__main__":
    main(*(sys.argv[1:2] or ["retrospective"]))
