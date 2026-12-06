"""Exploratory, post hoc (D10): blind labels for the flagged pairs behind the exposed qualifying events.

  venv/bin/python -I code/explore_event_pairs.py make    -> data/validation/packet_EV_L<1|2>.md, key_EV.json
  venv/bin/python -I code/explore_event_pairs.py score   -> results/tables/explore_event_pairs.json

Pairs: every pair with containment >= 0.50 and no shared author that touches a PLOS article whose first retraction
qualifies under H1 and is exposed at 0.50, and that is not already in the validation sample. Same brief, same
600-word cut, new random tokens; labeller 2 gets a different order and swapped sides. Disagreements are reported as
such (no adjudication). Results are counts by label only: no DOI, pair text or reason leaves data/.
"""
import csv
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean as C  # noqa: E402
import validation as V  # noqa: E402

VD, TAB, DATA = V.VD, V.TAB, V.DATA


def targets():
    exp = {r["article_id"]: r for r in csv.DictReader(open(DATA / "exposure.tsv"), delimiter="\t")}
    out = {r["article_id"]: r for r in csv.DictReader(open(DATA / "outcomes.tsv"), delimiter="\t")}
    ev = {a for a, o in out.items() if o["e_primary"] == "1" and exp.get(a, {}).get("exp050") == "1"}
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    idx = {i for i, m in enumerate(meta) if m["article_id"] in ev}
    sampled = {(r["a"], r["b"]) for r in csv.DictReader(open(VD / "sample.tsv"), delimiter="\t")}
    ps = [p for p in csv.DictReader(open(DATA / "pairs.tsv"), delimiter="\t")
          if p["share_author"] == "0" and max(float(p["c_a_in_b"]), float(p["c_b_in_a"])) >= 0.5
          and (int(p["a"]) in idx or int(p["b"]) in idx)]
    todo = [p for p in ps if (p["a"], p["b"]) not in sampled]
    return meta, ps, todo


def make():
    meta, ps, todo = targets()
    need = {meta[int(p[k])]["report_id"] for p in todo for k in ("a", "b")}
    B = C.load_boiler()
    txt = {}
    for c in ("plos", "f1000", "elife"):
        for line in gzip.open(DATA / f"reports_{c}.jsonl.gz", "rt"):
            r = json.loads(line)
            if r["report_id"] in need:
                txt[r["report_id"]] = " ".join(C.clean(r["text"], B)[0].split()[:600])
    rng = random.Random(20261207 + 10)
    key = {}
    for p in todo:
        t = f"k{rng.randrange(16 ** 8):08x}"
        while t in key:
            t = f"k{rng.randrange(16 ** 8):08x}"
        key[t] = (p["a"], p["b"])
    for L in (1, 2):
        order = list(key)
        random.Random(20261207 + 10 + L).shuffle(order)
        lines = [V.BRIEF, ""]
        for t in order:
            a, b = key[t]
            ta, tb = txt[meta[int(a)]["report_id"]], txt[meta[int(b)]["report_id"]]
            if L == 2:
                ta, tb = tb, ta
            lines += [f"### Item {t}", "", f"**A:** {ta}", "", f"**B:** {tb}", ""]
        (VD / f"packet_EV_L{L}.md").write_text("\n".join(lines))
    (VD / "key_EV.json").write_text(json.dumps({t: list(v) for t, v in key.items()}, indent=1))
    print(json.dumps({"pairs_touching_events": len(ps), "already_in_sample": len(ps) - len(todo), "to_label": len(todo)}))


def score():
    key = json.loads((VD / "key_EV.json").read_text())
    l1 = json.loads((VD / "labels_EV_L1.json").read_text())
    l2 = json.loads((VD / "labels_EV_L2.json").read_text())
    assert set(l1) == set(key) == set(l2)
    both = Counter((l1[t]["label"], l2[t]["label"]) for t in key)
    res = {"pairs": len(key), "agree": sum(v for (x, y), v in both.items() if x == y),
           "label_pairs_L1_L2": {f"{x}{y}": v for (x, y), v in sorted(both.items())},
           "A_by_both": both[("A", "A")], "A_by_either": sum(v for (x, y), v in both.items() if "A" in (x, y)),
           "note": "Exploratory, post hoc (D10). The two event pairs already in the validation sample were both final A."}
    (TAB / "explore_event_pairs.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
