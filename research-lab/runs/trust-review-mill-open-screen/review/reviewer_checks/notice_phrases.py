"""Reviewer check: how the first-retraction notice wording splits across qualifying / peer-review events and
exposure. Aggregates only."""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
RUN = Path(sys.argv[1]); D = RUN / "data"
rows = json.load(open(D / "review_notes/outcome_rederive.json"))
notices = {}
for line in open(D / "outcomes/notices.jsonl"):
    n = json.loads(line); notices[n["notice_doi"].lower()] = n
ev = {}
for r in csv.DictReader(open(D / "outcomes/events.csv")):
    if r["kind"] == "retraction": ev.setdefault(r["doi"].lower(), []).append(r)
PUBPROC = re.compile(r"manipulation of the (?:publication|peer[- ]review|review) process", re.I)
PRINT = re.compile(r"peer[\s-]*review|reviewer|referee", re.I)
tab = Counter()
for r in rows:
    first = sorted(ev[r["doi"]], key=lambda x: x["date"])[0]
    n = notices.get(first["notice"].lower(), {})
    t = (n.get("title") or "") + " " + (n.get("body") or "")
    cls = "pubproc" if PUBPROC.search(t) else ("review_text" if PRINT.search(t) else "other")
    r["cls"] = cls
    tab[("qual" if r["qualifies"] else "PR", "exp" if r["exp050"] else "unexp", cls)] += 1
for k in sorted(tab): print(k, tab[k])
json.dump(rows, open(D / "review_notes/outcome_rederive.json", "w"), indent=1)
