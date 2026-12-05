"""Synthetic check of the detector and the district bootstrap (plan.md section 4). Uses no real data.

Each world has 20 districts × 30 specialties. A cell's long-waiter stock follows a log random walk with drift (growth
2017-2023, decline from mid-2024) and AR(1) month noise, and some cells are small. In the analysis window, sweeps are
injected into a random 15% of cells: a one-month removal of 20-40% of the stock, district-clustered (half the
districts carry most sweeps). The check reports:
  - recall of injected sweeps (flagged in their month);
  - the leave-one-year-out baseline flag rate (no sweeps are injected in baseline years);
  - the window flag rate in cells without sweeps;
  - coverage of the true share A* = (sum of D over truly swept cell-months) / F by the district bootstrap of A.

  venv/bin/python -I code/synthetic_checks.py   -> results/tables/synthetic_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

months = pd.period_range("2015-01", "2026-06", freq="M")
rng = np.random.default_rng(L.SEED)  # reset per detector in the loop below


def world():
    rows, truth = [], []
    hot = set(rng.choice(20, 10, replace=False))
    for dname in range(20):
        for s in range(30):
            lvl = np.exp(rng.uniform(np.log(15), np.log(800)))
            x, e = np.log(lvl), 0.0
            series = []
            for m in months:
                drift = 0.004 if m < pd.Period("2017-01", "M") else (0.012 if m < pd.Period("2024-07", "M") else -0.02)
                e = 0.5 * e + rng.normal(0, 0.06)
                x += drift
                series.append(np.exp(x + e))
            series = np.array(series)
            p_sweep = 0.25 if dname in hot else 0.05
            if rng.random() < p_sweep:
                k = rng.integers(0, len(L.WIN))
                t = months.get_loc(L.WIN[k])
                cut = rng.uniform(0.2, 0.4)
                series[t:] *= (1 - cut)
                truth.append((dname, s, L.WIN[k]))
            for m, v in zip(months, np.round(series)):
                rows.append((dname, s, m, v))
    d = pd.DataFrame(rows, columns=["District", "Specialty", "month", "L"])
    return d, set(truth)


def run(detector):
    res = dict(recall=[], loo_fp_rate=[], window_fp_rate=[], cover=0, worlds=0, A=[], A_true=[])
    wrng_state = rng.bit_generator.state
    for w in range(40):
        d, truth = world()
        Lw = L.wide(d, "L")
        D = Lw.shift(1, axis=1) - Lw
        if detector == "raw (lead)":
            thr, n = L.thresholds(D, L.BASE)
            f, ok, _ = L.flags(Lw, thr, list(L.WIN))
            fb, okb = L.loo_baseline_flags(Lw, D)
        else:
            E, _ = L.excess(Lw)
            thr, n = L.thresholds_e(E, L.BASE)
            f, ok, _ = L.flags_e(Lw, E, thr, list(L.WIN))
            fb, okb = L.loo_baseline_flags_e(Lw, E)
        flagged = {(i[0], i[1], m) for i, row in f.iterrows() for m, v in row.items() if v}
        res["recall"].append(len(flagged & truth) / max(1, len(truth)))
        swept_cells = {(a, b) for a, b, _ in truth}
        clean = [i for i in f.index if i not in swept_cells]
        res["window_fp_rate"].append(float(f.loc[clean].to_numpy().sum() / max(1, ok.loc[clean].to_numpy().sum())))
        res["loo_fp_rate"].append(float(fb.to_numpy().sum() / okb.to_numpy().sum()))
        Fd = (Lw[pd.Period("2024-06", "M")] - Lw[pd.Period("2026-06", "M")]).groupby(level=0).sum()
        num = (D[list(L.WIN)].where(f, 0)).sum(axis=1).groupby(level=0).sum()
        tmask = pd.DataFrame(False, index=f.index, columns=f.columns)
        for a, b, m in truth:
            tmask.loc[(a, b), m] = True
        numt = (D[list(L.WIN)].where(tmask, 0)).sum(axis=1).groupby(level=0).sum()
        pdx = pd.DataFrame({"num": num, "F": Fd,
                            "fw": f.sum(axis=1).groupby(level=0).sum(), "okw": ok.sum(axis=1).groupby(level=0).sum(),
                            "fb": fb.sum(axis=1).groupby(level=0).sum(), "okb": okb.sum(axis=1).groupby(level=0).sum()})
        A = num.sum() / Fd.sum()
        net = lambda q: (q["num"] / q["F"]) * max(0.0, 1 - (q["fb"] / q["okb"]) / (q["fw"] / q["okw"])) if q["fw"] > 0 else 0.0  # noqa: E731
        An = net(pdx.sum())
        lo_n, hi_n, _ = L.district_boot(pdx, net, b=400, seed=L.SEED + w)
        res.setdefault("An", []).append(float(An)); res.setdefault("cover_n", []).append(lo_n <= ((numt.sum()) / Fd.sum()) <= hi_n)
        A_true = numt.sum() / Fd.sum()
        lo, hi, _ = L.district_boot(pdx, lambda s: s["num"] / s["F"], b=400, seed=L.SEED + w)
        res["cover"] += lo <= A_true <= hi
        res["worlds"] += 1
        res["A"].append(float(A)); res["A_true"].append(float(A_true))
    return dict(worlds=res["worlds"], recall_median=float(np.median(res["recall"])), recall_min=float(np.min(res["recall"])),
                loo_baseline_flag_rate_median=float(np.median(res["loo_fp_rate"])),
                window_flag_rate_clean_cells_median=float(np.median(res["window_fp_rate"])),
                bootstrap_coverage_of_true_share=res["cover"] / res["worlds"],
                A_minus_true_median=float(np.median(np.array(res["A"]) - np.array(res["A_true"]))),
                A_true_median=float(np.median(res["A_true"])),
                A_net_minus_true_median=float(np.median(np.array(res["An"]) - np.array(res["A_true"]))),
                bootstrap_coverage_net=float(np.mean(res["cover_n"])))


out = {}
for det in ("raw (lead)", "trend-adjusted (D1)"):
    rng = np.random.default_rng(L.SEED)
    out[det] = run(det)
    print(det, json.dumps(out[det]))
(L.TAB / "synthetic_checks.json").write_text(json.dumps(out, indent=1))
