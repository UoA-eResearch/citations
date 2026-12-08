"""Reviewer re-implementation of the primary BSS and its circular block bootstrap from pairs.csv (own code, not
crw_lib.bss_ci). Also: block-length sensitivity (13, 26, 52, 104), a year-block bootstrap, reliability bins,
Murphy decomposition, misses/false alarms, and every report number that comes from pairs.csv.

  python3 -I review/reviewer_checks/rc2_bss_bootstrap.py
"""
import csv
import json
import os

import numpy as np

RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(RUN, "review", "reviewer_checks")


def load(sample):
    rows = []
    with open(os.path.join(RUN, "results", "tables", sample, "pairs.csv")) as fh:
        for r in csv.DictReader(fh):
            if r["hawaii"] == "0":
                rows.append(r)
    return rows


def per_issue(rows, a, b, e="e"):
    ics = sorted({r["ic"] for r in rows})
    ix = {k: n for n, k in enumerate(ics)}
    A = np.zeros(len(ics)); B = np.zeros(len(ics))
    for r in rows:
        y = float(r[e])
        A[ix[r["ic"]]] += (float(r[a]) - y) ** 2
        B[ix[r["ic"]]] += (float(r[b]) - y) ** 2
    return ics, A, B


def circ_boot(A, B, L, reps, seed):
    rng = np.random.default_rng(seed)
    n = len(A)
    nb = int(np.ceil(n / L))
    out = np.empty(reps)
    for k in range(reps):
        starts = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(L)) % n for s in starts])[:n]
        out[k] = 1 - A[idx].sum() / B[idx].sum()
    return out


