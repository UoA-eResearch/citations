"""G7 validation (plan 2.5).

  python3 -I code/validation.py sample      -> data/validation/sample.tsv, data/validation/packets/<PMCID>.md
                                              (masked eligibility and outcome texts; no classifier output) and
                                              data/validation/batches/batch_NN.txt (20 PMCIDs each, shuffled)
  python3 -I code/validation.py score       -> results/tables/validation.json
      (needs data/validation/labeller_A.jsonl, labeller_B.jsonl and adjudicated.jsonl: one JSON object per line,
       {"pmcid", "focus", "community_approval", "quote"})

Sample: 160 articles (seed 20261207) from the analysis journals, stratified by the classifier's labels
(60 indigenous_focus+approval yes, 60 indigenous_focus+approval no, 20 variable_only, 20 not_indigenous), each
stratum split evenly between PLOS and comparator journals where possible. Packets are shuffled across strata.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"
TAB = RUN / "results" / "tables"
V = DATA / "validation"
STRATA = {"focus_yes": 60, "focus_no": 60, "variable_only": 20, "not_indigenous": 20}


def stratum(L):
    if L["focus"] == "indigenous_focus":
        return "focus_yes" if L["community_approval"] == "yes" else "focus_no"
    return L["focus"]


def rows():
    art = {r["pmcid"]: r for r in csv.DictReader(open(TAB / "articles.tsv", encoding="utf-8"), delimiter="\t")}
    lab = [r for r in csv.DictReader(open(TAB / "labels.tsv", encoding="utf-8"), delimiter="\t") if r["status"] == "ok"]
    out = []
    for L in lab:
        a = art[L["pmcid"]]
        if a["group"] in ("plos", "comparator") and a["year"] != "2021":
            out.append({**L, "group": a["group"], "journal": a["journal"], "year": a["year"]})
    return out


def sample():
    rng = random.Random(20261207)
    R = rows()
    by = defaultdict(list)
    for r in R:
        by[(stratum(r), r["group"])].append(r)
    pick = []
    for s, n in STRATA.items():
        half = n // 2
        a, b = by[(s, "plos")], by[(s, "comparator")]
        rng.shuffle(a); rng.shuffle(b)
        na = min(half, len(a)); nb = min(n - na, len(b)); na = min(n - nb, len(a))
        pick += [(s, r) for r in a[:na] + b[:nb]]
    rng.shuffle(pick)
    V.mkdir(parents=True, exist_ok=True)
    (V / "packets").mkdir(exist_ok=True)
    with open(V / "sample.tsv", "w", encoding="utf-8") as fh:
        fh.write("pmcid\tstratum\tgroup\n")
        for s, r in pick:
            fh.write(f"{r['pmcid']}\t{s}\t{r['group']}\n")
    (V / "batches").mkdir(exist_ok=True)
    for s_, r in pick:                                   # one packet per article, so labellers can read and search it
        x = json.loads((DATA / "extract" / f"{r['pmcid']}.json").read_text())
        (V / "packets" / f"{r['pmcid']}.md").write_text(
            f"# ARTICLE {r['pmcid']}\n\n## Eligibility text\n\n{x['eligibility_text']}\n\n"
            f"## Outcome text\n\n{x['outcome_text']}\n")
    for i in range(0, len(pick), 20):                    # shuffled order across strata and groups
        (V / "batches" / f"batch_{i // 20:02d}.txt").write_text("\n".join(r["pmcid"] for _, r in pick[i:i + 20]) + "\n")
    print(Counter((s, r["group"]) for s, r in pick), len(pick))


def kappa(a, b):
    n = len(a)
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def readj(f):
    return {j["pmcid"]: j for j in (json.loads(l) for l in open(f, encoding="utf-8") if l.strip())}


def score():
    samp = [l.split("\t") for l in (V / "sample.tsv").read_text().splitlines()[1:]]
    A, B, ADJ = readj(V / "labeller_A.jsonl"), readj(V / "labeller_B.jsonl"), readj(V / "adjudicated.jsonl")
    lab = {r["pmcid"]: r for r in rows()}
    pop = Counter(stratum(r) + "|" + r["group"] for r in rows())
    sn = Counter(f"{s}|{g}" for _, s, g in samp)
    out = {"n_sample": len(samp)}
    ids = [p for p, _, _ in samp if p in A and p in B]
    out["labeller_agreement"] = {
        "focus_kappa": kappa([A[p]["focus"] for p in ids], [B[p]["focus"] for p in ids]),
        "approval_kappa": kappa([A[p]["community_approval"] for p in ids], [B[p]["community_approval"] for p in ids]),
        "n_both": len(ids),
        "disagreements_focus": sum(A[p]["focus"] != B[p]["focus"] for p in ids),
        "disagreements_approval": sum(A[p]["community_approval"] != B[p]["community_approval"] for p in ids)}

    def final(p):
        if p in ADJ:
            return ADJ[p]
        return A[p]   # A and B agree when no adjudication exists

    for grp in ("all", "plos", "comparator"):
        tp = fp = fn = tn = 0.0
        ftp = ffp = ffn = 0.0
        for p, s, g in samp:
            if grp != "all" and g != grp:
                continue
            w = pop[f"{s}|{g}"] / sn[f"{s}|{g}"]          # weight back to the population strata
            t = final(p)
            c = lab[p]
            truth_focus = t["focus"] == "indigenous_focus"
            pred_focus = c["focus"] == "indigenous_focus"
            ftp += w * (truth_focus and pred_focus); ffp += w * (pred_focus and not truth_focus)
            ffn += w * (truth_focus and not pred_focus)
            if truth_focus or pred_focus:
                ty = truth_focus and t["community_approval"] == "yes"
                py = pred_focus and c["community_approval"] == "yes"
                tp += w * (ty and py); fp += w * (py and not ty); fn += w * (ty and not py); tn += w * (not ty and not py)
        out[f"classifier_{grp}"] = {
            "focus_precision": ftp / (ftp + ffp) if ftp + ffp else None,
            "focus_recall": ftp / (ftp + ffn) if ftp + ffn else None,
            "approval_precision": tp / (tp + fp) if tp + fp else None,
            "approval_recall": tp / (tp + fn) if tp + fn else None,
            "approval_specificity": tn / (tn + fp) if tn + fp else None}
    (TAB / "validation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
