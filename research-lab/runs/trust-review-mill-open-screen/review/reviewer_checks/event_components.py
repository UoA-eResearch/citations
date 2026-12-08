"""Reviewer check: for each exposed qualifying event, what happened to the other PLOS articles in its duplicate
component (retracted? same date? which notice class?). Aggregates only."""
import csv, json, sys
from collections import defaultdict, Counter
from pathlib import Path
RUN = Path(sys.argv[1]); D = RUN / "data"
rows = {r["doi"]: r for r in json.load(open(D / "review_notes/outcome_rederive.json"))}
ex = {r["article_id"].lower(): r for r in csv.DictReader(open(D / "exposure.tsv"), delimiter="\t")}
eoc = {}
for r in csv.DictReader(open(D / "outcomes/events.csv")):
    if r["kind"] == "eoc": eoc.setdefault(r["doi"].lower(), r["date"])
members = defaultdict(list)
for a, r in ex.items(): members[r["component"]].append(a)
k = 0
summary = Counter()
for d, r in rows.items():
    if r["qualifies"] and r["exp050"]:
        k += 1
        c = ex[d]["component"]
        others = [a for a in members[c] if a != d]
        corp = Counter(ex[a]["corpus"] for a in others)
        ret = [rows[a] for a in others if a in rows]
        same_day = sum(1 for x in ret if x["date"] == r["date"])
        print(f"event {k}: class {r['cls']}; component: {len(others)} other articles {dict(corp)}; "
              f"retracted {len(ret)} (same date {same_day}; classes {Counter((x['cls'], 'qual' if x['qualifies'] else 'PR') for x in ret)}); "
              f"EoC {sum(1 for a in others if a in eoc)}")
