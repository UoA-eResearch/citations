"""Preregistered backtest (plan.md sections 1-2) on data/energy_daily.csv.

  venv/bin/python -I code/backtest.py   -> results/tables/backtest_origins.csv, backtest_results.json,
                                           h2_shares.csv, lake_trends.csv, verdicts.json
"""
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bt_lib as bt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
LAKES = ["TPO", "WKA", "TEK", "PKI", "OHU", "HWE", "WAN", "TAU", "MAN"]
BAD_QUALITY = {"100", "310", "330", "335", "340", "350"}       # D1: secondary 8
SEED, REPS = 20261205, 9999
BLOCK = 3        # D2: kept at 3 (longer blocks covered worse on synthetic histories)
WIDEN = 1.38     # D2: no-trend synthetic ratio of the spread of R across histories to the bootstrap-implied sd


def load():
    rows = list(csv.DictReader(open(RUN / "data" / "energy_daily.csv", newline="")))
    start = date.fromisoformat(rows[0]["date"])
    assert all(date.fromisoformat(r["date"]) == start + timedelta(i) for i, r in enumerate(rows)), "date grid"
    cols = {c: [float(r[c]) if r[c] != "" else np.nan for r in rows] for c in LAKES + ["NZ", "SI", "NI"]}
    q = list(csv.DictReader(open(RUN / "data" / "quality_daily.csv", newline="")))
    bad = [any(r[k] in BAD_QUALITY for k in LAKES) for r in q]
    return start, cols, bad


def run_backtest(series, h, min_year=None, bad_series=None, origin_years=bt.ORIGIN_YEARS):
    """Per-origin records for one region and horizon."""
    years = range(bt.FIRST_MEMBER_YEAR, max(origin_years) + 1)
    S = bt.window_table(series, h, years, bt.ORIGIN_MD)
    B = bt.window_table(bad_series, h, years, bt.ORIGIN_MD) if bad_series is not None else None
    out = []
    for Y in origin_years:
        for k, (m, d) in enumerate(bt.ORIGIN_MD):
            x = S[Y][k]
            if np.isnan(x):
                out.append(dict(Y=Y, m=m, d=d, x=np.nan, dropped="outcome window incomplete"))
                continue
            my = [y for y in range(bt.FIRST_MEMBER_YEAR, Y)]
            mv = [S[y][k] for y in my]
            if B is not None:       # secondary 8: drop member years with a flagged day in the member window
                mv = [v if B[y][k] == 0 else np.nan for y, v in zip(my, mv)]
            e0, e1, e2, b = bt.ensembles(my, mv, Y, min_year=min_year)
            rec = dict(Y=Y, m=m, d=d, x=x, n0=len(e0), n1=len(e1), slope=b, dropped="")
            for name, e in (("E0", e0), ("E1", e1), ("E2", e2)):
                for tau in bt.TAUS:
                    q = bt.q7(e, tau)
                    rec[f"q_{name}_{tau}"] = q
                    rec[f"L_{name}_{tau}"] = bt.pinball(q, x, tau)
                rec[f"crps_{name}"] = bt.crps(e, x)
            out.append(rec)
    return out


def by_year(recs, key):
    ys = sorted({r["Y"] for r in recs})
    return np.array([sum(r[key] for r in recs if r["Y"] == y and not r["dropped"]) for y in ys])


def compare(recs, a, b, seed=SEED):
    r, lo, hi = bt.ratio_ci(by_year(recs, a), by_year(recs, b), reps=REPS, block=BLOCK, seed=seed)
    wlo, whi = r - WIDEN * (r - lo), r + WIDEN * (hi - r)       # D2 sensitivity, not confirmatory
    return dict(R=r, ci95=[lo, hi], verdict_rule=bt.verdict_h1(r, lo, hi),
                ci95_widened=[wlo, whi], verdict_widened=bt.verdict_h1(r, wlo, whi),
                n_origins=sum(1 for x in recs if not x["dropped"]), n_dropped=sum(1 for x in recs if x["dropped"]))


