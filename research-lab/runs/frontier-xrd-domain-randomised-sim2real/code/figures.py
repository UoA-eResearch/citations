"""Figures for the XRD report, from results/tables/eval.json only.

  venv/bin/python -I code/figures.py   -> results/figures/fig1_top5_by_arm.png, fig2_h3_factors.png (+ .txt captions)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
FIG = RUN / "results" / "figures"
ev = json.loads((RUN / "results" / "tables" / "eval.json").read_text())
FACTORS = {1: "instrument profile", 2: "Cu Kα2", 3: "zero shift", 4: "background", 5: "preferred orientation",
           6: "crystallite size", 7: "impurity phase", 8: "Poisson noise", 9: "lattice scale", 10: "measured range"}
INK, MUTED, GRID = "#1f2328", "#57606a", "#d0d7de"
COL = {"RRUFF-325": "#0072B2", "RRUFF-473": "#E69F00", "opXRD-98": "#009E73"}   # Okabe-Ito, CVD-safe
MARK = {"RRUFF-325": "o", "RRUFF-473": "s", "opXRD-98": "^"}
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "text.color": INK})


def fig1():
    order = ["prior", "mp_prior", "B", "A"] + [f"C{k}" for k in range(1, 11)]
    labels = ["bundled prior", "training-frequency prior", "B: ideal simulation", "A: all 10 factors"] + \
             [f"A without {FACTORS[k]}" for k in range(1, 11)]
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for j, (b, B) in enumerate(ev["benchmarks"].items()):
        xs = [100 * B["acc"][m]["top5"] for m in order]
        ys = [len(order) - 1 - i + (j - 1) * 0.22 for i in range(len(order))]
        ax.scatter(xs, ys, s=28, marker=MARK[b], color=COL[b], label=f"{b} (n = {B['n']})", zorder=3,
                   edgecolors="white", linewidths=0.6)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(labels[::-1])
    ax.axhline(len(order) - 4.5, color=GRID, lw=1)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Top-5 extinction-group accuracy on real patterns (%)")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "fig1_top5_by_arm.png", dpi=200)
    (FIG / "fig1_top5_by_arm.txt").write_text(
        "Figure 1. Top-5 extinction-group accuracy on the three real benchmarks for the two input-blind priors, the "
        "ideal-simulation arm B, the fully randomised arm A and the ten leave-one-factor-out arms C1-C10. Each arm "
        "averages the softmax of three seeds. The bundled prior equals RRUFF's own most common groups (D1). Source: "
        "results/tables/eval.json.\n")


def fig2():
    r = ev["benchmarks"]["RRUFF-325"]["A_minus_C_top5"]
    ks = sorted(r, key=lambda a: r[a]["diff"])
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    for i, a in enumerate(ks):
        v = r[a]
        ax.plot([100 * v["ci99.5"][0], 100 * v["ci99.5"][1]], [i, i], color=GRID, lw=5, solid_capstyle="round", zorder=1)
        ax.plot([100 * v["ci95"][0], 100 * v["ci95"][1]], [i, i], color="#0072B2", lw=2, solid_capstyle="round", zorder=2)
        ax.scatter([100 * v["diff"]], [i], s=30, color="#0072B2", zorder=3, edgecolors="white", linewidths=0.6)
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels([f"{a}: without {FACTORS[int(a[1:])]}" for a in ks])
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.axvline(3, color=MUTED, lw=0.8, ls="--")
    ax.text(3.3, len(ks) - 0.6, "3-point bar", color=MUTED, fontsize=8)
    ax.set_xlabel("Top-5 points lost without the factor (RRUFF-325)")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_h3_factors.png", dpi=200)
    (FIG / "fig2_h3_factors.txt").write_text(
        "Figure 2. H3: Top-5 accuracy of arm A minus each leave-one-factor-out arm on RRUFF-325, in percentage points. "
        "Dark bars: 95% paired-bootstrap intervals; pale bars: 99.5% (Bonferroni over ten factors). A factor "
        "'matters' if the difference is at least 3 points and the interval's lower bound is above 0. Source: "
        "results/tables/eval.json.\n")


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    print("figures written")
