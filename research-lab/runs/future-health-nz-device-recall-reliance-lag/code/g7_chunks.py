"""Split each labeller's items (data/g7/items_X.json) into plain-text files of 50 items, keeping that labeller's own
shuffled order and A/B sides. Content is unchanged.

  python3 -I code/g7_chunks.py A B    -> data/g7/X/chunk_01.txt ...
  python3 -I code/g7_chunks.py C      (after g7_merge.py agree: items_C.json holds the disagreements only)
"""
import json
import sys
from pathlib import Path

G7 = Path(__file__).resolve().parents[1] / "data" / "g7"
for lab in sys.argv[1:]:
    src = G7 / (f"items_{lab}.json")
    items = json.loads(src.read_text())
    d = G7 / lab
    d.mkdir(exist_ok=True)
    for k in range(0, len(items), 50):
        lines = []
        for it in items[k:k + 50]:
            lines += [f"### {it['id']}", "Record A", it["record_a"], "", "Record B", it["record_b"], ""]
        (d / f"chunk_{k // 50 + 1:02d}.txt").write_text("\n".join(lines))
    print(lab, len(items), "items in", (len(items) + 49) // 50, "files")
