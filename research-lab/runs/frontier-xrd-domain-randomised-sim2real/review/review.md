Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Review: frontier-xrd-domain-randomised-sim2real

Started 2026-12-08 18:30 NZDT; this version written at 18:45. The reviewer is the same model as the lab agent, so
the review is independent in context only. It is adversarial, as the brief asked. Scripts and their JSON outputs are in
`review/reviewer_checks/`:
- `rescore.py`: H1-H3 from raw files;
- `seed_checks.py`: seed-level robustness;
- `overlap.py` and `overlap_subsets.py`: compound overlap;
- `truncation.py`: the 512-peak cap.

None of them imports the study's code. No GPU was used, nothing was unpickled, and no .pt file was loaded.

## Verdict: publish with edits (the edits are required)

H1 and H2 reproduce exactly from the raw files with independent code, and their verdicts follow from the
preregistered rules. H3's preregistered lists reproduce too. No leakage path from real data into training was
found.

Three problems must still be fixed before publication.
- **A factual error in a headline framing claim.** Beryl is *not* in the training split (finding 1).
- **A false statement that the overlap cannot be counted.** It can be counted, and it changes how big the result
  looks (finding 2).
- **An unjustified claim that the overlap leaves H2 and H3 untouched** (finding 3).

H3's robustness and the factor story also need restating (findings 4 and 5). None of this changes a verdict tag.

## Findings

### 1. Beryl is not among the training structures: it is in the held-out validation split (moderate: factual error in the standfirst, plain terms, D5 and G3)

- **What the study says.** The standfirst, "In plain terms" ("all three we checked were"), "What this does and does
  not show", D5 and plausibility.md section 3 (column "In MP training with true EG": "yes: mp-6030") all say that
  quartz, microcline and beryl are in the Materials Project *training* set.
- **What the data show.**
  - `data/peaks/all.npz` has exactly one usable Be₃Al₂Si₆O₁₈ structure, mp-6030 (EG 80).
  - Its formula string hashes into the formula-grouped validation split (`md5(formula) % 20 == 0`, the same rule
    as `train.py`), so no beryl structure was ever trained on.
- **Why the study got it wrong.** `g3_checks.py` searched all usable structures, not the training split.
- **Two consequences.**
  - "All three checked are" is false: two of three are.
  - The report misses a point in its own favour. Arm A ranks beryl's group first (p 0.41) without beryl in
    training.
- **Fix.**
  - Correct the trace table (add a split column), D5 (as a D-entry: post-result correction), the standfirst, the
    plain terms and the does/does-not-show bullet.
  - Re-label G5 rows 4, 33 and 45 Overstated, and rewrite those sentences.

### 2. The overlap can be counted, and it roughly halves the H1 effect on unfamiliar compounds (moderate to major for interpretation; not verdict-changing)

The report says: "The benchmark carries no formulas, so the overlap cannot be removed or counted" (G5 row 46, and
plausibility section 5). That is not true, for two reasons.

- **opXRD-98 carries exact formulas.** Its own manifest, which is already in the run folder
  (`data/raw/bench/benchmark_payloads/opxrd/opxrd_cukalpha_10_80_manifest.csv`), has a `reduced_formula` column for
  every one of the 98 records.
- **RRUFF-325 can be mapped from mineral names to ideal formulas offline.** I mapped 138 of the 168 minerals. The
  other 30 are solid solutions or too complex (the mapping is in `overlap.py` and `overlap.json`).

An exact match (same reduced formula and same EG in the **training** split) gives the following
(`overlap_subsets.py`; mineral- or formula-clustered bootstrap, 10,000 resamples):

