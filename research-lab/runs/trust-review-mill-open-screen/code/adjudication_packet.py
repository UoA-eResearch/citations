"""Third blind pass over the validation disagreements (plan section 5; tools/agreement.py --merge).

  venv/bin/python -I code/validation.py score        (lists the disagreements in results/tables/validation.json)
  venv/bin/python -I code/adjudication_packet.py make  -> data/validation/packet_ADJ.md, key_ADJ.json
  venv/bin/python -I code/adjudication_packet.py merge -> data/validation/labels_adjudicated_bypair.json
  venv/bin/python -I code/validation.py score        (final labels: shared label, else the adjudicator's)

The adjudicator is a fresh agent with the same brief. It sees the two cleaned texts only, under new random tokens and
in a new random order, with the A/B sides drawn at random per item: no containment score, venue, DOI, name, date,
outcome, or either labeller's label.
"""
import csv
import gzip
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean as C  # noqa: E402
import validation as V  # noqa: E402

VD, TAB, DATA = V.VD, V.TAB, V.DATA


def make():
    dis = json.loads((TAB / "validation.json").read_text())["disagreements"]
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    rows = {r["pair"]: r for r in csv.DictReader(open(VD / "sample.tsv"), delimiter="\t")}
    need = {meta[int(rows[p][k])]["report_id"] for p in dis for k in ("a", "b")}
    B = C.load_boiler()
    txt = {}
    for c in ("plos", "f1000", "elife"):
        for line in gzip.open(DATA / f"reports_{c}.jsonl.gz", "rt"):
            r = json.loads(line)
            if r["report_id"] in need:
                txt[r["report_id"]] = " ".join(C.clean(r["text"], B)[0].split()[:600])
    rng = random.Random(20261207 + 3)
    order = list(dis)
    rng.shuffle(order)
    key, lines = {}, [V.BRIEF, ""]
    for p in order:
        t = f"j{rng.randrange(16 ** 8):08x}"
        while t in key:
            t = f"j{rng.randrange(16 ** 8):08x}"
        key[t] = p
        ta, tb = txt[meta[int(rows[p]["a"])]["report_id"]], txt[meta[int(rows[p]["b"])]["report_id"]]
        if rng.random() < 0.5:
            ta, tb = tb, ta
        lines += [f"### Item {t}", "", f"**A:** {ta}", "", f"**B:** {tb}", ""]
    (VD / "packet_ADJ.md").write_text("\n".join(lines))
    (VD / "key_ADJ.json").write_text(json.dumps(key, indent=1))
    print("adjudication items:", len(key))


def merge():
    key = json.loads((VD / "key_ADJ.json").read_text())
    lab = json.loads((VD / "labels_ADJ.json").read_text())
    assert set(lab) == set(key), "adjudicator must label every item"
    out = {key[t]: v for t, v in lab.items()}
    (VD / "labels_adjudicated_bypair.json").write_text(json.dumps(out, indent=1))
    print("adjudicated:", len(out))


if __name__ == "__main__":
    {"make": make, "merge": merge}[sys.argv[1]]()
