# G3 plausibility: domain-randomised simulation against the input-blind prior on real XRD patterns

Written 2026-12-06 after the single real-data evaluation (23:12). Checks are in `code/g3_checks.py`, with output in
`results/tables/g3_checks.json`. That script imports nothing from `code/evaluate.py`.

## 1. Expected ranges

The plan set no numeric range for real-data accuracy, because the lead's question was whether any gain exists. The
middle column is what the gate (D1), the pilot and the literature implied. It was written after scoring, so it is
context, not a preregistered range.

| Quantity | What prior information implied | Found | Consistent? |
|---|---|---|---|
| Prior, RRUFF-325 Top-5 | 43.7% (gate D1: the bundled prior equals the benchmark's own top-5 groups) | 43.7% | yes |
| Published final checkpoint, RRUFF-325 | 10.46 / 43.69 (gate D1) | 10.46 / 43.69 (S5) | yes |
| Arm B (ideal simulation), real data | near the prior or below: synthetic-only models transfer poorly (InformedXRD's own checkpoints; Xtalyst) | Top-5 44.3% RRUFF-325, 45.7% RRUFF-473, 9.2% opXRD-98 | yes |
| Arm A, synthetic validation (S8) | below arm B, because A's own recipe is harder | A 85% Top-5, B 94% | yes |
| Arm A, real data | unknown. Augmented-simulation classifiers in the literature reach well above input-blind baselines on experimental patterns when the test compounds are represented in training | Top-5 85.2% / 82.9% / 55.1% (RRUFF-325 / -473 / opXRD-98) | not prespecified; see 4 |
| Seed spread (S6), arm A Top-5 | a few points | 80.3-83.4% RRUFF-325; 79.1-81.6% RRUFF-473; 53.1-55.1% opXRD-98 | yes |
| opXRD-98 below RRUFF | expected: its 10-80° range and laboratory instruments differ more from the training grid | 55% against 85% | yes |

The result is large, so it was checked hardest: sections 2 to 4 below. None of the checks found an error.

## 2. Invariants (all hold)

- 36 runs × 3 benchmarks = 108 probability arrays saved. All 36 runs reached 40,000 steps, and none was capped (G2).
- Every probability row sums to 1, to within 4.2 × 10⁻⁷.
- Labels lie in 1-99 in every benchmark. Indexing is pinned by the gate (D1).
- **Independent recomputation.** Every arm's ensemble Top-1 and Top-5 on every benchmark, and the prior's, were
  recomputed from the per-seed probabilities with independent code. All 78 values match `eval.json` exactly.
- Per-seed Top-5 recomputed from the saved probabilities matches `eval_per_seed.csv` for every run.
- Bootstrap differences equal the difference of the reported accuracies; for H1, 0.852 − 0.437 = 0.415.

## 3. Three hand traces (RRUFF-325)

Each trace gives the pattern's true extinction group (EG), each arm's ensemble top 5, and whether the mineral's
composition occurs among the Materials Project structures with the same EG, and in which split (training or
the held-out validation split; D6).

| Pattern | True EG | Arm A top 5 (p of true) | Arm B top 5 (p of true) | Prior top 5 | Among MP structures with true EG (split, D6) |
|---|---|---|---|---|---|
| Quartz (index 222) | 72 | 72, 78, 73, 63, 89 (0.13) | 72, 33, 27, 69, 78 (0.83) | 4, 17, 5, 99, 6 | yes, training split: 3 of 321 SiO₂ structures (mp-6930, mp-7000, mp-640917) |
| Microcline (176) | 99 (triclinic) | 99, 6, 4, 22, 5 (0.43) | 99, 22, 4, 14, 21 (0.67) | 4, 17, 5, 99, 6 | yes, training split: 2 of 4 KAlSi₃O₈ structures |
| Beryl (31) | 80 | 80, 63, 71, 5, 29 (0.41) | 99, 5, 2, 75, 6 (≈ 0) | 4, 17, 5, 99, 6 | **validation split only** (mp-6030, the only Be₃Al₂Si₆O₁₈ structure; never trained on) |

What the traces show:
- The scoring is right for each pattern: the true group is read from `y_test`, and the arms' top 5 are read
  directly from the ensemble probabilities.
- **Two of the three traced test compounds are in the training split** (quartz, microcline). This is the expected
  leakage named in plan G1 point 3. Beryl's only structure is in the formula-grouped validation split, which is
  never trained on: the first version of this table said "yes" because `g3_checks.py` searched all usable
  structures rather than the training split (corrected after review, D6). Arm A still ranks beryl's group first
  (0.41); arm B puts essentially zero probability on it.
- The overlap is the same set for every arm, but its benefit is not (D6): on RRUFF-325 the A − B gap is 46.5 points
  on patterns with a training match and 30.4 on the rest (`results/tables/d6_overlap.json`). So the H2 contrast is
  less exposed to the overlap than H1, but not free of it.
- Arm A is less confident than B where B is right (quartz 0.13 against 0.83). That fits A's broader training
  distribution and the ECE of 0.15 (S10).

## 4. Robustness of the verdicts (post-result checks)

- **Clustering by mineral.** RRUFF-325 holds 325 patterns of 168 minerals, with up to 5 patterns per mineral. The
  preregistered bootstrap resamples patterns, which treats patterns of one mineral as independent. Resampling
  minerals instead (10,000 resamples, seed 20261206) gives:
  - H1: 0.415 (95% CI 0.328 to 0.500), against the bar Δ ≥ 0.10 with a lower bound above 0;
  - H2: 0.409 (0.334 to 0.484), against Δ ≥ 0.05.

  Both stay Supported. The report gives the clustered intervals beside the preregistered ones.
- **Prior choice.** H1 against the training-frequency prior (S11, the paper's definition applied to our training
  split) gives 0.585 (0.529 to 0.640). The preregistered comparator is the harder one.
- **Other benchmarks.** The A-minus-prior gain holds on RRUFF-473 (0.315, 0.266 to 0.364) and opXRD-98 (0.255, 0.143
  to 0.367). A-minus-B holds on both (0.372 and 0.459).
- **Where the gain comes from (S4).** Among RRUFF-325 patterns whose true group is outside the prior's top 5 (183),
  arm A's Top-5 is 78.7%; the prior scores 0% there by construction. Among the 142 common ones, A gets 93.7%
  against the prior's 100%. So the gain is not confined to frequent groups.

## 5. What G3 cannot settle

- **Overlap of compounds.** The payload carries mineral names, not formulas, so G3 could not count the overlap.
  After review (D6) it was counted from ideal end-member formulas mapped by the reviewer (138 of 168 minerals; 12
  spot-checked by the lab): 213 of 325 RRUFF-325 patterns (106 minerals) match a training structure in formula and
  extinction group. opXRD-98's manifest carries exact formulas: 22 of 98 patterns match. See
  `results/tables/d6_overlap.json`.
- **Labels.** The labels are RRUFF's reported space groups, mapped to EGs by InformedXRD. Arms are trained on
  spglib groups of DFT-relaxed structures (symprec 0.1). A mismatch between the two labelings would lower every
  arm's score, not raise it.
