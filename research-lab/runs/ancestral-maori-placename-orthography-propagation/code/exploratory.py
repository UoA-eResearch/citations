"""Post-result exploratory checks (not preregistered; labelled as such in the report).

  venv/bin/python -I code/exploratory.py   -> results/tables/exploratory_concentration.json, results/figures/f2_*

E1  P180 for the dominant notice (2025-ln5442) and for the other notices.
E2  How much of P180 rests on the largest single changeset.
E3  Streams against every other feature group, at each time point.
E4  Distinct mappers and changesets behind all R-cohort adoptions to the snapshot (counts only; no user names are
    written anywhere in results/).
Reads data/name_states_full.csv (git-ignored: it holds mapper names and changeset ids).
"""
import csv
import json
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
FIG = RUN / "results" / "figures"
BIG = "2025-ln5442"


def share(g, col="d180_state"):
    g = [r for r in g if r[col]]
    k = sum(r[col] == "exact" for r in g)
    return dict(n=len(g), exact=k, share=round(k / len(g), 3) if g else None)


def main():
    rows = list(csv.DictReader(open(RUN / "data" / "name_states_full.csv", encoding="utf-8")))
    R = [r for r in rows if r["cohort"] == "R"]
    den = [r for r in R if r["d180_state"]]
    ex = dict(E1_notice_2025_ln5442=share([r for r in den if r["notice"] == BIG]),
              E1_other_notices=share([r for r in den if r["notice"] != BIG]),
              E1_other_notices_count=len({r["notice"] for r in den if r["notice"] != BIG}))
    ev = [r for r in R if r.get("km_event") == "1" and int(r["km_days"]) <= 180]
    cs = Counter(c for r in ev for c in r["exact_changesets"].split(";") if c)
    top, n_top = cs.most_common(1)[0]
    ex.update(E2_adopted_by_180=len(ev), E2_largest_changeset_names=n_top,
              E2_exact_d180_without_largest_changeset=sum(
                  r["d180_state"] == "exact" and top not in r.get("exact_changesets", "").split(";") for r in den),
              E2_d180_denominator=len(den))
    labs = ("m1", "d30", "d90", "d180", "snap")
    ex["E3"] = {grp: {lab: share([r for r in R if (r["group"] == "water-flow") == (grp == "streams")], f"{lab}_state")
                      for lab in labs} for grp in ("streams", "other features")}
    allev = [r for r in R if r.get("km_event") == "1"]
    ex.update(E4_all_R_adoptions_to_snapshot=len(allev),
              E4_distinct_mappers=len({u for r in allev for u in r["exact_users"].split(";") if u}),
              E4_distinct_changesets=len({c for r in allev for c in r["exact_changesets"].split(";") if c}))
    (TAB / "exploratory_concentration.json").write_text(json.dumps(ex, indent=1))
    print(json.dumps(ex, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=150)
    xs = range(len(labs))
    for k, (grp, col) in enumerate((("streams", "#9a5b2e"), ("other features", "#2f6f73"))):
        v = [100 * (ex["E3"][grp][lab]["share"] or 0) for lab in labs]
        ax.bar([x + (k - 0.5) * 0.38 for x in xs], v, width=0.36, color=col, label=grp)
    ax.axhline(50, ls="--", lw=0.8, color="#a33")
    ax.set_xticks(list(xs), ["day −1", "day 30", "day 90", "day 180", "4 Dec 2026"])
    ax.set_ylabel("Names exact in OSM (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "f2_streams_vs_other.png")
    (FIG / "f2_streams_vs_other.txt").write_text(
        "Exploratory (not preregistered). Share of retrospective-cohort names exact in OpenStreetMap by days after the "
        "Gazette notice, streams (Gazetteer feature types stream, river, creek and similar) against every other "
        "feature group. Denominator: names with at least one matched element existing on that day. Dashed line: "
        "H1's 50% threshold.\n")


if __name__ == "__main__":
    main()