| Subset | n patterns (clusters) | A Top-5 | Prior Top-5 | B Top-5 | A − prior (95% CI) | A − B (95% CI) |
|---|---|---|---|---|---|---|
| RRUFF-325, exact match in training | 214 (106 minerals) | 91.6% | 41.1% | 45.3% | 50.5 (40.1 to 60.7) | 46.3 (37.2 to 55.4) |
| RRUFF-325, no exact match (incl. 54 unmapped patterns) | 111 (62) | 73.0% | 48.6% | 42.3% | 24.3 (9.9 to 38.7) | 30.6 (18.4 to 43.5) |
| RRUFF-325, formula only in the validation split (8 minerals, incl. beryl) | 17 (8) | 94.1% | 64.7% | 29.4% | 29.4 (0.0 to 65.2) | 64.7 (38.9 to 93.3) |
| opXRD-98, exact match in training | 22 (12 formulas) | 95.5% | 18.2% | 4.5% | 77.3 (33.3 to 94.2) | 90.9 (66.7 to 100) |
| opXRD-98, no exact match | 76 (54) | 43.4% | 32.9% | 10.5% | 10.5 (−2.7 to 28.6) | 32.9 (16.3 to 57.1) |

(`overlap.py`, which counts by pattern, gives 213 rather than 214 for the RRUFF match. One wollastonite pattern
differs because that mineral carries two EGs.)

**What this means:**
- **Most RRUFF-325 patterns are familiar compounds.** At least 213 of 325 patterns (106 of 168 minerals) have an
  exact composition-and-group match among the training structures.
- **H1 still holds on the rest, at about half the size.** On the remaining patterns arm A still clears the prior by
  24 points (cluster CI 9.9 to 38.7), which meets H1's rule descriptively. On familiar compounds the gain is 50
  points.
- **opXRD-98's gain over the prior comes from familiar compounds.** There, A's gain is 10.5 points (−2.7 to 28.6) on
  compounds without a training match, and A (43.4%) is far below opXRD-98's own leave-one-out label histogram on
  that subset (64.5%).
- **"The same pattern holds on the two secondary benchmarks" needs qualifying.** For opXRD-98 the pattern holds only
  thanks to known compounds.

**Caveats for the agent.** The mapping is the reviewer's, from ideal end-member formulas. Spot-check `overlap.json`
before using it. "No exact match" does not mean a novel structure type: witherite and cerussite are held out, but
other aragonite-type carbonates are in training.

**Fix.**
- Add this as an exploratory, post-result analysis (a D-entry), with the caveats.
- Replace "cannot be removed or counted".
- Give the no-match numbers in the verdict block and in "In plain terms".
- Qualify the secondary-benchmark sentence.

### 3. "Overlap flatters every arm equally, so it does not affect H2 and H3" is contradicted by the data (moderate)

- **The claim.** It appears in Limits, in "the H2 contrast, with identical overlap, is the clean comparison" and in
  plausibility section 3.
- **Why it doesn't follow.** The overlap set is the same for every arm. Its *benefit* is not: matching a real pattern
  to a simulated version of the same compound is exactly what randomisation enables.
- **What the data show.**
  - **RRUFF-325:** the A − B gap is 46.3 points on matched patterns against 30.6 on the rest. The difference is 15.6
    (mineral-cluster 95% CI −0.4 to 31.0).
  - **opXRD-98:** 90.9 against 32.9. The difference is 58.0 (21.6 to 78.2).
- **What survives.** H2 remains well above its 5-point bar on unmatched patterns (30.6, 18.4 to 43.5), and that is
  the honest support for "randomisation helps beyond familiar compounds".
- **Fix.** Say H2 is *less* exposed to overlap than H1, not free of it. Report the gap on matched and unmatched
  patterns. Re-label G5 row 49 Partially supported.

### 4. H3's intervals ignore training-seed variance; preferred orientation does not survive it (moderate)

- **What the bootstrap leaves out.** The preregistered bootstrap resamples patterns, conditional on three trained
  seeds. Single models vary widely on RRUFF-325 Top-5: 73.9-84.9% within C9, 67.1-75.4% within C8, 75.7-82.2%
  within C1.
- **Pairing by seed barely reduces that noise.** D2's paired draws give paired per-seed differences A − C9 of −4.6,
  +9.5 and +0.9.
