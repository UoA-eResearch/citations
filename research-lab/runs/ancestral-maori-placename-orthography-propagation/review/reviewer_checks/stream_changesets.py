"""Reviewer check 6: distinct changesets behind stream adoptions (counts only), several definitions.
Run: venv/bin/python -I review/reviewer_checks/stream_changesets.py"""
import csv, json
from pathlib import Path
RUN = Path(__file__).resolve().parents[2]
R = [r for r in csv.DictReader(open(RUN/"data/name_states_full.csv", encoding="utf-8")) if r["cohort"] == "R"]
st = [r for r in R if r["group"] == "water-flow" and r.get("km_event") == "1"]
def cs(rows): return {c for r in rows for c in r["exact_changesets"].split(";") if c}
after = [r for r in st if int(r["km_days"]) > 180]
out = dict(stream_adoptions=len(st), after_180=len(after), changesets_after_180=len(cs(after)),
           changesets_all_stream_adoptions=len(cs(st)),
           after_180_in_may_aug_2026_by_kmdays=None)
(Path(__file__).parent/"stream_changesets.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