def main():
    prim = load("primary")
    res = {}
    ics, A, B = per_issue(prim, "p_o", "p_b")
    y = np.array([float(r["e"]) for r in prim])
    po = np.array([float(r["p_o"]) for r in prim]); pb = np.array([float(r["p_b"]) for r in prim])
    pc = np.array([float(r["p_c"]) for r in prim])
    res["n_pairs"] = len(prim); res["n_issues"] = len(ics); res["event_rate"] = float(y.mean())
    res["bs_o"] = float(((po - y) ** 2).mean()); res["bs_b"] = float(((pb - y) ** 2).mean())
    res["bs_c"] = float(((pc - y) ** 2).mean())
    res["bss"] = float(1 - A.sum() / B.sum())
    res["boot"] = {}
    for L in (13, 26, 52, 104):
        bb = circ_boot(A, B, L, 9999, 777)
        lo, hi = np.percentile(bb, [2.5, 97.5])
        res["boot"][str(L)] = dict(lo=float(lo), hi=float(hi), share_ge_005=float((bb >= 0.05).mean()),
                                   share_le_0=float((bb <= 0).mean()),
                                   lo_w175=float(res["bss"] - 1.75 * (res["bss"] - lo)),
                                   hi_w175=float(res["bss"] + 1.75 * (hi - res["bss"])))
    # whole-calendar-year bootstrap (8 years, 2019-2026; partial years at both ends)
    yrs = sorted({ic[:4] for ic in ics})
    Ay = np.array([sum(A[k] for k, ic in enumerate(ics) if ic[:4] == yy) for yy in yrs])
    By = np.array([sum(B[k] for k, ic in enumerate(ics) if ic[:4] == yy) for yy in yrs])
    rng = np.random.default_rng(5)
    yb = []
    for _ in range(9999):
        k = rng.integers(0, len(yrs), len(yrs))
        yb.append(1 - Ay[k].sum() / By[k].sum())
    res["year_bootstrap"] = dict(years=yrs, bss_by_year=[float(1 - a / b) for a, b in zip(Ay, By)],
                                 lo=float(np.percentile(yb, 2.5)), hi=float(np.percentile(yb, 97.5)))
    # leave-one-year-out
    res["leave_one_year_out"] = {yy: float(1 - (Ay.sum() - Ay[k]) / (By.sum() - By[k])) for k, yy in enumerate(yrs)}
    # reliability bins and Murphy
    def murphy(p):
        k = np.clip(np.rint(p * 10).astype(int), 0, 10)
        rel = res_ = 0.0; tab = []
        for b in range(11):
            m = k == b
            if m.sum() == 0:
                continue
            rel += m.sum() * (p[m].mean() - y[m].mean()) ** 2
            res_ += m.sum() * (y[m].mean() - y.mean()) ** 2
            tab.append([b / 10, int(m.sum()), float(p[m].mean()), float(y[m].mean())])
        return dict(rel=rel / len(y), res=res_ / len(y), unc=float(y.mean() * (1 - y.mean())), bins=tab)
    res["murphy_o"] = murphy(po); res["murphy_b"] = murphy(pb)
    res["mean_p_o"] = float(po.mean()); res["mean_p_b"] = float(pb.mean())
    res["events"] = int(y.sum()); res["events_po0"] = int(((po == 0) & (y == 1)).sum())
    res["events_pb_lt_01"] = int(((pb < 0.1) & (y == 1)).sum())
    res["n_po_ge_08"] = int((po >= 0.8 - 1e-9).sum()); res["events_po_ge_08"] = int(((po >= 0.8 - 1e-9) & (y == 1)).sum())
    res["po0_n"] = int((po == 0).sum()); res["po0_event_rate"] = float(y[po == 0].mean())
    # AUC (Mann-Whitney, ties = 0.5)
    def auc(p):
        from itertools import groupby
        order = np.argsort(p, kind="mergesort")
        ps = p[order]; ys = y[order]
        ranks = np.empty(len(p))
        i = 0
        while i < len(p):
            j = i
            while j + 1 < len(p) and ps[j + 1] == ps[i]:
                j += 1
            ranks[i:j + 1] = (i + j) / 2 + 1
            i = j + 1
        n1 = ys.sum(); n0 = len(ys) - n1
        return float((ranks[ys == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    res["auc_o"] = auc(po); res["auc_b"] = auc(pb)
    # by year event rate
    res["event_rate_by_year"] = {yy: float(np.mean([float(r["e"]) for r in prim if r["ic"][:4] == yy])) for yy in yrs}
    # ENSO subsets (RONI at issue as stored)
    roni = np.array([float(r["roni"]) for r in prim])
    for name, m in (("el_nino", roni >= 0.5), ("la_nina", roni <= -0.5), ("neutral", (roni > -0.5) & (roni < 0.5))):
        sub = [r for r, k in zip(prim, m) if k]
        _, a, b = per_issue(sub, "p_o", "p_b")
        res[f"S6_{name}"] = dict(n_issues=len(a), bss=float(1 - a.sum() / b.sum()))
    # E1 check: table from secondary
    sec = load("secondary")
    ys = np.array([float(r["e"]) for r in sec]); ls = np.rint(np.array([float(r["p_o"]) for r in sec]) * 10).astype(int)
    tab = {k: (ys[ls == k].sum() + 0.5) / ((ls == k).sum() + 1) for k in range(11)}
    pe1 = np.array([tab[k] for k in np.rint(po * 10).astype(int)])
    res["E1_bs"] = float(((pe1 - y) ** 2).mean()); res["E1_bss"] = float(1 - res["E1_bs"] / res["bs_b"])
    res["E1_table"] = {k / 10: float(v) for k, v in tab.items()}
    # E2-style: binned recalibration of both forecasts with the same 11-level binning (fair comparison)
    def binned(p, nb):
        k = np.clip(np.rint(p * (nb - 1)).astype(int), 0, nb - 1)
        f = {b: y[k == b].mean() for b in range(nb) if (k == b).any()}
        return np.array([f[b] for b in k])
    res["E2_alt_binned11_both"] = float(1 - ((binned(po, 11) - y) ** 2).mean() / ((binned(pb, 11) - y) ** 2).mean())
    res["E2_alt_binned21_baseline"] = float(1 - ((binned(po, 11) - y) ** 2).mean() / ((binned(pb, 21) - y) ** 2).mean())
    json.dump(res, open(os.path.join(OUT, "rc2_out.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("murphy_o", "murphy_b")}, indent=0)[:4000])


if __name__ == "__main__":
    main()
