"""Reviewer re-derivation of the H1 outcome from the raw inputs (independent of code/link_outcomes.py).
Writes identifying detail only to data/review_notes/; prints aggregates."""
import csv, json, re, sys, random
from datetime import date
from pathlib import Path
RUN = Path(sys.argv[1]); D = RUN / "data"; NOTES = D / "review_notes"
CUT = date(2026, 12, 5)
csv.field_size_limit(10**9)
coh = {}
for r in csv.DictReader(open(D / "articles_plos.tsv"), delimiter="\t"):
    if r["has_history"] == "1":
        coh[r["article_id"].lower()] = r
exp = {}
for r in csv.DictReader(open(D / "exposure.tsv"), delimiter="\t"):
    if r["corpus"] == "plos":
        exp[r["article_id"].lower()] = r
notices = {}
for line in open(D / "outcomes/notices.jsonl"):
    n = json.loads(line); notices[n["notice_doi"].lower()] = n
rw = {}
with open(D / "outcomes/retraction_watch.csv", newline="", encoding="utf-8", errors="replace") as f:
    for r in csv.DictReader(f):
        rw.setdefault(r["OriginalPaperDOI"].strip().lower(), []).append(r)
ret = {}
for r in csv.DictReader(open(D / "outcomes/events.csv")):
    d = r["doi"].lower()
    if d in coh and r["kind"] == "retraction" and date.fromisoformat(r["date"]) <= CUT:
        ret.setdefault(d, []).append(r)
# broad review-related text pattern (wider than the plan's)
BROAD = re.compile(r"peer[\s-]*review|review(?:er|ers|ing)?\b|referee|editor(?:ial)? process|citation manipulat|"
                   r"citations? to|cite|third[- ]part|compromis|manipulat", re.I)
rows = []
for d, es in ret.items():
    es.sort(key=lambda r: r["date"]); first = es[0]
    rwr = [x for x in rw.get(d, []) if "retraction" in x["RetractionNature"].lower()]
    rw_any = rw.get(d, [])
    n = notices.get(first["notice"].lower(), {})
    ntext = (n.get("title") or "") + " " + (n.get("body") or "")
    if rwr:
        reasons = ";".join(x["Reason"] for x in rwr)
        q = "peer review" not in reasons.lower()
        how = "rw"
    else:
        reasons = ""
        q = not re.search(r"peer[ -]review|reviewer", ntext, re.I)
        how = "notice"
    e = exp.get(d, {})
    rows.append(dict(doi=d, date=first["date"], how=how, qualifies=q, exp050=int(e.get("exp050", 0) or 0),
                     exp060=int(e.get("exp060", 0) or 0), comp=e.get("component", ""), csize=e.get("component_size", ""),
                     rw_reasons=reasons, rw_nature=";".join(x["RetractionNature"] for x in rw_any),
                     notice_mentions_review=bool(re.search(r"peer[\s-]*review|reviewer|referee", ntext, re.I)),
                     notice_broad=sorted(set(m.group(0).lower() for m in BROAD.finditer(ntext))),
                     notice_len=len(ntext.split()), has_notice=bool(n), mill=first["mill"]))
q = [r for r in rows if r["qualifies"]]
print("retracted", len(rows), "qualifying", len(q), "peer-review", len(rows) - len(q))
print("by how", {h: sum(1 for r in rows if r["how"] == h) for h in ("rw", "notice")})
qe = [r for r in q if r["exp050"]]
print("qualifying exposed (0.50)", len(qe), "at 0.60", sum(r["exp060"] for r in q))
print("all retracted exposed", sum(r["exp050"] for r in rows))
print("qualifying events whose first notice mentions peer review/reviewer/referee:",
      sum(r["notice_mentions_review"] for r in q), "of which exposed", sum(r["notice_mentions_review"] for r in qe))
print("qualifying with no notice text:", sum(not r["has_notice"] for r in q))
NOTES.mkdir(exist_ok=True)
with open(NOTES / "outcome_rederive.json", "w") as f:
    json.dump(rows, f, indent=1)
