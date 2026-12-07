"""Figures from the committed result tables (counts only).

  ../blue-pacific-connectivity-disruption-ledger/venv/bin/python -I code/figures.py   (any Python with matplotlib)

fig1_rd_by_window   Mantel-Haenszel risk difference A minus B (Y: withdrawn or image lost) for each window
fig2_mia_monthly    MIA: monthly share of A and B objects withdrawn or losing their image, 2022-01 to 2025-12 (S7)
fig3_met            The Met (S3): removal, public-domain withdrawal and gallery number cleared, A and B, test and placebo
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
T = RUN / "results/tables"
OUT = RUN / "results/figures"
OUT.mkdir(parents=True, exist_ok=True)
CA, CB, INK, MUTED = "#1f6f8b", "#c4622d", "#222222", "#6b7280"
a = json.load(open(T / "analysis.json"))
ex = json.load(open(T / "explore_checks.json"))
met = json.load(open(T / "met_s3.json"))


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=8.5)


# Figure 1
h1, s6 = a["H1"], a["secondary"]["S6_later_window"]
loo = ex["E2_S6_by_stratum"]["loo_top"]
win = [("LP", "Apr 2022 -\nApr 2023", s6["RD"]["LP"], "S6 placebo"),
       ("P1", "Oct 2022 -\nApr 2023", h1["RD"]["P1"], "H1 placebo"),
       ("P2", "Apr 2023 -\nOct 2023", h1["RD"]["P2"], "H1 placebo"),
       ("T", "Oct 2023 -\nApr 2024", h1["RD"]["T"], "H1 test"),
       ("L", "Apr 2024 -\nApr 2025", s6["RD"]["L"], "S6 later")]
fig, ax = plt.subplots(figsize=(8.2, 3.6))
x = list(range(len(win)))
ax.axhline(0, color=MUTED, lw=0.8)
ax.axhline(2, color=MUTED, lw=0.8, ls=":")
ax.text(4.45, 2.05, "2-point bar (H1)", fontsize=8, color=MUTED, ha="right", va="bottom")
for xi, (k, lab, rd, kind) in zip(x, win):
    ax.plot([xi], [rd * 100], "o", ms=7, color=CA if k in ("T", "L") else MUTED, zorder=3)
    ax.text(xi + 0.12, rd * 100 + (0.12 if k == "T" else 0), f"{rd * 100:+.2f}", fontsize=8, va="center", color=INK)
ci = h1["ci95"]["RD_T"]
ax.plot([3, 3], [ci[0] * 100, ci[1] * 100], color=CA, lw=2)
ax.plot([4], [loo["RD"]["L"] * 100], "o", ms=7, mfc="white", mec=CA, zorder=3)
ax.text(3.9, loo["RD"]["L"] * 100 - 0.15, f"{loo['RD']['L'] * 100:+.2f} without\none museum", fontsize=8,
        va="top", ha="right", color=INK)
ax.axvline(2.75, color=MUTED, lw=0.8, ls="--")
ax.text(2.78, 2.6, "rule in force\n12 Jan 2024", fontsize=8, color=MUTED, va="top")
ax.set_xticks(x, [f"{w[1]}\n({w[3]})" for w in win], fontsize=8)
ax.set_ylabel("A minus B, percentage points", fontsize=9, color=INK)
ax.set_ylim(-0.5, 2.8)
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig1_rd_by_window.png", dpi=150)
(OUT / "fig1_rd_by_window.txt").write_text(
    "Figure 1. Mantel-Haenszel risk difference between US Native American (A) and Indigenous Oceanian or Latin "
    "American (B) object records in the share withdrawn or losing their image, for each six- or twelve-month window "
    "(DPLA strata with at least 10 of each class, plus MIA; Smithsonian units excluded). Bar: 95% stratum-cluster "
    "bootstrap interval for window T. Hollow point: the later window without the Children's Museum of Indianapolis "
    "(exploratory, D4). Dotted line: the 2-point excess the plan set for H1. Source: results/tables/analysis.json, "
    "explore_checks.json.\n")

# Figure 2
rows = ex["E3_mia_monthly"]
fig, ax = plt.subplots(figsize=(8.2, 3.3))
xs = list(range(len(rows)))
for k, c in (("A", CA), ("B", CB)):
    ys = [1000 * (r[k]["W"] + r[k]["L"]) / r[k]["n"] if r[k]["n"] else 0 for r in rows]
    ax.plot(xs, ys, color=c, lw=2, label={"A": "A (US Native)", "B": "B (Oceania, Latin America)"}[k])
ax.legend(fontsize=8, frameon=False, loc="upper left")
sp = next(i for i, r in enumerate(rows) if r["to"] == "2025-05")
ax.annotate("Apr 2025: image status changed\nacross the collection (both classes)", xy=(sp, 120), xytext=(sp + 2, 95),
            fontsize=8, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
idx = next(i for i, r in enumerate(rows) if r["to"] == "2024-02")
ax.axvline(idx - 0.5, color=MUTED, lw=0.8, ls="--")
ax.text(idx - 0.3, ax.get_ylim()[1] * 0.95, "rule in force 12 Jan 2024", fontsize=8, color=MUTED, va="top")
ticks = [i for i, r in enumerate(rows) if r["to"].endswith("-01")]
ax.set_xticks(ticks, [rows[i]["to"][:4] for i in ticks])
ax.set_xlim(-1, len(rows) + 1)
ax.set_ylabel("per 1,000 objects a month", fontsize=9, color=INK)
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig2_mia_monthly.png", dpi=150)
(OUT / "fig2_mia_monthly.txt").write_text(
    "Figure 2. Minneapolis Institute of Art (S7): objects in scope withdrawn from the public collection data or "
    "losing their image (image no longer valid, or newly restricted) each month, per 1,000 objects of each class, "
    "from month-start states of the museum's public git repository, 2022-01 to 2025-12. Source: "
    "results/tables/explore_checks.json (E3).\n")

# Figure 3
ct, cp = met["counts"]["T"], met["counts"]["P"]
meas = [("removed", "n", "Record removed"), ("pd_flip", "pd_flip_n", "Public domain withdrawn"),
        ("gal_cleared", "gal_n", "Gallery number cleared")]
fig, ax = plt.subplots(figsize=(8.2, 3.4))
labels, y = [], 0
for key, den, lab in meas:
    for per, cc, name in (("test", ct, "Jun 2023 - Oct 2026"), ("placebo", cp, "May 2019 - Sep 2022")):
        for k, col, off in (("A", CA, 0.17), ("B", CB, -0.17)):
            n = cc[k][den]
            if n == 0:
                if k == "A":
                    ax.text(0.8, y, "no gallery numbers in these files", fontsize=7.5, va="center", color=MUTED)
                continue
            v = 100 * cc[k][key] / n
            ax.barh(y + off, v, height=0.3, color=col)
            ax.text(v + 0.8, y + off, f"{cc[k][key]} of {n:,}", fontsize=7.5, va="center", color=INK)
        labels.append((y, f"{lab}\n{name}"))
        y -= 1
ax.set_yticks([p for p, _ in labels], [t for _, t in labels], fontsize=8)
ax.set_xlabel("share of objects (%)", fontsize=9, color=INK)
ax.set_xlim(0, 70)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CA), plt.Rectangle((0, 0), 1, 1, color=CB)],
          labels=["A (US Native)", "B (Oceania, Latin America)"], fontsize=8, frameon=False, loc="lower right")
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig3_met.png", dpi=150)
(OUT / "fig3_met.txt").write_text(
    "Figure 3. The Metropolitan Museum of Art's open-access file (S3, level evidence): share of A and B objects "
    "removed from the file, losing public-domain status (of those public domain at the start), or losing their "
    "gallery number (of those with one; the placebo-period file has no gallery numbers), between the June 2023 and "
    "October 2026 versions, and over the placebo pair of 2019-2022 versions. Photographs and Drawings and Prints are "
    "left out. Class precision was not validated for the Met. Source: results/tables/met_s3.json.\n")
print("figures written")
