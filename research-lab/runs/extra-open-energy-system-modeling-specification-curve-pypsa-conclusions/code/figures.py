"""Figures for report.md, from results/tables/claims.csv (no network is read).

  figures.py   (pixi environment python of PyPSA-Eur v2026.09.0) -> results/figures/*.png + *.txt captions
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
FIG = RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
c = pd.read_csv(RUN / "results/tables/claims.csv")

# cost year is ordinal: one hue, light to dark (sequential)
CY = {2030: "#9ecae1", 2040: "#4292c6", 2050: "#08306b"}
INK, MUTED, GRID = "#1f2328", "#59636e", "#d0d7de"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})

PANELS = [  # claim, title, statistic label, threshold, published value, percent?
    ("C1", "C1  Brown et al. 2018 (95% CO$_2$ cut)", "extra cost without cross-border\ntransmission", 0.135, 0.27),
    ("C6", "C6  Neumann 2021 (zero emissions)", "extra cost without cross-border\ntrade", 0.40, None),
    ("C3", "C3  Frysztacki et al. 2021 (95% cut)", "cost saved by +50% grid\nover today's", 0.08, 0.16),
    ("C4", "C4  Neumann et al. 2022 (zero emissions)", "overstatement of grid expansion\nwhen losses are ignored", 0.10, 0.20),
]

fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.4), constrained_layout=True)
for ax, (claim, title, ylab, thr, pub) in zip(axes.flat, PANELS):
    g = c[c.claim == claim].sort_values("statistic").reset_index(drop=True)
    for i, r in g.iterrows():
        ax.scatter(i, r.statistic * 100, s=26, color=CY[r.horizon], edgecolor="white", linewidth=0.8, zorder=3)
    ax.axhline(thr * 100, color=INK, linewidth=1.2, linestyle="--", zorder=2)
    ax.text(len(g) - 0.5, thr * 100, f"holds at ≥ {thr * 100:.1f}%", ha="right", va="bottom", fontsize=8, color=INK)
    if pub is not None:
        ax.axhline(pub * 100, color=MUTED, linewidth=1, linestyle=":", zorder=2)
        ax.text(0, pub * 100, f"published {pub * 100:.0f}%", ha="left", va="bottom", fontsize=8, color=MUTED)
    held = int(g.holds.astype(bool).sum())
    ax.set_title(f"{title}\nholds in {held} of {len(g)} cells", fontsize=9, loc="left", color=INK)
    ax.set_ylabel(ylab + " (%)")
    ax.set_xlabel("the 30 cells (weather year × cost year), sorted")
    ax.set_xticks([])
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    lo = min(g.statistic.min(), thr, pub or thr) * 100
    hi = max(g.statistic.max(), thr, pub or thr) * 100
    ax.set_ylim(max(0, lo - 0.12 * (hi - lo) - 1), hi + 0.15 * (hi - lo) + 1)
handles = [plt.Line2D([], [], marker="o", linestyle="", color=CY[h], markersize=6, label=f"cost year {h}") for h in CY]
fig.legend(handles=handles, loc="outside lower center", ncol=3, frameon=False)
fig.savefig(FIG / "fig1_spec_curves.png", dpi=180)
(FIG / "fig1_spec_curves.txt").write_text(
    "Figure 1. Specification curves for the four single-number claims. Each dot is one cell of the grid (10 weather "
    "years × 3 cost years), sorted by its statistic and coloured by cost year. The dashed line is the preregistered "
    "'holds' threshold (half the published magnitude, or the paper's own threshold for C6); the dotted line is the "
    "published value where the paper states one number.")

# C2 near-optimal minima, as a share of the least-cost value (log scale)
parts = [("wind", "wind capacity"), ("h2", "hydrogen storage"), ("grid", "grid expansion"), ("battery", "battery storage")]
fig, ax = plt.subplots(figsize=(7.6, 3.6), constrained_layout=True)
floor = 1e-6
for k, (p, label) in enumerate(parts):
    g = c[c.claim == f"C2-{p}"]
    for j, r in enumerate(g.itertuples()):
        x = k + (j - len(g) / 2) * 0.018
        ax.scatter(x, max(r.statistic, floor), s=18, color=CY[r.horizon], edgecolor="white", linewidth=0.6, zorder=3)
ax.axhline(0.10, color=INK, linewidth=1.2, linestyle="--")
ax.text(1.5, 0.13, "essential if ≥ 10% of the least-cost value", ha="center", va="bottom", fontsize=8, color=INK)
ax.set_yscale("log")
ax.set_ylim(floor / 2, 1.2)
ax.set_yticks([1e-6, 1e-4, 1e-2, 1])
ax.set_yticklabels(["≤ 0.0001%", "0.01%", "1%", "100%"])
ax.set_xticks(range(len(parts)))
ax.set_xticklabels([f"{label}\n(published: {'not ' if p == 'battery' else ''}essential)" for p, label in parts])
ax.set_ylabel("lowest value within 10% of the\nleast cost, as share of least-cost value")
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_title("C2  Neumann & Brown 2020 (zero emissions, 10% above least cost): what can be cut",
             fontsize=9, loc="left", color=INK)
fig.legend(handles=handles, loc="outside lower center", ncol=3, frameon=False)
fig.savefig(FIG / "fig2_near_optimal.png", dpi=180)
(FIG / "fig2_near_optimal.txt").write_text(
    "Figure 2. Near-optimal minima for claim C2. For each cell, the model minimised one quantity while total cost stayed "
    "within 10% of the least cost; the dot shows that minimum as a share of the quantity's least-cost value (log scale; "
    "values below 0.0001%, i.e. zero up to solver tolerance, are drawn at the floor). Above the dashed line the "
    "quantity is 'essential' by the preregistered definition. The claim needs wind, hydrogen and grid essential and "
    "battery not essential.")
print("wrote", sorted(p.name for p in FIG.iterdir()))
