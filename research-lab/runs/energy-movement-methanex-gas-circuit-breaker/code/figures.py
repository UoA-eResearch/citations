"""Figures for the report (PNG plus a .txt caption each).

  venv/bin/python -I code/figures.py   -> results/figures/fig1_daily_2018_2026.png, fig2_2024_window.png,
                                          fig3_release_by_window.png, fig4_passthrough.png
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

FIG = L.RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
METH, POWER, SHADE = "#2f6f9f", "#c2611f", "#e8edf2"   # blue / orange: a CVD-safe pair, and every series is labelled
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True})
P = L.load_panel()
A = json.loads((L.TAB / "analysis.json").read_text())
EPS = A["H2"]["episodes"]


def save(fig, name, caption):
    fig.savefig(FIG / f"{name}.png", dpi=160, bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


# ---- fig 1: 2018-2026 seven-day means, dry episodes shaded --------------------------------------------------------
r = P[["M", "G"]].rolling(7, min_periods=7).mean()
fig, ax = plt.subplots(figsize=(9, 3.6))
for e in EPS:
    ax.axvspan(pd.Timestamp(e["start"]), pd.Timestamp(e["end"]), color=SHADE, lw=0)
ax.axvspan(pd.Timestamp("2024-07-01"), pd.Timestamp("2024-10-31"), fill=False, ec=MUTED, lw=0.8, ls="--")
ax.plot(r.index, r["M"], color=METH, lw=1.4, label="Methanex")
ax.plot(r.index, r["G"], color=POWER, lw=1.4, label="Power stations")
ax.legend(loc="upper right", frameon=False, fontsize=9)
ax.text(pd.Timestamp("2024-06-20"), 262, "Jul-Oct 2024\n(H1 window)", color=MUTED, fontsize=8, va="top", ha="right")
ax.set_ylabel("Gas use, TJ/day (7-day mean)")
ax.set_ylim(0, 270)
ax.margins(x=0.01)
save(fig, "fig1_daily_2018_2026", """
Figure 1. Daily gas use by Methanex (Motunui + Waitara Valley, blue) and by gas-fired power stations (Huntly, TCC,
Stratford peaker, Junction Road, Te Rapa, orange), 7-day means, 1 January 2018 to 3 December 2026. Grey bands: the
five dry episodes, when national controlled hydro storage (seven lakes, HMD) was below its date-wise 2000-2025 10th
percentile for at least 21 consecutive days. Dashed box: the H1 window, 1 July to 31 October 2024. Source: Gas Industry
Co daily production and consumption workbook; Electricity Authority Hydrological Modelling Dataset.
""")

# ---- fig 2: the 2024 window ---------------------------------------------------------------------------------------
w = P.loc["2024-04-02":"2024-10-31"]
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.axvspan(pd.Timestamp("2024-07-09"), pd.Timestamp("2024-08-30"), color=SHADE, lw=0)
ax.plot(w.index, w["M"], color=METH, lw=1.3)
ax.plot(w.index, w["G"], color=POWER, lw=1.3)
b = A["H1"]["baseline_tj_day"]
ax.hlines(b, pd.Timestamp("2024-07-01"), pd.Timestamp("2024-10-31"), color=METH, lw=1, ls="--")
ax.annotate(f"Methanex baseline {b:.0f} TJ/day\n(median, 2 Apr-30 Jun)", xy=(pd.Timestamp("2024-10-05"), b),
            xytext=(pd.Timestamp("2024-09-08"), 128), color=METH, fontsize=8,
            arrowprops=dict(arrowstyle="-", color=METH, lw=0.8))
ax.axvline(pd.Timestamp("2024-08-13"), color=MUTED, lw=0.8)
ax.text(pd.Timestamp("2024-08-14"), 172, "13 Aug: Methanex\nsells its gas", color=MUTED, fontsize=8, va="top")
ax.axvline(pd.Timestamp("2024-07-01"), color=MUTED, lw=0.6, ls=":")
ax.text(pd.Timestamp("2024-04-05"), 150, "Methanex", color=METH, fontsize=9, fontweight="bold")
ax.text(pd.Timestamp("2024-04-05"), 30, "Power stations", color=POWER, fontsize=9, fontweight="bold")
ax.set_ylabel("Gas use, TJ/day")
ax.set_ylim(0, 180)
ax.margins(x=0.01)
save(fig, "fig2_2024_window", f"""
Figure 2. Daily gas use by Methanex (blue) and by gas-fired power stations (orange), 2 April to 31 October 2024. The
dashed line is the preregistered baseline, Methanex's median offtake over the 90 days before 1 July
({b:.1f} TJ/day). The release over 1 July to 31 October is the area between this line and the blue curve:
{A['H1']['release_pj']:.2f} PJ. Grey band: the 2024 dry episode (9 July to 30 August). Vertical line: 13 August 2024,
when Methanex stopped production and sold its contracted gas to Genesis and Contact (Electricity Authority, Review of
winter 2024). Source: Gas Industry Co daily workbook.
""")

# ---- fig 3: release by window -------------------------------------------------------------------------------------
items = [(f"{o['start'][:7]}\n({o['days']} d)" if "days" in o else o["label"], o) for o in EPS]
lab, val, kind = [], [], []
for o in EPS:
    days = o["window_days"]
    lab.append(f"Episode\n{o['start'][:7]}\n{days} days")
    val.append(o["release_pj"] if o["baseline_computable"] else float("nan"))
    kind.append("ep")
lab.append("H1 window\nJul-Oct 2024\n123 days"); val.append(A["H1"]["release_pj"]); kind.append("h1")
lab.append("May-Jun 2026\n(descriptive)\n61 days"); val.append(A["S4"]["release_pj"]); kind.append("s4")
fig, ax = plt.subplots(figsize=(9, 3.8))
x = range(len(lab))
for i, (v, k) in enumerate(zip(val, kind)):
    if v != v:
        ax.text(i, 0.4, "no\nbaseline", ha="center", color=MUTED, fontsize=8)
        continue
    ax.bar(i, v, width=0.6, color=METH if k != "s4" else "white", ec=METH, hatch="///" if k == "s4" else None, lw=1)
    ax.text(i, v + 0.2, f"{v:.1f}", ha="center", color=INK, fontsize=9)
s1 = A["S1"]
alts = [s1["floor_50"]["release_pj"], s1["same_months_2023"]["release_pj"], s1["q1_2024_median"]["release_pj"]]
i_h1 = kind.index("h1")
ax.vlines(i_h1 + 0.42, min(alts), max(alts), color=INK, lw=1)
for v in alts:
    ax.plot(i_h1 + 0.42, v, "o", ms=4, color=INK)
ax.text(i_h1 + 0.5, max(alts), "other\nbaselines", fontsize=8, color=INK, va="top")
ax.axhline(7, color=POWER, lw=1.2, ls="--")
ax.text(0.65, 7.25, "7 PJ: Concept's driest-year LNG need (2028 stress scenario)", color=POWER, fontsize=8)
ax.set_xticks(list(x), lab, fontsize=8)
ax.set_ylabel("Gas released by Methanex, PJ")
ax.set_ylim(0, 14)
ax.set_xlim(-0.6, len(lab) - 0.3)
save(fig, "fig3_release_by_window", f"""
Figure 3. Net gas released by Methanex in each window: the sum over the window of (baseline - daily offtake), where
the baseline is Methanex's median offtake over the 90 days before the window. Bars: the four dry episodes with a
computable baseline (the January 2018 episode starts on the first day of the data, D2), the H1 window, and May-June
2026 (hatched, descriptive: the window was chosen from a GIC report). Dots beside the H1 bar: the three preregistered
alternative baselines (S1): a 50 TJ/day floor ({alts[0]:.1f} PJ), the same months of 2023 ({alts[1]:.1f} PJ), and the
median of January-March 2024 ({alts[2]:.1f} PJ). Dashed line: 7 PJ, the driest-year LNG requirement in Concept
Consulting's most stressed 2028 scenario (MBIE document 32086).
""")

# ---- fig 4: pass-through ----------------------------------------------------------------------------------------------
rows = [(f"Episode {o['start'][:7]}", o["beta"], o["beta_ci"]) for o in EPS]
rows.append(("H1 window Jul-Oct 2024", A["H1"]["beta"], A["H1"]["beta_ci"]))
rows.append(("All five episodes, pooled (H3)", A["H3"]["beta"], A["H3"]["beta_ci"]))
fig, ax = plt.subplots(figsize=(8, 3.6))
for i, (n, b_, ci) in enumerate(rows[::-1]):
    ax.hlines(i, ci[0], ci[1], color=METH if "pooled" not in n else INK, lw=2)
    ax.plot(b_, i, "o", ms=6, color=METH if "pooled" not in n else INK)
ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]], fontsize=9)
for t, lbl in ((0.5, "0.5 (H3)"), (0.75, "0.75 (H1)")):
    ax.axvline(t, color=POWER, lw=1, ls="--")
    ax.text(t + 0.02, len(rows) - 0.55, lbl, color=POWER, fontsize=8)
ax.axvline(0, color=MUTED, lw=0.8)
ax.set_xlabel("Same-day pass-through: extra TJ burned by power stations per TJ Methanex gives up")
ax.set_xlim(-1.0, 1.4)
ax.set_ylim(-0.6, len(rows) - 0.2)
save(fig, "fig4_passthrough", """
Figure 4. Same-day pass-through with 95% week-block bootstrap intervals (2,000 resamples). Each estimate is minus the
coefficient on the day-to-day change in Methanex's offtake, in a regression of the day-to-day change in power-station
gas use on that change, the change in field production and day-of-week effects. The pooled estimate (black) adds
episode fixed effects and resamples weeks within episodes. Dashed lines: the preregistered thresholds (0.75 for H1,
0.5 for H3). Most single-window intervals are wide; the 2020 and 2021 intervals exclude 1. In July-October 2024, four
days carry 93% of the variation in Methanex's offtake. May-June 2026 is omitted: Methanex was idle almost throughout, so
the estimate is not identified.
""")
print("figures written")
