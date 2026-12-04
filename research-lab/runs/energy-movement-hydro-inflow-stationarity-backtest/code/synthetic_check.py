"""Synthetic check of the backtest machinery (plan.md section 3), before the real backtest runs.

Each synthetic history resamples whole real calendar years (1932-2025) of daily NZ energy inflow at random with
replacement: the seasonal cycle and within-year dependence are real, any trend is destroyed. Settings:
  null  - no trend (R's 95% CI should cover 0 in about 95% of histories; E2 slightly worse than E0);
  trend - plus a level shift of +3% of the mean annual energy per decade.
200 histories per setting; bootstrap 999 replicates per history (9,999 in the real run). Prints and stores summary
statistics of synthetic histories only; no statistic of the real series is computed.

  venv/bin/python -I code/synthetic_check.py   -> results/tables/synthetic_check.csv
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bt_lib as bt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
H, TAU, N_HIST, REPS, SEED = 364, 0.10, 200, 999, 20261205


def real_years():
    rows = list(csv.DictReader(open(RUN / "data" / "energy_daily.csv", newline="")))
    by = {}
    for r in rows:
        d = date.fromisoformat(r["date"])
        if 1932 <= d.year <= 2025 and r["NZ"] != "":
            by.setdefault(d.year, {})[(d.month, d.day)] = float(r["NZ"])
    return by


def history(by, rng, per_decade):
    src_years = sorted(by)
    vals, start = [], date(1932, 1, 1)
    d = start
    picks = {t: src_years[rng.integers(len(src_years))] for t in range(1932, 2026)}
    while d <= date(2025, 12, 31):
        s = by[picks[d.year]]
        v = s.get((d.month, d.day), s.get((2, 28)))      # Feb 29 in a non-leap source year -> its Feb 28
        vals.append(v + per_decade * (d.year - 1932) / 10.0)
        d += timedelta(1)
    return bt.Series(start, vals)


def one(series):
    years = range(bt.FIRST_MEMBER_YEAR, 2025)
    S = bt.window_table(series, H, years, bt.ORIGIN_MD)
    L0 = np.zeros(len(bt.ORIGIN_YEARS))
    L2 = np.zeros(len(bt.ORIGIN_YEARS))
    for i, Y in enumerate(bt.ORIGIN_YEARS):
        for k in range(len(bt.ORIGIN_MD)):
            x = S[Y][k]
            my = list(range(bt.FIRST_MEMBER_YEAR, Y))
            e0, _, e2, _ = bt.ensembles(my, [S[y][k] for y in my], Y)
            L0[i] += bt.pinball(bt.q7(e0, TAU), x, TAU)
            L2[i] += bt.pinball(bt.q7(e2, TAU), x, TAU)
    return L0, L2


def main():
    by = real_years()
    mean_annual = float(np.mean([sum(v.values()) for v in by.values()]))
    per_day_decade = 0.03 * mean_annual / 365.0
    rng = np.random.default_rng(SEED)
    out = []
    for setting, inc in (("null", 0.0), ("trend_3pct_per_decade", per_day_decade)):
        for hst in range(N_HIST):
            L0, L2 = one(history(by, rng, inc))
            r, lo, hi = bt.ratio_ci(L0, L2, reps=REPS, seed=SEED + hst)
            out.append(dict(setting=setting, hist=hst, R=r, lo=lo, hi=hi, verdict=bt.verdict_h1(r, lo, hi)))
        s = [o for o in out if o["setting"] == setting]
        print(setting, "mean R %.4f" % np.mean([o["R"] for o in s]),
              "| CI covers 0: %.3f" % np.mean([o["lo"] <= 0 <= o["hi"] for o in s]),
              "| Supported %.3f Refuted %.3f Inconclusive %.3f" % tuple(
                  np.mean([o["verdict"] == v for o in s]) for v in ("Supported", "Refuted", "Inconclusive")), flush=True)
    with open(RUN / "results" / "tables" / "synthetic_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
