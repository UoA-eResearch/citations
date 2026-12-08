"""Reviewer: independent rescoring from data/eval_probs_main.npz and the raw benchmark files.
Does not import evaluate.py or g3_checks.py."""
import csv, json, sys
from pathlib import Path
import numpy as np, h5py

RUN = Path(sys.argv[1])
OUT = RUN / "review" / "reviewer_checks"
z = np.load(RUN / "data/eval_probs_main.npz", allow_pickle=False)
B = RUN / "data/raw/bench"
res = {}

# labels from raw files
lab = {}
with h5py.File(B / "benchmark_payloads/RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
    lab["RRUFF-325"] = h["y_test"][:].astype(int); minerals325 = [m.decode() for m in h["minerals"][:]]
with h5py.File(B / "benchmark_payloads/RRUFF_option1_473_with_buckets_maxnorm.hdf5", "r") as h:
    lab["RRUFF-473"] = h["y_test"][:].astype(int)
    minerals473 = [m.decode() if isinstance(m, bytes) else str(m) for m in h["minerals"][:]]
o = np.load(B / "benchmark_payloads/opxrd/opxrd_cukalpha_10_80_maxnorm.npz", allow_pickle=False)
lab["opXRD-98"] = o["eg"].astype(int)
for k in lab:
    assert np.array_equal(lab[k], z[f"labels__{k}"].astype(int)), k
res["labels_match_npz"] = True
res["label_range"] = {k: [int(v.min()), int(v.max())] for k, v in lab.items()}

# precomputed inference true_eg vs y_test (indexing)
P = json.load(open(B / "reviewer_subset/rruff325_precomputed_inference.json"))["examples"]
res["precomp_true_eq_y"] = int(sum(int(e["true_eg"]) == y for e, y in zip(P, lab["RRUFF-325"])))

# prior: groups sorted by prob desc, ties by group number asc (explicit lexsort, no epsilon)
pri = {int(r["ext_group"]): float(r["probability"]) for r in csv.DictReader(open(B / "reviewer_subset/ext_group_priors.csv"))}
g = np.arange(1, 100); p = np.array([pri[i] for i in g])
order = g[np.lexsort((g, -p))]
res["prior_top5"] = order[:5].tolist()
res["prior_rank5_6_probs"] = [float(pri[order[4]]), float(pri[order[5]])]
res["prior_tie_at_boundary"] = bool(pri[order[4]] == pri[order[5]])

def topk_hits(prob, y, k):
    # rank by prob desc, ties by group asc; count ties explicitly
    out = np.zeros(len(y), bool); ties = 0
    for i in range(len(y)):
        o_ = np.lexsort((g, -prob[i].astype(np.float64)))
        out[i] = y[i] in g[o_[:k]]
        if prob[i][o_[k - 1]] == prob[i][o_[k]]: ties += 1
    return out, ties

arms = ["A", "B"] + [f"C{i}" for i in range(1, 11)]
H = {}; ens = {}; tiecount = {}
for bm, y in lab.items():
    H[bm] = {}
    H[bm]["prior"] = {k: np.isin(y, order[:k]) for k in (1, 5)}
    for a in arms:
        seeds = [z[f"{a}_s{s}__{bm}"].astype(np.float64) for s in range(3)]
        m = np.mean(seeds, 0); ens[(a, bm)] = m
        H[bm][a] = {}
        for k in (1, 5):
            H[bm][a][k], t = topk_hits(m, y, k); tiecount[f"{a}_{bm}_top{k}"] = t
        for s in range(3):
            H[bm][f"{a}_s{s}"] = {k: topk_hits(seeds[s], y, k)[0] for k in (1, 5)}
res["model_ties_at_boundary_total"] = int(sum(tiecount.values()))
res["acc"] = {bm: {a: {f"top{k}": round(float(H[bm][a][k].mean()), 4) for k in (1, 5)} for a in ["prior"] + arms} for bm in lab}

def boot(a, b, seed, nb=10000, cl=(0.95, 0.995), clusters=None):
    d = a.astype(float) - b.astype(float); rng = np.random.default_rng(seed)
    if clusters is None:
        idx = rng.integers(0, len(d), (nb, len(d))); bs = d[idx].mean(1)
    else:
        u, inv = np.unique(clusters, return_inverse=True)
        s = np.bincount(inv, weights=d); n = np.bincount(inv)
        idx = rng.integers(0, len(u), (nb, len(u))); bs = s[idx].sum(1) / n[idx].sum(1)
    r = {"diff": round(float(d.mean()), 4)}
    for c in cl:
        r[str(c)] = [round(float(x), 4) for x in np.percentile(bs, [50 * (1 - c), 50 * (1 + c)])]
    return r

y = lab["RRUFF-325"]; R = H["RRUFF-325"]
for seed in (20261205, 1):
    res[f"H1_seed{seed}"] = boot(R["A"][5], R["prior"][5], seed)
    res[f"H2_seed{seed}"] = boot(R["A"][5], R["B"][5], seed)
    res[f"H3_seed{seed}"] = {c: boot(R["A"][5], R[c][5], seed) for c in arms[2:]}
res["H1_cluster"] = boot(R["A"][5], R["prior"][5], 7, clusters=np.array(minerals325))
res["H2_cluster"] = boot(R["A"][5], R["B"][5], 7, clusters=np.array(minerals325))
res["H3_cluster"] = {c: boot(R["A"][5], R[c][5], 7, clusters=np.array(minerals325)) for c in arms[2:]}

# H3 seed robustness: per-seed paired differences (same seed index => same draws per D2) and leave-one-seed-out ensembles
per = {}
for c in arms[2:]:
    per[c] = {"paired_seed_diffs": [round(float(R[f"A_s{s}"][5].mean() - R[f"{c}_s{s}"][5].mean()), 4) for s in range(3)]}
    loso = []
    for drop in range(3):
        keep = [s for s in range(3) if s != drop]
        mA = np.mean([z[f"A_s{s}__RRUFF-325"].astype(np.float64) for s in keep], 0)
        mC = np.mean([z[f"{c}_s{s}__RRUFF-325"].astype(np.float64) for s in keep], 0)
        loso.append(round(float(topk_hits(mA, y, 5)[0].mean() - topk_hits(mC, y, 5)[0].mean()), 4))
    per[c]["leave_one_seed_out_ens_diffs"] = loso
    # all 9 cross-seed pairings, single models
    per[c]["cross_seed_single_diffs_min_max"] = [round(float(min(R[f"A_s{i}"][5].mean() - R[f"{c}_s{j}"][5].mean() for i in range(3) for j in range(3))), 4),
                                                 round(float(max(R[f"A_s{i}"][5].mean() - R[f"{c}_s{j}"][5].mean() for i in range(3) for j in range(3))), 4)]
res["H3_seed_robustness"] = per
res["per_seed_top5_325"] = {a: [round(float(R[f"{a}_s{s}"][5].mean()), 4) for s in range(3)] for a in arms}
res["per_seed_top1_325"] = {a: [round(float(R[f"{a}_s{s}"][1].mean()), 4) for s in range(3)] for a in arms}
# ensemble vs mean single model
res["A_ens_vs_mean_single_top5_325"] = [round(float(R["A"][5].mean()), 4), round(float(np.mean([R[f"A_s{s}"][5].mean() for s in range(3)])), 4)]
res["n_minerals_325"] = len(set(minerals325))
# S4 strata
common = R["prior"][5]
res["S4"] = {"common_n": int(common.sum()), "A_common": round(float(R["A"][5][common].mean()), 4), "A_rare": round(float(R["A"][5][~common].mean()), 4),
             "B_common": round(float(R["B"][5][common].mean()), 4), "B_rare": round(float(R["B"][5][~common].mean()), 4)}
# H3 on RRUFF-473 with intervals
R4 = H["RRUFF-473"]
res["H3_473"] = {c: boot(R4["A"][5], R4[c][5], 20261205) for c in arms[2:]}
res["H2_473"] = boot(R4["A"][5], R4["B"][5], 20261205)
Ro = H["opXRD-98"]
res["H3_opxrd"] = {c: boot(Ro["A"][5], Ro[c][5], 20261205) for c in arms[2:]}
json.dump(res, open(OUT / "rescore.json", "w"), indent=1)
print(json.dumps(res, indent=1)[:6000])
