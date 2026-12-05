# Plan (preregistration): does domain-randomised simulation from open structures beat the input-blind prior on real powder patterns?

Lead: `frontier-xrd-domain-randomised-sim2real`. Written 2026-12-05 (NZDT). This plan is committed before any model is
trained, before any real diffraction pattern's intensities are read, and before any benchmark label is tabulated.

## What had been seen before this plan

- **The scout** read the InformedXRD paper's abstract and the benchmark and checkpoint listings on Hugging Face.
- **Me, 2026-12-05.**
  - **Papers, abstracts only.**
    - InformedXRD (arXiv 2611.01525): an input-blind frequency predictor matches published models on aggregate
      Top-k on RRUFF. I have not read its results tables, so I do not know the prior's or the models' RRUFF-325
      numbers.
    - Baggett et al. (2026, PRX Intelligence): about 10% end-to-end Top-1 on real data.
    - The Xtalyst preprint (arXiv 2608.22400): synthetic denoising gave no lift on real spectra, while correcting
      peak-position drift did.
  - **The InformedXRD code repository** (commit b3598869; read, not run):
    - the 230→99 extinction-group tables: extinction groups are numbered 1-99, and 99 is the triclinic group;
    - the topology adjacency file;
    - the evaluation doc, which says the bundled prior `ext_group_priors.json` is an aggregate over the ICSD source
      corpus, not over RRUFF;
    - a historical note that their ViT was trained on about 10M augmented patterns covering 70 of 99 groups.
  - **Benchmark files (Hugging Face revision ad3f2c9f), structure only.**
    - Shapes: RRUFF-325 and RRUFF-473 hold `X_test` (N × 8501, max-normalised), with `two_theta` identical for every
      row: 5-90°, step 0.01°. Each also has `y_test`, `minerals`, `case_ids`, `fit_bucket`, `severity` and `rwp`.
    - opXRD-98 is a `.npz` on a 10-80° grid of 7,001 points.
    - The first two case IDs and mineral names of each file were printed, as was one header row of the reviewer
      metadata (P-1 → extinction group 99).
    - **No intensity, no label distribution and no prior accuracy was looked at.**
  - **Materials Project.** 60 structures were used in a timing test: pymatgen pattern simulation took 0.23 s per
    structure, with a median of 318 peaks over 2-120°. Their spglib space groups were printed.

## 0. Data and definitions

- **Training structures.** All Materials Project structures from the keyless OPTIMADE endpoint (154,387 on
  2026-12-05; `code/fetch_mp.py`).
- **Labels.** Space group from spglib (symprec 0.1, angle tolerance default), mapped to the 99 extinction groups (EG)
  with InformedXRD's `FINAL_SPG_ExtG_CrysS_Table.csv`. Structures where spglib fails, or where no peak falls in
  5-90°, are dropped and counted (G2).
- **Peak lists.** pymatgen `XRDCalculator(wavelength="CuKa1")` over 2θ 3-100°, with Lorentz-polarisation and atomic
  form factors as pymatgen implements them.
  - **Stored per peak:** d-spacing, intensity, and the Cartesian reciprocal vector of the first listed hkl (for
    preferred orientation).
  - **Cap:** at most 512 peaks per structure, keeping the strongest. The number truncated is recorded.
- **Synthetic validation split.** 5% of structures, grouped by reduced formula so that no formula is in both.
  - The split is used only for monitoring (S8), never for choosing checkpoints.
- **Test sets** (frozen, InformedXRD, Hugging Face revision ad3f2c9f):
  - RRUFF-325 (primary);
  - RRUFF-473 and opXRD-98 (secondary).
  - Patterns are used as given, max-normalised on 5-90° in steps of 0.01°. opXRD-98 is placed on the same grid by
    linear interpolation, with zeros outside its 10-80° range.
- **Input-blind prior (the baseline).** InformedXRD's bundled deployable prior: `ext_group_priors` from the ICSD
  source corpus. Its Top-k prediction is the k most probable groups, for every pattern. Ties are broken by group
  number.

## 1. Arms

Every arm uses the same network, budget and seeds (section 3). Only the simulation recipe differs.

- **A, full domain randomisation.** Factors 1-10 below, all active.
- **B, ideal simulation.** Pseudo-Voigt peaks with fixed FWHM 0.10° and η = 0.5, Kα1 only, no other factor. Max-
  normalised.
- **C1-C10.** Arm A with factor k switched off (set to its ideal value).

