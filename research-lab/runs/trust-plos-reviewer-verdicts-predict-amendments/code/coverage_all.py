"""G2: one results/tables/coverage.json from every stage (cohort parse, harvest, classification, linkage)."""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

out = RUN / "results" / "tables" / "coverage.json"
if out.exists():
    out.unlink()
c = json.load(open(RUN / "results" / "tables" / "cohort_summary.json"))
cov = Coverage("cohort: window research articles -> parsed final-round Q1", out, allowed=())
cov.add_counts(ok=c["with_parsed_q1"], drops={"no published review history": c["research_articles_in_window"] - c["with_review_history"],
                                               "history but no parsed Q1 answer (no questionnaire, or no response)": c["history_but_no_q1"]})
cov.save()
llm = json.load(open(RUN / "data" / "classes_llm.json"))
new = RUN / "data" / "classes_llm_new.json"     # D3: corrections added by the extended harvest
if new.exists():
    llm.update(json.load(open(new)))
cov = Coverage("classification: correction notices (LLM)", out, allowed=())
err = sum(1 for v in llm.values() if v.startswith("error"))
cov.add_counts(ok=len(llm) - err, drops={"call failed": err} if err else {})
cov.save()
for f in ("coverage_harvest.json", "coverage_linkage.json"):
    for stage, d in json.load(open(RUN / "results" / "tables" / f)).items():
        cov = Coverage(stage, out, allowed=())
        cov.add_counts(ok=d["ok"], drops=d["drop_reasons"])
        cov.save()
