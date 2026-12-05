"""Figures from results/tables/lags_primary.csv and analysis.json (run after analyse.py).

  venv/bin/python -I code/figures.py   -> results/figures/fig1_lag_distribution.png, fig2_by_year.png, fig3_fda_nz_km.png (+ .txt captions)
"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
INK, MUTED, ACCENT, GRID = "#1f2933", "#616e7c", "#2f6f9f", "#d9dee3"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
res = json.loads((TAB / "analysis.json").read_text())
lags = np.array([int(r["lag_days"]) for r in csv.DictReader(open(TAB / "lags_primary.csv"))])

# Fig 1: distribution of lags
fig, ax = plt.subplots(figsize=(7.5, 3.6))
bins = np.arange(-365, 372, 14)
ax.hist(lags, bins=bins, color=ACCENT, edgecolor="white", linewidth=0.6)
med = float(np.median(lags))
ax.axvline(med, color=INK, lw=1.2)
ax.axvline(90, color=MUTED, lw=1, ls="--")
ax.axvline(0, color=MUTED, lw=0.8, ls=":")
ymax = ax.get_ylim()[1]
ax.text(med + 6, ymax * 0.92, f"median {med:.0f} days", color=INK, fontsize=9)
ax.text(96, ymax * 0.78, "90 days", color=MUTED, fontsize=9)
ax.set_xlabel("Medsafe start minus earliest linked TGA or FDA start (days; negative = New Zealand first)")
ax.set_ylabel("Medsafe actions")
ax.grid(axis="y", color=GRID, lw=0.6)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(FIG / "fig1_lag_distribution.png", dpi=150)
(FIG / "fig1_lag_distribution.txt").write_text(
    f"Figure 1. Lag between each linked Medsafe device recall action (2016-2025, n = {len(lags)}) and the earliest linked "
    "TGA or FDA action for the same problem, in 14-day bins. Solid line: median; dashed line: 90 days; dotted line: same "
    "day. Lags are limited to +-365 days by the matching window.\n")
plt.close(fig)

# Fig 2: median lag by year with interquartile range
by = res["S3_by_year"]
years = sorted(by)
rows = list(csv.DictReader(open(TAB / "lags_primary.csv")))
q = {y: np.percentile([int(r["lag_days"]) for r in rows if r["nz_date"][:4] == y], [25, 50, 75]) for y in years if by[y]["n"]}
fig, ax = plt.subplots(figsize=(7.5, 3.4))
xs = [int(y) for y in q]
ax.vlines(xs, [q[y][0] for y in q], [q[y][2] for y in q], color=ACCENT, lw=2, alpha=0.45)
ax.plot(xs, [q[y][1] for y in q], "o-", color=ACCENT, lw=2, ms=6)
ax.axhline(0, color=MUTED, lw=0.8, ls=":")
ax.set_xticks(xs)
ax.set_xlabel("Year the Medsafe action started")
ax.set_ylabel("Lag (days)")
ax.grid(axis="y", color=GRID, lw=0.6)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(FIG / "fig2_by_year.png", dpi=150)
(FIG / "fig2_by_year.txt").write_text(
    "Figure 2. Median lag (points) and interquartile range (bars) by the year the Medsafe action started, linked "
    "actions only. Counts per year: " + ", ".join(f"{y} {by[y]['n']}" for y in years) + ".\n")
plt.close(fig)

# Fig 3: S4 cumulative share of FDA events naming NZ with a linked Medsafe action
s4 = res["S4_fda_distribution_names_nz"]
km = s4.get("km_cumulative_full") or s4.get("km_cumulative") or []
if km:
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    t = [0] + [a for a, _ in km]
    v = [0] + [b for _, b in km]
    ax.step(t, v, where="post", color=ACCENT, lw=2)
    ax.set_xlim(0, 365)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Days after the FDA recall started")
    ax.set_ylabel("Share with a Medsafe action")
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_fda_nz_km.png", dpi=150)
    (FIG / "fig3_fda_nz_km.txt").write_text(
        f"Figure 3. FDA device recall events of 2016-2024 whose distribution list names New Zealand (n = {s4['n_events']}): "
        "cumulative share with a linked Medsafe action, by days after the FDA start (Kaplan-Meier, censored at 365 "
        "days; a Medsafe action before the FDA start counts at day 0).\n")
    plt.close(fig)
print("figures written")
