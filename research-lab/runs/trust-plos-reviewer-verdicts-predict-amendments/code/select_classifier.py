"""G4/G7 classifier selection (plan.md section 0). Run after data/g7/final_labels.json exists.

  python3 -I code/select_classifier.py   -> results/tables/classifier_selection.json, data/notice_classes.csv
The classifier with the higher Cohen's kappa against the adjudicated labels classifies every correction notice;
a tie goes to the rules. Errors from the LLM count as disagreements in the kappa and, if the LLM is chosen, those
notices fall back to the rules class (counted and reported).
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from agreement import kappa  # noqa: E402

CLASSES = ("substantive", "minor", "unclear")


def confusion(truth, pred, ids):
    m = {t: {p: 0 for p in CLASSES + ("error",)} for t in CLASSES}
    for i in ids:
        p = pred[i] if pred[i] in CLASSES else "error"
        m[truth[i]][p] += 1
    return m


def main():
    final = {k: (v["label"] if isinstance(v, dict) else v) for k, v in json.load(open(RUN / "data" / "g7" / "final_labels.json")).items()}
    rules = json.load(open(RUN / "data" / "classes_rules.json"))
    llm = json.load(open(RUN / "data" / "classes_llm.json"))
    ids = sorted(final)
    assert len(ids) == 300 and all(final[i] in CLASSES for i in ids)
    out = {"n": len(ids), "truth_counts": dict(Counter(final[i] for i in ids))}
    for name, pred in (("llm", llm), ("rules", rules)):
        po, k = kappa([final[i] for i in ids], [pred.get(i, "error") for i in ids])
        # primary-relevant binary agreement: substantive vs not (unclear counts as minor)
        b_t = [final[i] == "substantive" for i in ids]
        b_p = [pred.get(i) == "substantive" for i in ids]
        pb, kb = kappa(b_t, b_p)
        tp = sum(t and p for t, p in zip(b_t, b_p))
        out[name] = dict(percent_agreement=round(po, 4), cohen_kappa=round(k, 4), binary_kappa=round(kb, 4),
                         substantive_sensitivity=round(tp / max(1, sum(b_t)), 4),
                         substantive_ppv=round(tp / max(1, sum(b_p)), 4),
                         confusion=confusion(final, {i: pred.get(i, "error") for i in ids}, ids))
    chosen = "llm" if out["llm"]["cohen_kappa"] > out["rules"]["cohen_kappa"] else "rules"
    out["chosen"] = chosen
    allids = sorted(rules)
    fallback = 0
    with open(RUN / "data" / "notice_classes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["notice_doi", "class", "classifier"])
        for i in allids:
            if chosen == "llm" and llm.get(i) in CLASSES:
                w.writerow([i, llm[i], "llm"])
            else:
                fallback += chosen == "llm"
                w.writerow([i, rules[i], "rules"])
    out["llm_errors_all"] = sum(1 for i in allids if llm.get(i) not in CLASSES)
    out["fallback_to_rules"] = fallback
    out["frozen_class_counts"] = dict(Counter(llm[i] if (chosen == "llm" and llm.get(i) in CLASSES) else rules[i] for i in allids))
    (RUN / "results" / "tables" / "classifier_selection.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("llm", "rules")}, indent=1))
    for n in ("llm", "rules"):
        print(n, {k: v for k, v in out[n].items() if k != "confusion"})


if __name__ == "__main__":
    main()
