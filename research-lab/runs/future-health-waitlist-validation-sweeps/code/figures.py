"""Figures for the report (PNG plus a .txt caption each), plus results/tables/rates_by_period.csv.

  venv/bin/python -I code/figures.py   -> results/figures/fig1_national.png, fig2_rates.png, fig3_injection.png,
                                          fig4_south_island.png
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

FIG = L.RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
BLUE, ORANGE, SHADE = "#2f6f9f", "#c2611f", "#f3e3d6"   # blue / orange: a CVD-safe pair; every series is labelled
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True})
E = json.loads((L.TAB / "explore_checks.json").read_text())
P = lambda s: pd.Period(s, "M")  # noqa: E731


def save(fig, name, caption):
    fig.savefig(FIG / f"{name}.png", dpi=160, bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


# ---- fig 1: national long-waiter count --------------------------------------------------------------------------------
nat = pd.read_csv(L.TAB / "monthly_national.csv", index_col=0)
x = pd.PeriodIndex(nat.index, freq="M").to_timestamp(how="end")
fig, ax = plt.subplots(figsize=(7.5, 3.6))
ax.axvspan(P("2024-07").to_timestamp(), P("2026-06").to_timestamp(how="end"), color=SHADE, lw=0)
ax.axvspan(P("2020-03").to_timestamp(), P("2021-12").to_timestamp(how="end"), color=GRID, alpha=0.5, lw=0)
ax.plot(x, nat["L"] / 1000, color=BLUE, lw=1.6)
ax.text(P("2024-08").to_timestamp(), 95, "Analysis window\nJul 2024-Jun 2026", fontsize=8, color=INK, va="top")
ax.text(P("2020-04").to_timestamp(), 95, "COVID months\n(not baseline)", fontsize=8, color=MUTED, va="top")
for m, lab, dx, ha in (("2025-06", "June 2025\nvalidation drive", -14, "right"), ("2025-12", "South Island\nproject", 6, "left")):
    t = P(m).to_timestamp(how="end")
    ax.annotate(lab, (t, nat.loc[m, "L"] / 1000), xytext=(dx, -80), textcoords="offset points", ha=ha,
                fontsize=7.5, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
ax.set_ylim(0, 100)
ax.set_ylabel("Waiting 4 months or more\n(thousands)")
ax.set_title("People waiting four months or more for a first specialist assessment, New Zealand", fontsize=10, loc="left", color=INK)
save(fig, "fig1_national", """
Figure 1. People waiting four months (120 days) or more for a first specialist assessment, national total by month,
January 2015 to June 2026. This is the long-waiter count L = total waiting − waiting under 120 days, summed over 20
districts and 37 specialties, from the Health NZ waitlist extract (Q4 2025/26 vintage); "<5" cells count as 2. The
shaded band is the analysis window. Grey marks the COVID months left out of the baseline. The count was close to
zero until about 2018 (563 in June 2017). It rose to 74,846 by June 2024 and was 66,639 in June 2026. Within each
year it peaks in January and falls toward June, the month the health target is reported. The two labels mark the
June 2025 validation drive (South Island districts) and the South Island validation project announced on 27
November 2025.
""")

# ---- fig 2: how often cells fall abruptly, by period -------------------------------------------------------------------
d = L.fsa_long(L.Q4)
Lw = L.wide(d, "L")
Ew, _ = L.excess(Lw)
thr, _ = L.thresholds_e(Ew, L.BASE)
fb, okb = L.loo_baseline_flags_e(Lw, Ew)
fw, okw, _ = L.flags_e(Lw, Ew, thr, list(L.WIN))
elig = thr.notna().to_numpy()[:, None]
Pm = Lw.shift(1, axis=1)
ok15 = Ew.notna() & Pm.notna() & (Pm >= L.MIN_STOCK) & Lw.notna() & elig
f15 = ok15 & (Ew < np.log(0.85))
periods = [(str(y), [m for m in L.BASE if m.year == y], "base") for y in L.BASE_YEARS] + \
          [("24/25", list(pd.period_range("2024-07", "2025-06", freq="M")), "win"),
           ("25/26", list(pd.period_range("2025-07", "2026-06", freq="M")), "win")]
rows = []
for lab, ms, kind in periods:
    if kind == "base":
        a, b = fb[ms].to_numpy().sum(), okb[ms].to_numpy().sum()
    else:
        a, b = fw[ms].to_numpy().sum(), okw[ms].to_numpy().sum()
    c, e = f15[ms].to_numpy().sum(), ok15[ms].to_numpy().sum()
    rows.append(dict(period=lab.replace("\n", ""), kind=kind, main_flags=int(a), main_flaggable=int(b), main_rate=a / b,
                     rule15_flags=int(c), rule15_flaggable=int(e), rule15_rate=c / e))
R = pd.DataFrame(rows)
R.to_csv(L.TAB / "rates_by_period.csv", index=False)
q = np.nanpercentile(thr, [10, 25, 50, 75, 90])
(L.TAB / "threshold_summary.json").write_text(json.dumps(dict(
    cells_eligible=int(thr.notna().sum()), thr_quantiles_10_25_50_75_90=[float(v) for v in q],
    median_pct_fall_beyond_trend=float((1 - np.exp(q[2])) * 100)), indent=1))
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.6))
xs = np.arange(len(R))
for ax, col, title in ((axs[0], "main_rate", "(a) Confirmatory detector"), (axs[1], "rule15_rate", "(b) 15% rule alone")):
    cols = [BLUE if k == "base" else ORANGE for k in R["kind"]]
    ax.bar(xs, R[col] * 100, color=cols, width=0.72)
    for xi, v in zip(xs, R[col] * 100):
        ax.text(xi, v, f"{v:.0f}" if v >= 10 else f"{v:.1f}", ha="center", va="bottom", fontsize=7, color=INK)
    ax.set_xticks(xs, [p for p, _, _ in periods], fontsize=7, rotation=0)
    ax.set_title(title, fontsize=9.5, loc="left", color=INK)
    ax.set_ylabel("% of cell-months flagged")
axs[0].text(0.98, 0.95, "blue: baseline years\norange: analysis window", transform=axs[0].transAxes, ha="right",
            va="top", fontsize=7.5, color=INK)
fig.tight_layout()
save(fig, "fig2_rates", """
Figure 2. How often a district × specialty long-waiter count fell abruptly, by period: the share of eligible
cell-months flagged (stock of at least 20 the month before). Blue bars: baseline years (2020-2021 left out). Orange
bars: the two years of the analysis window (24/25 = July 2024 to June 2025; 25/26 = July 2025 to June 2026).
(a) The confirmatory detector (D1): a fall of more than 15% beyond the cell's local trend AND beyond the cell's 1st
percentile of baseline months. Baseline years use thresholds from the other baseline years (leave-one-year-out).
The early years' high rates reflect tiny, volatile stocks.
(b) The 15% rule alone, with no percentile (exploratory, D3): about one cell-month in four or five falls this much in
any recent year. The window's rate (20%) is lower than 2022-2023's (24%).
""")

# ---- fig 3: injection recall ------------------------------------------------------------------------------------------
inj = E["injection_recall_real_cells"]
cs = [20, 30, 40, 60]
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.plot(cs, [inj[f"remove_{c}pct"]["recall_rule15_only"] * 100 for c in cs], "o-", color=ORANGE, lw=1.6, ms=6)
ax.plot(cs, [inj[f"remove_{c}pct"]["recall_main_detector"] * 100 for c in cs], "o-", color=BLUE, lw=1.6, ms=6)
ax.text(61, inj["remove_60pct"]["recall_rule15_only"] * 100, " 15% rule alone", color=ORANGE, va="center", fontsize=8.5)
ax.text(61, inj["remove_60pct"]["recall_main_detector"] * 100, " confirmatory\n detector", color=BLUE, va="center", fontsize=8.5)
ax.set_xlim(15, 75)
ax.set_ylim(0, 105)
ax.set_xticks(cs, [f"{c}%" for c in cs])
ax.set_xlabel("Share of a cell's long-waiters removed in one month (simulated)")
ax.set_ylabel("Removals detected, %")
save(fig, "fig3_injection", """
Figure 3. How often each detector would catch a simulated validation sweep in the real data (exploratory, D3). For
400 randomly chosen eligible window cell-months (seeded), the cell's long-waiter count was cut by 20, 30, 40 or 60%
from that month onward, the local-trend change e was recomputed, and the month was checked against each rule. The
confirmatory detector caught 1.5-7.8%: real counts already swing so much that each cell's 1st-percentile threshold is
extreme (the median cell needs a fall of 78% beyond trend). The 15% rule alone caught 72-99%.
""")

# ---- fig 4: South Island district totals --------------------------------------------------------------------------------
di = L.fsa_long(L.Q4, impute=2)
Ld = L.wide(di, "L").groupby(level=0).sum(min_count=1)
ms = pd.period_range("2025-07", "2026-06", freq="M")
fig, axs = plt.subplots(1, 5, figsize=(10.5, 2.7), sharey=False)
for ax, dn in zip(axs, L.SOUTH):
    s = Ld.loc[dn, ms]
    xx = np.arange(len(ms))
    ax.axvspan(list(ms).index(P("2025-12")) - 0.5, list(ms).index(P("2026-01")) + 0.5, color=SHADE, lw=0)
    ax.plot(xx, s.to_numpy(), color=BLUE if dn != "Southern" else MUTED, lw=1.5, marker="o", ms=3)
    ax.set_title(dn + (" (control)" if dn == "Southern" else ""), fontsize=8.5, loc="left", color=INK)
    ax.set_xticks([0, 6, 11], ["Jul\n2025", "Jan\n2026", "Jun\n2026"], fontsize=7)
    ax.tick_params(axis="y", labelsize=7)
    lo, hi = s.min(), s.max()
    ax.set_ylim(0, hi * 1.15)
axs[0].set_ylabel("Waiting 4+ months", fontsize=8)
fig.tight_layout()
save(fig, "fig4_south_island", """
Figure 4. Long-waiter counts for a first specialist assessment in the five South Island districts, July 2025 to June
2026 (district totals over specialties; "<5" counts as 2; each panel has its own scale, starting at zero). The
shaded months, December 2025 and January 2026, are H2's test months: the South Island validation project was
announced on 27 November 2025 for Canterbury, Nelson Marlborough, South Canterbury and West Coast, and was expected
to take about a month. Southern was not named and is the control. In none of the four named districts did the count
fall in those months beyond its local trend; Canterbury's rose from 9,721 (November) to 10,599 (January). South
Canterbury's count fell from 309 to 66 in June 2026, outside H2's test months (see the report's exploratory section).
""")
print(R.to_string())
