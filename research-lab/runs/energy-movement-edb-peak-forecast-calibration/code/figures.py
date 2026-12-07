"""Figures for the report (PNG plus a .txt caption each), from analysis.json and explore_checks.json.

  venv/bin/python -I code/figures.py   -> results/figures/fig1_horizon_profile.png, fig2_per_edb.png,
                                          fig3_util5_band.png, fig4_same_target.png
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

FIG = L.RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
OLD, NEW = "#2f6f9f", "#c2611f"   # blue / orange: a CVD-safe pair; every series is labelled
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True})
A = json.loads((L.TAB / "analysis.json").read_text())
E = json.loads((L.TAB / "explore_checks.json").read_text())
pct = lambda r: np.expm1(np.asarray(r, dtype=float)) * 100  # noqa: E731


def save(fig, name, caption):
    fig.savefig(FIG / f"{name}.png", dpi=160, bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


# ---- fig 1: horizon profile, two vintage eras ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 3.8))
hs = [0, 1, 2, 3, 4, 5]
old = [A["S2"]["0"]] + [E["E4_vintage_era"][f"h{h}"]["v2013_2021"] for h in (1, 2, 3, 4)] + [A["H1"]]
new = [E["E4_vintage_era"][f"h{h}"]["v2022_plus"] for h in (1, 2, 3, 4)]
for xs, rows, col, lab, dx in ((hs, old, OLD, "Plans of 2013-2021", -0.06), ([1, 2, 3, 4], new, NEW, "Plans of 2022-2025", 0.06)):
    m = pct([r["median"] for r in rows]); lo = pct([r["ci"][0] for r in rows]); hi = pct([r["ci"][1] for r in rows])
    x = np.array(xs) + dx
    ax.errorbar(x, m, yerr=[m - lo, hi - m], fmt="o-", color=col, lw=1.6, ms=6, capsize=3, label=lab)
ax.axhline(0, color=MUTED, lw=0.8)
ax.axhline(5, color=MUTED, lw=0.8, ls="--")
ax.text(5.35, 5, "H1 bar\n(5%)", color=MUTED, fontsize=8, va="center")
ax.set_xticks(hs, ["0\n(year of\nthe plan)", "1", "2", "3", "4", "5\n(H1)"])
ax.set_xlim(-0.4, 5.9)
ax.set_xlabel("Years ahead")
ax.set_ylabel("Median over-forecast, %")
ax.legend(loc="upper left", frameon=False, fontsize=9)
save(fig, "fig1_horizon_profile", """
Figure 1. How far network peak-demand forecasts overshot, by years ahead. Each point is the median, over all
distributors and plan years, of forecast maximum coincident system demand (Schedule 12c) divided by the demand later
disclosed as realised (Schedule 9e), shown as a percentage over (positive) or under (negative). Bars are 95%
intervals from a bootstrap that resamples distributors. Blue: plans of 2013-2021 (at five years ahead this is H1, 258
pairs from 29 distributors). Orange: plans of 2022-2025, scored only where the target year has been disclosed (to
2026); these are exploratory, cover target years 2023-2026 only, and include few pairs at three and four years ahead
(58 and 29). Dashed line: the 5% bar H1 set. Source: Commerce Commission EDB information disclosure data.
""")

# ---- fig 2: per-EDB median at h = 5 --------------------------------------------------------------------------------
per = A["S4"]["per_edb"]
names = list(per)
vals = pct(list(per.values()))
fig, ax = plt.subplots(figsize=(7.5, 7.2))
y = np.arange(len(names))
ax.hlines(y, 0, vals, color=[NEW if v > 0 else OLD for v in vals], lw=2)
ax.plot(vals, y, "o", color=INK, ms=4)
ax.axvline(0, color=MUTED, lw=0.8)
ax.axvline(pct(A["H1"]["median"]), color=MUTED, lw=0.8, ls=":")
ax.text(pct(A["H1"]["median"]) + 0.4, 1.0, f"pooled median {pct(A['H1']['median']):.1f}%", color=MUTED, fontsize=8, va="center")
ax.set_yticks(y, names, fontsize=8.5)
ax.set_xlabel("Median over-forecast at five years ahead, % (plans of 2013-2021)")
ax.set_ylim(-0.7, len(names) - 0.3)
save(fig, "fig2_per_edb", f"""
Figure 2. Each distributor's median over-forecast of its network peak, five years ahead, across its plans of 2013-2021
(up to 9 per distributor). Orange bars: forecasts above what happened; blue: below. {A['S4']['n_over']} distributors
over-forecast on median and {A['S4']['n_under']} under-forecast (two-sided sign test p = {A['S4']['sign_test_p']:.2f}).
Dotted line: the pooled median of all 258 pairs. Each distributor has only a handful of pairs, so single values are
noisy. Source: Commerce Commission EDB information disclosure data (Schedules 12c and 9e).
""")

# ---- fig 3: substation over-forecast by forecast utilisation band --------------------------------------------------
B = E["E3_by_util5_band"]
lab = ["under 50%", "50-70%", "70-90%", "90-100%", "100-120%", "over 120%"]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
x = np.arange(len(B))
m = pct([b["median_r"] for b in B])
ax.bar(x, m, width=0.6, color=OLD)
for xi, b, mi in zip(x, B, m):
    ax.text(xi, mi + (0.4 if mi >= 0 else -0.4), f"{mi:.1f}%", ha="center", va="bottom" if mi >= 0 else "top", fontsize=8, color=INK)
    ax.text(xi, -3.4, f"n={b['n']:,}\n{b['share_constrained'] * 100:.0f}% flagged", ha="center", va="top", fontsize=7.5, color=MUTED)
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_xticks(x, lab)
ax.set_ylim(-7.5, 15)
ax.set_yticks([0, 5, 10, 15])
ax.set_xlabel("Forecast load in five years as a share of firm capacity (utilisation +5)", labelpad=26)
ax.set_ylabel("Median over-forecast, %")
save(fig, "fig3_util5_band", """
Figure 3. Zone-substation forecasts overshot more where the forecast itself was higher. Bars: median over-forecast of
the implied five-year peak (utilisation +5 × firm capacity +5, plans of 2013-2021) against the peak reported five years
later, grouped by the forecast utilisation. Under each bar: the number of substation pairs and the share the distributor
flagged as capacity-constrained within five years. The constraint flag sits mostly in the two right-hand bands, so
some of the H3 gap between flagged and unflagged substations is expected even if forecasts were merely noisy
(regression to the mean); the size of that part was not estimated, and below 100% utilisation the gap is still 4.7
points (1.7 to 8.0). Exploratory (D3). Source: Commerce Commission EDB information disclosure data (Schedule 12b).
""")

# ---- fig 4: the same target year, forecast by successive plans ----------------------------------------------------
S = E["E7_same_target_by_vintage"]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
cols = {"2024": "#7b8794", "2025": OLD, "2026": NEW}
for yv, o in S.items():
    vs = sorted(int(v) for v in o)
    ax.plot(vs, pct([o[str(v)]["median"] for v in vs]), "o-", color=cols[yv], lw=1.6, ms=5, label=f"Peak of {yv}")
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_xticks(range(2019, 2026))
ax.set_xlabel("Year of the plan that made the forecast")
ax.set_ylabel("Median over-forecast, %")
ax.legend(loc="upper left", frameon=False, fontsize=9)
save(fig, "fig4_same_target", """
Figure 4. The same year's peak, as forecast by successive plans. Each line follows one target year (disclosure years
2024, 2025 and 2026); each point is the median over-forecast across about 29 distributors made by the plan of the year
on the horizontal axis (one to five years earlier). Plans written in 2022-2024 overshot the 2025 and 2026 peaks by
about 7-10%, while plans written in 2020-2021 overshot the same peaks by 1-3%: the later plans raised their forecasts
and the higher forecasts did not materialise by 2026. For the 2024 peak the gap is smaller (3-5% against −0.5%).
Fixing the target year rules out target-year weather, not plans building on the high peaks of 2022 and 2024.
Exploratory (D3); three target years only. Source: Commerce
Commission EDB information disclosure data (Schedules 12c and 9e).
""")
print("ok")
