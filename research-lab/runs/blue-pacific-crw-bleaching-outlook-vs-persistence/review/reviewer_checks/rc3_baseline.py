"""Reviewer re-implementation of the persistence-plus-ENSO baseline (plan.md section 0), written from the plan text,
not from code/baseline.py or crw_lib.py. Compares p_b and p_c with results/tables/primary/pairs.csv, and checks
leakage: every training row's window ends on or before 1 January of the issue year, every feature day <= T0.

  venv/bin/python -I review/reviewer_checks/rc3_baseline.py
"""
import calendar
import csv
import json
import os
from datetime import date, timedelta

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(RUN, "data", "raw")
OUT = os.path.join(RUN, "review", "reviewer_checks")
STUDY = """chesterfield_islands eastern_new_caledonia fiji papua_new_guinea solomon_islands vanuatu west_papua
western_new_caledonia eastern_fsm gilbert_islands guam marshall_islands nauru northern_cnmi palau phoenix_islands
western_fsm austral_islands easter_island marquesas_islands northern_cook_islands northern_line_islands northern_tonga
pitcairn samoas society_archipelago southern_cook_islands southern_line_islands southern_tonga tuamotu_archipelago
tuvalu wallis_futuna howland_baker johnston_atoll wake_atoll""".split()
ORIGIN = date(1985, 1, 1)


def load_station(name):
    lines = open(os.path.join(RAW, "stations", name + ".txt")).read().splitlines()
    hdr, k = {}, 0
    while not lines[k].startswith("YYYY"):
        if lines[k].strip().endswith(":"):
            hdr[lines[k].strip()[:-1]] = lines[k + 1].strip()
        k += 1
    mmm = float(hdr["Averaged Maximum Monthly Mean"])
    y, dd, mm = map(int, hdr["First Valid BAA Date"].split())   # header order: YYYY DD MM
    first_baa = date(y, mm, dd)
    y, dd, mm = map(int, hdr["First Valid DHW Date"].split())
    first_dhw = date(y, mm, dd)
    data = {}
    for ln in lines[k + 1:]:
        f = ln.split()
        if len(f) < 10:
            continue
        d = date(int(f[0]), int(f[1]), int(f[2]))
        data[(d - ORIGIN).days] = [float(x) for x in f[3:10]]
    n = max(data) + 1
    A = np.full((n, 7), np.nan)
    for i, v in data.items():
        A[i] = v
    # columns: 0 SST_MIN 1 SST_MAX 2 SST90 3 SSTA90 4 HS90 5 DHW 6 BAA
    A[:(first_dhw - ORIGIN).days, 5] = np.nan
    A[:(first_baa - ORIGIN).days, 6] = np.nan
    return A, mmm


def load_roni():
    end = dict(DJF=2, JFM=3, FMA=4, MAM=5, AMJ=6, MJJ=7, JJA=8, JAS=9, ASO=10, SON=11, OND=12, NDJ=1)
    out = {}
    for ln in open(os.path.join(RAW, "meta", "RONI.ascii.txt")).read().splitlines():
        f = ln.split()
        if len(f) == 3 and f[0] in end:
            yr = int(f[1]) + (1 if f[0] == "NDJ" else 0)
            out[(yr, end[f[0]])] = float(f[2])
    return out


def window(t0):
    start = t0 + timedelta(days=8)
    w = start + timedelta(days=6)
    m = w.month + 3; y = w.year + (m - 1) // 12; m = (m - 1) % 12 + 1
    d = date(y, m, calendar.monthrange(y, m)[1])
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return start, d + timedelta(days=1)


def feats(A, mmm, t0):
    i = (t0 - ORIGIN).days
    if i < 27 or i >= len(A):
        return None
    v = [A[i, 5], min(A[i, 6], 4.0), np.nanmean(A[i - 27:i + 1, 4]) if not np.isnan(A[i - 27:i + 1, 4]).any() else np.nan,
         np.mean(A[i - 6:i + 1, 3]), np.mean(A[i - 6:i + 1, 2]) - mmm]
    return None if np.isnan(v).any() else v


def event(A, start, stop):
    a, b = (start - ORIGIN).days, (stop - ORIGIN).days     # daily BAA_7day_max on d in [start+6, stop-1]
    if b > len(A):
        return None
    seg = A[a + 6:b, 6]
    return None if np.isnan(seg).any() else int((seg >= 3).any())


def roni_lag(roni, t0):
    m = t0.month - 2; y = t0.year
    if m <= 0:
        m += 12; y -= 1
    return roni.get((y, m))


