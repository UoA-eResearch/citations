"""G3 for the outcome sources: retractions and EoCs of window research articles (2019-05..2025-12) found in PLOS's own
notices against Retraction Watch's independent curation; correction and retraction rates by publication year.
Standard library only.

  python3 -I code/g3_outcome_check.py   -> results/tables/g3_outcome_check.json
"""
import csv
import json
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
window = {r["doi"]: r for r in csv.DictReader(open(RUN / "data" / "cohort.csv"))}
notices = [json.loads(l) for l in open(RUN / "data" / "notices.jsonl")]
plos = {"retraction": set(), "expression-of-concern": set(), "correction": set()}
for n in notices:
    for d in n["related"]:
        if d in window:
            plos[n["type"]].add(d)
rw = {"retraction": set(), "expression of concern": set(), "correction": set()}
with open(RUN / "data" / "retraction_watch.csv", newline="", encoding="utf-8", errors="replace") as f:
    for r in csv.DictReader(f):
        d = (r.get("OriginalPaperDOI") or "").strip().lower()
        nat = (r.get("RetractionNature") or "").strip().lower()
        if d in window and nat in rw:
            rw[nat].add(d)
out = {"window_research_articles": len(window)}
for a, b in (("retraction", "retraction"), ("expression-of-concern", "expression of concern")):
    P, R = plos[a], rw[b]
    out[a] = dict(plos_notices=len(P), retraction_watch=len(R), both=len(P & R), plos_only=len(P - R), rw_only=len(R - P))
out["articles_with_correction"] = len(plos["correction"])
years = Counter(r["pub_date"][:4] for r in window.values())
out["by_pub_year"] = {y: dict(articles=n,
                              retracted_pct=round(100 * sum(1 for d in plos["retraction"] if window[d]["pub_date"][:4] == y) / n, 3),
                              corrected_pct=round(100 * sum(1 for d in plos["correction"] if window[d]["pub_date"][:4] == y) / n, 2))
                      for y, n in sorted(years.items())}
(RUN / "results" / "tables" / "g3_outcome_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