Factors 1-8 are the lead's recipe. Factors 9 and 10 are added here, before any real data are seen:
- **factor 9:** DFT-relaxed lattices are typically 1-3% too large, and peak-position drift is the gap the literature
  points to;
- **factor 10:** real scans often cover less than 5-90°.

| # | Factor | Arm A draws (per pattern, independent) | Ideal value |
|---|---|---|---|
| 1 | Instrument profile | Pseudo-Voigt; FWHM(2θ) = f0·(1 + a·tan θ), f0 ~ U(0.04°, 0.25°), a ~ U(0, 1); η ~ U(0, 1) | f0 0.10°, a 0, η 0.5 |
| 2 | Cu Kα2 | Kα2 peaks (λ 1.544390 Å) at ratio ~ U(0.45, 0.55) of Kα1 (λ 1.540598 Å) | absent |
| 3 | Zero shift | Δ2θ ~ U(−0.15°, +0.15°) | 0 |
| 4 | Background | Chebyshev polynomial, degree ~ {0..4}, coefficients ~ N(0, 1), rescaled to a peak-to-peak height ~ U(0, 0.3); plus an amorphous hump with probability 0.5: Gaussian centred at 2θ ~ U(15°, 35°), FWHM ~ U(5°, 15°), height ~ U(0, 0.25). Heights are relative to the pattern's maximum peak before noise. | none |
| 5 | Preferred orientation | March-Dollase, r ~ U(0.6, 1.4), direction a random low-index vector (h, k, l ∈ {−1, 0, 1}, not all zero) in reciprocal space, applied with each peak's first listed hkl | r = 1 |
| 6 | Crystallite size | Lorentzian Scherrer broadening, L ~ log-U(5, 200) nm, K = 0.9, added to the Lorentzian width | none |
| 7 | Impurity phase | With probability 0.5, a second random training structure's peaks are added at weight w ~ U(0, 0.3), with the same instrument draw. The label stays the main phase. | none |
| 8 | Poisson noise | Peak maximum scaled to N counts, N ~ log-U(100, 100,000); Poisson draw; then max-normalised | none (exact intensities) |
| 9 | Lattice scale | Isotropic d-spacing scale s ~ U(0.97, 1.01) | 1 |
| 10 | Measured range | Intensity zeroed outside [a, b], with a ~ U(5°, 15°) and b ~ U(60°, 90°), with probability 0.5 | full 5-90° |

- **Rendering.** On the GPU: each peak is evaluated on a ±3° window of the 0.01° grid and scatter-added. The window
  truncates far Lorentzian tails, and the same renderer is used for every arm.
- **Order of operations.** Peaks (factors 2, 3, 5, 9), then profile (1, 6), then impurity (7), then background (4),
  then noise (8), then range (10), then max-normalisation.

## 2. Hypotheses and decision rules

**Arm statistic.** The softmax outputs of an arm's three seeds are averaged per pattern. Top-k is correct if the true
EG is among the k highest averaged probabilities. Per-seed results are reported too (S6).

**Intervals.** A paired bootstrap over test patterns: 10,000 resamples, seed 20261205, percentile intervals.

**H1 (primary).** Δ1 = Top-5 accuracy(A) − Top-5 accuracy(prior), on RRUFF-325.
- **Supported** if Δ1 ≥ 0.10 and the CI lower bound > 0.
- **Refuted** if the CI upper bound < 0.10.
- **Inconclusive** otherwise.

**H2 (does randomisation help?).** Δ2 = Top-5 accuracy(A) − Top-5 accuracy(B), on RRUFF-325.
- **Supported** if Δ2 ≥ 0.05 and the CI lower bound > 0.
- **Refuted** if the CI upper bound < 0.05.
- **Inconclusive** otherwise.

**H3 (which factors matter; ten comparisons, reported as a family).** For each k, Δ3k = Top-5(A) − Top-5(C_k) on
RRUFF-325.
- A factor "matters" if Δ3k ≥ 0.03 and its CI lower bound > 0.
- A Bonferroni-adjusted version (99.5% intervals) is reported beside it.
- H3 has no single verdict. The report lists which factors matter under both versions.

## 3. Training (identical across arms)

- **Network.** A 1D residual CNN: a stem conv (k 15, stride 2, 32 channels), then 6 residual stages (channels 32, 64,
  64, 128, 128, 256; each stage 2 blocks of k 7, stride 2 at its first block), global average and max pooling, and a
  linear layer to 99 classes. Input 8501 points.
