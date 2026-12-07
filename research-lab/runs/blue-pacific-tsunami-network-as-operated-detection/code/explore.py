"""Exploratory checks after the main results (post-result; not preregistered; no verdicts).

  venv/bin/python -I code/explore.py   -> results/tables/explore.json

E1  H2 with a month-block bootstrap CI (the plan's Wilson interval treats source-days as independent).
E2  H2 by source region.
E3  Mean minutes lost by year, split into source-days where the operated network has a station within 60 min of
    travel time and those where it does not; and the share of the year's minutes lost from the 5% largest losses.
E4  Blind source-days (H2) by the designed network's nearest station that day: how concentrated the blind days are on
    a few stations (the share from the top 3 stations), with station ids and owner classes. Not a ranking of operators:
    a station matters here only because of where it sits relative to the sources.
E5  H1's statistic before and after the NZ DART network (days before 2019-12-13 and from 2020-01-01), with H1's
    month-block interval (the interval was added after the first E5 numbers were seen).
E6  Reporting days by year for the stations nearest the three trench regions' sources (the designed network's
    nearest station on at least 5% of source-days), to explain years with large losses.
E7  GeoNet down-days (installed, not reporting) inside a sensor deployment versus between deployments.
"""
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
import sys

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import analysis as A  # noqa: E402


def main():
    z, src, TT = A.load()
    keys, cls = list(z["keys"]), list(z["cls"])
    des = z["installed"] & ~z["not_arch"]
    op = des & (z["slots"] >= 48)
    nday = des.shape[1]
    days = [A.D0 + timedelta(days=i) for i in range(nday)]
    months = np.array([d.year * 12 + d.month for d in days])
    years = np.array([d.year for d in days])
    Td0, To0 = A.detection(TT, des, 0.0), A.detection(TT, op, 0.0)
    elig, blind = Td0 <= 30.0, (Td0 <= 30.0) & (To0 > 30.0)
    out = {}
    # E1
    um = np.unique(months)
    idx = {m: np.flatnonzero(months == m) for m in um}
    rng = np.random.default_rng(A.SEED)
    boots = []
    for _ in range(A.B):
        cols = np.concatenate([idx[m] for m in rng.choice(um, size=len(um), replace=True)])
        boots.append(blind[:, cols].sum() / max(1, elig[:, cols].sum()))
    boots = np.sort(boots)
    out["E1_H2_month_block_ci"] = [round(float(boots[int(0.025 * A.B)]), 4), round(float(boots[int(0.975 * A.B) - 1]), 4)]
    # E2
    out["E2_H2_by_region"] = {}
    for g in sorted({s["region"] for s in src}):
        rows = np.array([s["region"] == g for s in src])
        n, k = int(elig[rows].sum()), int(blind[rows].sum())
        out["E2_H2_by_region"][g] = {"eligible": n, "blind": k, "share": round(k / n, 4) if n else None}
    # E3
    Td, To = A.detection(TT, des), A.detection(TT, op)
    lost = np.where(np.isfinite(To) & np.isfinite(Td), To - Td, np.nan)
    e3 = {}
    for y in range(2016, 2026):
        m = years == y
        L = lost[:, m]
        near = To0[:, m] <= 60.0
        flat = np.sort(L[np.isfinite(L)])[::-1]
        top = flat[:max(1, int(0.05 * len(flat)))].sum() / max(1e-9, flat.sum())
        e3[str(y)] = {"mean_lost": round(float(np.nanmean(L)), 2),
                      "mean_lost_operated_within_60": round(float(np.nanmean(np.where(near, L, np.nan))), 2),
                      "mean_lost_operated_beyond_60": round(float(np.nanmean(np.where(~near, L, np.nan))), 2),
                      "share_source_days_operated_beyond_60": round(float(np.mean(~near)), 4),
                      "share_of_minutes_lost_from_top5pct": round(float(top), 4)}
    out["E3_minutes_lost_by_year"] = e3
    # E4
    near_station = Counter()
    for s in range(len(src)):
        M = np.where(des, TT[s], np.inf)
        k = M.argmin(axis=0)
        for d in np.flatnonzero(blind[s]):
            near_station[keys[k[d]]] += 1
    tot = sum(near_station.values())
    top3 = near_station.most_common(3)
    out["E4_blind_by_nearest_designed_station"] = {
        "blind_source_days": tot, "stations_involved": len(near_station),
        "top3": [{"station": s, "class": cls[keys.index(s)], "blind_source_days": n, "share": round(n / tot, 4)} for s, n in top3],
        "top3_share": round(sum(n for _, n in top3) / tot, 4)}
    # E5
    cut0, cut1 = (date(2019, 12, 13) - A.D0).days, (date(2020, 1, 1) - A.D0).days
    for name, sl in (("before_2019-12-13", slice(0, cut0)), ("from_2020", slice(cut1, nday))):
        Tdd, Too = Td[:, sl], To[:, sl]
        r_era, ci_era = A.ratio_block(Tdd, Too, months[sl])
        out.setdefault("E5_H1_by_era", {})[name] = {
            "R": round(r_era, 4), "ci95_month_block": [round(ci_era[0], 4), round(ci_era[1], 4)],
            "median_designed": round(float(np.median(Tdd)), 2), "median_operated": round(float(np.median(Too)), 2),
            "mean_lost": round(float(np.nanmean(lost[:, sl])), 2)}
    # E6
    nearest_counts = Counter()
    for s in range(len(src)):
        M = np.where(des, TT[s], np.inf)
        k = M.argmin(axis=0)
        for d in np.flatnonzero(des.any(axis=0)):
            nearest_counts[keys[k[d]]] += 1
    total = sum(nearest_counts.values())
    e6 = {}
    for st, n in nearest_counts.most_common():
        if n / total < 0.05:
            continue
        kk = keys.index(st)
        e6[st] = {"class": cls[kk], "share_of_source_days_as_nearest": round(n / total, 4),
                  "by_year": {str(y): {"designed_days": int(des[kk, years == y].sum()),
                                       "reporting_days": int(op[kk, years == y].sum())} for y in range(2016, 2026)}}
    out["E6_nearest_stations_reporting"] = e6
    # E7
    import csv
    from datetime import datetime
    inv = [r for r in csv.DictReader(open(A.TAB / "inventory.csv")) if r["source"] == "geonet"]
    e7 = {}
    for st in sorted({r["station"] for r in inv}):
        kk = keys.index(st)
        inside = np.zeros(nday, dtype=bool)
        for r in inv:
            if r["station"] != st:
                continue
            a0 = (datetime.strptime(r["first"][:10], "%Y-%m-%d").date() - A.D0).days
            b0 = (datetime.strptime(r["last"][:10], "%Y-%m-%d").date() - A.D0).days
            inside[max(0, a0):min(nday, b0 + 1)] = True
        down = des[kk] & ~op[kk]
        e7[st] = {"designed_days": int(des[kk].sum()), "down_days": int(down.sum()),
                  "down_inside_deployment": int((down & inside).sum()), "down_between_deployments": int((down & ~inside).sum())}
    out["E7_geonet_down_inside_vs_between"] = e7
    (A.TAB / "explore.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
