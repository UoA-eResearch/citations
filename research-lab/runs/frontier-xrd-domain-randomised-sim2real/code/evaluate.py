"""Score every trained arm once on the real benchmarks (plan.md sections 2 and 5, deviations D1). Run only after all
training has finished.

  venv/bin/python -I code/evaluate.py [--tag main]
    -> results/tables/eval.json, results/tables/eval_per_seed.csv, results/tables/predictions_rruff325.csv,
       data/eval_probs_<tag>.npz (D4: every seed's softmax on every benchmark, plus labels, so all statistics can be
       recomputed without the model weights; archived to LFS)

Arm statistic: softmax averaged over the arm's seeds, per pattern. Paired bootstrap over patterns: 10,000 resamples,
seed 20261205, percentile intervals (95%; 99.5% for the Bonferroni version of H3).
"""
import argparse
import csv
import glob
import hashlib
import json
import sys
from collections import deque
from pathlib import Path

import h5py
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import NCLS, ResNet1D  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
BENCH = RUN / "data" / "raw" / "bench"
TOPO = Path("/mnt/work/informedxrd-src/assets/topology/extinction_group_adjacency.json")
TAB = RUN / "results" / "tables"
ARMS = ["A", "B"] + [f"C{k}" for k in range(1, 11)]
NB, SEED = 10000, 20261205
GRID = 5.0 + 0.01 * np.arange(8501)


def load_benchmarks():
    out = {}
    for name, f in (("RRUFF-325", "RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5"),
                    ("RRUFF-473", "RRUFF_option1_473_with_buckets_maxnorm.hdf5")):
        with h5py.File(BENCH / "benchmark_payloads" / f, "r") as h:
            X = h["X_test"][:].astype(np.float32)
            tt = h["two_theta"][0]
            y = h["y_test"][:].astype(int)
        assert np.allclose(tt, GRID, atol=1e-4)
        out[name] = (X, y)
    z = np.load(BENCH / "benchmark_payloads" / "opxrd" / "opxrd_cukalpha_10_80_maxnorm.npz", allow_pickle=False)
    Xo = np.stack([np.interp(GRID, z["two_theta"], row, left=0.0, right=0.0) for row in z["intensity"]]).astype(np.float32)
    out["opXRD-98"] = (Xo, z["eg"].astype(int))
    for k, (X, y) in out.items():
        assert y.min() >= 1 and y.max() <= 99, k
        X /= np.clip(X.max(1, keepdims=True), 1e-12, None)        # max-normalise (no-op where already done)
        out[k] = (X, y)
    return out


def priors():
    p = {int(r["ext_group"]): float(r["probability"]) for r in csv.DictReader(open(BENCH / "reviewer_subset" / "ext_group_priors.csv"))}
    bundled = np.array([p[g] for g in range(1, 100)])
    z = np.load(RUN / "data" / "peaks" / "all.npz")
    ok = z["status"] == 0
    val = np.array([int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 == 0 for f in z["formula"][ok]])
    eg = z["eg"][ok][~val]
    mp = np.bincount(eg, minlength=100)[1:].astype(float)
    return bundled, mp / mp.sum()


def fixed_scores(prob):
    """A fixed ranking as a score matrix row (ties by group number: higher score for lower group)."""
    return prob - 1e-12 * np.arange(1, 100)


def correct_k(scores, y, k):
    top = np.argsort(-scores, axis=1, kind="stable")[:, :k] + 1
    return (top == y[:, None]).any(1)


def oracle_loo(y, k):
    out = np.zeros(len(y), bool)
    for i in range(len(y)):
        cnt = np.bincount(np.delete(y, i), minlength=100)[1:].astype(float)
        out[i] = y[i] in (np.argsort(-fixed_scores(cnt), kind="stable")[:k] + 1)
    return out


