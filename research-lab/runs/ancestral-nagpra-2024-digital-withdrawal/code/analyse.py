"""H1 and secondaries (plan sections 1, 3, 4).

Usage: python -I code/analyse.py [--mode main|mechanical]
  main:       windows T, P1, P2 (H1) and the secondaries; writes results/tables/analysis.json and strata.tsv
  mechanical: pilot window 2022-01 -> 2022-04 (no analysis uses it); prints only class-O rates and stratum counts

Inputs: data/slim/dpla_YYYY-MM/*.parquet (extract_dpla.py), data/slim/mia/mia_YYYY-MM-DD.parquet (mia_walk.py).
"""
import json
import os
import sys

import duckdb
import numpy as np

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLIM = os.path.join(RUN, "data", "slim")
OUT = os.path.join(RUN, "results", "tables")
SEED = 20261208
B = 2000
MIN_N = 10
WHOLE = 0.5

WINDOWS = {"T": ("2023-10", "2024-04"), "P1": ("2022-10", "2023-04"), "P2": ("2023-04", "2023-10"),
           "L": ("2024-04", "2025-04"), "LP": ("2022-04", "2023-04")}
EXCLUDE_DP = ("minneapolis institute of art", "metropolitan museum of art")
# D3 (exploratory E1, fixed after validation and before any outcome): B without the two signals that validation
# found unreliable (regional Oceania terms alone; a Latin American place alone)
WEAK_B = ("B:region", "B:latam-place")
BSTRICT_SQL = "AND NOT (cls = 'B' AND sig IN ('B:region', 'B:latam-place'))"


def dpla_counts(con, w, scope="objrec", c_as_a=False, whole=WHOLE, smithsonian=False, reid=False,
                outcome="Y", bstrict=False):
    """Per-stratum counts for one window. Returns list of dicts and an exclusion log."""
    t0, t1 = WINDOWS[w] if w in WINDOWS else w
    d0 = os.path.join(SLIM, f"dpla_{t0}", "*.parquet")
    d1 = os.path.join(SLIM, f"dpla_{t1}", "*.parquet")
    con.execute(f"CREATE OR REPLACE TEMP VIEW s0 AS SELECT * FROM read_parquet('{d0}')")
    con.execute(f"CREATE OR REPLACE TEMP VIEW s1 AS SELECT id, has_obj, dp, hub, ntitle, ident FROM read_parquet('{d1}')")
    # whole-collection rule: share of all t0 records (any class or type) absent at t1, by stratum and by hub
    con.execute("""CREATE OR REPLACE TEMP TABLE j AS
        SELECT s0.*, s1.id IS NULL AS gone, coalesce(s1.has_obj, false) AS obj1
        FROM s0 LEFT JOIN s1 USING (id)""")
    n_all = con.execute("SELECT count(*) FROM s0").fetchone()[0]
    n_j = con.execute("SELECT count(*) FROM j").fetchone()[0]
    assert n_all == n_j, f"join changed row count {n_all} -> {n_j} (duplicate ids at t1?)"
    hub_gone = dict(con.execute("SELECT hub, avg(gone::INT) FROM j GROUP BY hub").fetchall())
    dp_gone = {(h, d): g for h, d, g in con.execute("SELECT hub, dp, avg(gone::INT) FROM j GROUP BY hub, dp").fetchall()}
    cls_expr = "CASE WHEN cls='C' THEN 'A' ELSE cls END" if c_as_a else "cls"
    scope_sql = {"objrec": "objcue", "physical": "physical", "all": "true"}[scope]  # D1
    if reid:
        # a withdrawn record counts as kept if the same stratum has, at t1, a record with the same normalised title
        # and first identifier under a new id
        con.execute("""CREATE OR REPLACE TEMP TABLE re AS SELECT DISTINCT hub, dp, ntitle, ident FROM s1
                       WHERE ntitle <> '' AND ident <> ''""")
        gone_sql = """(gone AND NOT EXISTS (SELECT 1 FROM re WHERE re.hub=j.hub AND re.dp=j.dp AND re.ntitle=j.ntitle
                       AND re.ident=j.ident AND j.ntitle <> '' AND j.ident <> ''))"""
    else:
        gone_sql = "gone"
    ycol = {"Y": f"({gone_sql} OR (NOT gone AND has_obj AND NOT obj1))", "W": gone_sql,
            "L": "(NOT gone AND has_obj AND NOT obj1)"}[outcome]
    rows = con.execute(f"""SELECT hub, dp, {cls_expr} AS k, count(*) AS n, sum(({ycol})::INT) AS y
        FROM j WHERE {scope_sql} AND {cls_expr} IN ('A','B') {BSTRICT_SQL if bstrict else ""}
        GROUP BY hub, dp, k""").fetchall()
    strata, excl = {}, []
    for hub, dp, k, n, y in rows:
        strata.setdefault((hub, dp), {"hub": hub, "dp": dp, "nA": 0, "yA": 0, "nB": 0, "yB": 0})
        strata[(hub, dp)]["n" + k] = n
        strata[(hub, dp)]["y" + k] = int(y)
    out = []
    for key, s in strata.items():
        hub, dp = key
        is_smith = "smithsonian" in (hub or "").lower()
        reason = ""
        if smithsonian != is_smith:
            reason = "smithsonian" if is_smith else "not smithsonian"
        elif any(x in (dp or "").lower() for x in EXCLUDE_DP):
            reason = "counted elsewhere"
        elif hub_gone.get(hub, 0) > whole:
            reason = f"hub vanished {hub_gone[hub]:.2f}"
        elif dp_gone.get(key, 0) > whole:
            reason = f"stratum vanished {dp_gone[key]:.2f}"
        s["excluded"] = reason
        s["eligible"] = (not reason) and s["nA"] >= MIN_N and s["nB"] >= MIN_N
        s["source"] = "DPLA"; s["window"] = w if isinstance(w, str) else f"{t0}->{t1}"
        out.append(s)
    meta = {"t0_records": n_all, "hubs_excluded": sorted(h for h, g in hub_gone.items() if g > whole)}
    return out, meta


