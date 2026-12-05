"""Gate (plan.md section 4): reproduce the deployable prior, the oracle prior and the published checkpoint's scores on
RRUFF-325 and RRUFF-473, and pin the label indexing. Reads labels only; no pattern intensities, no model.

  venv/bin/python -I code/gate_reproduce.py   -> results/tables/gate_reproduce.json
"""
import csv
import json
from pathlib import Path

import h5py
import numpy as np

RUN = Path(__file__).resolve().parents[1]
B = RUN / "data" / "raw" / "bench"
SRC = Path("/mnt/work/informedxrd-src/assets/lookups")
OUT = RUN / "results" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

prior = {int(r["ext_group"]): float(r["probability"]) for r in csv.DictReader(open(B / "reviewer_subset" / "ext_group_priors.csv"))}
# rank by probability, ties by group number (plan section 0)
ranked = sorted(prior, key=lambda g: (-prior[g], g))
sg2eg = {int(r["Space Group"]): int(r["Extinction Group"]) for r in csv.DictReader(open(SRC / "FINAL_SPG_ExtG_CrysS_Table.csv"))}
canon = {}
for r in csv.DictReader(open(SRC / "canonical_extinction_to_space_group.csv")):
    canon[int(r["Index"])] = json.loads(r["Space Group Numbers"])
# consistency of the two tables: canonical Index i <-> FINAL extinction group i+1 ?
agree = sum(all(sg2eg[s] == i + 1 for s in sgs) for i, sgs in canon.items())


def topk(y, k, offset):
    sel = set(g - offset for g in ranked[:k])
    return float(np.mean([v in sel for v in y]))


def oracle(y, k):
    # fixed ranking by the benchmark's own label frequencies (in-sample, as the paper's Table 6)
    vals, cnt = np.unique(y, return_counts=True)
    order = [v for _, v in sorted(zip(-cnt, vals))]
    return float(np.mean(np.isin(y, order[:k])))


res = {"prior_groups": len(prior), "prior_top5_groups": ranked[:5], "canonical_vs_final_tables_agree_index_plus_1": f"{agree}/{len(canon)}"}
for name, f in (("RRUFF-325", "RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5"),
                ("RRUFF-473", "RRUFF_option1_473_with_buckets_maxnorm.hdf5")):
    with h5py.File(B / "benchmark_payloads" / f, "r") as h:
        y = h["y_test"][:].astype(int)
    res[name] = {"n": int(len(y)), "y_min": int(y.min()), "y_max": int(y.max()), "n_distinct": int(len(set(y))),
                 "prior_if_labels_1_99": {"top1": topk(y, 1, 0), "top5": topk(y, 5, 0)},
                 "prior_if_labels_0_98": {"top1": topk(y, 1, 1), "top5": topk(y, 5, 1)},
                 "oracle_in_sample": {"top1": oracle(y, 1), "top5": oracle(y, 5)}}
    if name == "RRUFF-325":
        y325 = y

P = json.load(open(B / "reviewer_subset" / "rruff325_precomputed_inference.json"))
ex = P["examples"]
true = np.array([int(e["true_eg"]) for e in ex])
t1 = np.mean([int(e["top1_eg"]) == int(e["true_eg"]) for e in ex])
t5 = np.mean([int(e["true_eg"]) in [int(v) for v in (e["top5_eg"] if isinstance(e["top5_eg"], list) else json.loads(e["top5_eg"]))] for e in ex])
res["checkpoint_final_calibrated_325"] = {"top1": float(t1), "top5": float(t5),
                                          "true_eg_equals_y_test": int(np.sum(true == y325)),
                                          "true_eg_equals_y_test_plus_1": int(np.sum(true == y325 + 1))}
res["paper"] = {"deployable_prior": {"top1": 0.097, "top5": 0.272},
                "oracle_325": {"top1": 0.126, "top5": 0.437}, "oracle_473": {"top1": 0.129, "top5": 0.514},
                "final_calibrated_325": {"top1": 0.1046, "top5": 0.4369}}
(OUT / "gate_reproduce.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
