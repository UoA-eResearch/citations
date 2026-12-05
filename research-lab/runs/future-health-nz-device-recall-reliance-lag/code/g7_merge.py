"""G7 bookkeeping: gather each labeller's chunk outputs, compute agreement (tools/agreement.py), build the
adjudicator's file (disagreements only, in the adjudicator's own shuffled order and sides), and merge final labels.

  python3 -I code/g7_merge.py gather A      data/g7/A/labels_chunk_*.json -> data/g7/labels_A.json (+ _map.json)
  python3 -I code/g7_merge.py agree         -> results/tables/g7_agreement.json, data/g7/items_C.json
  python3 -I code/g7_merge.py final         data/g7/C/labels_chunk_*.json -> data/g7/final_labels.json
"""
import json
import subprocess
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
G7, TAB = RUN / "data" / "g7", RUN / "results" / "tables"
AGREE = RUN.parents[1] / "tools" / "agreement.py"


def gather(lab):
    items = {it["id"] for it in json.loads((G7 / f"items_{lab}.json").read_text())}
    got = {}
    for f in sorted((G7 / lab).glob("labels_chunk_*.json")):
        for r in json.loads(f.read_text()):
            assert r["label"] in ("SAME", "DIFFERENT"), (f.name, r)
            assert r["id"] not in got or got[r["id"]] == r["label"], ("conflicting duplicate", r)
            got[r["id"]] = r["label"]
    missing, extra = items - set(got), set(got) - items
    assert not extra, f"labels for items not given to {lab}: {sorted(extra)[:5]}"
    if missing:
        raise SystemExit(f"{lab}: {len(missing)} items unlabelled, e.g. {sorted(missing)[:5]}")
    (G7 / f"labels_{lab}.json").write_text(json.dumps([dict(id=i, label=got[i]) for i in sorted(got)], indent=1))
    (G7 / f"labels_{lab}_map.json").write_text(json.dumps(got, indent=1))
    print(lab, len(got), "labels;", sum(v == "SAME" for v in got.values()), "SAME")


def agree():
    out = TAB / "g7_agreement.json"
    subprocess.run([sys.executable, "-I", str(AGREE), str(G7 / "labels_A_map.json"), str(G7 / "labels_B_map.json"),
                    "--out", str(out)], check=True)
    dis = set(json.loads(out.read_text())["disagreements"])
    allc = json.loads((G7 / "items_C_all.json").read_text())
    (G7 / "items_C.json").write_text(json.dumps([it for it in allc if it["id"] in dis], indent=1))
    print(len(dis), "items for the adjudicator")


def final():
    got = {}
    for f in sorted((G7 / "C").glob("labels_chunk_*.json")):
        for r in json.loads(f.read_text()):
            assert r["label"] in ("SAME", "DIFFERENT"), (f.name, r)
            got[r["id"]] = r["label"]
    (G7 / "labels_C_map.json").write_text(json.dumps(got, indent=1))
    merged = G7 / "final_merged.json"
    subprocess.run([sys.executable, "-I", str(AGREE), "--merge", str(G7 / "labels_A_map.json"), str(G7 / "labels_B_map.json"),
                    str(G7 / "labels_C_map.json"), "--out", str(merged)], check=True)
    m = json.loads(merged.read_text())
    (G7 / "final_labels.json").write_text(json.dumps([dict(id=i, label=v["match"], source=v["source"]) for i, v in sorted(m.items())], indent=1))
    print(len(m), "final labels")


if __name__ == "__main__":
    {"gather": lambda: gather(sys.argv[2]), "agree": agree, "final": final}[sys.argv[1]]()