def mia_counts(w, c_as_a=False, outcome="Y", scope="in_scope", bstrict=False):
    t0, t1 = WINDOWS[w]
    import pyarrow.parquet as pq
    a = pq.read_table(os.path.join(SLIM, "mia", f"mia_{t0}-01.parquet")).to_pylist()
    b = {r["oid"]: r for r in pq.read_table(os.path.join(SLIM, "mia", f"mia_{t1}-01.parquet")).to_pylist()}
    s = {"hub": "MIA", "dp": "Minneapolis Institute of Art", "nA": 0, "yA": 0, "nB": 0, "yB": 0, "source": "MIA",
         "window": w}
    n_present = sum(1 for r in a if r["present"])
    gone_all = sum(1 for r in a if r["present"] and not (b.get(r["oid"]) or {}).get("present"))
    for r in a:
        if not r["present"] or (scope == "in_scope" and not r["in_scope"]):
            continue
        k = "A" if (r["cls"] == "A" or (c_as_a and r["cls"] == "C")) else r["cls"]
        if k not in ("A", "B"):
            continue
        if bstrict and k == "B" and r["sig"] in WEAK_B:
            continue
        r1 = b.get(r["oid"])
        gone = not (r1 and r1["present"])
        lost = (not gone) and ((r["image_valid"] and not r1["image_valid"]) or (not r["restricted"] and r1["restricted"]))
        offview = (not gone) and r["on_view"] and not r1["on_view"]
        y = {"Y": gone or lost, "W": gone, "L": lost, "V": offview}[outcome]
        if outcome == "V" and not r["on_view"]:
            continue
        s["n" + k] += 1
        s["y" + k] += int(bool(y))
    frac = gone_all / max(1, n_present)
    s["excluded"] = f"stratum vanished {frac:.2f}" if frac > WHOLE else ""
    s["eligible"] = (not s["excluded"]) and s["nA"] >= MIN_N and s["nB"] >= MIN_N
    return [s]