- **Optimiser.** AdamW, learning rate 1e-3 with a 1,000-step warm-up then cosine decay to 0, weight decay 1e-4,
  batch 256, mixed precision (bf16), cross-entropy without class weights. Classes keep their natural Materials Project
  frequency.
- **Budget.** 40,000 steps (about 10.2M rendered patterns). A fresh random draw of every factor at every step.
- **Checkpoint.** The final one; there is no checkpoint selection.
- **Seeds.** 0, 1, 2 for every arm: 12 arms × 3 seeds = 36 runs. Seeds set Python, NumPy and torch, and the
  augmentation streams.
- **Pilot (before the main runs).** Arms A and B, seed 0, 1,500 steps. It checks throughput, that the loss falls, and
  rendering, against pymatgen's own profile for three structures (G3). Pilot models are never evaluated on real data.

## 4. Gate before any model is scored on real data

Reproduce the deployable prior's Top-1 and Top-5, and the published checkpoints' scores, on RRUFF-325 and RRUFF-473.
- **Inputs.** `reviewer_subset/rruff325_precomputed_inference.json` and the paper's tables. Checkpoints are not
  unpickled.
- **Bar.** Within 1 percentage point of the paper.
- **This pins the label indexing** (1-99 against 0-98).
- **If it cannot be reproduced,** stop and record a deviation before any arm is evaluated.

## 5. Secondary analyses (reported, not confirmatory)

- **S1.** Top-1 on RRUFF-325, A against the prior and A against B.
- **S2.** RRUFF-473: Top-1 and Top-5 for every arm, against the prior.
- **S3.** opXRD-98: the same.
- **S4, strata.** Patterns whose true EG is in the prior's top 5 ("common"), against the rest ("rare"). The prior
  scores 100% and 0% on these by construction, so this shows where any gain comes from.
- **S5.** The published checkpoints' Top-1 and Top-5 (precomputed inference) beside A.
- **S6.** Each seed separately, and the spread across seeds.
- **S7.** An oracle prior: RRUFF-325's own label frequencies, leave-one-out. This is a ceiling for any input-blind
  predictor.
- **S8.** Synthetic validation Top-1 and Top-5 for every arm, with each arm's own recipe and fixed seeds.
- **S9.** Hierarchy-aware error: mean shortest-path hop distance between the top-1 prediction and the true EG on
  InformedXRD's extinction-group adjacency graph (undirected), against the prior's.
- **S10.** Calibration: expected calibration error (15 bins) of A on RRUFF-325.

**Dropped from the lead's design:**
- **The formula-held-out analysis.** The frozen payload has mineral names but no formulas, and matching names to
  Materials Project entries would need another database.
- **The opXRD extension.** Zenodo is still blocked.

## 6. Stopping rules and caps

- **Per run.** Each training run has a 3-hour hard cap.
- **Budget from the pilot.** If the pilot's throughput shows the 36 runs cannot finish by the deadline below at
  40,000 steps, the step budget is cut by the same factor for every arm before the main runs, and logged as a
  deviation. No real data are involved in that decision.
- **The whole GPU programme** must finish by **2026-12-08 08:00 NZDT**: the A100 goes with the VM on 2026-12-09. If
  time runs short, runs are dropped in this order: C-arm seed 2, then C-arm seed 1. Arms A and B always keep three
  seeds.
- **Fewer seeds.** If an arm ends with fewer than three seeds, its ensemble uses the seeds it has, and the report says
  so.
- **No re-runs after real-data scoring.** Once any arm is scored on real data, nothing is re-trained and no recipe
  is changed. Any later run is labelled post-result.

## 7. G1 leakage audit

1. **Training uses only simulations from Materials Project structures.** No real pattern enters training, tuning or
   checkpoint choice.
2. **Factor ranges come from general diffractometer practice** and the DFT lattice-bias literature, set before any
   real pattern's intensities were read.
3. **Many RRUFF minerals will exist in Materials Project as the same compound.** Training on their simulated patterns
   is legitimate: the benchmark tests reading real patterns, not novelty of compounds. It does flatter all arms
   equally. It cannot be removed (section 5) and will be stated.
4. **The baseline prior comes from ICSD,** not from the test sets.
5. **The test sets are scored once per arm, after all training has finished.** The pilot touches no real data.
6. **The gate in section 4 reads labels.** That is needed to pin the indexing. It happens after this plan is
   committed and before any arm is scored.
