"""Validation of the flag (plan section 5; G4, G7). Drawn after detection, before outcome linkage.

  venv/bin/python -I code/validation.py sample    -> data/validation/sample.tsv (hidden from labellers)
  venv/bin/python -I code/validation.py packets   -> data/validation/packet_L<1|2>_<batch>.md (+ key files)
  venv/bin/python -I code/validation.py score     -> results/tables/validation.json, results/tables/error_audit.json

Sample (seed 20261207): 150 flagged pairs (author rule applied; max containment >= 0.50), 50 in each containment bin
[0.50, 0.70), [0.70, 0.90), [0.90, 1.00], spread over corpus combinations in proportion; plus 50 pairs with max
containment in [0.30, 0.50). Labellers see only the two cleaned texts (each cut at 600 words) under random item
tokens: no score, venue, DOI, name, date or outcome. Labeller 1 and 2 get independently shuffled orders, and the
A/B sides are swapped for labeller 2 (order-swap probe). Labels: A reused reviewer content; B shared template or
quoted guidance; C other.
"""
import csv
import gzip
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean as C  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
DATA, TAB, VD = RUN / "data", RUN / "results" / "tables", RUN / "data" / "validation"
BINS = [(0.50, 0.70), (0.70, 0.90), (0.90, 1.0001)]
BATCH = 50
BRIEF = """You are a blind labeller. Each item shows two peer-review report texts, A and B, from two different
manuscripts. The texts are cleaned: lower case, digits shown as 0, punctuation removed. Judge what the text they
share is, if they share any:

- A: reused reviewer content. Substantial passages of reviewer-written commentary (critique, requests, assessment)
  appear in both, even if generic in tone.
- B: shared template or quoted guidance. The overlap is text written by a publisher, a journal, a reporting guideline
  or a policy (questionnaire items, instructions, standard criteria), not by the reviewer.
- C: other. For example, the two texts concern the same manuscript, the overlap is too small to judge, or they share
  nothing meaningful.

Return JSON only: {"<item token>": {"label": "A"|"B"|"C", "reason": "<= 20 words"}, ...} covering every item.
"""


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def sample():
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    pairs = [p for p in csv.DictReader(open(DATA / "pairs.tsv"), delimiter="\t") if p["share_author"] == "0"]
    for p in pairs:
        p["cmax"] = max(float(p["c_a_in_b"]), float(p["c_b_in_a"]))
        p["combo"] = "+".join(sorted((meta[int(p["a"])]["corpus"], meta[int(p["b"])]["corpus"])))
    rng = random.Random(20261207)
    out = []
    for lo, hi in BINS + [(0.30, 0.50)]:
        pool = [p for p in pairs if lo <= p["cmax"] < hi]
        k = min(50, len(pool))
        by = defaultdict(list)
        for p in pool:
            by[p["combo"]].append(p)
        alloc = {c: round(k * len(v) / len(pool)) for c, v in by.items()} if pool else {}
        while sum(alloc.values()) > k:
            alloc[max(alloc, key=alloc.get)] -= 1
        while sum(alloc.values()) < k:
            alloc[max(by, key=lambda c: len(by[c]) - alloc[c])] += 1
        for c, n in alloc.items():
            for p in rng.sample(by[c], min(n, len(by[c]))):
                out.append((p["a"], p["b"], p["cmax"], f"{lo:.2f}-{min(hi, 1):.2f}", c))
    VD.mkdir(parents=True, exist_ok=True)
    with open(VD / "sample.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["pair", "a", "b", "cmax", "bin", "combo"])
        for i, r in enumerate(out):
            w.writerow([f"p{i:03d}", *r])
    print(json.dumps({"sampled": len(out), "by_bin": Counter(r[3] for r in out), "by_combo": Counter(r[4] for r in out)}))


def packets():
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    rows = list(csv.DictReader(open(VD / "sample.tsv"), delimiter="\t"))
    need = {meta[int(r[k])]["report_id"] for r in rows for k in ("a", "b")}
    B = C.load_boiler()
    txt = {}
    for c in ("plos", "f1000", "elife"):
        for line in gzip.open(DATA / f"reports_{c}.jsonl.gz", "rt"):
            r = json.loads(line)
            if r["report_id"] in need:
                txt[r["report_id"]] = " ".join(C.clean(r["text"], B)[0].split()[:600])
    # D8: tokens are random and carry no sample index (sample.tsv is ordered by containment bin)
    trng = random.Random(20261207 + 99)
    tok = {}
    for r in rows:
        t = f"i{trng.randrange(16 ** 8):08x}"
        while t in tok.values():
            t = f"i{trng.randrange(16 ** 8):08x}"
        tok[r["pair"]] = t
    for L in (1, 2):
        order = list(rows)
        random.Random(20261207 + L).shuffle(order)
        key = {}
        for b in range(0, len(order), BATCH):
            lines = [BRIEF, ""]
            for r in order[b:b + BATCH]:
                ta, tb = txt[meta[int(r["a"])]["report_id"]], txt[meta[int(r["b"])]["report_id"]]
                if L == 2:
                    ta, tb = tb, ta
                t = tok[r["pair"]]
                key[t] = r["pair"]
                lines += [f"### Item {t}", "", f"**A:** {ta}", "", f"**B:** {tb}", ""]
            (VD / f"packet_L{L}_{b // BATCH + 1}.md").write_text("\n".join(lines))
        (VD / f"key_L{L}.json").write_text(json.dumps(key, indent=1))
    print("packets written:", sorted(p.name for p in VD.glob("packet_*.md")))


def score():
    rows = {r["pair"]: r for r in csv.DictReader(open(VD / "sample.tsv"), delimiter="\t")}
    lab = {}
    for L in (1, 2):
        key = json.loads((VD / f"key_L{L}.json").read_text())
        merged = {}
        for f in sorted(VD.glob(f"labels_L{L}_*.json")):
            merged.update(json.loads(f.read_text()))
        lab[L] = {key[t]: v for t, v in merged.items() if t in key}
        (VD / f"labels_L{L}_bypair.json").write_text(json.dumps(lab[L], indent=1))
    a1, a2 = lab[1], lab[2]
    items = sorted(set(a1) & set(a2))
    agree = sum(a1[i]["label"] == a2[i]["label"] for i in items)
    adj = {}
    adjf = VD / "labels_adjudicated_bypair.json"
    if adjf.exists():
        adj = json.loads(adjf.read_text())
    final = {i: (a1[i]["label"] if a1[i]["label"] == a2[i]["label"] else adj.get(i, {}).get("label")) for i in items}
    pe = sum(Counter(a1[i]["label"] for i in items)[k] * Counter(a2[i]["label"] for i in items)[k]
             for k in "ABC") / len(items) ** 2
    po = agree / len(items)

    def prec(labels, subset):
        ks = [labels[i] for i in subset if labels.get(i)]
        k = sum(x == "A" for x in ks)
        return {"A": k, "n": len(ks), "precision": k / len(ks) if ks else None, "ci95": wilson(k, len(ks))}
    flagged = [i for i in items if float(rows[i]["cmax"]) >= 0.50]
    near = [i for i in items if float(rows[i]["cmax"]) < 0.50]
    out = {"items": len(items), "percent_agreement": po, "cohen_kappa": (po - pe) / (1 - pe) if pe < 1 else None,
           "disagreements": [i for i in items if a1[i]["label"] != a2[i]["label"]],
           "unadjudicated": [i for i in items if final[i] is None],
           "precision_flagged_final": prec(final, flagged),
           "precision_flagged_L1": prec({i: a1[i]["label"] for i in items}, flagged),
           "precision_flagged_L2": prec({i: a2[i]["label"] for i in items}, flagged),
           "by_combo_final": {c: prec(final, [i for i in flagged if rows[i]["combo"] == c])
                              for c in sorted({rows[i]["combo"] for i in flagged})},
           "by_bin_final": {b: prec(final, [i for i in items if rows[i]["bin"] == b])
                            for b in sorted({rows[i]["bin"] for i in items})},
           "near_threshold_A_share": prec(final, near),
           "rule": "If precision < 0.70 the report states the flag is noisy and shows S2 at 0.60 beside the primary; "
                   "the verdict rule is unchanged (plan section 5)."}
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "validation.json").write_text(json.dumps(out, indent=1))
    # reasons may echo report text, so they stay in data/; results/ gets ids, bins and labels only
    reasons = {i: {"L1": a1[i].get("reason", ""), "L2": a2[i].get("reason", "")} for i in flagged
               if final[i] in ("B", "C")}
    (VD / "error_audit_reasons.json").write_text(json.dumps(reasons, indent=1))
    audit = [{"pair": i, "bin": rows[i]["bin"], "combo": rows[i]["combo"], "final": final[i]} for i in reasons]
    (TAB / "error_audit.json").write_text(json.dumps({"flagged_pairs_labelled": len(flagged),
                                                      "errors_B_or_C": len(audit),
                                                      "by_label": dict(Counter(x["final"] for x in audit)),
                                                      "items": audit}, indent=1))
    print(json.dumps({k: out[k] for k in ("items", "percent_agreement", "cohen_kappa", "precision_flagged_final")}))


if __name__ == "__main__":
    {"sample": sample, "packets": packets, "score": score}[sys.argv[1]]()
