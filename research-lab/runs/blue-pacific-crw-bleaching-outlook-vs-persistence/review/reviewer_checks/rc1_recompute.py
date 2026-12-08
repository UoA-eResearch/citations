"""Reviewer re-implementation (independent of code/crw_lib.py, baseline.py, score.py).

Recomputes, from the raw files, for every primary issue x study station:
  P_O (90th pct 'higher' of cell probabilities inside the polygon, matplotlib.path point-in-polygon, lon in 0-360),
  E (BAA_7day_max >= 3 on d with d-6 >= start, d < stop), the window rule, the date_issued rule,
and compares with results/tables/primary/pairs.csv. Also checks the percentile-file orientation and whether the
four-month composite equals the max of the weekly layers inside the window.

  venv/bin/python -I review/reviewer_checks/rc1_recompute.py  (from the run folder)
"""
import calendar
import csv
import glob
import json
import os
import re
import sys
from datetime import date, datetime, timedelta

import numpy as np
import netCDF4
from matplotlib.path import Path as MPath

RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(RUN, "data", "raw")
OUT = os.path.join(RUN, "review", "reviewer_checks")

STUDY = """chesterfield_islands eastern_new_caledonia fiji papua_new_guinea solomon_islands vanuatu west_papua
western_new_caledonia eastern_fsm gilbert_islands guam marshall_islands nauru northern_cnmi palau phoenix_islands
western_fsm austral_islands easter_island marquesas_islands northern_cook_islands northern_line_islands northern_tonga
pitcairn samoas society_archipelago southern_cook_islands southern_line_islands southern_tonga tuamotu_archipelago
tuvalu wallis_futuna howland_baker johnston_atoll wake_atoll""".split()
assert len(STUDY) == 35


def read_station(name):
    baa = {}
    with open(os.path.join(RAW, "stations", name + ".txt")) as fh:
        started = False
        for ln in fh:
            if ln.startswith("YYYY"):
                started = True
                continue
            if not started:
                continue
            f = ln.split()
            if len(f) < 10:
                continue
            d = date(int(f[0]), int(f[1]), int(f[2]))
            baa[d] = float(f[9])
    return baa


def window_rule(t0):
    start = t0 + timedelta(days=8)
    wk_end = start + timedelta(days=6)
    m = wk_end.month + 3
    y = wk_end.year + (m - 1) // 12
    m = (m - 1) % 12 + 1
    d = date(y, m, calendar.monthrange(y, m)[1])
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return start, d + timedelta(days=1)


def p90_higher(v):
    v = np.sort(np.asarray(v))
    k = int(np.ceil(0.9 * (len(v) - 1)))
    return float(v[k])


def polygons():
    d = json.load(open(os.path.join(RAW, "meta", "vs_polygons.json")))
    out, holes = {}, {}
    for ft in d["features"]:
        g = ft["geometry"]
        k = ft["properties"]["gauge_page"].replace(".php", "")
        if g["type"] == "Polygon":
            polys = [g["coordinates"]]
        elif g["type"] == "MultiPolygon":
            polys = g["coordinates"]
        else:
            continue
        for p in polys:
            out.setdefault(k, []).append(p[0])
            holes[k] = holes.get(k, 0) + len(p) - 1
    return out, holes


def cells_for(rings, lat, lon, valid):
    LON, LAT = np.meshgrid(lon, lat)
    pts = np.column_stack([LON.ravel(), LAT.ravel()])
    inside = np.zeros(LON.size, bool)
    span = []
    for r in rings:
        xy = np.array(r, float)
        xy[:, 0] = np.mod(xy[:, 0], 360.0)
        span.append(float(xy[:, 0].max() - xy[:, 0].min()))
        inside |= MPath(xy).contains_points(pts)
    inside = inside.reshape(LON.shape) & valid
    idx = list(zip(*np.where(inside)))
    return idx, max(span)