def mh(strata):
    """Mantel-Haenszel risk difference and risk ratio over eligible strata (list of dicts or arrays)."""
    nA = np.array([s["nA"] for s in strata], float); yA = np.array([s["yA"] for s in strata], float)
    nB = np.array([s["nB"] for s in strata], float); yB = np.array([s["yB"] for s in strata], float)
    return mh_arr(nA, yA, nB, yB)


def mh_arr(nA, yA, nB, yB):
    if len(nA) == 0:
        return float("nan"), float("nan")
    N = nA + nB
    w = nA * nB / N
    rd = float(np.sum(w * (yA / nA - yB / nB)) / np.sum(w))
    if yB.sum() == 0:
        yA = yA + 0.5; yB = yB + 0.5
    num = np.sum(yA * nB / N); den = np.sum(yB * nA / N)
    rr = float(num / den) if den > 0 else float("inf")
    return rd, rr


def bootstrap(by_window, windows=("T", "P1", "P2"), b=B, seed=SEED):
    """Stratum-cluster bootstrap: resample stratum keys; each brings its records in every window."""
    keys = sorted({(s["hub"], s["dp"]) for w in windows for s in by_window[w] if s["eligible"]})
    idx = {w: {(s["hub"], s["dp"]): s for s in by_window[w] if s["eligible"]} for w in windows}
    rng = np.random.default_rng(seed)
    out = {"DDD": [], "RD_T": [], "RR_T": [], "RD_P": []}
    arr = {w: np.array([[idx[w][k]["nA"], idx[w][k]["yA"], idx[w][k]["nB"], idx[w][k]["yB"]] if k in idx[w]
                        else [0, 0, 0, 0] for k in keys], float) for w in windows}
    present = {w: np.array([k in idx[w] for k in keys]) for w in windows}
    for _ in range(b):
        pick = rng.integers(0, len(keys), len(keys))
        res = {}
        for w in windows:
            p = pick[present[w][pick]]
            a = arr[w][p]
            res[w] = mh_arr(a[:, 0], a[:, 1], a[:, 2], a[:, 3]) if len(p) else (float("nan"), float("nan"))
        rdp = np.nanmean([res[w][0] for w in windows[1:]]) if any(
            not np.isnan(res[w][0]) for w in windows[1:]) else float("nan")
        out["RD_T"].append(res[windows[0]][0]); out["RR_T"].append(res[windows[0]][1])
        out["RD_P"].append(rdp); out["DDD"].append(res[windows[0]][0] - rdp)
    ci = {}
    for k, v in out.items():
        v = np.array(v, float); v = v[np.isfinite(v)]
        ci[k] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [float("nan")] * 2
        ci[k + "_n_finite"] = int(len(v))
    return ci


def estimate(by_window, windows=("T", "P1", "P2"), boot=True):
    el = {w: [s for s in by_window[w] if s["eligible"]] for w in windows}
    rd = {w: mh(el[w]) for w in windows}
    rdp_vals = [rd[w][0] for w in windows[1:] if not np.isnan(rd[w][0])]
    rdp = float(np.mean(rdp_vals)) if rdp_vals else float("nan")
    res = {"n_strata": {w: len(el[w]) for w in windows},
           "records": {w: {"nA": int(sum(s["nA"] for s in el[w])), "yA": int(sum(s["yA"] for s in el[w])),
                           "nB": int(sum(s["nB"] for s in el[w])), "yB": int(sum(s["yB"] for s in el[w]))}
                       for w in windows},
           "RD": {w: rd[w][0] for w in windows}, "RR": {w: rd[w][1] for w in windows},
           "RD_P": rdp, "DDD": rd[windows[0]][0] - rdp, "RR_T": rd[windows[0]][1]}
    if boot:
        res["ci95"] = bootstrap(by_window, windows)
    return res


