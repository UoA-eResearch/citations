"""G2 coverage stages other than the per-repository checks (which analyse.py writes): harvest, selection, XML,
extraction, successor search and the H1/H2 analysis sets. Counts only; reads data/ and results/summary.json.

  python3 -I code/coverage_build.py   -> adds stages to results/tables/coverage.json
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parent.parent / "tools"))
from coverage import Coverage  # noqa: E402

COV = TAB / "coverage.json"
FAILS = ("FAIL_GONE", "FAIL_EMPTY", "FAIL_AUTH")

# harvest: Europe PMC ID queries (hitCount against IDs returned)
ids = json.loads((D / "harvest" / "ids_summary.json").read_text())
for q, r in ((k, v) for k, v in ids.items() if isinstance(v, dict)):
    cv = Coverage(f"harvest_{q}", COV, allowed=())
    short = max(0, r["hitCount"] - r["n"])
    cv.add_counts(ok=r["n"], drops={"Europe PMC returned fewer IDs than its hitCount (D3)": short})
    cv.save()

# selection: RO articles in full, DOI articles sampled 2,000 per repository (plan section 0)
sel = list(csv.DictReader(open(D / "harvest" / "selected.tsv", encoding="utf-8"), delimiter="\t"))
by = defaultdict(set)
for r in sel:
    by[r["group"]].add(r["pmcid"])
for g in ("RO", "DOI"):
    rows = [r for r in sel if r["group"] == g]
    cv = Coverage(f"select_{g}", COV, allowed=())
    cv.add_counts(ok=len(by[g]), drops={"same article selected under two repositories (one article, several rows)": len(rows) - len(by[g])})
    cv.save()

# XML and extraction
arts = list(csv.DictReader(open(D / "articles.tsv", encoding="utf-8"), delimiter="\t"))
st = Counter(a["status"] for a in arts)
cv = Coverage("xml", COV, allowed=())
cv.add_counts(ok=st["ok"], drops={"no full-text XML (HTTP 500 after retries)": st["missing_xml"]})
cv.save()
ptrs = list(csv.DictReader(open(D / "pointers.tsv", encoding="utf-8"), delimiter="\t"))
pc = Counter((p["group"], p["form"], p["in_scope"]) for p in ptrs)

# successor search (D7, D8)
succ = Counter(json.loads(l)["state"] for l in open(D / "successors.jsonl"))
summ = json.loads((RUN / "results" / "summary.json").read_text())
need = summ["S9_successor_bounds"]["articles_needing_search"]
not_reached = summ["S9_successor_bounds"]["articles_not_reached"]
searched = sum(succ.values())
cv = Coverage("successor", COV, allowed=("not reached by the 15:00 deadline: D7 estimator imputes; S9 bounds",))
cv.add_counts(ok=succ["FOUND"] + succ["NONE"],
              drops={"UNVERIFIABLE search": succ["UNVERIFIABLE"],
                     "article has no DOI (cannot be searched)": need - searched - not_reached},
              fallbacks={"not reached by the 15:00 deadline: D7 estimator imputes; S9 bounds": not_reached})
cv.save()

# analysis sets (H1, H2)
h1 = summ["H1"]
ro_scope = pc[("RO", "RO", "1")]
cv = Coverage("analysis_RO_pointers", COV, allowed=())
cv.add_counts(ok=h1["ro_pointers"], drops={"not reached or UNVERIFIABLE (excluded, S7)": ro_scope - h1["ro_pointers"]})
cv.save()
doi_scope = pc[("DOI", "DOI", "1")]
arts_by = {a["pmcid"]: a for a in arts}
in_sampled = sum(1 for p in ptrs if p["group"] == "DOI" and p["form"] == "DOI" and p["in_scope"] == "1"
                 and p["repo"] in arts_by[p["pmcid"]]["repos"].split(","))
cv = Coverage("analysis_DOI_pointers", COV, allowed=())
cv.add_counts(ok=h1["doi_pointers"], drops={"DOI to a repository other than the one the article was sampled for": doi_scope - in_sampled,
                                            "not reached or UNVERIFIABLE (excluded, S7)": in_sampled - h1["doi_pointers"]})
cv.save()
print(json.dumps({k: v for k, v in json.loads(COV.read_text()).items() if not k.startswith("check_")}, indent=1)[:4000])
