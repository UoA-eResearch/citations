"""Figures for the ICU report, from results/tables/scores_gpcp.json (and scores_cmap.json).

  venv/bin/python -I code/figures.py   -> results/figures/*.png, *.svg and a .txt caption per figure
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
BLUE, ORANGE = "#2a6fdb", "#d9822b"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def save(fig, name, caption):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=160, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


def forest(g, c):
    rows = [("H1, GPCP (primary)", g["H1"]["delta_rpss"], g["H1"]["ci"], "primary"),
            ("S5 CMAP truth", c["H1"]["delta_rpss"], c["H1"]["ci"], "sens")]
    for k, lab in (("S6_no_climatology_rows", "S6 without 'climatology' rows"),
                   ("S7_expanding_terciles", "S7 expanding-window terciles"),
                   ("S11_no_season_conflict", "S11 without season-conflict issues"),
                   ("S8_ordinal", "S8 ordinal baseline"), ("S8_roni", "S8 RONI baseline"),
                   ("S8_m1_upper", "S8 baseline with M-1 Nino 3.4 (upper bound)")):
        rows.append((lab, g[k]["delta_rpss"], g[k]["ci"], "sens"))
    for k, lab in (("fmt=html", "Era: HTML pages (2002-09)"), ("fmt=pdf_triple", "Era: PDF triple tables (2001-16)"),
                   ("fmt=pdf_image", "Era: PDF image tables (scattered, 2001-20)"), ("fmt=pdf_text", "Era: PDF column tables (2016-22)"),
                   ("model_era=0", "Before issue 107"), ("model_era=1", "From issue 107"),
                   ("enso=El Nino", "El Nino at issue"), ("enso=La Nina", "La Nina at issue"),
                   ("enso=neutral", "ENSO-neutral at issue")):
        s = g["S3_strata"][k]
        rows.append((lab, s["delta_rpss"], s["delta_ci"], "stratum"))
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    style(ax)
    n = len(rows)
    for i, (lab, v, ci, kind) in enumerate(rows):
        y = n - 1 - i
        col = INK if kind == "primary" else (BLUE if kind == "sens" else MUTED)
        ax.plot(ci, [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot([v], [y], "o", color=col, ms=6 if kind == "primary" else 5, mec="white", mew=1)
    ax.axvline(0.02, color=ORANGE, lw=1.2, ls="--")
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.text(0.02, n - 0.3, " H1 bar (0.02)", color=ORANGE, fontsize=8, va="bottom")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=8.5, color=INK)
    ax.set_xlabel("ΔRPSS = RPSS(ICU) − RPSS(ENSO baseline), with 95% CI", fontsize=9, color=INK)
    ax.set_ylim(-0.8, n - 0.2)
    save(fig, "fig1_delta_rpss",
         "Figure 1. Added skill of the Island Climate Update outlooks over an ENSO-only baseline (ΔRPSS, with 95% "
         "block-bootstrap intervals). Black: the preregistered H1 estimate (GPCP truth). Blue: preregistered "
         "sensitivity analyses. Grey: strata (secondary, no verdicts). The dashed line is the H1 bar of 0.02: H1 "
         "is Refuted when the whole interval lies to its right. Source: results/tables/scores_gpcp.json and "
         "scores_cmap.json.")


def reliability(g):
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.4), sharey=True)
    for ax, cat, lab in zip(axes, ("below", "normal", "above"), ("Below normal", "Near normal", "Above normal")):
        style(ax)
        ax.grid(axis="y", color=GRID, lw=0.6)
        b = g["S2_reliability"][cat]["bins"]
        ax.plot([0, 1], [0, 1], color=GRID, lw=1)
        xs = [x["mean_p"] for x in b]
        ys = [x["obs"] for x in b]
        ax.plot(xs, ys, "-o", color=BLUE, ms=5, lw=1.8, mec="white", mew=1)
        for x, y, r in zip(xs, ys, b):
            ax.annotate(str(r["n"]), (x, y), textcoords="offset points", xytext=(4, -10), fontsize=7, color=MUTED)
        ax.set_xlim(0, 0.9)
        ax.set_ylim(0, 0.9)
        ax.set_title(lab, fontsize=10, color=INK)
        ax.set_xlabel("Issued probability (bin mean)", fontsize=8.5, color=INK)
    axes[0].set_ylabel("Observed frequency (GPCP)", fontsize=8.5, color=INK)
    save(fig, "fig2_reliability",
         "Figure 2. Reliability of the issued probabilities, by category (GPCP truth, 5,245 rows). Points are bin "
         "means (bins 0-0.2, 0.2-0.3, 0.3-0.4, 0.4-0.5, 0.5-1), labelled with the number of rows; the diagonal is "
         "perfect reliability. Strong near-normal calls (above 0.5) verified only 37% of the time. Source: "
         "results/tables/scores_gpcp.json (S2).")


def per_group(g):
    d = g["S4_per_group"]
    items = sorted(d.items(), key=lambda kv: kv[1]["rpss_icu"])
    fig, ax = plt.subplots(figsize=(7.2, 7.4))
    style(ax)
    for i, (k, v) in enumerate(items):
        ax.plot([v["rpss_enso"], v["rpss_icu"]], [i, i], color=GRID, lw=2)
        ax.plot([v["rpss_enso"]], [i], "o", color=MUTED, ms=5, mec="white", mew=1)
        ax.plot([v["rpss_icu"]], [i], "o", color=BLUE, ms=6, mec="white", mew=1)
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([k for k, _ in items], fontsize=8, color=INK)
    ax.set_xlabel("RPSS against equal-odds climatology", fontsize=9, color=INK)
    ax.plot([], [], "o", color=BLUE, label="ICU outlooks")
    ax.plot([], [], "o", color=MUTED, label="ENSO baseline")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "fig3_per_group",
         "Figure 3. Skill by island group (descriptive, S4; no intervals, not a ranking). Blue: the issued "
         "outlooks; grey: the ENSO-only baseline; both against equal-odds climatology with GPCP truth. Groups "
         "near the equator, where ENSO dominates rainfall, have the highest skill. Groups that appear only in "
         "2016-2022 (e.g. Nauru, the Kiribati sub-groups) are scored over that period only. Source: "
         "results/tables/scores_gpcp.json (S4).")


def main():
    g = json.loads((TAB / "scores_gpcp.json").read_text())
    c = json.loads((TAB / "scores_cmap.json").read_text())
    forest(g, c)
    reliability(g)
    per_group(g)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