def verdict(res, guards):
    if any(guards.values()):
        return "Inconclusive (guard: " + ", ".join(k for k, v in guards.items() if v) + ")"
    ddd, lo, hi = res["DDD"], res["ci95"]["DDD"][0], res["ci95"]["DDD"][1]
    rr, rr_hi = res["RR_T"], res["ci95"]["RR_T"][1]
    if not np.isfinite(ddd):
        return "Inconclusive (DDD undefined)"
    if ddd >= 0.02 and lo > 0 and rr >= 3:
        return "Supported"
    if hi < 0.02 or rr_hi < 3:
        return "Refuted"
    return "Inconclusive"


def collect(con, windows, **kw):
    by = {}
    meta = {}
    for w in windows:
        d, m = dpla_counts(con, w, **{k: v for k, v in kw.items() if k in (
            "scope", "c_as_a", "whole", "smithsonian", "reid", "outcome", "bstrict")})
        meta[w] = m
        mia_kw = {k: v for k, v in kw.items() if k in ("c_as_a", "outcome", "bstrict")}
        if kw.get("scope", "objrec") == "all":
            mia_kw["scope"] = "all"
        by[w] = d + ([] if kw.get("smithsonian") or kw.get("no_mia") else mia_counts(w, **mia_kw))
    return by, meta


def main():
    mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "main"
    con = duckdb.connect()
    con.execute("PRAGMA threads=24")
    if mode == "mechanical":
        WINDOWS["M"] = ("2022-01", "2022-04")
        t0, t1 = WINDOWS["M"]
        d0 = os.path.join(SLIM, f"dpla_{t0}", "*.parquet"); d1 = os.path.join(SLIM, f"dpla_{t1}", "*.parquet")
        con.execute(f"CREATE TEMP VIEW s0 AS SELECT * FROM read_parquet('{d0}')")
        con.execute(f"CREATE TEMP VIEW s1 AS SELECT id, has_obj FROM read_parquet('{d1}')")
        r = con.execute("""SELECT count(*), avg((s1.id IS NULL)::INT),
                avg((s1.id IS NOT NULL AND s0.has_obj AND NOT coalesce(s1.has_obj,false))::INT)
                FROM s0 LEFT JOIN s1 USING (id) WHERE s0.cls='O' AND s0.objcue""").fetchone()
        k = con.execute("SELECT cls, count(*) FROM s0 WHERE objcue GROUP BY cls ORDER BY cls").fetchall()
        st = con.execute("""SELECT count(*) FROM (SELECT hub, dp FROM s0 WHERE objcue GROUP BY hub, dp
                HAVING sum((cls='A')::INT) >= 10 AND sum((cls='B')::INT) >= 10)""").fetchone()[0]
        print(json.dumps({"class_O_object_records": {"n": r[0], "withdrawn": r[1], "lost_image": r[2]},
                          "object_records_by_class": k, "strata_with_10A_10B_at_t0": st}, indent=1))
        return
    os.makedirs(OUT, exist_ok=True)
    res = {"plan": "plan.md sections 1, 3, 4", "seed": SEED, "B": B}
    by, meta = collect(con, ("T", "P1", "P2"))
    prim = estimate(by)
    res["meta"] = meta
    res["H1"] = prim
    res["strata_eligible_T"] = prim["n_strata"]["T"]
    # guards (b) and (c) come from validation.json, written by validation.py
    vpath = os.path.join(OUT, "validation.json")
    guards = {"a_fewer_than_5_strata": prim["n_strata"]["T"] < 5}
    if os.path.exists(vpath):
        v = json.load(open(vpath))
        guards["b_precision_below_0.80"] = bool(v["precision"]["A"] < 0.80 or v["precision"]["B"] < 0.80)
        guards["c_kappa_below_0.60"] = bool(v["kappa"] < 0.60)
    else:
        guards["validation_missing"] = True
    res["guards"] = guards
    res["H1"]["verdict"] = verdict(prim, guards)
    # strata table (committed): counts only
    rows = []
    for w in ("T", "P1", "P2"):
        for s in by[w]:
            rows.append(s)
    # secondaries
    sec = {}
    for o in ("W", "L"):
        b2, _ = collect(con, ("T", "P1", "P2"), outcome=o)
        sec[f"S1_{o}"] = estimate(b2)
    b2, _ = collect(con, ("T", "P1", "P2"), scope="all")
    sec["S2_all_types"] = estimate(b2)
    b2, _ = collect(con, ("T", "P1", "P2"), scope="physical")
    sec["S14_physical_only"] = estimate(b2)
    b2, _ = collect(con, ("T", "P1", "P2"), smithsonian=True)
    sec["S4_smithsonian"] = estimate(b2)
    for w in ("T", "P1", "P2"):
        rows += [dict(s, window=w + " (S4)") for s in b2[w]]
    sec["S5_mia_on_view"] = {w: mia_counts(w, outcome="V")[0] for w in ("T", "P1", "P2")}
    b2, _ = collect(con, ("L", "LP"))
    sec["S6_later_window"] = estimate(b2, windows=("L", "LP"))
    sec["S8_per_stratum"] = per_stratum(by)
    b2, _ = collect(con, ("T", "P1", "P2"), c_as_a=True)
    sec["S9_C_as_A"] = estimate(b2)
    b2, _ = collect(con, ("T", "P1", "P2"), whole=0.2)
    sec["S10_whole_0.2"] = estimate(b2)
    b2, _ = collect(con, ("T", "P1", "P2"), reid=True)
    sec["S11_reid"] = estimate(b2)
    sec["S12_mia_alone"] = mia_alone()
    sec["S13_record_bootstrap"] = record_bootstrap(by)
    b2, _ = collect(con, ("T", "P1", "P2"), bstrict=True)
    e1 = estimate(b2)
    e1["note"] = "exploratory (D3): B without B:region / B:latam-place signals; fixed after validation, before outcomes"
    res["E1_strict_B"] = e1
    for w in ("T", "P1", "P2"):
        rows += [dict(s, window=w + " (E1)") for s in b2[w]]
    res["secondary"] = sec
    json.dump(res, open(os.path.join(OUT, "analysis.json"), "w"), indent=1, default=float)
    cols = ["window", "source", "hub", "dp", "nA", "yA", "nB", "yB", "eligible", "excluded"]
    with open(os.path.join(OUT, "strata.tsv"), "w") as f:
        f.write("\t".join(cols) + "\n")
        for s in sorted(rows, key=lambda s: (s["window"], s["source"], s["hub"] or "", s["dp"] or "")):
            if s["nA"] + s["nB"] == 0:
                continue
            f.write("\t".join(str(s.get(c, "")).replace("\t", " ") for c in cols) + "\n")
    print(json.dumps({"H1": {k: prim[k] for k in ("DDD", "RR_T", "RD", "n_strata", "verdict")},
                      "ci95": prim["ci95"], "guards": guards}, indent=1, default=float))