def h2_shares(daily_si, start):
    """Winter (May-Sep) share of calendar-year SI energy inflow, 1932-2025."""
    rows = []
    for y in range(1932, 2026):
        tot = win = 0.0
        ok = True
        d = date(y, 1, 1)
        while d.year == y:
            v = daily_si[(d - start).days]
            if np.isnan(v):
                ok = False
                break
            tot += v
            if 5 <= d.month <= 9:
                win += v
            d += timedelta(1)
        rows.append(dict(year=y, annual=tot if ok else np.nan, winter=win if ok else np.nan,
                         share=100 * win / tot if ok else np.nan))
    return rows


def period_diff_ci(early, late, reps=REPS, block=BLOCK, seed=SEED):
    e, l_ = np.asarray(early), np.asarray(late)
    diff = l_.mean() - e.mean()
    ie = bt.block_bootstrap_years(len(e), block, reps, seed)
    il = bt.block_bootstrap_years(len(l_), block, reps, seed + 1)
    db = l_[il].mean(axis=1) - e[ie].mean(axis=1)
    lo, hi = np.percentile(db, [2.5, 97.5])
    return float(diff), float(lo), float(hi)


def trend_ci(years, vals, reps=REPS, block=BLOCK, seed=SEED):
    """Theil-Sen slope per decade, CI by circular block bootstrap of residuals around the fitted line."""
    y = np.asarray(years, float)
    v = np.asarray(vals, float)
    b = bt.theil_sen_slope(y, v)
    a = float(np.median(v - b * y))
    res = v - (a + b * y)
    idx = bt.block_bootstrap_years(len(y), block, reps, seed)
    bs = np.array([bt.theil_sen_slope(y, a + b * y + res[i]) for i in idx])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return 10 * b, 10 * float(lo), 10 * float(hi)


