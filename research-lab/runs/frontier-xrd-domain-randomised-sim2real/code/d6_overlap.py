"""D6 (post-result, prompted by the independent review): the lab's own implementation of the compound-overlap
analysis. Exploratory.

  venv/bin/python -I code/d6_overlap.py   -> results/tables/d6_overlap.json

Match rule: a benchmark pattern "matches" if its reduced formula AND its true extinction group (EG) occur among the
usable Materials Project structures of the TRAINING split (train.py's rule: md5(formula) % 20 != 0).
- opXRD-98: formulas from the benchmark's own manifest (reduced_formula), aligned by record.
- RRUFF-325: the benchmark carries mineral names only. Formulas are the reviewer's ideal end-member mapping
  (review/reviewer_checks/overlap.json, 138 of 168 minerals; 12 spot-checked by the lab, all correct). Unmapped
  minerals count as "no match". The match status itself is recomputed here against the training split.
Statistics: Top-5 of the 3-seed ensemble (mean softmax), prior ranked as in evaluate.py (bundled ext_group_priors,
ties by EG number). Intervals: bootstrap of clusters (RRUFF: mineral; opXRD: formula), 10,000 resamples; a gap
difference resamples clusters within each subset independently (stratified).
"""
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from pymatgen.core import Composition

RUN = Path(__file__).resolve().parents[1]
B = RUN / "data" / "raw" / "bench"
P = np.load(RUN / "data" / "eval_probs_main.npz", allow_pickle=False)
NB, SEED = 10000, 20261208


def red(f):
    return Composition(f).reduced_formula


# training-split index: reduced formula -> set of EGs (train) / (val)
z = np.load(RUN / "data" / "peaks" / "all.npz", allow_pickle=False)
ok = z["status"] == 0
idx = {}
for f, e in zip(z["formula"][ok], z["eg"][ok]):
    is_val = int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 == 0
    d = idx.setdefault(red(str(f)), {"train": set(), "val": set()})
    d["val" if is_val else "train"].add(int(e))

pri = {int(r["ext_group"]): float(r["probability"]) for r in csv.DictReader(open(B / "reviewer_subset" / "ext_group_priors.csv"))}
g = np.arange(1, 100)
top5_prior = g[np.lexsort((g, -np.array([pri[i] for i in g])))][:5]


def hits(arm, bm, y, k=5):
    p = np.mean([P[f"{arm}_s{s}__{bm}"].astype(np.float64) for s in range(3)], 0)
    return (np.argsort(-p, 1)[:, :k] + 1 == y[:, None]).any(1).astype(float)


def boot_mean(d, cl, rng):
    u = np.unique(cl)
    grp = [np.flatnonzero(cl == c) for c in u]
    s = np.array([d[i].sum() for i in grp]); n = np.array([len(i) for i in grp])
    ix = rng.integers(0, len(u), (NB, len(u)))
    return s[ix].sum(1) / n[ix].sum(1)


def ci(b):
    return [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])]


def analyse(bm, y, cl, match):
    out = {}
    H = {"A": hits("A", bm, y), "B": hits("B", bm, y), "prior": np.isin(y, top5_prior).astype(float)}
    boots = {}
    for name, m in (("all", np.ones(len(y), bool)), ("match", match), ("no_match", ~match)):
        rng = np.random.default_rng(SEED)
        r = {"n_patterns": int(m.sum()), "n_clusters": int(len(np.unique(cl[m])))}
        for a in H:
            r[f"{a}_top5"] = round(float(H[a][m].mean()), 4)
        for lab, d in (("A_minus_prior", H["A"] - H["prior"]), ("A_minus_B", H["A"] - H["B"])):
            rng = np.random.default_rng(SEED)
            b = boot_mean(d[m], cl[m], rng)
            boots[(name, lab)] = b
            r[lab] = {"point": round(float(d[m].mean()), 4), "ci95": ci(b)}
        out[name] = r
    for lab in ("A_minus_prior", "A_minus_B"):
        diff = boots[("match", lab)] - boots[("no_match", lab)]
        pt = out["match"][lab]["point"] - out["no_match"][lab]["point"]
        out[f"gap_{lab}_match_minus_no_match"] = {"point": round(pt, 4), "ci95": ci(diff)}
    return out


