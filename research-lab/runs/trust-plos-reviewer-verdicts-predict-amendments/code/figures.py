"""Figures: cumulative incidence by exposure (fig1) and the hazard-ratio forest (fig2).

  venv/bin/python -I code/figures.py   -> results/figures/fig1_cumulative_incidence.png/.txt, fig2_forest.png/.txt
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
FIG = RUN / "results" / "figures"
INK, MUTED, GRID = "#1f2328", "#5b636e", "#d8dde3"
C0, C1 = "#3b6ea8", "#c0562a"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})


def km_curve(t, e, min_at_risk=500):
    """Cumulative incidence (%); the curve stops where fewer than min_at_risk articles remain at risk."""
    o = np.argsort(t)
    t, e = t[o], e[o]
    times = np.unique(t[e == 1])
    s, xs, ys = 1.0, [0.0], [0.0]
    for u in times:
        if (t >= u).sum() < min_at_risk:
            break
        s *= 1 - ((t == u) & (e == 1)).sum() / (t >= u).sum()
        xs.append(u / 365.25); ys.append(100 * (1 - s))
    return np.array(xs), np.array(ys)


df = pd.read_csv(RUN / "data" / "analysis.csv", keep_default_na=False)
df = df[df["final_round"].astype(int) >= 0]
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
lab = {0: "No standing objection", 1: "Standing objection at acceptance"}
for g, col in ((0, C0), (1, C1)):
    d = df[df["exposure"].astype(int) == g]
    x, y = km_curve(d["t_primary"].astype(float).values, d["e_primary"].astype(int).values)
    ax.step(x, y, where="post", color=col, lw=2, label=f"{lab[g]} (n = {len(d):,})")
ax.legend(loc="upper left", frameon=False, fontsize=9)
ax.set_xlabel("Years since publication")
ax.set_ylabel("Articles with a substantive amendment (%)")
ax.set_xlim(0, 6.5)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_title("Cumulative share retracted, flagged or substantively corrected", loc="left", color=INK, fontsize=11)
fig.tight_layout()
fig.savefig(FIG / "fig1_cumulative_incidence.png")
r = json.load(open(RUN / "results" / "tables" / "cox_results.json"))
(FIG / "fig1_cumulative_incidence.txt").write_text(
    "Figure 1. Kaplan-Meier cumulative incidence of the primary outcome (first retraction, expression of concern or "
    "substantive correction) by exposure, for PLOS research articles with a published review history and parsed "
    f"questionnaire answers (n = {r['n_cohort']:,}). Exposure: in the final reviewer round at least one reviewer "
    "answered No or Partly to 'technically sound' or No to 'statistics appropriate'. Unadjusted; follow-up to the "
    "harvest cutoff. Each curve stops where fewer than 500 articles in its group remain at risk.\n")
rows = [("H1 primary (all substantive amendments)", r["H1_primary"]["exposure"]),
        ("S1 retraction or EoC only", r["S1_retraction_eoc"]["exposure"]),
        ("S2 substantive correction only", r["S2_corr_substantive"]["exposure"]),
        ("S3 minor correction only (negative control)", r["S3_negative_control_minor"]["exposure"]),
        ("S8 unclear corrections counted", r["S8_unclear_as_substantive"]["exposure"]),
        ("S9 paper-mill notices censored", r["S9_paper_mill_censored"]["exposure"]),
        ("S4 one objecting reviewer", r["S4_dose"]["obj1"]),
        ("S4 two or more objecting reviewers", r["S4_dose"]["obj2p"]),
        ("S5 objection in any round", r["S5_any_round"]["any_round"]),
        ("S6 'technically sound' No/Partly only", r["S6_q1_only"]["x_q1"]),
        ("S6 'statistics' No only", r["S6_q2_only"]["x_q2"]),
        ("S7 data not fully available (No)", r["S7_q3_data_no"]["x_q3"]),
        ("S10 PLOS ONE only", r["S10_plosone_only"]["exposure"]),
        ("S11 strata only, no covariates", r["S11_strata_only"]["exposure"])]
fig, ax = plt.subplots(figsize=(7.4, 5.6), dpi=150)
for i, (name, v) in enumerate(rows):
    y = len(rows) - 1 - i
    col = C1 if i == 0 else INK
    ax.plot([v["lo"], v["hi"]], [y, y], color=col, lw=2 if i == 0 else 1.4, solid_capstyle="round")
    ax.plot(v["HR"], y, "o", color=col, ms=7 if i == 0 else 5.5, mec="white", mew=1)
    ax.text(3.35, y, f"{v['HR']:.2f} ({v['lo']:.2f}–{v['hi']:.2f})", va="center", fontsize=8.5, color=INK)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([n for n, _ in rows][::-1], fontsize=8.5)
ax.set_xscale("log")
ax.set_xticks([0.5, 0.75, 1, 1.5, 2, 3]); ax.set_xticklabels(["0.5", "0.75", "1", "1.5", "2", "3"])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.set_xlim(0.45, 3.3)
ax.axvline(1, color=MUTED, lw=1)
ax.axvline(1.5, color=C1, lw=1, ls=(0, (4, 3)))
ax.text(1.5, len(rows) - 0.3, "1.5: H1 threshold", color=C1, fontsize=8, ha="center")
ax.set_xlabel("Hazard ratio, standing objection vs none (95% CI, log scale)")
ax.grid(axis="x", color=GRID, lw=0.6)
fig.tight_layout()
fig.savefig(FIG / "fig2_forest.png")
(FIG / "fig2_forest.txt").write_text(
    "Figure 2. Adjusted hazard ratios (Cox, strata journal x year, covariates as preregistered) for the primary "
    "outcome and the 14 preregistered secondaries, with Wald 95% confidence intervals. The dashed line marks the "
    "H1 threshold of 1.5: Supported needs HR >= 1.5 with the lower bound above 1; Refuted needs the upper bound "
    "below 1.5. Secondaries are reported, not confirmatory.\n")
print("figures written")