def main():
    start, cols, bad = load()
    ser = {reg: bt.Series(start, cols[reg]) for reg in ("NZ", "SI", "NI")}
    bad_ser = bt.Series(start, np.array(bad, dtype=float))
    res, allrecs = {}, []

    recs = {}
    for reg in ("NZ", "SI", "NI"):
        for h in (91, 182, 364):
            if reg != "NZ" and h != 364:
                continue
            recs[(reg, h)] = run_backtest(ser[reg], h)
            for r in recs[(reg, h)]:
                allrecs.append(dict(region=reg, h=h, **r))
    P = recs[("NZ", 364)]
    res["H1_NZ_h364_tau0.10_E2_vs_E0"] = compare(P, "L_E0_0.1", "L_E2_0.1")
    res["H3_NZ_h364_tau0.04_E2_vs_E0"] = compare(P, "L_E0_0.04", "L_E2_0.04")
    # secondaries
    res["S1_NZ_h364_tau0.10_E1_vs_E0"] = compare(P, "L_E0_0.1", "L_E1_0.1")
    res["S1_NZ_h364_tau0.04_E1_vs_E0"] = compare(P, "L_E0_0.04", "L_E1_0.04")
    for h in (91, 182, 364):
        for tau in bt.TAUS:
            for ch in ("E1", "E2"):
                res[f"S2_NZ_h{h}_tau{tau}_{ch}_vs_E0"] = compare(recs[("NZ", h)], f"L_E0_{tau}", f"L_{ch}_{tau}")
        for ch in ("E1", "E2"):
            res[f"S2_NZ_h{h}_crps_{ch}_vs_E0"] = compare(recs[("NZ", h)], "crps_E0", f"crps_{ch}")
    for reg in ("SI", "NI"):
        for tau in (0.04, 0.1):
            res[f"S3_{reg}_h364_tau{tau}_E2_vs_E0"] = compare(recs[(reg, 364)], f"L_E0_{tau}", f"L_E2_{tau}")
    late = [r for r in P if r["Y"] >= 1990]
    for tau in (0.04, 0.1):
        res[f"S4_NZ_h364_tau{tau}_origins1990_E2_vs_E0"] = compare(late, f"L_E0_{tau}", f"L_E2_{tau}")
    d = [r["L_E0_0.1"] - r["L_E2_0.1"] for r in P if not r["dropped"]]
    res["S5_DM_NZ_h364_tau0.10"] = dict(mean_diff=float(np.mean(d)), dm_stat=bt.newey_west_dm(d, 104), lag=104)
    r1950 = run_backtest(ser["NZ"], 364, min_year=1950)
    for tau in (0.04, 0.1):
        res[f"S7_NZ_h364_tau{tau}_members1950_E2_vs_E0"] = compare(r1950, f"L_E0_{tau}", f"L_E2_{tau}")
    rq = run_backtest(ser["NZ"], 364, bad_series=bad_ser)
    nflag = int(np.sum(bad))
    res["S8_quality"] = dict(flagged_days=nflag, mean_members=float(np.mean([r["n0"] for r in rq if not r["dropped"]])))
    if all(r["n0"] >= 10 for r in rq if not r["dropped"]):
        for tau in (0.04, 0.1):
            res[f"S8_NZ_h364_tau{tau}_quality_E2_vs_E0"] = compare(rq, f"L_E0_{tau}", f"L_E2_{tau}")
    # S9: size of the difference in GWh, origins in 2024, and the May-Sep 2024 window
    o24 = [r for r in P if r["Y"] == 2024 and not r["dropped"]]
    s9 = {f"mean_q_{e}_{t}": float(np.mean([r[f"q_{e}_{t}"] for r in o24])) for e in ("E0", "E2") for t in (0.04, 0.1)}
    win = [ser["NZ"].window(date(y, 5, 1), 153) for y in range(1932, 2024)]
    e0, _, e2, b = bt.ensembles(list(range(1932, 2024)), win, 2024)
    s9.update({f"maysep2024_q_{n}_{t}": bt.q7(e, t) for n, e in (("E0", e0), ("E2", e2)) for t in (0.04, 0.1)})
    s9["maysep2024_slope_gwh_per_year"] = b
    res["S9_size_GWh"] = s9

    # H2
    sh = h2_shares(cols["SI"], start)
    early = [r["share"] for r in sh if 1932 <= r["year"] <= 1976]
    later = [r["share"] for r in sh if 1981 <= r["year"] <= 2025]
    assert not np.isnan(early + later).any(), "H2: a year is incomplete"
    dlt, lo, hi = period_diff_ci(early, later)
    res["H2_SI_winter_share_diff"] = dict(delta_points=dlt, ci95=[lo, hi], mean_1932_1976=float(np.mean(early)),
                                          mean_1981_2025=float(np.mean(later)))
    with open(TAB / "h2_shares.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "annual", "winter", "share"])
        w.writeheader()
        w.writerows(sh)
    # S6: lake by lake
    lt = []
    for k in LAKES:
        s = h2_shares(cols[k], start)
        ys = [r["year"] for r in s]
        a = trend_ci(ys, [r["annual"] for r in s])
        b_ = trend_ci(ys, [r["share"] for r in s])
        lt.append(dict(lake=k, annual_slope_gwh_per_decade=a[0], annual_ci_lo=a[1], annual_ci_hi=a[2],
                       mean_annual_gwh=float(np.mean([r["annual"] for r in s])),
                       winter_share_slope_points_per_decade=b_[0], share_ci_lo=b_[1], share_ci_hi=b_[2]))
    with open(TAB / "lake_trends.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lt[0]))
        w.writeheader()
        w.writerows(lt)
    res["mean_annual_NZ_gwh_1932_2025"] = float(np.mean([r["annual"] for r in h2_shares(cols["NZ"], start)]))

    h1, h3 = res["H1_NZ_h364_tau0.10_E2_vs_E0"], res["H3_NZ_h364_tau0.04_E2_vs_E0"]
    h2 = res["H2_SI_winter_share_diff"]
    v2 = ("Supported" if h2["delta_points"] >= 2.0 and h2["ci95"][0] > 0 else
          "Refuted" if h2["ci95"][1] < 2.0 else "Inconclusive")
    verdicts = {"H1": h1["verdict_rule"], "H2": v2, "H3": h3["verdict_rule"]}
    (TAB / "verdicts.json").write_text(json.dumps(verdicts, indent=1))
    (TAB / "backtest_results.json").write_text(json.dumps(res, indent=1))
    keys = sorted({k for r in allrecs for k in r})
    with open(TAB / "backtest_origins.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(allrecs)
    print(json.dumps(verdicts))


if __name__ == "__main__":
    main()
