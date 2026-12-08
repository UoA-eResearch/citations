"""Figures for the report (aggregates only, from results/summary.json and results/tables/s1_rates.csv).

  python3 -I code/figures.py   (needs matplotlib; e.g. ../future-health-waitlist-validation-sweeps/venv/bin/python)
  -> results/figures/fig1_f1_by_repo.{png,svg,txt}, fig2_states_ro.{png,svg,txt}, fig3_osf_at_risk_years.{png,svg,txt}
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
FIG = RUN / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
S = json.loads((RUN / "results" / "summary.json").read_text())
S1 = list(csv.DictReader(open(RUN / "results" / "tables" / "s1_rates.csv")))
REPOS = ["osf", "figshare", "dryad", "zenodo", "mendeley"]
NAMES = {"osf": "OSF", "figshare": "figshare", "dryad": "Dryad", "zenodo": "Zenodo", "mendeley": "Mendeley Data"}
INK, MUTED = "#1f2430", "#6b7280"
C_RO, C_DOI = "#b4531f", "#2f6f8f"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name, caption):
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=160, bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


# ---- Figure 1: F1 by repository, reviewer-only links (RO group) vs DOIs (DOI group) --------------------------------
def row(g, form, repo):
    for r in S1:
        if r["group"] == g and r["form"] == form and r["repo"] == repo:
            return r
    return None


fig, ax = plt.subplots(figsize=(7.2, 3.6))
w = 0.38
for k, (g, form, col, lab) in enumerate((("RO", "RO", C_RO, "Reviewer-only links (RO group)"),
                                         ("DOI", "DOI", C_DOI, "DOIs (DOI group)"))):
    xs, ys, lo, hi = [], [], [], []
    for i, repo in enumerate(REPOS):
        r = row(g, form, repo)
        if not r:
            continue
        p = float(r["F1_rate"])
        xs.append(i + (k - 0.5) * w); ys.append(100 * p)
        lo.append(100 * (p - float(r["F1_lo"]))); hi.append(100 * (float(r["F1_hi"]) - p))
    ax.bar(xs, ys, width=w - 0.04, color=col, label=lab)
    ax.errorbar(xs, ys, yerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=1, capsize=2)
ax.set_xticks(range(len(REPOS)), [NAMES[r] for r in REPOS])
ax.set_ylabel("Pointers failing (F1), %")
ax.legend(frameon=False, loc="upper right")
ax.grid(axis="y", color="#e5e7eb", linewidth=0.8)
ax.set_axisbelow(True)
save(fig, "fig1_f1_by_repo", """
Figure 1. Share of data pointers that fail (F1: the link or DOI is gone, empty or login-only, and no successor deposit
linked to the article was found), by repository. Orange: reviewer-only links printed in published articles (RO
group). Blue: DOIs in articles sampled from the same repositories (DOI group). Bars are crude rates (S1) with Wilson
95% intervals; H1's ratio standardises the DOI rate by repository and year band. Failing pointers whose article the
successor search did not reach carry D7's imputed value (D8). Source: results/tables/s1_rates.csv.
""")

# ---- Figure 2: state composition of reviewer-only links, by repository ---------------------------------------------
STATES = [("OK_PUBLIC", "Public with files", "#4d7c5a"), ("OK_KEY_ONLY", "Files only through the link (private)", "#a3b18a"),
          ("FAIL_EMPTY", "Record with no files", "#d39b5a"), ("FAIL_AUTH", "Login only", "#c0623a"),
          ("FAIL_GONE", "Gone or never registered", "#8c2f1c")]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for i, repo in enumerate(REPOS):
    r = row("RO", "RO", repo)
    n = int(r["n"])
    left = 0.0
    for s, lab, col in STATES:
        v = 100 * int(r[s]) / n
        ax.barh(i, v, left=left, color=col, label=lab if i == 0 else None, height=0.62, edgecolor="white", linewidth=1)
        left += v
    ax.text(101, i, f"n = {n:,}", va="center", fontsize=9, color=MUTED)
ax.set_yticks(range(len(REPOS)), [NAMES[r] for r in REPOS])
ax.invert_yaxis()
ax.set_xlim(0, 112)
ax.set_xlabel("Share of checked reviewer-only links, %")
ax.legend(frameon=False, ncol=2, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.45, -0.2))
save(fig, "fig2_states_ro", """
Figure 2. What the checker found behind reviewer-only links in published articles, by repository (in-scope pointers,
checked 2026-12-06 to 12-08, before the successor search). Unverifiable checks (0.3% or fewer per repository) are
left out. Source: results/tables/s1_rates.csv.
""")

# ---- Figure 3: OSF at-risk set by publication year -----------------------------------------------------------------
by = {int(k): v for k, v in S["S4"]["by_year"].items()}
ys = sorted(by)
fig, ax = plt.subplots(figsize=(7.2, 3.0))
ax.bar(ys, [by[y] for y in ys], color="#6d5a9c", width=0.7)
for y in ys:
    ax.text(y, by[y] + 8, str(by[y]), ha="center", fontsize=8, color=INK)
ax.set_xticks(ys, [str(y) for y in ys], rotation=0, fontsize=8.5)
ax.set_ylabel("Pointers")
ax.grid(axis="y", color="#e5e7eb", linewidth=0.8)
ax.set_axisbelow(True)
save(fig, "fig3_osf_at_risk_years", f"""
Figure 3. The frozen H3 set: {S['S4']['at_risk_pointers']:,} reviewer-only OSF pointers in published articles that open
a private project through a view-only key, with no successor deposit found, by the article's publication year (2026
is January to early December). COS plans to make OSF read-only after 2027-02-19 and anticipates removing private
projects later, with 12 months' notice (ledger A1, A2). Source: results/summary.json (S4).
""")
print("figures written")
