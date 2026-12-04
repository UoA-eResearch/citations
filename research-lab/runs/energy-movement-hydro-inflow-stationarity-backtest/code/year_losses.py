"""Per-origin-year losses for the primary (NZ, h = 364, tau 0.10). Standard library only.

  python3 -I code/year_losses.py   -> results/tables/year_loss_differences.csv
"""
import csv
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
recs = [r for r in csv.DictReader(open(TAB / "backtest_origins.csv")) if r["region"] == "NZ" and r["h"] == "364"]
mean_annual = json.load(open(TAB / "backtest_results.json"))["mean_annual_NZ_gwh_1932_2025"]
rows = []
for y in sorted({int(r["Y"]) for r in recs}):
    rr = [r for r in recs if int(r["Y"]) == y]
    l0 = sum(float(r["L_E0_0.1"]) for r in rr)
    l2 = sum(float(r["L_E2_0.1"]) for r in rr)
    x = sum(float(r["x"]) for r in rr) / len(rr)
    rows.append(dict(origin_year=y, loss_E0=round(l0, 2), loss_E2=round(l2, 2), saved_by_E2=round(l0 - l2, 2),
                     mean_outcome_gwh=round(x, 1), outcome_vs_mean_pct=round(100 * (x * 365.25 / 364 / mean_annual - 1), 1),
                     mean_slope_gwh_per_year=round(sum(float(r["slope"]) for r in rr) / len(rr), 2)))
with open(TAB / "year_loss_differences.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
won = sum(r["saved_by_E2"] > 0 for r in rows)
worst = sorted(rows, key=lambda r: r["saved_by_E2"])[:3]
rest = sum(r["saved_by_E2"] for r in rows) - sum(r["saved_by_E2"] for r in worst)
print(f"E2 better in {won} of {len(rows)} years; worst three: " +
      "; ".join(f"{r['origin_year']} saved {r['saved_by_E2']:.0f}, outcome {r['outcome_vs_mean_pct']:+.1f}%, slope {r['mean_slope_gwh_per_year']:+.1f}" for r in worst) +
      f"; net of the other {len(rows) - 3} years {rest:+.0f}; total E0 loss {sum(r['loss_E0'] for r in rows):.0f}")
