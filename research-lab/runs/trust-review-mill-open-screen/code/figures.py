"""Figures for the review-mill report, from results/tables/ only (no DOI, text or name).

  venv/bin/python -I code/figures.py   -> results/figures/*.png, *.svg and a .txt caption per figure
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
BLUE, ORANGE, GREEN = "#2a6fdb", "#d9822b", "#2f9e6e"


def style(ax, axis="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis=axis, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def save(fig, name, caption):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=160, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


def forest(h):
    p, s = h["primary_cox"], h["secondary"]
    rows = [("H1: retraction, reasons not about peer review (0.50)", p["HR"], p["lo"], p["hi"], p["events_exposed"], "primary")]
    for k, lab in (("S2_t040", "S2: flag at containment 0.40"), ("S2_t060", "S2: flag at containment 0.60"),
                   ("S5_no_self_reuse", "S5: same signed reviewer pairs dropped"),
                   ("S8_unadjusted_stratified", "S8: unadjusted, stratified")):
        rows.append((lab, s[k]["HR"], s[k]["lo"], s[k]["hi"], s[k]["events_exposed"], "sens"))
    e = s["exact_rr_primary"]
    rows.append(("Exact conditional rate ratio (low-event check)", e["RR"], e["lo"], e["hi"], e["observed"], "sens"))
    for k, lab in (("S3_all_reason_retraction", "S3: any retraction (partly circular)"),
                   ("S4_eoc", "S4: expression of concern (partly circular)")):
        rows.append((lab, s[k]["HR"], s[k]["lo"], s[k]["hi"], s[k]["events_exposed"], "circ"))
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    style(ax)
    n = len(rows)
    for i, (lab, v, lo, hi, ev, kind) in enumerate(rows):
        y = n - 1 - i
        col = INK if kind == "primary" else (BLUE if kind == "sens" else MUTED)
        ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot([v], [y], "o", color=col, ms=6.5 if kind == "primary" else 5, mec="white", mew=1)
        ax.text(17.5, y, f"{ev} exposed events", va="center", fontsize=7.5, color=MUTED)
    ax.set_xscale("log")
    ax.set_xlim(0.8, 40)
    ax.set_xticks([1, 2, 3, 5, 10, 20])
    ax.set_xticklabels(["1", "2", "3", "5", "10", "20"])
    ax.axvline(3, color=ORANGE, lw=1.2, ls="--")
    ax.axvline(1, color=MUTED, lw=0.8)
    ax.text(3, n - 0.35, " H1 bar (3)", color=ORANGE, fontsize=8, va="bottom")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=8.5, color=INK)
    ax.set_ylim(-0.7, n - 0.1)
    ax.set_xlabel("Hazard ratio, exposed against unexposed PLOS articles (log scale), with 95% CI", fontsize=9, color=INK)
    save(fig, "fig1_hazard_ratios",
         "Figure 1. Hazard of retraction for exposed PLOS articles (at least one review report whose text largely "
         "reappears in a report on another article, by reviewers with no author in common) against unexposed ones. "
         "Black: the preregistered H1 estimate (Cox model stratified by journal and year, adjusted for country and "
         "subject, cluster-robust interval). Blue: preregistered sensitivity analyses and the exact low-event check. "
         "Grey: outcomes the plan called partly circular. Dashed line: the H1 bar of 3. Every estimate rests on few "
         "exposed events (right). Source: results/tables/h1.json.")


def precision(v):
    b = v["by_bin_final"]
    order = ["0.30-0.50", "0.50-0.70", "0.70-0.90", "0.90-1.00"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    style(ax, "y")
    for i, k in enumerate(order):
        r = b[k]
        col = MUTED if k == "0.30-0.50" else BLUE
        ax.plot([i, i], r["ci95"], color=col, lw=2)
        ax.plot([i], [r["precision"]], "o", color=col, ms=6, mec="white", mew=1)
        ax.text(i + 0.08, r["precision"], f"{r['A']}/{r['n']}", fontsize=8, color=MUTED, va="center")
    ax.axhline(0.70, color=ORANGE, lw=1.1, ls="--")
    ax.text(3.45, 0.705, "0.70 line", color=ORANGE, fontsize=8, va="bottom", ha="right")
    ax.set_xticks(range(4))
    ax.set_xticklabels(["0.30-0.50\n(below threshold)", "0.50-0.70", "0.70-0.90", "0.90-1.00"], fontsize=8.5, color=INK)
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("Share judged reused reviewer text", fontsize=8.5, color=INK)
    ax.set_xlabel("Containment of the pair (share of one report's 5-word phrases found in the other)", fontsize=8.5, color=INK)
    save(fig, "fig2_flag_precision",
         "Figure 2. How often a flagged pair was really reused reviewer text, by containment, from two blind "
         "labellers and a blind adjudicator (50 pairs per bin; Wilson 95% intervals). Overall precision of the flag "
         f"is {v['precision_flagged_final']['precision']:.3f}, below the plan's 0.70 line. The highest-containment "
         "pairs are most often publisher template text that the cleaning missed, or the same review under two "
         "records. Source: results/tables/validation.json.")


def prevalence(pv):
    r = pv["S1"]["reports"]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    style(ax, "y")
    for corpus, col, lab in (("plos", BLUE, "PLOS"), ("f1000", GREEN, "F1000 platforms"), ("elife", MUTED, "eLife")):
        ys = sorted(int(k.split("/")[1]) for k in r if k.startswith(f"corpus_year:{corpus}/"))
        ys = [y for y in ys if r[f"corpus_year:{corpus}/{y}"]["n"] >= 500]
        vals = [100 * r[f"corpus_year:{corpus}/{y}"]["share"] for y in ys]
        lo = [100 * r[f"corpus_year:{corpus}/{y}"]["ci95"][0] for y in ys]
        hi = [100 * r[f"corpus_year:{corpus}/{y}"]["ci95"][1] for y in ys]
        ax.fill_between(ys, lo, hi, color=col, alpha=0.15, lw=0)
        ax.plot(ys, vals, "-o", color=col, ms=4, lw=1.8, mec="white", mew=0.8, label=lab)
    ax.set_ylabel("Flagged reports, % of reports (100+ words)", fontsize=8.5, color=INK)
    ax.set_xlabel("Year of the reviewed article", fontsize=8.5, color=INK)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    save(fig, "fig3_prevalence",
         "Figure 3. Share of review reports flagged at containment 0.50, by corpus and year (S1; years with at "
         "least 500 reports; shaded: Wilson 95% intervals). A flag is not a finding of misconduct: about a third of "
         "flagged pairs were template text or duplicates (Figure 2). Source: results/tables/prevalence.json.")


def main():
    h = json.loads((TAB / "h1.json").read_text())
    v = json.loads((TAB / "validation.json").read_text())
    pv = json.loads((TAB / "prevalence.json").read_text())
    forest(h)
    precision(v)
    prevalence(pv)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
