"""Synthetic coverage check of H1's month-block bootstrap (exploratory; added after the main run, not preregistered).

  venv/bin/python -I code/synthetic_check.py [REPS] [B]   -> results/tables/synthetic_check.json

Known answer, with the real network's dependence structure:
  - The real designed network (installed and archived station-days) and the real travel times.
  - Outages simulated per station as a two-state Markov chain. Each station's chain matches its real share of
    designed days not reporting and its real mean outage spell length (in days).
  - True R: the ratio of medians over 60 simulated ten-year panels pooled (fixed seed).
  - Each replicate: one simulated ten-year panel, R and its month-block bootstrap 95% CI with B resamples.
  - Coverage: the share of replicate CIs that contain the true R. Also reported: the mean CI width, and the
    replicate R's 2.5th and 97.5th percentiles.
"""
import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import analysis as A  # noqa: E402


def chain_params(des_k, op_k):
    """(p_down_given_up, p_up_given_down) matching the station's down share and mean spell length on designed days."""
    d = des_k
    down = (~op_k) & d
    n_des = d.sum()
    if n_des == 0 or down.sum() == 0:
        return 0.0, 1.0
    share = down.sum() / n_des
    starts = np.flatnonzero(down & ~np.r_[False, down[:-1]])
    spells = len(starts)
    mean_len = down.sum() / max(1, spells)
    q = 1.0 / mean_len                       # P(up | down)
    p = q * share / max(1e-9, 1 - share)     # P(down | up), for stationary share
    return min(1.0, p), min(1.0, q)


def simulate(params, des, rng):
    """Markov outages, stepped day by day with all stations at once."""
    n_st, nday = des.shape
    p = np.array([x[0] for x in params])
    q = np.array([x[1] for x in params])
    share = np.where(p + q > 0, p / np.maximum(p + q, 1e-12), 0.0)
    state = rng.random(n_st) < share           # True = down
    u = rng.random((nday, n_st))
    down = np.zeros((n_st, nday), dtype=bool)
    for d in range(nday):
        state = np.where(state, u[d] >= q, u[d] < p)
        down[:, d] = state
    return des & ~down


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    B = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    z, src, TT = A.load()
    des = z["installed"] & ~z["not_arch"]
    op_real = des & (z["slots"] >= 48)
    nday = des.shape[1]
    months = np.array([(A.D0 + timedelta(days=i)).year * 12 + (A.D0 + timedelta(days=i)).month for i in range(nday)])
    params = [chain_params(des[k], op_real[k]) for k in range(des.shape[0])]
    Td = A.detection(TT, des)
    rng = np.random.default_rng(20261207)
    num = []
    for _ in range(60):
        num.append(A.detection(TT, simulate(params, des, rng)))
    true_R = float(np.median(np.concatenate(num, axis=1))) / float(np.median(np.tile(Td, (1, 60))))
    A.B = B
    cover, widths, Rs = 0, [], []
    for r in range(reps):
        To = A.detection(TT, simulate(params, des, rng))
        R, (lo, hi) = A.ratio_block(Td, To, months, rng_seed=1000 + r)
        Rs.append(R)
        widths.append(hi - lo)
        cover += lo <= true_R <= hi
    out = {"reps": reps, "B": B, "true_R": round(true_R, 4), "coverage": round(cover / reps, 4),
           "mean_ci_width": round(float(np.mean(widths)), 4),
           "replicate_R_p2.5_p97.5": [round(float(np.percentile(Rs, 2.5)), 4), round(float(np.percentile(Rs, 97.5)), 4)],
           "replicate_R_mean": round(float(np.mean(Rs)), 4),
           "real_down_share_designed": round(float(((~op_real) & des).sum() / des.sum()), 4)}
    (A.TAB / "synthetic_check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
