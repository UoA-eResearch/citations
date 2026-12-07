"""G7 validation (plan sections 2.3 and 2.5).

  python3 -I code/validation.py focus_sample   -> data/validation/focus/sample.tsv (dataset, predicted class),
                                                  packets/F###.md (title, description, subjects; no repository, no
                                                  classifier output), batches/batch_NN.txt (30 packet ids, shuffled)
  python3 -I code/validation.py policy_sample  -> data/validation/policy/sample.tsv, packets/P###.md (the exact input
                                                  text the classifier saw), batches/batch_NN.txt (6 packet ids)
  python3 -I code/validation.py score          -> results/tables/validation.json
      needs data/validation/{focus,policy}/labels_A.tsv, labels_B.tsv, adjudicated.tsv (id<TAB>class; adjudicated
      lists only disagreements)

Focus sample: 80 datasets per predicted class (all if fewer), seed 20261207, excluding the 100 pilot datasets.
Policy sample: every repository predicted "commitment", plus a random sample (seed 20261207) of the other classified
repositories, to make max(20% of classified repositories, 40) in total.
Final validation label = A where A == B, else the adjudicated label.
Focus precision/recall: precision of the focus class is read within its stratum; recall weights each stratum's true
focus share by that stratum's size in the full set (stratified estimator). Wilson intervals.
"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify_focus as CF  # noqa: E402
import classify_policy as CP  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
V = DATA / "validation"
SEED = 20261207


def read_tsv(f, cols=2):
    out = {}
    for l in list(open(f))[1:]:
        p = l.rstrip("\n").split("\t")
        out[p[0]] = p[1] if cols == 2 else p[1:]
    return out


def write_batches(d, ids, size):
    ids = list(ids)
    random.Random(SEED + 1).shuffle(ids)
    (d / "batches").mkdir(parents=True, exist_ok=True)
    for i in range(0, len(ids), size):
        (d / "batches" / f"batch_{i // size + 1:02d}.txt").write_text("\n".join(ids[i:i + size]) + "\n")


def focus_sample():
    d = V / "focus"
    (d / "packets").mkdir(parents=True, exist_ok=True)
    ds = {x["dataset"]: x for x in CF.datasets()}
    pil = CF.pilot_ids(list(ds.values()))
    lab = read_tsv(TAB / "focus_labels.tsv")
    rng = random.Random(SEED)
    rows = []
    for cls in ("focus", "variable_only", "not"):
        pool = sorted(k for k, v in lab.items() if v == cls and k not in pil)
        rows += [(k, cls) for k in (rng.sample(pool, 80) if len(pool) > 80 else pool)]
    order = list(range(len(rows)))
    rng.shuffle(order)
    with open(d / "sample.tsv", "w") as fh:
        fh.write("id\tdataset\tpredicted\n")
        ids = []
        for n, i in enumerate(order):
            pid = f"F{n + 1:03d}"
            k, cls = rows[i]
            fh.write(f"{pid}\t{k}\t{cls}\n")
            x = ds[k]
            (d / "packets" / f"{pid}.md").write_text(
                f"# {pid}\n\nTITLE: {CF.clip(x['title'], 80) or '(none)'}\n\nDESCRIPTION: "
                f"{CF.clip(x['description'], 400) or '(none)'}\n\nSUBJECTS: {CF.clip(x['subjects'], 60) or '(none)'}\n")
            ids.append(pid)
    write_batches(d, ids, 30)
    print("focus sample", Counter(c for _, c in rows), flush=True)


def policy_sample():
    d = V / "policy"
    (d / "packets").mkdir(parents=True, exist_ok=True)
    lab = read_tsv(TAB / "policy_labels.tsv", cols=3)
    keys = sorted(k for k, v in lab.items() if v[0])
    commit = [k for k in keys if lab[k][0] == "commitment"]
    others = [k for k in keys if lab[k][0] != "commitment"]
    n = max(math.ceil(0.2 * len(keys)), 40)
    rng = random.Random(SEED)
    take = commit + rng.sample(others, max(0, min(len(others), n - len(commit))))
    rng.shuffle(take)
    with open(d / "sample.tsv", "w") as fh:
        fh.write("id\tkey\tpredicted\n")
        ids = []
        for i, k in enumerate(take):
            pid = f"P{i + 1:03d}"
            fh.write(f"{pid}\t{k}\t{lab[k][0]}\n")
            text = (DATA / "policy_input" / f"{CP.dirname(k)}.txt").read_text()
            (d / "packets" / f"{pid}.md").write_text(f"# {pid}\n\n{text}\n")
            ids.append(pid)
    write_batches(d, ids, 6)
    print(f"policy sample {len(take)} of {len(keys)} classified; commitment {len(commit)}", flush=True)


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


def finals(d):
    A, B = read_tsv(d / "labels_A.tsv"), read_tsv(d / "labels_B.tsv")
    adj = read_tsv(d / "adjudicated.tsv") if (d / "adjudicated.tsv").exists() else {}
    samp = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1:] for l in list(open(d / "sample.tsv"))[1:]}
    assert set(A) == set(B) == set(samp), "labeller files must cover the sample"
    dis = [k for k in samp if A[k] != B[k]]
    missing = [k for k in dis if k not in adj]
    assert not missing, f"disagreements without adjudication: {missing[:5]}"
    fin = {k: (A[k] if A[k] == B[k] else adj[k]) for k in samp}
    return samp, A, B, fin, dis


def score():
    out = {}
    # focus
    d = V / "focus"
    samp, A, B, fin, dis = finals(d)
    ids = sorted(samp)
    full = Counter(read_tsv(TAB / "focus_labels.tsv").values())
    pred = {k: samp[k][1] for k in ids}
    k_lab = kappa([A[k] for k in ids], [B[k] for k in ids])
    k_cls = kappa([pred[k] for k in ids], [fin[k] for k in ids])
    per = {}
    for cls in ("focus", "variable_only", "not"):
        s = [k for k in ids if pred[k] == cls]
        tf = sum(fin[k] == "focus" for k in s)
        per[cls] = {"n": len(s), "true_focus": tf, "true_variable_only": sum(fin[k] == "variable_only" for k in s),
                    "true_not": sum(fin[k] == "not" for k in s), "stratum_size": full.get(cls, 0)}
    prec_k, prec_n = per["focus"]["true_focus"], per["focus"]["n"]
    est_tp = full.get("focus", 0) * (prec_k / prec_n if prec_n else 0)
    est_fn = sum(full.get(c, 0) * (per[c]["true_focus"] / per[c]["n"] if per[c]["n"] else 0)
                 for c in ("variable_only", "not"))
    out["focus"] = {"n": len(ids), "disagreements": len(dis), "kappa_labellers": k_lab,
                    "kappa_classifier_vs_final": k_cls, "per_predicted_class": per,
                    "precision_focus": prec_k / prec_n if prec_n else None,
                    "precision_focus_wilson": wilson(prec_k, prec_n),
                    "recall_focus_weighted": est_tp / (est_tp + est_fn) if (est_tp + est_fn) else None,
                    "estimated_true_focus_in_full_set": est_tp + est_fn}
    # policy
    d = V / "policy"
    samp, A, B, fin, dis = finals(d)
    ids = sorted(samp)
    pred = {k: samp[k][1] for k in ids}
    bin_ = lambda c: "commitment" if c == "commitment" else "not"  # noqa: E731
    out["policy"] = {"n": len(ids), "disagreements": len(dis),
                     "kappa_labellers_3class": kappa([A[k] for k in ids], [B[k] for k in ids]),
                     "kappa_classifier_vs_final_binary": kappa([bin_(pred[k]) for k in ids],
                                                               [bin_(fin[k]) for k in ids]),
                     "kappa_classifier_vs_final_3class": kappa([pred[k] for k in ids], [fin[k] for k in ids]),
                     "confusion": {f"{p}->{f}": n for (p, f), n in Counter((pred[k], fin[k]) for k in ids).items()},
                     "final_labels": {samp[k][0]: fin[k] for k in ids}}
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "validation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("final_labels", "per_predicted_class")}
                      for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    {"focus_sample": focus_sample, "policy_sample": policy_sample, "score": score}[sys.argv[1]]()
