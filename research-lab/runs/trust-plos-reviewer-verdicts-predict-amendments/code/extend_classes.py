"""D3: correction notices added by the extended harvest get a class from the chosen classifier (the LLM, same
prompt); classes already frozen are not touched.

  python3 -I code/extend_classes.py prepare   -> data/corrections_new.jsonl
  python3 -I code/classify_llm.py data/corrections_new.jsonl data/classes_llm_new.json
  python3 -I code/extend_classes.py merge     -> results/tables/notice_classes.csv (+ new rows), data/notice_classes.csv
"""
import csv
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
FROZEN = RUN / "results" / "tables" / "notice_classes.csv"
if sys.argv[1] == "prepare":
    have = {r["notice_doi"] for r in csv.DictReader(open(FROZEN))}
    new = [json.loads(l) for l in open(RUN / "data" / "notices.jsonl")]
    new = [r for r in new if r["type"] == "correction" and r["notice_doi"] not in have]
    with open(RUN / "data" / "corrections_new.jsonl", "w") as f:
        for r in new:
            f.write(json.dumps(r) + "\n")
    print(len(new), "new correction notices")
else:
    res = json.load(open(RUN / "data" / "classes_llm_new.json"))
    bad = [k for k, v in res.items() if v not in ("substantive", "minor", "unclear")]
    assert not bad, f"{len(bad)} LLM errors: rerun those"
    with open(FROZEN, "a", newline="") as f:
        w = csv.writer(f)
        for k in sorted(res):
            w.writerow([k, res[k], "llm (D3)"])
    shutil.copy(FROZEN, RUN / "data" / "notice_classes.csv")
    print("appended", len(res), dict(Counter(res.values())))
