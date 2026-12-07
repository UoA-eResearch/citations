"""Estimator check before any outcome is classified (plan section 4).

  data/venv-stats/bin/python -I code/synthetic_check.py [REPS] [WCB_DRAWS]   -> results/tables/synthetic_check.json
  data/venv-stats/bin/python -I code/synthetic_check.py [REPS] [WCB_DRAWS] --eligible
      -> results/tables/synthetic_check_eligible.json (D4: the plan's "real eligible panel"; reads only the focus and
         region columns of labels.tsv, never an outcome column; no thinning; region fixed effects in the fit)

Uses only the design structure: research-article counts per journal and year (results/tables/articles.tsv, status
ok, PLOS and comparator journals, 2021 excluded), thinned at random to 60% to stand in for eligibility. Outcomes are
simulated as Bernoulli(0.25 + journal effect (SD 0.05) + journal-year effect (SD 0.03) + beta * treat), clipped to
[0.01, 0.99], for beta in {0, 0.05, 0.10}. Region fixed effects are not simulated (regions are not known before
classification). Reported per beta: coverage of the primary CR1 journal-year CI (90% and 95%), coverage of the wild
cluster bootstrap by journal (S7), and the share of replicates where H1's rule says Supported, Refuted, Inconclusive.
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


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    wcb = int(sys.argv[2]) if len(sys.argv) > 2 else 499
    eligible = "--eligible" in sys.argv
    sys.argv = [a for a in sys.argv if a != "--eligible"]
    rows = [r for r in csv.DictReader(open(TAB / "articles.tsv", encoding="utf-8"), delimiter="\t")
            if r["status"] == "ok" and r["group"] in ("plos", "comparator") and r["year"] != "2021"]
    keep = 0.6
    if eligible:
        foc = {}
        with open(TAB / "labels.tsv", encoding="utf-8") as fh:
            rd = csv.reader(fh, delimiter="\t")
            head = next(rd)
            ip, ist, ifo, ire = head.index("pmcid"), head.index("status"), head.index("focus"), head.index("region")
            for line in rd:                      # only these four columns are read
                if line[ist] == "ok" and line[ifo] == "indigenous_focus":
                    foc[line[ip]] = line[ire]
        rows = [dict(r, region=foc[r["pmcid"]]) for r in rows if r["pmcid"] in foc]
        keep = 1.0
    rng = np.random.default_rng(20261207)
    journals = sorted({r["journal"] for r in rows})
    out = {"reps": reps, "wcb_draws": wcb, "n_research_articles": len(rows),
           "journal_year_counts": dict(Counter(f"{r['journal']}/{r['year']}" for r in rows)), "by_beta": {}}
    for beta in (0.0, 0.05, 0.10):
        cov90 = cov95 = wcov95 = 0
        verdicts = Counter()
        widths = []
        for i in range(reps):
            sub = [r for r in rows if rng.random() < keep]
            je = {j: rng.normal(0, 0.05) for j in journals}
            jye = {}
            data = []
            for r in sub:
                k = (r["journal"], r["year"])
                if k not in jye:
                    jye[k] = rng.normal(0, 0.03)
                treat = int(r["group"] == "plos" and int(r["year"]) >= 2022)
                p = min(0.99, max(0.01, 0.25 + je[r["journal"]] + jye[k] + beta * treat))
                data.append({"treat": treat, "journal": r["journal"], "year": r["year"], "y": float(rng.random() < p),
                             "jy": f"{r['journal']}/{r['year']}", "region": r.get("region", "")})
            X, _ = did.design(data, ["journal", "year", "region"] if eligible else ["journal", "year"])
            y = np.array([d["y"] for d in data])
            f = did.fit(X, y, [d["jy"] for d in data])
            cov90 += f["ci90"][0] <= beta <= f["ci90"][1]
            cov95 += f["ci95"][0] <= beta <= f["ci95"][1]
            widths.append(f["ci95"][1] - f["ci95"][0])
            verdicts[did.verdict_h1(f["ci90"], f["ci95"])] += 1
            if i < min(reps, 200):   # the bootstrap is slow; 200 replicates for S7
                w = did.wild_cluster(X, y, [d["journal"] for d in data], B=wcb, seed=1000 + i)
                wcov95 += w["ci95"][0] <= beta <= w["ci95"][1]
        out["by_beta"][str(beta)] = {"coverage_primary_90": cov90 / reps, "coverage_primary_95": cov95 / reps,
                                     "mean_width_primary_95": float(np.mean(widths)),
                                     "coverage_wcb_journal_95": wcov95 / min(reps, 200),
                                     "verdict_shares": {k: v / reps for k, v in verdicts.items()}}
        print(beta, out["by_beta"][str(beta)], flush=True)
    c = min(out["by_beta"][b]["coverage_primary_95"] for b in out["by_beta"])
    from scipy import stats
    out["widen_factor"] = 1.0 if c >= 0.90 else float(stats.norm.ppf(0.975) / stats.norm.ppf(0.5 + c / 2))
    out["panel"] = "eligible (indigenous_focus, region fixed effects)" if eligible else "all research articles thinned to 60%"
    (TAB / ("synthetic_check_eligible.json" if eligible else "synthetic_check.json")).write_text(json.dumps(out, indent=1))
    print("widen factor", out["widen_factor"])


if __name__ == "__main__":
    main()
