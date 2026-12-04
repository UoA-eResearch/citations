"""Draw the 300-notice G7 validation sample (seed 20261205) from all harvested correction notices, and write each
labeller's copy in its own shuffled order. Links nothing to the cohort.

  python3 -I code/make_g7_sample.py   -> data/g7/sample.jsonl, data/g7/for_A.json, data/g7/for_B.json, data/g7/for_C_all.json
"""
import json
import random
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
G7 = RUN / "data" / "g7"
G7.mkdir(parents=True, exist_ok=True)
corr = [json.loads(l) for l in open(RUN / "data" / "notices.jsonl")]
corr = sorted([r for r in corr if r["type"] == "correction"], key=lambda r: r["notice_doi"])
sample = random.Random(20261205).sample(corr, 300)
with open(G7 / "sample.jsonl", "w") as f:
    for r in sample:
        f.write(json.dumps(r) + "\n")
items = [{"id": r["notice_doi"], "title": r["title"], "text": r["body"][:6000]} for r in sample]
for who, seed in (("A", 1), ("B", 2), ("C_all", 3)):
    s = items[:]
    random.Random(seed).shuffle(s)
    (G7 / f"for_{who}.json").write_text(json.dumps(s, indent=1, ensure_ascii=False))
print(len(sample), "sampled from", len(corr), "correction notices")