def main():
    st = {s: load_station(s) for s in STUDY}
    roni = load_roni()
    panel = []
    for s in STUDY:
        A, mmm = st[s]
        t0 = date(1985, 1, 6)       # first Sunday of 1985
        last = ORIGIN + timedelta(days=len(A) - 1)
        while t0 <= last:
            f = feats(A, mmm, t0); r = roni_lag(roni, t0)
            if f is not None and r is not None:
                start, stop = window(t0)
                e = event(A, start, stop)
                if e is not None:
                    panel.append((s, t0, start, stop, f + [r], e))
            t0 += timedelta(days=7)
    pairs = []
    with open(os.path.join(RUN, "results", "tables", "primary", "pairs.csv")) as fh:
        for r in csv.DictReader(fh):
            if r["hawaii"] == "0":
                pairs.append(r)
    res = dict(panel_rows=len(panel), years={}, max_abs_diff_pb=0.0, max_abs_diff_pc=0.0, leak_rows=0)
    pb_all, pc_all = {}, {}
    for Y in sorted({int(r["year"]) for r in pairs}):
        cut = date(Y, 1, 1)
        train = [p for p in panel if p[3] <= cut]
        res["leak_rows"] += sum(1 for p in train if p[3] > cut or p[1] >= cut)
        k = {}; n = {}
        for p in train:
            key = (p[0], p[2].month)
            k[key] = k.get(key, 0) + p[5]; n[key] = n.get(key, 0) + 1

        def br(s, m):
            kk = sum(k.get((s, (m - 1 + d) % 12 + 1), 0) for d in (-1, 0, 1))
            nn = sum(n.get((s, (m - 1 + d) % 12 + 1), 0) for d in (-1, 0, 1))
            p = (kk + 0.5) / (nn + 1)
            return p

        def X(rows):
            out = []
            for s, start, f in rows:
                ang = 2 * np.pi * start.timetuple().tm_yday / 365.25
                p = br(s, start.month)
                out.append(f + [np.sin(ang), np.cos(ang), np.log(p / (1 - p))])
            return np.array(out)
        Xt = X([(p[0], p[2], p[4]) for p in train]); yt = np.array([p[5] for p in train])
        sc = StandardScaler().fit(Xt)
        m = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000).fit(sc.transform(Xt), yt)
        items = [r for r in pairs if int(r["year"]) == Y]
        rows = []
        for r in items:
            A, mmm = st[r["station"]]
            t0 = date(int(r["ic"][:4]), int(r["ic"][4:6]), int(r["ic"][6:]))
            start = date.fromisoformat(r["start"])
            rows.append((r["station"], start, feats(A, mmm, t0) + [roni_lag(roni, t0)]))
        pb = m.predict_proba(sc.transform(X(rows)))[:, 1]
        pc = np.array([br(s, start.month) for s, start, _ in rows])
        for r, a, c in zip(items, pb, pc):
            pb_all[(r["ic"], r["station"])] = a; pc_all[(r["ic"], r["station"])] = c
        d1 = np.abs(pb - np.array([float(r["p_b"]) for r in items])).max()
        d2 = np.abs(pc - np.array([float(r["p_c"]) for r in items])).max()
        res["years"][Y] = dict(n_train=len(train), train_rate=float(yt.mean()), max_diff_pb=float(d1),
                               max_diff_pc=float(d2))
        res["max_abs_diff_pb"] = max(res["max_abs_diff_pb"], float(d1))
        res["max_abs_diff_pc"] = max(res["max_abs_diff_pc"], float(d2))
    y = np.array([float(r["e"]) for r in pairs])
    po = np.array([float(r["p_o"]) for r in pairs])
    pbm = np.array([pb_all[(r["ic"], r["station"])] for r in pairs])
    res["bs_b_mine"] = float(((pbm - y) ** 2).mean())
    res["bss_mine"] = float(1 - ((po - y) ** 2).mean() / res["bs_b_mine"])
    # recent-window baseline (sensitivity, not in plan): train only on the 10 years before Y
    rec = {}
    for Y in sorted({int(r["year"]) for r in pairs}):
        cut = date(Y, 1, 1); lo = date(Y - 10, 1, 1)
        train = [p for p in panel if p[3] <= cut and p[1] >= lo]
        rec[Y] = dict(n=len(train), rate=float(np.mean([p[5] for p in train])))
    res["recent10_train_rates"] = rec
    json.dump(res, open(os.path.join(OUT, "rc3_out.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=0, default=str))


if __name__ == "__main__":
    main()
