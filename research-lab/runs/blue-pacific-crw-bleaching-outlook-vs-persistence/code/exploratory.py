"""Exploratory recalibration (D5 item 3; post hoc, after the primary results).

E1: map each outlook probability level to its observed frequency in the reprocessed secondary sample
    (smoothed (k + 0.5) / (n + 1)), apply to the primary pairs, score against the baseline (same block bootstrap).
E2: in-sample oracle bound on the primary pairs: binned recalibration of the outlook, isotonic regression of the
    baseline; BSS of one against the other (point estimate).

  venv/bin/python -I code/exploratory.py   -> results/tables/primary/exploratory.json
"""
import csv
import json

import numpy as np
from sklearn.isotonic import IsotonicRegression

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L  # noqa: E402

TAB = L.RUN / "results" / "tables"


def load(sample):
    with open(TAB / sample / "pairs.csv") as fh:
        return [r for r in csv.DictReader(fh) if r["hawaii"] == "0"]


def by_issue(rows, pa, pb):
    ics = sorted({r["ic"] for r in rows})
    ix = {ic: k for k, ic in enumerate(ics)}
    sa, sb = np.zeros(len(ics)), np.zeros(len(ics))
    for r, a, b in zip(rows, pa, pb):
        e = float(r["e"])
        sa[ix[r["ic"]]] += (a - e) ** 2
        sb[ix[r["ic"]]] += (b - e) ** 2
    return sa, sb


def main():
    S = json.loads((TAB / "primary" / "summary.json").read_text())
    block, reps = S["block"], S["reps"]
    prim = load("primary")
    y = np.array([float(r["e"]) for r in prim])
    po = np.array([float(r["p_o"]) for r in prim])
    pb = np.array([float(r["p_b"]) for r in prim])
    lev = np.rint(po * 10).astype(int)
    out = {"block": block, "reps": reps, "n_pairs": len(prim)}

    sec_path = TAB / "secondary" / "pairs.csv"
    if sec_path.exists():
        sec = load("secondary")
        ys = np.array([float(r["e"]) for r in sec])
        ls = np.rint(np.array([float(r["p_o"]) for r in sec]) * 10).astype(int)
        table = {}
        for k in range(11):
            m = ls == k
            table[k] = dict(n=int(m.sum()), events=int(ys[m].sum()), freq=float((ys[m].sum() + 0.5) / (m.sum() + 1)))
        pe1 = np.array([table[k]["freq"] for k in lev])
        sa, sb = by_issue(prim, pe1, pb)
        bss, lo, hi, _ = L.bss_ci(sa, sb, block, reps=reps, seed=20261206)
        out["E1_secondary_table"] = {str(k / 10): v for k, v in table.items()}
        out["E1_recalibrated_outlook_vs_baseline"] = dict(bss=bss, lo=lo, hi=hi, n_secondary_pairs=len(sec),
                                                          bs_recal=float(((pe1 - y) ** 2).mean()))
        print("E1", out["E1_recalibrated_outlook_vs_baseline"])

    # E2 oracle
    freq = {k: y[lev == k].mean() for k in range(11) if (lev == k).any()}
    po2 = np.array([freq[k] for k in lev])
    pb2 = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(pb, y).predict(pb)
    bs = lambda p: float(((p - y) ** 2).mean())  # noqa: E731
    out["E2_oracle"] = dict(bs_outlook_raw=bs(po), bs_baseline_raw=bs(pb), bs_outlook_recal=bs(po2),
                            bs_baseline_recal=bs(pb2), bss_recal_outlook_vs_recal_baseline=1 - bs(po2) / bs(pb2),
                            bss_recal_outlook_vs_raw_baseline=1 - bs(po2) / bs(pb))
    print("E2", out["E2_oracle"])
    (TAB / "primary" / "exploratory.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
