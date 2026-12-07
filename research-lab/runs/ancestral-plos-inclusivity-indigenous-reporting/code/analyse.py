"""H1, H2 and secondaries S1-S9, S11-S13 (plan sections 1, 3, 4). S10 needs the validation sample (validation.py).

  data/venv-stats/bin/python -I code/analyse.py   -> results/tables/analysis.json

Inputs: results/tables/articles.tsv (journal, group, year, deterministic fields) and results/tables/labels.tsv.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import did  # noqa: E402

TAB = RUN / "results" / "tables"
PRE, POST = {2018, 2019, 2020}, {2022, 2023, 2024, 2025}


def load():
    art = {r["pmcid"]: r for r in csv.DictReader(open(TAB / "articles.tsv", encoding="utf-8"), delimiter="\t")}
    lab = {r["pmcid"]: r for r in csv.DictReader(open(TAB / "labels.tsv", encoding="utf-8"), delimiter="\t")}
    rows = []
    for p, a in art.items():
        if a["status"] != "ok" or p not in lab or lab[p]["status"] != "ok":
            continue
        y = int(a["year"])
        if y not in PRE | POST:
            continue
        L = lab[p]
        rows.append({"pmcid": p, "journal": a["journal"], "group": a["group"], "year": y, "post": int(y in POST),
                     "focus": L["focus"], "region": L["region"], "questionnaire": int(a["questionnaire"]),
                     "indig_aff": int(a["indig_aff"]), "truncated": int(a["truncated"]),
                     "community_approval": int(L["community_approval"] == "yes"),
                     "data_sovereignty": int(L["data_sovereignty"] == "yes"),
                     "engagement": int(L["engagement"] == "yes")})
    return rows


def did_fit(rows, outcome, treat_group="plos", fe=("journal", "year", "region"), cluster="jy", hc=False):
    data = [dict(r, treat=int(r["group"] == treat_group and r["post"] == 1), jy=f"{r['journal']}/{r['year']}")
            for r in rows]
    X, names = did.design(data, list(fe))
    y = np.array([float(r[outcome]) for r in data])
    if hc:
        return did.hc1(X, y)
    f = did.fit(X, y, [r[cluster] for r in data])
    f["share_treated_pre"] = share(rows, outcome, treat_group, 0)
    f["share_treated_post"] = share(rows, outcome, treat_group, 1)
    f["share_comparator_pre"] = share(rows, outcome, "comparator", 0)
    f["share_comparator_post"] = share(rows, outcome, "comparator", 1)
    return f


def share(rows, outcome, group, post):
    s = [r[outcome] for r in rows if r["group"] == group and r["post"] == post]
    return {"n": len(s), "share": round(float(np.mean(s)), 4) if s else None}


def event_study(rows, outcome):
    data = []
    for r in rows:
        d = dict(r)
        for y in (2018, 2019, 2022, 2023, 2024, 2025):
            d[f"plos_{y}"] = int(r["group"] == "plos" and r["year"] == y)
        d["jy"] = f"{r['journal']}/{r['year']}"
        data.append(d)
    keys = [f"plos_{y}" for y in (2018, 2019, 2022, 2023, 2024, 2025)]
    X, names = did.design(data, ["journal", "year", "region"], treat_key=keys)
    y = np.array([float(r[outcome]) for r in data])
    out = {}
    for j, k in enumerate(keys):
        if k in names:
            out[k] = did.fit(X, y, [r["jy"] for r in data], j=names.index(k))
    return out


def main():
    allrows = load()
    main_rows = [r for r in allrows if r["group"] in ("plos", "comparator")]
    focus = [r for r in main_rows if r["focus"] == "indigenous_focus"]
    # D4: the widening factor comes from the eligible-panel check; the stand-in check is the first version
    sfile = TAB / "synthetic_check_eligible.json"
    synth = json.loads(sfile.read_text())
    widen = synth.get("widen_factor", 1.0)
    out = {"counts": {"analysed_research_articles": len(allrows),
                      "focus_by_group_period": dict(Counter(f"{r['group']}/{'post' if r['post'] else 'pre'}/{r['focus']}" for r in allrows)),
                      "focus_by_journal": dict(Counter(f"{r['journal']}" for r in focus)),
                      "region_focus": dict(Counter(r["region"] for r in focus)),
                      "truncated_focus_by_group": dict(Counter(f"{r['group']}/{r['truncated']}" for r in focus))}}
    # H1
    h1 = did_fit(focus, "community_approval")
    if widen != 1.0:
        for k in ("ci90", "ci95"):
            c = h1[k]; h1[k + "_unwidened"] = c
            h1[k] = [h1["beta"] - (h1["beta"] - c[0]) * widen, h1["beta"] + (c[1] - h1["beta"]) * widen]
    h1["widen_factor"] = widen
    h1["verdict_rule"] = did.verdict_h1(h1["ci90"], h1["ci95"])
    out["H1"] = h1
    # H2
    plos_post = [r for r in focus if r["group"] == "plos" and r["post"] == 1]
    k, n = sum(r["questionnaire"] for r in plos_post), len(plos_post)
    lo, hi = did.wilson(k, n)
    out["H2"] = {"with_questionnaire": k, "eligible_plos_2022_2025": n, "share": round(k / n, 4) if n else None,
                 "wilson95": [lo, hi], "verdict_rule": "Supported" if hi is not None and hi < 0.20 else
                 ("Refuted" if lo is not None and lo >= 0.20 else "Inconclusive")}
    # secondaries
    out["S1_event_study"] = event_study(focus, "community_approval")
    out["S2_data_sovereignty"] = did_fit(focus, "data_sovereignty")
    out["S3_indigenous_affiliation"] = did_fit(focus, "indig_aff")
    out["S4_focus_plus_variable_only"] = did_fit([r for r in main_rows if r["focus"] in ("indigenous_focus", "variable_only")],
                                                 "community_approval")
    sci = [r for r in allrows if r["focus"] == "indigenous_focus" and r["group"] in ("plos", "scirep", "comparator")]
    out["S5_scirep"] = {
        "plos_vs_scirep": did_fit([r for r in sci if r["group"] in ("plos", "scirep")], "community_approval")
        if any(r["group"] == "scirep" for r in sci) else None,
        "scirep_vs_comparators": did_fit([r for r in sci if r["group"] in ("scirep", "comparator")], "community_approval",
                                         treat_group="scirep") if any(r["group"] == "scirep" for r in sci) else None}
    out["S6_leave_one_comparator_out"] = {}
    for j in sorted({r["journal"] for r in focus if r["group"] == "comparator"}):
        f = did_fit([r for r in focus if r["journal"] != j], "community_approval")
        out["S6_leave_one_comparator_out"][j] = {"beta": f["beta"], "ci95": f["ci95"]}
    data = [dict(r, treat=int(r["group"] == "plos" and r["post"] == 1)) for r in focus]
    X, _ = did.design(data, ["journal", "year", "region"])
    yv = np.array([float(r["community_approval"]) for r in data])
    out["S7_wild_cluster_journal"] = did.wild_cluster(X, yv, [r["journal"] for r in data], B=9999, seed=20261207)
    out["S7_wild_cluster_journal"]["verdict_rule_if_used"] = did.verdict_h1(out["S7_wild_cluster_journal"]["ci90"],
                                                                            out["S7_wild_cluster_journal"]["ci95"])
    out["S8_no_region_fe"] = did_fit(focus, "community_approval", fe=("journal", "year"))
    out["S8_hc1"] = did_fit(focus, "community_approval", hc=True)
    out["S9_plos_one_only"] = did_fit([r for r in focus if r["group"] == "comparator" or r["journal"] == "PLOS ONE"],
                                      "community_approval")
    q = [r for r in plos_post]
    out["S11_within_plos_post"] = {"with_questionnaire": share([dict(r, group="x") for r in q if r["questionnaire"]], "community_approval", "x", 1),
                                   "without": share([dict(r, group="x") for r in q if not r["questionnaire"]], "community_approval", "x", 1)}
    out["S12_engagement"] = did_fit(focus, "engagement")
    gph = [r for r in allrows if r["group"] == "plos_gph" and r["focus"] == "indigenous_focus" and r["post"] == 1]
    out["S13_plos_gph"] = {"n": len(gph), "questionnaire": sum(r["questionnaire"] for r in gph),
                           "community_approval": sum(r["community_approval"] for r in gph)}
    (TAB / "analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("counts", "H1", "H2")}, indent=1))


if __name__ == "__main__":
    main()