- **Factor by factor:**
  - **C5 (preferred orientation):** paired per-seed differences are 0.9, 8.0 and 2.8 points; two of three are under
    the 3-point bar. A two-level bootstrap (resample seed indices, paired across arms, then patterns;
    `seed_checks.py`) gives 95% CI 0.0 to 9.8 (paired seeds) or −0.6 to 9.8 (unpaired). By the plan's rule, that is
    not "matters".
  - **C4 (background)** is robust: paired seeds 8.0, 10.8 and 9.8; two-level 99.5% CI 3.1 to 16.3.
  - **C8 (Poisson noise)** survives at 95% (3.1 to 15.7). Its Bonferroni status is borderline: 99.5% lower bound 1.2
    (paired) or −0.3 (unpaired).
  - With 3 seeds this resampling is crude (only 10 seed multisets, and duplicate seeds weaken the ensemble).
    It is a sensitivity check, not a replacement statistic.
- **Clustering by mineral changes no list.** Mineral-clustered H3 intervals: C5 95% 0.6 to 9.1; C8 99.5% 0.3 to 14.2.
- **Fix.**
  - Keep the preregistered lists as the result.
  - State next to them that C5 is not robust to seed variance and that C8's Bonferroni status is borderline.
  - Add the per-seed paired differences table.
  - Soften "H3 names two factors" and the plain-terms line to match.

### 5. The 3-seed ensemble helps arms unequally, and single models point to two harmful factors (moderate, framing)

- **Ensemble gain differs by arm.** Ensemble Top-5 minus mean single-seed Top-5 is 3.5 points for A, but 0.1 for C6
  and 1.5 for C10.
- **Single models favour dropping two factors.**
  - On mean single-seed Top-5, C6 (no crystallite size, 86.1%) and C10 (no range cut, 85.2%) beat A (81.7%) by 4.3
    and 3.5 points.
  - Every paired seed favours them. A − C6: −6.2, −1.9 and −4.9. A − C10: −4.9, −1.5 and −4.0.
  - At Top-1, C6 beats A in every seed pair, by 10.8, 11.7 and 16.3 points.
- **The report understates this and lists the wrong example.** "The other seven factors show no loss" and "Top-1
  tells a partly different story ... no intervals" undersell a consistent pattern. One of the Top-1 reversals the
  report lists, no impurity (C7), is *not* consistent across seeds (paired −12.9, +5.9, −5.5).
- **A possible mechanism (finding 9b).** Crystallite-size broadening as drawn (log-U 5-200 nm) may hurt this
  classifier on these well-crystallised minerals.
- **Fix.**
  - Say that H3 is defined on a 3-seed ensemble whose gain differs by arm.
  - Report per-seed means.
  - Name C6, and more weakly C10, as factors whose removal improves single models (exploratory).
  - Drop C7 from the Top-1 reversal examples, or flag it as seed-inconsistent.

### 6. The link "the factors that matter are the ones opXRD names" is speculative (minor to moderate)

- **RRUFF patterns have almost no background to match.** RRUFF-325 patterns are essentially background-subtracted:
  the per-pattern median intensity is 0.3% of the maximum, 26% of values are exactly zero, and 58% of patterns are
  zero-filled below 6°.
- **Where backgrounds are real, the factor barely registers.** opXRD-98 has real backgrounds (median 3.2% of the
  maximum). There, removing background costs only 4.1 Top-5 points (−2.0 to 10.2), and removing noise 5.1 (0.0 to
  10.2). Neither clears the H3 rule at 95%.
- **So the benefit is probably not physical matching.** Background randomisation helps on RRUFF, but probably as
  regularisation or robustness, not by matching real backgrounds.
- **Fix.** Say so, and do not present the H3 ranking as confirming opXRD's diagnosis.

### 7. opXRD-98 is dominated by two compounds (minor)

- **Two compounds supply 31 of the 98 patterns.**
  - "C9NCl" accounts for 20 patterns, all EG 54, and arm A misses every one.
  - H8C2NCl accounts for 11 patterns, all EG 2. That compound is in training, and A gets every one right.