def boot_diff(a, b, alphas=(0.95, 0.995)):
    rng = np.random.default_rng(SEED)
    n = len(a)
    d = a.astype(float) - b.astype(float)
    idx = rng.integers(0, n, (NB, n))
    bs = d[idx].mean(1)
    res = {"diff": float(d.mean())}
    for al in alphas:
        lo, hi = np.percentile(bs, [100 * (1 - al) / 2, 100 * (1 + al) / 2])
        res[f"ci{int(al * 1000) / 10:g}"] = [float(lo), float(hi)]
    return res


def topo_dist():
    T = json.load(open(TOPO))
    canon2node = {}
    for key, v in T["nodes"].items():
        for c in v["merged_from"]:
            canon2node[int(c)] = key
    adj = {k: set() for k in T["nodes"]}
    for k, nb in T["adjacency"].items():
        for j in nb:
            adj[k].add(j); adj[j].add(k)

    def dist(eg_a, eg_b):
        s, t = canon2node[eg_a - 1], canon2node[eg_b - 1]
        if s == t:
            return 0
        seen, q = {s: 0}, deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in seen:
                    seen[w] = seen[u] + 1
                    if w == t:
                        return seen[w]
                    q.append(w)
        return np.nan
    return dist


def ece(prob, y, bins=15):
    conf = prob.max(1); pred = prob.argmax(1) + 1; acc = (pred == y).astype(float)
    edges = np.linspace(0, 1, bins + 1)
    e = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            e += m.mean() * abs(acc[m].mean() - conf[m].mean())
    return float(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    a = ap.parse_args()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    data = load_benchmarks()
    bundled, mpfreq = priors()
    probs, per_seed, meta = {}, [], {}
    seedprobs = {f"labels__{k}": y.astype(np.int16) for k, (X, y) in data.items()}   # D4
    for arm in ARMS:
        fs = sorted(glob.glob(str(RUN / "data" / "models" / a.tag / f"{arm}_s*.pt")))
        if not fs:
            continue
        acc = {k: [] for k in data}
        meta[arm] = []
        for f in fs:
            ck = torch.load(f, map_location=dev, weights_only=True)
            m = ResNet1D().to(dev); m.load_state_dict(ck["model"]); m.eval()
            meta[arm].append({"seed": int(ck["seed"]), "steps_done": int(ck["steps_done"]), "capped": bool(ck["capped"])})
            for k, (X, y) in data.items():
                with torch.no_grad():
                    p = torch.cat([torch.softmax(m(torch.from_numpy(X[i:i + 128]).to(dev)).float(), 1)
                                   for i in range(0, len(X), 128)]).cpu().numpy()
                acc[k].append(p)
                seedprobs[f"{arm}_s{int(ck['seed'])}__{k}"] = p.astype(np.float32)
                per_seed.append({"arm": arm, "seed": int(ck["seed"]), "benchmark": k,
                                 "top1": float(correct_k(p, y, 1).mean()), "top5": float(correct_k(p, y, 5).mean())})
        probs[arm] = {k: np.mean(v, 0) for k, v in acc.items()}
    np.savez_compressed(RUN / "data" / f"eval_probs_{a.tag}.npz", **seedprobs)   # D4
    res = {"arms_scored": {k: v for k, v in meta.items()}, "benchmarks": {}}
    dist = topo_dist()
    for k, (X, y) in data.items():
        n = len(y)
        prior_s = np.tile(fixed_scores(bundled), (n, 1)); mp_s = np.tile(fixed_scores(mpfreq), (n, 1))
        C = {"prior": {1: correct_k(prior_s, y, 1), 5: correct_k(prior_s, y, 5)},
             "mp_prior": {1: correct_k(mp_s, y, 1), 5: correct_k(mp_s, y, 5)},
             "oracle_loo": {1: oracle_loo(y, 1), 5: oracle_loo(y, 5)}}
        for arm, pr in probs.items():
            C[arm] = {1: correct_k(pr[k], y, 1), 5: correct_k(pr[k], y, 5)}
        B = {"n": int(n), "acc": {m: {"top1": float(v[1].mean()), "top5": float(v[5].mean())} for m, v in C.items()}}
        if "A" in C:
            B["A_minus_prior_top5"] = boot_diff(C["A"][5], C["prior"][5])
            B["A_minus_prior_top1"] = boot_diff(C["A"][1], C["prior"][1])
            B["A_minus_mp_prior_top5"] = boot_diff(C["A"][5], C["mp_prior"][5])
            if "B" in C:
                B["A_minus_B_top5"] = boot_diff(C["A"][5], C["B"][5])
                B["A_minus_B_top1"] = boot_diff(C["A"][1], C["B"][1])
            B["A_minus_C_top5"] = {arm: boot_diff(C["A"][5], C[arm][5]) for arm in probs if arm.startswith("C")}
            common = C["prior"][5]
            B["S4_strata"] = {s: {"n": int(m.sum()), **{arm: float(C[arm][5][m].mean()) for arm in probs},
                                  "prior": float(C["prior"][5][m].mean())}
                              for s, m in (("common", common), ("rare", ~common))}
            top1A = probs["A"][k].argmax(1) + 1
            dA = np.array([dist(int(p), int(t)) for p, t in zip(top1A, y)])
            dP = np.array([dist(int(np.argmax(fixed_scores(bundled)) + 1), int(t)) for t in y])
            wrong = top1A != y
            B["S9_hops"] = {"A_mean_all": float(np.nanmean(dA)), "prior_mean_all": float(np.nanmean(dP)),
                            "A_mean_wrong": float(np.nanmean(dA[wrong])) if wrong.any() else None,
                            "unreachable": int(np.isnan(dA).sum() + np.isnan(dP).sum())}
            B["S10_ece_A"] = ece(probs["A"][k], y)
        res["benchmarks"][k] = B
        if k == "RRUFF-325" and "A" in probs:
            with open(TAB / "predictions_rruff325.csv", "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["index", "true_eg"] + [f"{arm}_top5" for arm in probs])
                for i in range(n):
                    w.writerow([i, int(y[i])] + [" ".join(str(int(g) + 1) for g in np.argsort(-probs[arm][k][i])[:5])
                                                 for arm in probs])
    # S5: published checkpoint (precomputed inference, RRUFF-325 only)
    P = json.load(open(BENCH / "reviewer_subset" / "rruff325_precomputed_inference.json"))["examples"]
    t5 = [e["top5_eg"] if isinstance(e["top5_eg"], list) else json.loads(e["top5_eg"]) for e in P]
    res["S5_published_final_calibrated_rruff325"] = {
        "top1": float(np.mean([int(e["top1_eg"]) == int(e["true_eg"]) for e in P])),
        "top5": float(np.mean([int(e["true_eg"]) in [int(v) for v in t] for e, t in zip(P, t5)]))}
    # verdicts
    r = res["benchmarks"]["RRUFF-325"]
    if "A_minus_prior_top5" in r:
        d1 = r["A_minus_prior_top5"]
        res["H1"] = "Supported" if d1["diff"] >= 0.10 and d1["ci95"][0] > 0 else ("Refuted" if d1["ci95"][1] < 0.10 else "Inconclusive")
    if "A_minus_B_top5" in r:
        d2 = r["A_minus_B_top5"]
        res["H2"] = "Supported" if d2["diff"] >= 0.05 and d2["ci95"][0] > 0 else ("Refuted" if d2["ci95"][1] < 0.05 else "Inconclusive")
    if "A_minus_C_top5" in r:
        res["H3_matters_95"] = [arm for arm, v in r["A_minus_C_top5"].items() if v["diff"] >= 0.03 and v["ci95"][0] > 0]
        res["H3_matters_bonferroni"] = [arm for arm, v in r["A_minus_C_top5"].items() if v["diff"] >= 0.03 and v["ci99.5"][0] > 0]
    (TAB / "eval.json").write_text(json.dumps(res, indent=1))
    with open(TAB / "eval_per_seed.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["arm", "seed", "benchmark", "top1", "top5"])
        w.writeheader(); w.writerows(per_seed)
    print(json.dumps({k: res.get(k) for k in ("H1", "H2", "H3_matters_95", "H3_matters_bonferroni")}, indent=1))
    print(json.dumps(r.get("acc"), indent=1))


if __name__ == "__main__":
    main()
