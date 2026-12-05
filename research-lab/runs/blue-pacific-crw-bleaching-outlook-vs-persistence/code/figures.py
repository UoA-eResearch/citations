"""Figures from results/tables/<sample>/summary.json and pairs.csv (each PNG gets a .txt caption).

  venv/bin/python -I code/figures.py primary
"""
import csv
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L  # noqa: E402

INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee3"
C_O, C_B, C_C = "#1c6e8c", "#c2571a", "#7a7f87"     # outlook, baseline, climatology


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="both", color=GRID, lw=0.6)
    ax.tick_params(colors=INK, labelsize=8)


def save(fig, out, name, caption):
    fig.savefig(out / f"{name}.png", dpi=160, bbox_inches="tight")
    (out / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


def main(sample):
    tab = L.RUN / "results" / "tables" / sample
    out = L.RUN / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    S = json.loads((tab / "summary.json").read_text())

    # fig1: reliability diagrams
    fig, ax = plt.subplots(figsize=(4.6, 4.4))
    ax.plot([0, 1], [0, 1], color=MUTED, lw=0.8, ls="--")
    for key, col, lab in (("p_o", C_O, "CRW outlook"), ("p_b", C_B, "Persistence + ENSO"), ("p_c", C_C, "Climatology")):
        b = S["S4_murphy"][key]["bins"]
        x = [r["mean_p"] for r in b]
        y = [r["obs"] for r in b]
        n = np.array([r["n"] for r in b])
        ax.plot(x, y, color=col, lw=1.6, label=lab)
        ax.scatter(x, y, s=8 + 60 * n / n.max(), color=col, zorder=3, edgecolor="white", lw=0.6)
    ax.set_xlabel("Forecast probability of Alert Level 1+", fontsize=9, color=INK)
    ax.set_ylabel("Observed frequency", fontsize=9, color=INK)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    style(ax)
    p = S["primary_set"]
    save(fig, out, f"fig1_reliability_{sample}", f"""
Reliability of the three forecasts of Alert Level 1 or higher within the four-month window, {sample} sample
({p['n_pairs']} issue-station pairs, {p['n_issues']} weekly issues, 35 stations). Each point is one of 11
probability bins (marker area proportional to the number of pairs); the dashed line is perfect reliability.""")

    # fig2: forest plot of BSS (outlook vs baseline) across analyses
    rows = [("Primary (H1)", S["primary_set"]), ("Two-way bootstrap (S12)", S["S12_two_way"]),
            ("Alert Level 2 (S2)", S["S2_alert_level_2"])]
    for m in ("1", "2", "3", "4"):
        rows.append((f"Lead month {m} (S5)", S["S5_by_lead"][m]))
    for k, lab in (("el_nino", "El Niño at issue"), ("neutral", "ENSO-neutral"), ("la_nina", "La Niña at issue")):
        if S["S6_enso"].get(k):
            rows.append((f"{lab} (S6)", S["S6_enso"][k]))
    if S.get("S7_global_event_2023_25"):
        rows.append(("2023-25 global event (S7)", S["S7_global_event_2023_25"]))
    if S.get("S8_hawaii"):
        rows.append(("Hawai'i stations (S8)", S["S8_hawaii"]))
    for k, lab in (("p_o_max", "Max over cells (S10)"), ("p_o_cent", "Centroid cell (S10)"),
                   ("p_o_nb3", "3x3 max at centroid (S10)")):
        rows.append((lab, S["S10_cells"][k]))
    rows.append(("Boosted-tree baseline (S11)", S["S11_hgb_baseline"]))
    rows.append(("Outlook vs climatology (S1)", S["S1_outlook_vs_climatology"]))
    rows.append(("Baseline vs climatology (S1)", S["S1_baseline_vs_climatology"]))
    fig, ax = plt.subplots(figsize=(6.4, 0.32 * len(rows) + 0.9))
    labels = []
    for i, (lab, r) in enumerate(rows):
        y = len(rows) - 1 - i
        col = INK if i == 0 else C_O
        if r.get("n_issues", S["block"]) < S["block"]:      # fewer issues than one block: no interval (D5)
            lab = f"{lab}, point only"
            ax.scatter([r["bss"]], [y], color="white", edgecolor=col, s=26, zorder=3, lw=1.4)
        else:
            ax.plot([r["lo"], r["hi"]], [y, y], color=col, lw=1.6)
            ax.scatter([r["bss"]], [y], color=col, s=22, zorder=3)
        labels.append(lab)
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.axvline(0.05, color=C_B, lw=0.8, ls="--")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels[::-1], fontsize=8)
    ax.set_xlabel("Brier skill score (95% interval)", fontsize=9, color=INK)
    style(ax)
    save(fig, out, f"fig2_bss_forest_{sample}", f"""
Brier skill score of the CRW Four-Month Outlook against the persistence-plus-ENSO baseline (unless the label says
otherwise), with 95% block-bootstrap intervals (blocks of {S['block']} weekly issues). In the synthetic check such
intervals covered the truth 81-87% of the time, not 95% (D4). The dashed line marks the H1 bar of +0.05; positive
values mean the outlook scored better. A hollow point has no interval: the subset holds fewer issues than one block
(D5). {sample} sample.""")

    # fig3: per-station BSS
    st = [(s, v) for s, v in S["by_station"].items() if v and v["bss"] is not None]
    st.sort(key=lambda t: t[1]["bss"])
    fig, ax = plt.subplots(figsize=(6.4, 0.2 * len(st) + 0.8))
    ys = np.arange(len(st))
    vals = [max(-1.5, v["bss"]) for _, v in st]
    ax.barh(ys, vals, color=[C_O if v >= 0 else C_B for v in vals], height=0.7)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{s.replace('_', ' ')} ({v['events']}/{v['n']})" for s, v in st], fontsize=7)
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_xlabel("Brier skill score, outlook vs baseline (clipped at -1.5)", fontsize=9, color=INK)
    style(ax)
    save(fig, out, f"fig3_by_station_{sample}", f"""
Brier skill score of the outlook against the baseline at each of the 35 stations, {sample} sample. Labels give
the number of issues whose window held an Alert Level 1+ event, out of the issues scored. Station-level values
rest on few independent seasons and are descriptive only.""")


if __name__ == "__main__":
    main(sys.argv[1])