res = {"note": __doc__.strip().splitlines()[0], "prior_top5_egs": top5_prior.tolist()}

# RRUFF-325
ov = json.load(open(RUN / "review" / "reviewer_checks" / "overlap.json"))["RRUFF-325_per_mineral"]
with h5py.File(B / "benchmark_payloads" / "RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
    mins = np.array([m.decode() for m in h["minerals"][:]]); y = h["y_test"][:].astype(int)
assert np.array_equal(y, P["labels__RRUFF-325"])
match, valonly = [], []
for m_, t in zip(mins, y):
    if m_ not in ov:
        match.append(False); valonly.append(False); continue
    e = idx.get(red(ov[m_]["formula"]), {"train": set(), "val": set()})
    match.append(t in e["train"]); valonly.append(t in e["val"] and t not in e["train"])
match = np.array(match)
res["RRUFF-325"] = analyse("RRUFF-325", y, mins, match)
res["RRUFF-325"]["minerals_mapped"] = int(len(ov)); res["RRUFF-325"]["minerals_total"] = int(len(np.unique(mins)))
res["RRUFF-325"]["patterns_true_eg_only_in_val_split"] = int(np.sum(valonly))
res["RRUFF-325"]["minerals_true_eg_only_in_val_split"] = sorted(set(mins[np.array(valonly)].tolist()))

# opXRD-98
o = np.load(B / "benchmark_payloads" / "opxrd" / "opxrd_cukalpha_10_80_maxnorm.npz", allow_pickle=False)
man = {r["record"]: r for r in csv.DictReader(open(B / "benchmark_payloads" / "opxrd" / "opxrd_cukalpha_10_80_manifest.csv"))}
yo = o["eg"].astype(int)
assert np.array_equal(yo, P["labels__opXRD-98"])
fo = np.array([red(man[str(r)]["reduced_formula"]) for r in o["record"]])
mo = np.array([t in idx.get(f, {"train": set()})["train"] for f, t in zip(fo, yo)])
res["opXRD-98"] = analyse("opXRD-98", yo, fo, mo)
u, c = np.unique(fo, return_counts=True)
res["opXRD-98"]["largest_formula_clusters"] = {str(k): int(v) for k, v in sorted(zip(u, c), key=lambda x: -x[1])[:3]}

# background level of the real benchmarks (finding 6): per-pattern median intensity / max
with h5py.File(B / "benchmark_payloads" / "RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
    X = h["X_test"][:].astype(float).reshape(325, -1)
X = X / X.max(1, keepdims=True)
O = o["intensity"].astype(float); O = O / O.max(1, keepdims=True)
res["background"] = {"RRUFF-325_median_of_pattern_median_over_max": round(float(np.median(np.median(X, 1))), 4),
                     "RRUFF-325_share_of_values_exactly_zero": round(float((X == 0).mean()), 3),
                     "opXRD-98_median_of_pattern_median_over_max": round(float(np.median(np.median(O, 1))), 4)}
print(res["background"])
(RUN / "results" / "tables" / "d6_overlap.json").write_text(json.dumps(res, indent=1))
for bm in ("RRUFF-325", "opXRD-98"):
    r = res[bm]
    for k in ("all", "match", "no_match"):
        print(bm, k, {kk: r[k][kk] for kk in r[k]})
    print(bm, "gap A-prior", r["gap_A_minus_prior_match_minus_no_match"], "gap A-B", r["gap_A_minus_B_match_minus_no_match"])
print(res["RRUFF-325"]["patterns_true_eg_only_in_val_split"], res["RRUFF-325"]["minerals_true_eg_only_in_val_split"])
print(res["opXRD-98"]["largest_formula_clusters"])
