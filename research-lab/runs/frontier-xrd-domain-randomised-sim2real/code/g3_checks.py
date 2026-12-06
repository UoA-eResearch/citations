"""G3 plausibility checks for the XRD study, written after the single real-data evaluation (2026-12-06 23:12).

  venv/bin/python -I code/g3_checks.py   -> results/tables/g3_checks.json (printed too)

Independent of evaluate.py (nothing is imported from it). It reads the saved per-seed probabilities
(data/eval_probs_main.npz, D4), the benchmark labels and the bundled prior, and checks:
  1. invariants: 36 runs x 3 benchmarks present; every probability row sums to 1; labels in 1-99;
  2. recomputation: every arm's ensemble Top-1/Top-5 and the prior's, against results/tables/eval.json;
  3. per-seed spread for every arm (S6) against eval_per_seed.csv;
  4. a mineral-cluster bootstrap of H1 and H2 (post-result robustness: RRUFF-325 holds several patterns of the same
     mineral, so the preregistered pattern-level bootstrap is optimistic);
  5. three hand traces (quartz, microcline, one beryl pattern): true group, each arm's top 5, and how many Materials
     Project training structures share the mineral's composition and group.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
P = RUN / "data" / "raw" / "bench" / "benchmark_payloads"
ARMS = ["A", "B"] + [f"C{k}" for k in range(1, 11)]
BENCH = ["RRUFF-325", "RRUFF-473", "opXRD-98"]


def topk_hits(scores, y, k):
    order = np.argsort(-scores, axis=1, kind="stable")[:, :k] + 1
    return np.array([y[i] in order[i] for i in range(len(y))])


def main():
    z = np.load(RUN / "data" / "eval_probs_main.npz", allow_pickle=False)
    ev = json.loads((TAB / "eval.json").read_text())
    out = {"invariants": {}, "recompute": {}, "per_seed": {}, "cluster_bootstrap": {}, "traces": []}

    # 1. invariants
    keys = [k for k in z.files if not k.startswith("labels__")]
    runs = sorted({k.split("__")[0] for k in keys})
    out["invariants"]["runs"] = len(runs)
    out["invariants"]["arrays"] = len(keys)
    worst = max(float(np.abs(z[k].sum(1) - 1).max()) for k in keys)
    out["invariants"]["max_row_sum_error"] = worst
    for b in BENCH:
        y = z[f"labels__{b}"]
        assert y.min() >= 1 and y.max() <= 99
    assert len(runs) == 36 and len(keys) == 108 and worst < 1e-3, out["invariants"]

    # bundled prior, ranked as plan section 0 (ties by group number)
    pr = {int(r["ext_group"]): float(r["probability"])
          for r in csv.DictReader(open(RUN / "data" / "raw" / "bench" / "reviewer_subset" / "ext_group_priors.csv"))}
    prior = np.array([pr[g] for g in range(1, 100)]) - 1e-12 * np.arange(1, 100)

    # 2. recomputation of every ensemble and the prior
    ens = {}
    mism = []
    for b in BENCH:
        y = z[f"labels__{b}"].astype(int)
        ens[b] = {}
        for arm in ARMS:
            seeds = sorted(k for k in keys if k.startswith(f"{arm}_s") and k.endswith(f"__{b}"))
            assert len(seeds) == 3, (arm, b, seeds)
            p = np.mean([z[k] for k in seeds], 0)
            ens[b][arm] = p
            for k in (1, 5):
                mine = float(topk_hits(p, y, k).mean())
                theirs = ev["benchmarks"][b]["acc"][arm][f"top{k}"]
                out["recompute"][f"{b} {arm} top{k}"] = mine
                if abs(mine - theirs) > 1e-12:
                    mism.append((b, arm, k, mine, theirs))
        for k in (1, 5):
            mine = float(topk_hits(np.tile(prior, (len(y), 1)), y, k).mean())
            out["recompute"][f"{b} prior top{k}"] = mine
            if abs(mine - ev["benchmarks"][b]["acc"]["prior"][f"top{k}"]) > 1e-12:
                mism.append((b, "prior", k, mine))
    out["recompute_mismatches"] = mism

    # 3. per-seed spread
    rows = list(csv.DictReader(open(TAB / "eval_per_seed.csv")))
    for arm in ARMS:
        for b in BENCH:
            t5 = [float(r["top5"]) for r in rows if r["arm"] == arm and r["benchmark"] == b]
            mine = sorted(float(topk_hits(z[f"{arm}_s{s}__{b}"], z[f"labels__{b}"].astype(int), 5).mean()) for s in (0, 1, 2))
            assert np.allclose(sorted(t5), mine), (arm, b)
            out["per_seed"][f"{arm} {b}"] = {"top5_min": min(mine), "top5_max": max(mine)}

    # 4. mineral-cluster bootstrap (post-result robustness)
    with h5py.File(P / "RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
        minerals = [x.decode() if isinstance(x, bytes) else str(x) for x in h["minerals"][:]]
        case_ids = [x.decode() if isinstance(x, bytes) else str(x) for x in h["case_ids"][:]]
    y = z["labels__RRUFF-325"].astype(int)
    hitA = topk_hits(ens["RRUFF-325"]["A"], y, 5).astype(float)
    hitB = topk_hits(ens["RRUFF-325"]["B"], y, 5).astype(float)
    hitP = topk_hits(np.tile(prior, (len(y), 1)), y, 5).astype(float)
    groups = defaultdict(list)
    for i, m in enumerate(minerals):
        groups[m].append(i)
    G = list(groups.values())
    rng = np.random.default_rng(20261206)
    d1, d2 = [], []
    for _ in range(10000):
        pick = rng.integers(0, len(G), len(G))
        idx = np.concatenate([G[j] for j in pick])
        d1.append(hitA[idx].mean() - hitP[idx].mean())
        d2.append(hitA[idx].mean() - hitB[idx].mean())
    out["cluster_bootstrap"] = {
        "minerals": len(G), "patterns": len(y), "max_patterns_per_mineral": max(len(g) for g in G),
        "H1_diff": float(hitA.mean() - hitP.mean()), "H1_ci95": [float(np.percentile(d1, 2.5)), float(np.percentile(d1, 97.5))],
        "H2_diff": float(hitA.mean() - hitB.mean()), "H2_ci95": [float(np.percentile(d2, 2.5)), float(np.percentile(d2, 97.5))],
        "seed": 20261206, "B": 10000}

    # 5. hand traces
    zz = np.load(RUN / "data" / "peaks" / "all.npz", allow_pickle=False)
    ok = zz["status"] == 0
    form, egs = zz["formula"][ok], zz["eg"][ok]
    comp = {"Quartz": "SiO2", "Microcline": "KAlSi3O8", "Beryl": "Be3Al2Si6O18"}
    import re
    from math import gcd
    from functools import reduce

    def canon(f):
        c = defaultdict(int)
        for el, n in re.findall(r"([A-Z][a-z]?)(\d*)", str(f)):
            c[el] += int(n or 1)
        g = reduce(gcd, c.values())
        return tuple(sorted((el, n // g) for el, n in c.items()))

    fcanon = np.array([canon(f) == canon(f) and str(canon(f)) for f in form])   # one pass over 154k formulas
    for name in ("Quartz", "Microcline", "Beryl"):
        i = next(j for j, m in enumerate(minerals) if m == name)
        f = comp[name]
        same = fcanon == str(canon(f))
        tr = {"index": i, "case_id": case_ids[i], "mineral": name, "formula_assumed": f, "true_eg": int(y[i]),
              "mp_structures_with_formula": int(same.sum()),
              "mp_structures_with_formula_and_true_eg": int((same & (egs == y[i])).sum()),
              "mp_ids_with_formula_and_true_eg": sorted(zz["ids"][ok][same & (egs == y[i])].tolist())[:5]}
        for arm in ("A", "B"):
            tr[f"{arm}_top5"] = [int(g) + 1 for g in np.argsort(-ens["RRUFF-325"][arm][i], kind="stable")[:5]]
            tr[f"{arm}_p_true"] = float(ens["RRUFF-325"][arm][i][y[i] - 1])
        tr["prior_top5"] = [int(g) + 1 for g in np.argsort(-prior, kind="stable")[:5]]
        out["traces"].append(tr)

    (TAB / "g3_checks.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("recompute", "per_seed")}, indent=1))
    print("per-seed top5 range, A and B:", {k: v for k, v in out["per_seed"].items() if k.split()[0] in ("A", "B")})


if __name__ == "__main__":
    main()
