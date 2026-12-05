"""Figures for the report.  venv/bin/python -I code/figures.py   -> results/figures/*.png + .txt captions"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee4"
BLUE, ORANGE, GREY = "#2563a8", "#c2571a", "#8a96a3"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
res = json.load(open(TAB / "backtest_results.json"))


def save(fig, name, caption):
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")


# fig1: synthetic distributions of R with the real R
syn = list(csv.DictReader(open(TAB / "synthetic_check.csv")))
fig, ax = plt.subplots(figsize=(7, 3.4))
bins = np.linspace(-0.25, 0.55, 41)
for s, col, lab in (("null", GREY, "no trend (200 synthetic histories)"),
                    ("trend_3pct_per_decade", BLUE, "+3% per decade (200 synthetic histories)")):
    ax.hist([float(r["R"]) for r in syn if r["setting"] == s], bins=bins, color=col, alpha=0.75, label=lab,
            edgecolor="white", linewidth=0.5)
h1 = res["H1_NZ_h364_tau0.10_E2_vs_E0"]
ax.axvline(h1["R"], color=ORANGE, lw=2, label=f"real record: R = {h1['R']:.3f}")
ax.axvspan(h1["ci95"][0], h1["ci95"][1], color=ORANGE, alpha=0.12, lw=0)
ax.axvline(0.05, color=INK, lw=1, ls="--", label="H1 bar, R = 0.05")
ax.set_xlabel("R = 1 − loss(trend-aware E2) / loss(equal-weight E0), 52-week NZ inflow, τ = 0.10")
ax.set_ylabel("histories")
ax.legend(frameon=False, fontsize=8, loc="upper right")
save(fig, "fig1_synthetic_vs_real",
     "Figure 1. Skill of the trend-aware ensemble E2 against the equal-weight ensemble E0 (R > 0: E2 better), "
     "52-week national energy inflow, 10% quantile, origins 1976-2024. Grey: synthetic histories that resample "
     "whole real years (no trend); blue: the same plus +3% of mean annual energy per decade. Orange line and band: "
     "the real record's R and its 95% block-bootstrap interval (about 88% actual coverage on the synthetic "
     "histories, D2). Dashed: the preregistered 5% bar. The real record sits where a no-trend world sits.")

# fig2: cumulative loss difference by origin year
recs = [r for r in csv.DictReader(open(TAB / "backtest_origins.csv")) if r["region"] == "NZ" and r["h"] == "364"]
years = sorted({int(r["Y"]) for r in recs})
fig, ax = plt.subplots(figsize=(7, 3.4))
for tau, col in (("0.1", BLUE), ("0.04", ORANGE)):
    d = [sum(float(r[f"L_E0_{tau}"]) - float(r[f"L_E2_{tau}"]) for r in recs if int(r["Y"]) == y) for y in years]
    ax.plot(years, np.cumsum(d) / 1000, color=col, lw=2, label=f"τ = {float(tau):.2f}")
ax.axhline(0, color=INK, lw=0.8)
ax.set_xlabel("origin year")
ax.set_ylabel("cumulative loss saved by E2\n(TWh, summed over weekly origins)")
ax.legend(frameon=False, fontsize=8, title="quantile", title_fontsize=8)
save(fig, "fig2_cumulative_loss_difference",
     "Figure 2. Running total of the pinball loss saved by the trend-aware ensemble E2 over the equal-weight E0 "
     "(rising: E2 better), summed over the 52 weekly origins of each year, 52-week national energy inflow. Units are "
     "loss summed over weekly origins, in TWh. Gains and losses come in multi-year runs, which is why intervals use "
     "blocks of whole origin years.")

# fig3: SI winter share by year
sh = list(csv.DictReader(open(TAB / "h2_shares.csv")))
yy = [int(r["year"]) for r in sh]
ss = [float(r["share"]) for r in sh]
h2 = res["H2_SI_winter_share_diff"]
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot(yy, ss, color=GREY, lw=1, marker="o", ms=2.5, label="each calendar year")
k = 11
sm = np.convolve(ss, np.ones(k) / k, mode="valid")
ax.plot(yy[k // 2: -(k // 2)], sm, color=BLUE, lw=2, label="11-year centred mean")
ax.hlines(h2["mean_1932_1976"], 1932, 1976, color=ORANGE, lw=2.5)
ax.hlines(h2["mean_1981_2025"], 1981, 2025, color=ORANGE, lw=2.5, label="period means (H2)")
ax.text(1954, h2["mean_1932_1976"] - 2.2, f"{h2['mean_1932_1976']:.1f}%", color=INK, ha="center", fontsize=9)
ax.text(1990, h2["mean_1981_2025"] + 1.0, f"{h2['mean_1981_2025']:.1f}%", color=INK, ha="center", fontsize=9)
ax.set_xlabel("year")
ax.set_ylabel("May–Sep share of annual SI inflow energy (%)")
ax.legend(frameon=False, fontsize=8, loc="upper left")
save(fig, "fig3_si_winter_share",
     "Figure 3. Share of each year's South Island controlled-lake inflow energy (seven lakes) arriving in May-"
     f"September. Orange: period means, {h2['mean_1932_1976']:.1f}% in 1932-1976 and {h2['mean_1981_2025']:.1f}% in "
     f"1981-2025 (difference {h2['delta_points']:.1f} points, 95% interval {h2['ci95'][0]:.1f} to {h2['ci95'][1]:.1f}). "
     "Blue: 11-year centred mean, for display only.")

# fig4: lake-by-lake slopes
lt = list(csv.DictReader(open(TAB / "lake_trends.csv")))
names = {"TPO": "Taupō", "WKA": "Waikaremoana", "TEK": "Tekapo", "PKI": "Pūkaki", "OHU": "Ōhau", "HWE": "Hāwea",
         "WAN": "Wānaka", "TAU": "Te Anau", "MAN": "Manapōuri"}
fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.6), sharey=True)
ypos = np.arange(len(lt))[::-1]
for ax, (v, lo, hi, lab) in zip(axes, (
        ("annual_slope_pct", "lo_pct", "hi_pct", "annual inflow energy (% of lake mean per decade)"),
        ("winter_share_slope_points_per_decade", "share_ci_lo", "share_ci_hi", "May–Sep share (points per decade)"))):
    for i, r in zip(ypos, lt):
        if v == "annual_slope_pct":
            m = float(r["mean_annual_gwh"])
            c, a, b = (100 * float(r[x]) / m for x in ("annual_slope_gwh_per_decade", "annual_ci_lo", "annual_ci_hi"))
        else:
            c, a, b = float(r[v]), float(r[lo]), float(r[hi])
        col = BLUE if a > 0 else (ORANGE if b < 0 else GREY)
        ax.plot([a, b], [i, i], color=col, lw=2)
        ax.plot(c, i, "o", color=col, ms=6, mec="white", mew=1)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel(lab, fontsize=8.5)
axes[0].set_yticks(ypos, [names[r["lake"]] for r in lt])
save(fig, "fig4_lake_trends",
     "Figure 4. Theil-Sen trends by lake, 1932-2025, with 95% block-bootstrap intervals (blue: interval above zero; "
     "grey: includes zero). Left: annual inflow energy, as a percentage of each lake's mean per decade. Right: the "
     "May-September share of each lake's annual inflow. Every South Island lake's winter-share trend is upward "
     "(on H2's period difference, Manapōuri's is not distinguishable from zero; D4); only Wānaka's annual total "
     "rises.")
print("figures written")
