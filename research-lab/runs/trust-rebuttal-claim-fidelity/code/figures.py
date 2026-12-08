"""Figures from the committed result tables (aggregates only).

  ../blue-pacific-connectivity-disruption-ledger/venv/bin/python -I code/figures.py   (any Python with matplotlib)

fig1_theta        theta with its three one-sided 95% intervals, the 5% bar, and two sensitivities (S5, first run)
fig2_by_type      verifier "not found" share by claim type (raw, before validation correction), with claim counts
fig3_validation   what the blind validation found in each verifier stratum (U, F, UL)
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
INK, MUTED, ACC, ACC2 = "#222222", "#6b7280", "#1f6f8b", "#c4622d"
a = json.load(open(T / "analysis.json"))
v = json.load(open(T / "validation.json"))
H, S = a["H1"], a["secondary"]


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=8.5)


# Figure 1: theta and intervals
rows = [("Primary: union interval (D2)", H["theta"], H["ci"]["union"], ACC),
        ("Plan's percentile bootstrap", H["theta"], H["ci"]["percentile"], MUTED),
        ("Jeffreys draw", H["theta"], H["ci"]["jeffreys"], MUTED),
        ("S5: UNCLEAR counted as not made", S["S5_unclear_as_not"]["theta"], S["S5_unclear_as_not"]["ci"]["union"], ACC2)]
fig, ax = plt.subplots(figsize=(7.6, 2.9))
for i, (lab, th, ci, col) in enumerate(rows):
    y = len(rows) - i
    ax.plot([ci["lower_one_sided_95"] * 100, ci["upper_one_sided_95"] * 100], [y, y], color=col, lw=2,
            solid_capstyle="round")
    ax.plot(th * 100, y, "o", color=col, ms=7, mec="white", mew=1.5)
    ax.text(ci["upper_one_sided_95"] * 100 + 0.25, y, f'{th*100:.1f}% ({ci["lower_one_sided_95"]*100:.1f} to '
            f'{ci["upper_one_sided_95"]*100:.1f})', va="center", fontsize=8, color=INK)
fr = S["D2_link_fix_as_first_run"]["theta"]
ax.plot(fr * 100, 0, "D", color=MUTED, ms=5)
ax.text(fr * 100 + 0.25, 0, f"first run, before the D2 link fix: {fr*100:.1f}% (point only)", va="center", fontsize=8,
        color=MUTED)
ax.axvline(5, color=INK, lw=1, ls="--")
ax.text(5.05, len(rows) + 0.55, "5% bar", fontsize=8, color=INK)
ax.set_yticks(range(len(rows), -1, -1), [r[0] for r in rows] + ["Sensitivity"], fontsize=8.5, color=INK)
ax.set_xlabel("Share of genuine checkable claims whose change is not in the next version (%)", fontsize=8.5,
              color=INK)
ax.set_xlim(2, 15.5)
ax.set_ylim(-0.6, len(rows) + 0.9)
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig1_theta.png", dpi=180)
fig.savefig(OUT / "fig1_theta.svg")
(OUT / "fig1_theta.txt").write_text(
    "Figure 1. The validation-corrected share of genuine, objectively checkable amendment-note claims whose change "
    "is not in the next public version (theta), with one-sided 95% bounds (the line runs from the lower to the upper "
    "bound). Supported needed the lower bound above 5%; Refuted needed the upper bound below 5%. The primary interval "
    "(D2) is the union of the plan's percentile bootstrap and a Jeffreys draw; all three straddle the bar. S5 counts "
    "UNCLEAR validation labels as not made. The diamond is the point estimate the first run would have given before "
    "the D2 link-filter fix. 2,379 claims, 1,847 articles, 334 validated claims.\n")
plt.close(fig)

# Figure 2: raw verifier U share by type
types = [t for t, d in S["S2_by_type"].items() if d["n"] >= 20]
types.sort(key=lambda t: S["S2_by_type"][t]["raw_share_U"])
names = {"TITLE": "Title changed", "AUTHOR_ADD": "Author added", "FIG_ADD": "Figure added", "FIG_REMOVE":
         "Figure removed", "TABLE_ADD": "Table added", "TABLE_REMOVE": "Table removed", "REF_ADD": "Reference added",
         "REF_REMOVE": "Reference removed", "LINK_ADD": "Data/code link added", "AUTHOR_REMOVE": "Author removed"}
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for i, t in enumerate(types):
    d = S["S2_by_type"][t]
    ax.barh(i, d["raw_share_U"] * 100, color=ACC, height=0.62)
    ax.text(d["raw_share_U"] * 100 + 0.6, i, f'{d["U"]} of {d["n"]}', va="center", fontsize=8, color=INK)
ax.set_yticks(range(len(types)), [names[t] for t in types], fontsize=8.5, color=INK)
ax.set_xlabel("Claims the verifier could not find in the next version (%, before validation)", fontsize=8.5,
              color=INK)
ax.set_xlim(0, 42)
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig2_by_type.png", dpi=180)
fig.savefig(OUT / "fig2_by_type.svg")
(OUT / "fig2_by_type.txt").write_text(
    "Figure 2. Share of claims of each type for which the structural verifier found no change of the claimed kind "
    "in the next version (raw U share, secondary S2), with counts. Types with fewer than 20 claims are omitted "
    "(author removed, 3 claims). These are raw verifier calls, not validated rates: in the blind validation, fewer "
    "than half of U calls were genuine claims (many describe edits inside an existing figure, table or reference, "
    "or a replacement whose caption did not change).\n")
plt.close(fig)

# Figure 3: validation composition
cats = [("fulfilled", "Change made", ACC), ("unclear", "Unclear from the lists", "#9aa5b1"),
        ("not", "Change not made", ACC2), ("not_claim", "Not a claim of that kind", "#d9dde3")]
strata = [("F", "Verifier: found\n(F)"), ("U", "Verifier: not found\n(U)"), ("UL", "Link claims re-called\nU in D2 (UL)")]
fig, ax = plt.subplots(figsize=(7.4, 2.8))
for i, (k, lab) in enumerate(strata):
    c = v["confusion_by_stratum"][k]
    n = sum(c.values())
    left = 0
    for key, name, col in cats:
        w = c.get(key, 0) / n * 100
        ax.barh(i, w, left=left, color=col, height=0.6, edgecolor="white", linewidth=1.5,
                label=name if i == 0 else None)
        if w >= 6:
            ax.text(left + w / 2, i, str(c.get(key, 0)), ha="center", va="center", fontsize=8,
                    color="white" if col in (ACC, ACC2) else INK)
        left += w
    ax.text(101, i, f"n = {n}", va="center", fontsize=8, color=INK)
ax.set_yticks(range(len(strata)), [s[1] for s in strata], fontsize=8.5, color=INK)
ax.set_xlim(0, 112)
ax.set_xlabel("Share of validated claims (%)", fontsize=8.5, color=INK)
ax.legend(ncol=4, fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, 1.22))
clean(ax)
fig.tight_layout()
fig.savefig(OUT / "fig3_validation.png", dpi=180)
fig.savefig(OUT / "fig3_validation.svg")
(OUT / "fig3_validation.txt").write_text(
    "Figure 3. What two blind labellers and an adjudicator found in random samples of the verifier's calls: 159 "
    "claims the verifier found (F), 160 it did not (U), and all 15 data-link claims re-called from found to not "
    "found by the D2 fix (UL). Numbers inside the bars are claim counts. theta weights each row by the number of "
    "claims with that call (F 2,095, U 269, UL 15).\n")
plt.close(fig)
print("figures written")
