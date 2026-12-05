"""D3 sensitivity calibration: how much must the block-bootstrap interval (L = chosen block) be widened, symmetric
about the point estimate, to cover the population BSS in 95% (and 93%) of synthetic histories in both pairs?

Replays exactly the histories of synthetic_check.py (same seeds; the history draws do not depend on the block loop).
  venv/bin/python -I code/synthetic_widen.py   -> results/tables/synthetic_widen.json
"""
import json
from datetime import date

import numpy as np

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L  # noqa: E402
from baseline import Baseline, build_panel  # noqa: E402
from synthetic_check import H, REPS, SEED, YEARS_PER_HISTORY  # noqa: E402

TAB = L.RUN / "results" / "tables"


def main():
    block = json.loads((TAB / "synthetic_check.json").read_text())["chosen_block"]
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
    ks = np.round(np.arange(1.0, 4.01, 0.05), 2)
    out = {"block": block, "pairs": {}}
    for name, pa in (("A1_baseline_vs_climatology", pa1), ("A0_climatology_plus_noise_vs_climatology", pa0)):
        sa = np.bincount(wk, weights=(pa - e) ** 2, minlength=len(weeks))
        sb = np.bincount(wk, weights=(pb - e) ** 2, minlength=len(weeks))
        pop = 1 - sa.sum() / sb.sum()
        hist_rng = np.random.default_rng(SEED + (1 if name.startswith("A1") else 2))
        yrs = np.arange(2000, 2019)
        trip = []
        for h in range(H):
            pick = hist_rng.choice(yrs, YEARS_PER_HISTORY, replace=True)
            idx = np.concatenate([np.where(year_of_week == y)[0] for y in pick])
            bss, lo, hi, _ = L.bss_ci(sa[idx], sb[idx], block, reps=REPS, seed=SEED + h)
            trip.append((bss, lo, hi))
        t = np.array(trip)
        cov = {}
        for k in ks:
            lo_k = t[:, 0] - k * (t[:, 0] - t[:, 1])
            hi_k = t[:, 0] + k * (t[:, 2] - t[:, 0])
            cov[float(k)] = dict(coverage=float(((lo_k <= pop) & (pop <= hi_k)).mean()),
                                 truth_above_upper=float((pop > hi_k).mean()),
                                 truth_below_lower=float((pop < lo_k).mean()))
        out["pairs"][name] = dict(population_bss=float(pop), unwidened=cov[1.0],
                                  median_halfwidth=float(np.median((t[:, 2] - t[:, 1]) / 2)), by_k=cov)
        print(name, "unwidened", cov[1.0], flush=True)
    for target in (0.95, 0.93):
        ok = [float(k) for k in ks if all(out["pairs"][p]["by_k"][float(k)]["coverage"] >= target for p in out["pairs"])]
        out[f"k_{int(target * 100)}"] = min(ok) if ok else None
    (TAB / "synthetic_widen.json").write_text(json.dumps(out, indent=1))
    print("k_95", out["k_95"], "k_93", out["k_93"])


if __name__ == "__main__":
    main()