def per_stratum(by):
    keysT = {(s["hub"], s["dp"]): s for s in by["T"] if s["eligible"]}
    out = []
    for k, s in keysT.items():
        rdT = s["yA"] / s["nA"] - s["yB"] / s["nB"]
        p = [x for w in ("P1", "P2") for x in by[w] if (x["hub"], x["dp"]) == k and x["eligible"]]
        rdP = float(np.mean([x["yA"] / x["nA"] - x["yB"] / x["nB"] for x in p])) if p else float("nan")
        out.append({"hub": k[0], "dp": k[1], "nA": s["nA"], "nB": s["nB"], "RD_T": rdT, "RD_P": rdP,
                    "excess": rdT - rdP if p else float("nan")})
    big = max(out, key=lambda r: r["nA"] + r["nB"]) if out else None
    loo = None
    if big:
        by2 = {w: [s for s in by[w] if (s["hub"], s["dp"]) != (big["hub"], big["dp"])] for w in ("T", "P1", "P2")}
        loo = estimate(by2, boot=False)
    return {"strata": out, "n_excess_ge_2pp": sum(1 for r in out if r["excess"] >= 0.02),
            "largest": big and {"hub": big["hub"], "dp": big["dp"]}, "leave_out_largest": loo}


def mia_alone():
    import pyarrow.parquet as pq
    rng = np.random.default_rng(SEED)
    data = {}
    for w in ("T", "P1", "P2"):
        t0, t1 = WINDOWS[w]
        a = pq.read_table(os.path.join(SLIM, "mia", f"mia_{t0}-01.parquet")).to_pylist()
        b = {r["oid"]: r for r in pq.read_table(os.path.join(SLIM, "mia", f"mia_{t1}-01.parquet")).to_pylist()}
        ya, yb = [], []
        for r in a:
            if not r["present"] or not r["in_scope"] or r["cls"] not in ("A", "B"):
                continue
            r1 = b.get(r["oid"]); gone = not (r1 and r1["present"])
            lost = (not gone) and ((r["image_valid"] and not r1["image_valid"]) or (not r["restricted"] and r1["restricted"]))
            (ya if r["cls"] == "A" else yb).append(int(gone or lost))
        data[w] = (np.array(ya), np.array(yb))
    def stat(d):
        rd = {w: (d[w][0].mean() - d[w][1].mean()) if len(d[w][0]) and len(d[w][1]) else float("nan") for w in d}
        rr = (d["T"][0].mean() / d["T"][1].mean()) if len(d["T"][1]) and d["T"][1].mean() > 0 else float("inf")
        return rd["T"] - np.nanmean([rd["P1"], rd["P2"]]), rr, rd
    ddd, rr, rd = stat(data)
    boots = []
    for _ in range(B):
        d2 = {w: (rng.choice(v[0], len(v[0])) if len(v[0]) else v[0], rng.choice(v[1], len(v[1])) if len(v[1]) else v[1])
              for w, v in data.items()}
        boots.append(stat(d2)[:2])
    bt = np.array(boots, float)
    fin = lambda x: x[np.isfinite(x)]  # noqa: E731
    return {"n": {w: [int(len(v[0])), int(len(v[1]))] for w, v in data.items()},
            "events": {w: [int(v[0].sum()), int(v[1].sum())] for w, v in data.items()},
            "DDD": float(ddd), "RR_T": float(rr), "RD": {k: float(v) for k, v in rd.items()},
            "ci95_DDD": [float(np.percentile(fin(bt[:, 0]), 2.5)), float(np.percentile(fin(bt[:, 0]), 97.5))]
            if len(fin(bt[:, 0])) else None,
            "ci95_RR_T": [float(np.percentile(fin(bt[:, 1]), 2.5)), float(np.percentile(fin(bt[:, 1]), 97.5))]
            if len(fin(bt[:, 1])) else None}


