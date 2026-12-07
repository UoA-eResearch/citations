"""G2 stages after retrieval (plan section 5): article type, classification (prompt 1), outcome classification
(prompt 2) and quote verification. Retrieval and full-text stages are written by harvest.py coverage.

  python3 -I code/coverage_build.py   -> results/tables/coverage.json (adds stages)
"""
import csv
import sys
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402


def main():
    art = list(csv.DictReader(open(TAB / "articles.tsv", encoding="utf-8"), delimiter="\t"))
    lab = {r["pmcid"]: r for r in csv.DictReader(open(TAB / "labels.tsv", encoding="utf-8"), delimiter="\t")}

    c = Coverage("article_type", TAB / "coverage.json")
    drops = Counter(r["status"] for r in art if r["status"] != "ok")
    c.add_counts(ok=sum(r["status"] == "ok" for r in art),
                 drops={f"excluded: {k}": v for k, v in drops.items()})
    c.save()

    ok_ids = [r["pmcid"] for r in art if r["status"] == "ok"]
    c = Coverage("classification_prompt1", TAB / "coverage.json")
    for p in ok_ids:
        c.attempt(p)
        L = lab.get(p)
        if L is None:
            c.drop(p, "not classified")
        elif L["status"].startswith("drop: prompt1"):
            c.drop(p, L["status"])
        else:
            c.ok(p)
    c.save()

    c = Coverage("classification_prompt2", TAB / "coverage.json")
    for p in ok_ids:
        L = lab.get(p)
        if L is None or L["focus"] not in ("indigenous_focus", "variable_only"):
            continue
        c.attempt(p)
        c.drop(p, L["status"]) if L["status"].startswith("drop") else c.ok(p)
    c.save()

    allowed = {"quote not found", "no approval word in quote"}
    for k in ("community_approval", "data_sovereignty", "engagement"):
        c = Coverage(f"quote_verification_{k}", TAB / "coverage.json", allowed=allowed)
        for p, L in lab.items():
            if L["status"] != "ok" or L.get(f"{k}_raw") != "yes":
                continue
            c.attempt(p)
            fb = L.get(f"{k}_fallback", "")
            c.fallback(p, fb) if fb else c.ok(p)
        c.save()


if __name__ == "__main__":
    main()