- **Effects on the reported numbers.**
  - Clustering by formula widens A − prior from 14.3-36.7 to 6.3-48.0.
  - The leave-one-out oracle (66.3%) is lifted by the 20 repeats of one EG-54 compound.
- **Fix.** Report the formula-clustered interval, and note the repeats beside "opXRD-98's own label histogram would
  score 66.3%".

### 8. Comparison with published models (minor)

- **The problem.** "Published models trained to reduce that overlap score far lower" (plain terms) uses the plural,
  but only Baggett et al. document a curriculum "chosen to reduce train-test overlap risk" (A6; checked against the
  abstract). InformedXRD's checkpoint corpus is sampled at RRUFF label frequencies (A12), and no overlap reduction is
  documented for it.
- **Fix.** "One published model (Baggett et al.), trained to reduce that overlap, scores far lower." Re-label G5 row 36
  Partially supported.
- **What is already fair.** The other comparisons (InformedXRD 10.46/43.69; Salgado 66% 230-way on 908 RRUFF
  patterns) are stated with their conditions. The report rightly makes no like-for-like claim.

### 9. Renderer physics: no bias that could favour A in H2; two notes for H3 (minor)

- **(a) Correct as implemented:**
  - Kα2 placement (Bragg angle from λ₂ = 1.544390 Å on the scaled d; ratio U(0.45, 0.55));
  - zero shift;
  - the instrument FWHM law;
  - Scherrer units (0.9λ/(L cos θ), with L in nm converted to Å, and radians converted to degrees of 2θ);
  - area-normalised pseudo-Voigt (both components correctly normalised to HWHM);
  - grid placement;
  - background scaling relative to the post-mixing maximum;
  - the hump FWHM-to-σ conversion;
  - Poisson scaling;
  - range zeroing;
  - lattice scale direction (s < 1 for PBE-expanded lattices).
- **(b) The ±3° window cuts broad Lorentzian tails into step edges.** For L = 5 nm the step at the window edge is
  7-11% of the peak height, with 17-22% of the area lost. At 10 nm it is 2-3%, and at ≥ 20 nm under 1%. About 19% of
  log-U(5, 200) draws have L < 10 nm.
  - The artefact appears in every arm with factor 6 on, and not in B or C6. So it cannot favour A in H2.
  - It may contribute to C6's single-model advantage (finding 5).
- **(c) Preferred orientation uses one member of each reflection family.** March-Dollase is applied with the first
  listed hkl only. The powder-averaged form would average P(α) over the family's equivalent reflections. This is a
  March-Dollase-*like* intensity perturbation, stronger and more erratic than the physical one. Call it that.
- **(d) The 512-peak cap is negligible.** I recomputed full pymatgen peak lists for 12 random truncated structures
  (`truncation.py`). The median share of 5-90° stick intensity dropped is 0.7% (max 5.0%), and the largest dropped
  peak is at most 0.7% of the strongest.
- **(e) opXRD-98 interpolation and zero-fill are correct.** The RRUFF payloads are scaled to a maximum of 1000, not 1.
  `evaluate.py` re-normalises correctly; its comment "no-op where already done" is wrong but harmless.

### 10. G2: coverage.json is stale (minor)

`benchmarks_scored` is `{}` against `benchmarks_expected` (325/473/98). It was written before scoring and never
regenerated. Fix: re-run `gates.py` after evaluation.

### 11. Items checked with no issue