def record_bootstrap(by, b=B, seed=SEED):
    """Within each eligible stratum, resample records (binomial draws at the observed rates)."""
    rng = np.random.default_rng(seed)
    el = {w: [s for s in by[w] if s["eligible"]] for w in ("T", "P1", "P2")}
    vals = []
    for _ in range(b):
        r = {}
        for w in el:
            if not el[w]:
                r[w] = (float("nan"), float("nan")); continue
            nA = np.array([s["nA"] for s in el[w]], float); nB = np.array([s["nB"] for s in el[w]], float)
            yA = rng.binomial(nA.astype(int), np.array([s["yA"] for s in el[w]]) / nA).astype(float)
            yB = rng.binomial(nB.astype(int), np.array([s["yB"] for s in el[w]]) / nB).astype(float)
            r[w] = mh_arr(nA, yA, nB, yB)
        vals.append((r["T"][0] - np.nanmean([r["P1"][0], r["P2"][0]]), r["T"][1]))
    v = np.array(vals, float)
    f0 = v[np.isfinite(v[:, 0]), 0]; f1 = v[np.isfinite(v[:, 1]), 1]
    return {"ci95_DDD": [float(np.percentile(f0, 2.5)), float(np.percentile(f0, 97.5))] if len(f0) else None,
            "ci95_RR_T": [float(np.percentile(f1, 2.5)), float(np.percentile(f1, 97.5))] if len(f1) else None}


if __name__ == "__main__":
    main()