def main():
    pairs = {}
    with open(os.path.join(RUN, "results", "tables", "primary", "pairs.csv")) as fh:
        for r in csv.DictReader(fh):
            pairs[(r["ic"], r["station"])] = r
    pat = re.compile(r"cfsv2_outlook-(\d{3})perc_4mon-and-wkly_v5_icwk(\d{8})_for_(\d{8})to(\d{8})\.nc")
    files = {}
    for p in glob.glob(os.path.join(RAW, "outlook", "*", "*.nc")):
        m = pat.fullmatch(os.path.basename(p))
        if m and m.group(2) >= "20190428":
            files.setdefault(m.group(2), {})[int(m.group(1))] = p
    st = {s: read_station(s) for s in STUDY}
    cutoff = min(max(st[s]) for s in STUDY)
    polys, holes = polygons()
    res = dict(cutoff=str(cutoff), issues_listed=len(files), drop={}, n_compared=0, po_mismatch=[], e_mismatch=[],
               rule_mismatch=[], orientation=dict(cells_checked=0, violations=0, cells_lvl10_gt_lvl100=0),
               composite_vs_weekly=dict(issues=0, cells_equal=0, cells_total=0, comp_gt_weekmax=0,
                                        comp_lt_weekmax=0), cells={}, holes={s: holes.get(s, 0) for s in STUDY})
    cellcache = None
    mine = {}
    for ic in sorted(files):
        fs = files[ic]
        t0 = datetime.strptime(ic, "%Y%m%d").date()
        if sorted(fs) != list(range(10, 101, 10)):
            res["drop"].setdefault("incomplete", []).append(ic)
            continue
        stack, weekly = [], []
        for pc in range(10, 101, 10):
            with netCDF4.Dataset(fs[pc]) as d:
                if pc == 10:
                    lat = np.asarray(d["lat"][:])
                    lon = np.asarray(d["lon"][:])
                    valid = np.asarray(d["surface_flag"][:]) == 0
                    start = datetime.strptime(d.getncattr("start_time")[:8], "%Y%m%d").date()
                    stop = datetime.strptime(d.getncattr("stop_time")[:8], "%Y%m%d").date()
                    issued = datetime.strptime(d.getncattr("date_issued")[:8], "%Y%m%d").date()
                    wk = {}
                    for k in range(1, 21):
                        v = d[f"CRW_BAA_Week_{k:02d}"]
                        wk[k] = (datetime.strptime(v.getncattr("start_time")[:8], "%Y%m%d").date(),
                                 datetime.strptime(v.getncattr("stop_time")[:8], "%Y%m%d").date())
                a = np.ma.filled(d["CRW_BAA_FourMonth"][0], -1).astype(int)
                stack.append(a)
                if pc == 50:
                    inwin = [k for k in range(1, 21) if wk[k][0] >= start and wk[k][1] <= stop]
                    wmax = np.max([np.ma.filled(d[f"CRW_BAA_Week_{k:02d}"][0], -1).astype(int) for k in inwin], axis=0)
                    c = valid & (a >= 0)
                    cv = res["composite_vs_weekly"]
                    cv["issues"] += 1
                    cv["cells_total"] += int(c.sum())
                    cv["cells_equal"] += int((a[c] == wmax[c]).sum())
                    cv["comp_gt_weekmax"] += int((a[c] > wmax[c]).sum())
                    cv["comp_lt_weekmax"] += int((a[c] < wmax[c]).sum())
                    cv.setdefault("weeks_in_window_counts", {})
                    key = f"{inwin[0]}-{inwin[-1]}"
                    cv["weeks_in_window_counts"][key] = cv["weeks_in_window_counts"].get(key, 0) + 1
        S = np.stack(stack)  # (10, ny, nx), p ascending
        ok = valid & (S.min(0) >= 0)
        o = res["orientation"]
        o["cells_checked"] += int(ok.sum())
        o["violations"] += int(((np.diff(S, axis=0) > 0) & ok[None]).sum())
        o["cells_lvl10_gt_lvl100"] += int(((S[0] > S[9]) & ok).sum())
        rule = window_rule(t0)
        if (start, stop) != rule:
            res["rule_mismatch"].append(ic)
        if (issued - t0).days > 14:
            res["drop"].setdefault("late", []).append([ic, (issued - t0).days])
            continue
        if stop - timedelta(days=1) > cutoff:
            res["drop"].setdefault("after_cutoff", []).append(ic)
            continue
        # cell probability: largest p with level >= 3
        hit = S >= 3
        pc_grid = np.zeros(S.shape[1:])
        for k in range(10):
            pc_grid = np.where(hit[k], (k + 1) / 10.0, pc_grid)
        if cellcache is None:
            cellcache = {}
            for s in STUDY:
                idx, span = cells_for(polys[s], lat, lon, valid)
                cellcache[s] = idx
                res["cells"][s] = dict(n=len(idx), max_ring_lon_span=span)
        for s in STUDY:
            idx = cellcache[s]
            if not idx:
                continue  # Nauru fallback: compared separately
            po = p90_higher([pc_grid[j, i] for j, i in idx])
            a0 = start + timedelta(days=6)
            days = [a0 + timedelta(days=n) for n in range((stop - a0).days)]
            vals = [st[s].get(dd) for dd in days]
            e = None if any(v is None for v in vals) else int(any(v >= 3 for v in vals))
            mine[(ic, s)] = (po, e)
            r = pairs.get((ic, s))
            if r is None:
                continue
            res["n_compared"] += 1
            if abs(float(r["p_o"]) - po) > 1e-9:
                res["po_mismatch"].append([ic, s, r["p_o"], po])
            if e is None or int(r["e"]) != e:
                res["e_mismatch"].append([ic, s, r["e"], e])
    res["n_mine_pairs"] = len(mine)
    res["mine_missing_e"] = sum(1 for v in mine.values() if v[1] is None)
    res["pairs_csv_study_rows"] = sum(1 for k, r in pairs.items() if r["hawaii"] == "0")
    res["pairs_csv_rows_not_in_mine"] = sum(1 for k, r in pairs.items() if r["hawaii"] == "0" and k not in mine
                                            and k[1] != "nauru")
    res["lab_cells"] = {s: int(next(r["n_cells"] for k, r in pairs.items() if k[1] == s)) for s in STUDY}
    res["po_mismatch_n"] = len(res["po_mismatch"])
    res["e_mismatch_n"] = len(res["e_mismatch"])
    res["po_mismatch"] = res["po_mismatch"][:30]
    res["e_mismatch"] = res["e_mismatch"][:30]
    json.dump(res, open(os.path.join(OUT, "rc1_out.json"), "w"), indent=1, default=str)
    with open(os.path.join(OUT, "rc1_mine.csv"), "w") as fh:
        w = csv.writer(fh)
        w.writerow(["ic", "station", "p_o", "e"])
        for (ic, s), (po, e) in sorted(mine.items()):
            w.writerow([ic, s, po, e])
    print(json.dumps({k: v for k, v in res.items() if k not in ("cells", "po_mismatch", "e_mismatch")}, default=str))


if __name__ == "__main__":
    main()
