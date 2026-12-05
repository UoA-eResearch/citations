"""Synthetic block-length check (plan.md section 3). Uses station truth for pseudo-issues 2000-2018 only; no outlook.

  venv/bin/python -I code/synthetic_check.py   -> results/tables/synthetic_check.json
"""
import json
from datetime import date

import numpy as np

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L
from baseline import Baseline, build_panel

TAB = L.RUN / "results" / "tables"
SEED = 20261206
H, YEARS_PER_HISTORY, REPS = 400, 7, 999
BLOCKS = [13, 26, 52]


def main():
    stations = {s: L.Station(s) for s in L.STUDY}
    roni = L.load_roni()
    panel = build_panel(stations, roni, last=date(2019, 1, 1))
    model = Baseline(panel, cutoff=date(2000, 1, 1), fit_stations=L.STUDY)
    test = [r for r in panel if 2000 <= r["t0"].year <= 2018 and r["stop"] <= date(2019, 1, 1)]
    e = np.array([r["e"] for r in test], float)
    pa1 = model.predict(test)
    pb = model.climatology(test)
    rng = np.random.default_rng(SEED)
    pa0 = np.clip(pb + rng.normal(0, 0.05, len(pb)), 0, 1)
    weeks = sorted({r["t0"] for r in test})
    wk_index = {w: k for k, w in enumerate(weeks)}
    wk = np.array([wk_index[r["t0"]] for r in test])
    year_of_week = np.array([w.year for w in weeks])

    def per_week(p):
        return np.bincount(wk, weights=(p - e) ** 2, minlength=len(weeks))

    out = {"panel_rows": len(test), "weeks": len(weeks), "event_rate": float(e.mean()),
           "train_rows": model.n_train, "histories": H, "years_per_history": YEARS_PER_HISTORY,
           "bootstrap_reps": REPS, "pairs": {}}
    for name, pa in (("A1_baseline_vs_climatology", pa1), ("A0_climatology_plus_noise_vs_climatology", pa0)):
        sa, sb = per_week(pa), per_week(pb)
        pop = 1 - sa.sum() / sb.sum()
        res = {"population_bss": float(pop)}
        hist_rng = np.random.default_rng(SEED + (1 if name.startswith("A1") else 2))
        yrs = np.arange(2000, 2019)
        cover = {b: [0, 0, 0] for b in BLOCKS}       # covered, truth above upper, truth below lower
        for h in range(H):
            pick = hist_rng.choice(yrs, YEARS_PER_HISTORY, replace=True)
            idx = np.concatenate([np.where(year_of_week == y)[0] for y in pick])
            for b in BLOCKS:
                _, lo, hi, _ = L.bss_ci(sa[idx], sb[idx], b, reps=REPS, seed=SEED + h)
                if lo <= pop <= hi:
                    cover[b][0] += 1
                elif pop > hi:
                    cover[b][1] += 1
                else:
                    cover[b][2] += 1
        res["by_block"] = {str(b): {"coverage": c[0] / H, "truth_above_upper": c[1] / H,
                                    "truth_below_lower": c[2] / H} for b, c in cover.items()}
        out["pairs"][name] = res
        print(name, json.dumps(res), flush=True)
    ok = [b for b in BLOCKS if all(out["pairs"][p]["by_block"][str(b)]["coverage"] >= 0.93 for p in out["pairs"])]
    if ok:
        chosen, why = min(ok), "smallest block with coverage >= 93% in both pairs"
    else:
        chosen = max(BLOCKS, key=lambda b: min(out["pairs"][p]["by_block"][str(b)]["coverage"] for p in out["pairs"]))
        why = "no block reached 93% in both pairs; highest minimum coverage"
    out["chosen_block"], out["rule_applied"] = chosen, why
    (TAB / "synthetic_check.json").write_text(json.dumps(out, indent=1))
    print("chosen block", chosen, why)


if __name__ == "__main__":
    main()
