"""Exploratory checks written AFTER the confirmatory results (deviations.md D4). Counts only, by stratum and class.

  python -I code/explore.py   -> results/tables/explore_checks.json

E2  S6 (later window, 2024-04 -> 2025-04 against 2022-04 -> 2023-04) by stratum: RD_L, RD_LP, excess; leave-one-out
    of the stratum with the largest excess; W and L separately in S6.
E3  MIA monthly rates of W and L by class, 2022-01 -> 2025-12 (S7 data, also used by figures.py).
E4  Window T with the 2025-04 export as t1 is not possible (t1 must be 2024-04); instead, for strata eligible in T,
    the share of t0 A and B records gone by 2025-04 (cumulative, descriptive).
"""
import json
import os
import sys

import duckdb
import numpy as np
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A  # noqa: E402

RUN = A.RUN if hasattr(A, "RUN") else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "results", "tables")


def rd(s):
    return s["yA"] / s["nA"] - s["yB"] / s["nB"]


def e2(con):
    res = {}
    byL, _ = A.collect(con, ("L", "LP"))
    el = {(s["hub"], s["dp"]): s for s in byL["L"] if s["eligible"]}
    ep = {(s["hub"], s["dp"]): s for s in byL["LP"] if s["eligible"]}
    rows = []
    for k, s in el.items():
        p = ep.get(k)
        rows.append({"hub": k[0], "dp": k[1], "nA": s["nA"], "yA": s["yA"], "nB": s["nB"], "yB": s["yB"],
                     "RD_L": rd(s), "RD_LP": rd(p) if p else None,
                     "excess": rd(s) - rd(p) if p else None})
    rows.sort(key=lambda r: -(r["excess"] if r["excess"] is not None else -9))
    res["strata"] = rows
    res["n_strata_excess_ge_2pp"] = sum(1 for r in rows if r["excess"] is not None and r["excess"] >= 0.02)
    top = rows[0] if rows else None
    if top:
        drop = (top["hub"], top["dp"])
        b2 = {w: [s for s in byL[w] if (s["hub"], s["dp"]) != drop] for w in ("L", "LP")}
        res["loo_top"] = {"dropped": list(drop), **A.estimate(b2, windows=("L", "LP"))}
    for o in ("W", "L"):
        b2, _ = A.collect(con, ("L", "LP"), outcome=o)
        res[f"S6_{o}"] = A.estimate(b2, windows=("L", "LP"))
    return res


def e3():
    mia = os.path.join(RUN, "data", "slim", "mia")
    months = sorted(f[4:11] for f in os.listdir(mia) if f.startswith("mia_") and f.endswith("-01.parquet"))
    out = []
    prev = None
    for m in months:
        cur = {r["oid"]: r for r in pq.read_table(os.path.join(mia, f"mia_{m}-01.parquet")).to_pylist()}
        if prev is not None:
            row = {"from": pm, "to": m}
            for k in ("A", "B"):
                n = w = lo = 0
                for oid, r in prev.items():
                    if not (r["present"] and r["in_scope"] and r["cls"] == k):
                        continue
                    n += 1
                    r1 = cur.get(oid)
                    if not (r1 and r1["present"]):
                        w += 1
                    elif (r["image_valid"] and not r1["image_valid"]) or (not r["restricted"] and r1["restricted"]):
                        lo += 1
                row[k] = {"n": n, "W": w, "L": lo}
            out.append(row)
        prev, pm = cur, m
    return out


def e4(con):
    by, _ = A.collect(con, ("T",))
    keys = {(s["hub"], s["dp"]) for s in by["T"] if s["eligible"] and s["source"] == "DPLA"}
    d0 = os.path.join(A.SLIM, "dpla_2023-10", "*.parquet")
    d1 = os.path.join(A.SLIM, "dpla_2025-04", "*.parquet")
    con.execute(f"CREATE OR REPLACE TEMP VIEW c0 AS SELECT * FROM read_parquet('{d0}')")
    con.execute(f"CREATE OR REPLACE TEMP VIEW c1 AS SELECT id FROM read_parquet('{d1}')")
    con.execute("CREATE OR REPLACE TEMP TABLE cj AS SELECT c0.*, c1.id IS NULL AS gone FROM c0 LEFT JOIN c1 USING (id)")
    # the plan's whole-collection rule over the longer interval: drop strata or hubs with > 50% of all records gone
    hub_gone = dict(con.execute("SELECT hub, avg(gone::INT) FROM cj GROUP BY hub").fetchall())
    dp_gone = {(h, d): g for h, d, g in con.execute("SELECT hub, dp, avg(gone::INT) FROM cj GROUP BY hub, dp").fetchall()}
    rows = con.execute("""SELECT hub, dp, cls, count(*), sum(gone::INT) FROM cj WHERE objcue AND cls IN ('A','B')
                          GROUP BY hub, dp, cls""").fetchall()
    tot = {"A": [0, 0], "B": [0, 0]}
    dropped = sorted({f"{h} | {d}" for h, d, c, n, g in rows if (h, d) in keys and
                      (hub_gone.get(h, 0) > A.WHOLE or dp_gone.get((h, d), 0) > A.WHOLE)})
    for h, d, c, n, g in rows:
        if (h, d) in keys and hub_gone.get(h, 0) <= A.WHOLE and dp_gone.get((h, d), 0) <= A.WHOLE:
            tot[c][0] += n
            tot[c][1] += int(g)
    out = {k: {"n": v[0], "gone_by_2025_04": v[1], "share": v[1] / v[0] if v[0] else None} for k, v in tot.items()}
    out["strata_dropped_whole_collection"] = dropped
    return out


def main():
    con = duckdb.connect()
    con.execute("PRAGMA threads=24")
    res = {"note": "exploratory, after the confirmatory results (D4)", "E2_S6_by_stratum": e2(con),
           "E3_mia_monthly": e3(), "E4_cumulative_gone_T_strata": e4(con)}
    json.dump(res, open(os.path.join(OUT, "explore_checks.json"), "w"), indent=1, default=float)
    e = res["E2_S6_by_stratum"]
    print("S6 strata", len(e["strata"]), "excess>=2pp", e["n_strata_excess_ge_2pp"])
    for r in e["strata"][:6]:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("LOO", {k: e["loo_top"][k] for k in ("DDD", "RR_T")}, e["loo_top"]["ci95"]["DDD"])
    for o in ("W", "L"):
        print(o, e[f"S6_{o}"]["DDD"], e[f"S6_{o}"]["ci95"]["DDD"])
    print("E4", res["E4_cumulative_gone_T_strata"])
    tot = {k: [sum(r[k][x] for r in res["E3_mia_monthly"]) for x in ("n", "W", "L")] for k in ("A", "B")}
    print("MIA monthly totals (record-months, W, L)", tot)


if __name__ == "__main__":
    main()