- **Scoring, from raw (`rescore.py`).**
  - Labels read from the HDF5/npz payloads equal the saved npz labels.
  - The precomputed-inference `true_eg` equals `y_test` for 325 of 325, and labels span 2-99, so 1-99 indexing holds.
  - All 78 accuracies, H1 41.5 (35.4 to 47.4), H2 40.9 (35.1 to 46.8) and all ten H3 intervals at 95% and 99.5%
    match eval.json. A different bootstrap seed moves bounds by at most 0.3 points.
  - Prior ranked by explicit lexsort: there is no tie at its rank-5/6 boundary (0.0788 against 0.0600), and no tie at
    any arm's rank-5 boundary, so tie handling cannot matter.
  - Rows sum to 1 within 3.2 × 10⁻⁷. Per-seed values match eval_per_seed.csv.
  - Every secondary number in the report (S1-S11, the RRUFF-473 C4/C8 losses of 9.9 and 9.3, the 45 EGs, and the
    Top-1 reversals' values) matches eval.json, g3_checks.json or the synval files.
  - report.html matches report.md, and its meta description is this study's own.
- **Prior (D1).**
  - Keeping the bundled prior is right: it was preregistered, it is the stricter choice, and the decision was made
    before training, knowing only the baselines.
  - It actually beats the leave-one-out oracle (43.7% against 38.2%). So "the best any fixed ranking can do" should
    say "in-sample".
  - S11 recomputed independently: training-split top five are 99, 94, 5, 4 and 71, giving Top-5 26.8%. It is correct.
- **Leakage (G1).**
  - `train.py`, `render.py`, `run_all.py` and `check_render.py` read only MP peak lists. No benchmark path appears in
    them.
  - Factor ranges and the S8 split were fixed in plan.md (d67acc2d) before the gate. S8 uses only MP validation
    structures.
  - The pilot used MP shards only.
  - The final checkpoint is used and the budget is fixed. Code was unchanged after D4 apart from D4's save (diff
    checked).
  - Evaluation ran once (one log, consistent mtimes).
  - The D1 gate read benchmark labels before training, but nothing in training depends on them.
  - G1 is real and complete, apart from the overlap, which it names.
- **Pairing (D2).** One generator per seed is consumed identically in every arm, noise has its own generator, and
  model initialisation is shared, so the pairing is real. In practice it buys little variance reduction (finding 4).
- **Clustered bootstrap (D5).**
  - Resampling minerals is the right unit, since patterns of one mineral share a compound.
  - My implementation gives H1 32.7 to 50.2, against the reported 32.8 to 50.0. No verdict changes.
  - It should also be applied to H3 (no change) and to opXRD-98 by formula (finding 7).
- **Gates.**
  - G2: passes, except finding 10.
  - G3: invariants hold, but the beryl trace is wrong (finding 1).
  - G4 and G7: not applicable; I agree.
  - G5: passes mechanically, but rows 4, 33, 45 and 46 should be Overstated, and rows 18-19, 36 and 49 Partially
    supported.
  - G6: `attribution.py check` passes (13 claims). Five claims spot-checked against their sources: A1 and A3
    (InformedXRD section 6.3 text: the permutation test, the oracle sentence, and the "9.7/27.2 on EG labels from
    real RRUFF patterns" sentence that names no specific benchmark), A2 (Table and section 6.3: 10.46/43.69; the PO-only
    model 13.54), A6 (Baggett abstract: 67% against about 10%, curriculum to reduce overlap risk) and A7 (Salgado:
    NPCNN 66% 230-way on RRUFF after training on the large synthetic set; 12-22% 7-way for less varied data). All are
    supported, with the right roles and conditions.

## Summary of required edits

1. Beryl: correct the trace and every "all three are in training" sentence (D-entry; G5 re-labels).
2. Add the exploratory overlap analysis: opXRD-98 exact, RRUFF-325 by mapped formulas. Replace "cannot be counted",
   and give the unmatched-pattern H1/H2 figures in the verdict block and plain terms.
3. Rewrite "flatters every arm equally / H2 unaffected / clean comparison".
4. H3: add the seed-level sensitivity (C5 not robust, C8 Bonferroni borderline) and per-seed tables. Restate the
   factor story (C6/C10 removal helps single models; C7 Top-1 reversal not seed-consistent).
5. Soften the opXRD link for the background factor. Add formula-clustered opXRD intervals and the note on repeated
   compounds. Change "published models" to the singular. Regenerate coverage.json. Call the orientation factor
   "March-Dollase-like".
