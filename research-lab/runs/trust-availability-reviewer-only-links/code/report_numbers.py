"""Descriptive numbers quoted in the report that are not already in summary.json (counts and rates only).

  python3 -I code/report_numbers.py   -> results/tables/report_numbers.json
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D, TAB = RUN / "data", RUN / "results" / "tables"
FAILS = ("FAIL_GONE", "FAIL_EMPTY", "FAIL_AUTH")
arts = {r["pmcid"]: r for r in csv.DictReader(open(D / "articles.tsv", encoding="utf-8"), delimiter="\t")}
P = list(csv.DictReader(open(TAB / "pointers_checked.csv", encoding="utf-8")))
handles = {}
for f in sorted((D / "checks").glob("*.jsonl")):
    if f.name.endswith("_v1.jsonl"):
        continue
    for l in open(f):
        r = json.loads(l)
        if r["form"] == "DOI":
            handles[(r["repo"], r["target"])] = str((r.get("evidence") or {}).get("handle"))
use = lambda p: p["state"] not in ("NOT_REACHED", "UNVERIFIABLE")  # noqa: E731
ro = [p for p in P if p["group"] == "RO" and p["form"] == "RO" and p["in_scope"] == "1" and use(p)]
dc = [p for p in P if p["group"] == "DOI" and p["form"] == "DOI" and p["in_scope"] == "1" and use(p)
      and p["repo"] in arts[p["pmcid"]]["repos"].split(",")]
out = {}
for name, ps in (("RO", ro), ("DOI", dc)):
    raw = [p for p in ps if p["state"] in FAILS]
    out[name] = dict(
        pointers=len(ps), articles=len({p["pmcid"] for p in ps}),
        raw_fail=len(raw), raw_fail_rate=len(raw) / len(ps),
        raw_fail_by_state=dict(Counter(p["state"] for p in raw)),
        raw_fail_never_registered_doi=sum(p["form"] == "DOI" and handles.get((p["repo"], p["target"])) == "100" for p in raw),
        F1=sum(float(p["F1"]) for p in ps), F1_rate=sum(float(p["F1"]) for p in ps) / len(ps),
        F2=sum(float(p["F2"]) for p in ps), F2_rate=sum(float(p["F2"]) for p in ps) / len(ps),
        key_only=sum(p["state"] == "OK_KEY_ONLY" for p in ps),
        articles_with_any_F1=len({p["pmcid"] for p in ps if p["state"] in FAILS and p["successor"] != "FOUND"}))
    byb = defaultdict(lambda: [0.0, 0])
    for p in ps:
        byb[p["band"]][0] += float(p["F1"]); byb[p["band"]][1] += 1
    out[name]["F1_by_band"] = {b: dict(F1=v[0], n=v[1], rate=v[0] / v[1]) for b, v in sorted(byb.items())}
# Dryad share links: how many now redirect to / sit beside a public record
dry = [p for p in ro if p["repo"] == "dryad"]
out["RO_dryad_by_target_kind"] = {k: dict(Counter(p["state"] for p in dry if p["target"].split(":")[0] == k))
                                  for k in sorted({p["target"].split(":")[0] for p in dry})}
out["RO_by_year"] = dict(sorted(Counter(p["year"] for p in ro).items()))
(TAB / "report_numbers.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
