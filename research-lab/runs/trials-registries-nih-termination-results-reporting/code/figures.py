"""Report figures: estimates with intervals, and on-time reporting by due year.

  figures.py -> results/figures/estimates.png (+ .txt), results/figures/trend.png (+ .txt)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
T, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
P = json.loads((T / "primary.json").read_text())
INK, MUTED, BLUE, ORANGE = "#1f1f1f", "#6b6b6b", "#2a6fdb", "#d9822b"

# 1. estimates (percentage points)
rows = [("Primary window (due Mar 2025 - Oct 2026)", P["H1"]["primary"]["rd"], P["H1"]["primary"]["ci"]),
        ("Placebo window (due 2023-2024, before the cuts)", P["H1"]["placebo"]["rd"], P["H1"]["placebo"]["ci"]),
        ("Difference in differences", P["secondary"]["did"]["estimate"], P["secondary"]["did"]["ci"]),
        ("Primary, certified trials included", P["secondary"]["primary_with_certified"]["rd"], P["secondary"]["primary_with_certified"]["ci"])]
fig, ax = plt.subplots(figsize=(7.6, 3.4))
for i, (lab, est, ci) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.plot([100 * ci[0], 100 * ci[1]], [y, y], color=BLUE if i == 0 else MUTED, lw=2.4, solid_capstyle="round")
    ax.plot(100 * est, y, "o", color=BLUE if i == 0 else MUTED, ms=8)
    ax.text(100 * ci[1] + 1.2, y, f"{100 * est:+.1f} pp", va="center", fontsize=9, color=INK)
ax.axvline(0, color=INK, lw=1)
ax.axvline(-10, color=ORANGE, lw=1, ls="--"); ax.text(-10.5, len(rows) - 0.45, "H1 bar -10", color=ORANGE, fontsize=8, ha="right")
ax.axvline(-5, color=MUTED, lw=1, ls=":"); ax.text(-4.5, len(rows) - 0.45, "refute above -5", color=MUTED, fontsize=8)
ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1], fontsize=9)
ax.set_xlabel("Risk difference in on-time results, terminated-grant trials minus other NIH trials (pp)")
ax.set_xlim(-40, 45); ax.set_ylim(-0.6, len(rows) - 0.2)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "estimates.png", dpi=150)
(FIG / "estimates.txt").write_text(
    "Matched risk differences with 95% grant-clustered bootstrap intervals. Primary window: results due March 2025 to "
    f"October 2026 ({P['H1']['primary']['exposed_total']} trials linked to terminated grants against "
    f"{P['H1']['primary']['unexposed_total']} other NIH trials). Placebo window: results due 2023-2024, before any "
    "termination. Dashed line: the preregistered -10 pp bar for H1; dotted: the -5 pp refutation bound.")

# 2. on-time share by due year
a = pd.read_csv(T / "analysis_set.csv", dtype=str, keep_default_na=False)
a = a[(a.eligible == "True") & (a.certified == "False") & a.group.isin(["exposed", "unexposed"])].copy()
a = a[a.due <= "2026-10-31"]   # D1: only deadlines (+ 30-day grace) that had passed at the pull on 2026-12-02
a["year"] = a.due.str[:4].astype(int); a = a[(a.year >= 2015) & (a.year <= 2026)]
g = a.groupby(["year", "group"]).reported.apply(lambda s: (s == "True").mean()).unstack()
n = a.groupby(["year", "group"]).size().unstack()
fig, ax = plt.subplots(figsize=(7.6, 3.6))
ax.axvspan(2022.5, 2024.5, color="#e9eef7", zorder=0); ax.text(2023.5, 0.93, "placebo", ha="center", fontsize=8, color=MUTED)
ax.axvspan(2024.5, 2026.5, color="#fbeee0", zorder=0); ax.text(2025.5, 0.93, "primary", ha="center", fontsize=8, color=MUTED)
ax.plot(g.index, g["unexposed"], "-o", color=MUTED, lw=2, ms=4, label="Other NIH trials")
big = n["exposed"].fillna(0) >= 10
ax.plot(g.index[big], g["exposed"][big], "-o", color=BLUE, lw=2, ms=5, label="Terminated-grant trials (years with n >= 10)")
ax.set_ylim(0, 1); ax.set_xlim(2014.5, 2026.5)
ax.set_ylabel("Results submitted within\n12 months + 30 days"); ax.set_xlabel("Year results fell due (2026: January to October)")
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.legend(frameon=False, fontsize=8, loc="upper left")
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "trend.png", dpi=150)
(FIG / "trend.txt").write_text(
    "Share of NIH-linked interventional trials that submitted results within 12 months + 30 days of actual primary "
    "completion, by the year results fell due (certified trials excluded; 2026 covers deadlines to 31 October, the last "
    "whose grace period had passed at the pull). On-time reporting rose almost every year for NIH trials; trials linked to "
    "grants terminated in 2025 are shown for years with at least 10 trials.")
print("figures written")
