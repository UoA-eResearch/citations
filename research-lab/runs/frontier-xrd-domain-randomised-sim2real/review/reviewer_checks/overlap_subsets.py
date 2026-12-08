"""Reviewer: H1/H2-type contrasts restricted to patterns WITHOUT an exact (formula, EG) match in the training split.
Uses overlap.json (reviewer's mapping). Cluster bootstrap by mineral (RRUFF) or formula (opXRD)."""
import csv, json, sys
from pathlib import Path
import numpy as np, h5py
RUN = Path(sys.argv[1]); OUT = RUN / "review/reviewer_checks"
ov = json.load(open(OUT / "overlap.json")); P = np.load(RUN / "data/eval_probs_main.npz", allow_pickle=False)
pri = {int(r["ext_group"]): float(r["probability"]) for r in csv.DictReader(open(RUN / "data/raw/bench/reviewer_subset/ext_group_priors.csv"))}
g = np.arange(1, 100); order = g[np.lexsort((g, -np.array([pri[i] for i in g])))]
def hits(arm, bm, y, k=5):
    p = np.mean([P[f"{arm}_s{s}__{bm}"].astype(np.float64) for s in range(3)], 0)
    return (np.argsort(-p, 1)[:, :k] + 1 == y[:, None]).any(1).astype(float)
def cb(d, cl, nb=10000, seed=3):
    cl = np.asarray(cl); u = np.unique(cl); groups = [np.flatnonzero(cl == c) for c in u]
    s = np.array([d[i].sum() for i in groups]); n = np.array([len(i) for i in groups])
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(u), (nb, len(u)))
    bs = s[idx].sum(1) / n[idx].sum(1)
    return [round(float(d.mean()), 4), [round(float(x), 4) for x in np.percentile(bs, [2.5, 97.5])], int(len(d)), int(len(u))]
res = {}
with h5py.File(RUN / "data/raw/bench/benchmark_payloads/RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
    mins = np.array([m.decode() for m in h["minerals"][:]]); y = h["y_test"][:].astype(int)
pm = ov["RRUFF-325_per_mineral"]
st = np.array([pm[m]["status"] if m in pm else "unmapped" for m in mins])
valonly = np.array([m in pm and bool(pm[m]["mp_val_egs"]) and not pm[m]["mp_train_egs"] for m in mins])
hA, hB, hP = hits("A", "RRUFF-325", y), hits("B", "RRUFF-325", y), np.isin(y, order[:5]).astype(float)
for name, mask in (("overlap (formula+EG in train)", st == "formula+eg in train"),
                   ("no exact match among mapped", (st == "no formula match") | (st == "formula in train, other eg only")),
                   ("no exact match incl. unmapped", st != "formula+eg in train"),
                   ("formula only in validation split", valonly)):
    m = mask
    res[f"RRUFF-325 | {name}"] = {"A_top5": round(float(hA[m].mean()), 4), "B_top5": round(float(hB[m].mean()), 4),
                                 "prior_top5": round(float(hP[m].mean()), 4),
                                 "A_minus_prior": cb((hA - hP)[m], mins[m]), "A_minus_B": cb((hA - hB)[m], mins[m]),
                                 "minerals": sorted(set(mins[m].tolist())) if name.startswith("formula only") else None}
o = np.load(RUN / "data/raw/bench/benchmark_payloads/opxrd/opxrd_cukalpha_10_80_maxnorm.npz", allow_pickle=False)
yo = o["eg"].astype(int)
man = {r["record"]: r["reduced_formula"] for r in csv.DictReader(open(RUN / "data/raw/bench/benchmark_payloads/opxrd/opxrd_cukalpha_10_80_manifest.csv"))}
fo = np.array([man[str(r)] for r in o["record"]])
# recompute opXRD status the same way overlap.py does (import-free): re-derive from overlap.py's counts is not stored per-pattern, so redo quickly
import hashlib
from collections import defaultdict
from pymatgen.core import Composition
z = np.load(RUN / "data/peaks/all.npz"); ok = z["status"] == 0
form = z["formula"][ok]; eg = z["eg"][ok].astype(int)
tr = defaultdict(set)
for f, e in zip(form, eg):
    if int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 != 0:
        tr[f].add(int(e))
trr = defaultdict(set)
for f, s in tr.items():
    trr[Composition(f).reduced_formula] |= s
sto = np.array([t in trr.get(Composition(f).reduced_formula, set()) for f, t in zip(fo, yo)])
hA, hB, hP = hits("A", "opXRD-98", yo), hits("B", "opXRD-98", yo), np.isin(yo, order[:5]).astype(float)
# LOO oracle on opXRD for the subset
def loo(y):
    out = np.zeros(len(y))
    for i in range(len(y)):
        c = np.bincount(np.delete(y, i), minlength=100)[1:].astype(float)
        out[i] = y[i] in g[np.lexsort((g, -c))][:5]
    return out
hO = loo(yo)
for name, m in (("overlap", sto), ("no exact match", ~sto)):
    res[f"opXRD-98 | {name}"] = {"A_top5": round(float(hA[m].mean()), 4), "B_top5": round(float(hB[m].mean()), 4),
                                "prior_top5": round(float(hP[m].mean()), 4), "oracle_loo_top5": round(float(hO[m].mean()), 4),
                                "A_minus_prior": cb((hA - hP)[m], fo[m]), "A_minus_B": cb((hA - hB)[m], fo[m])}
json.dump(res, open(OUT / "overlap_subsets.json", "w"), indent=1)
for k, v in res.items():
    print(k, v)
