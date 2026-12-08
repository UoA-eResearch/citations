# Can a classifier trained only on deliberately messy simulations read real powder patterns better than a blind guess? Yes on RRUFF-325: Top-5 85.2% against the prior's 43.7% (difference 41.5 points, 95% CI 35.4 to 47.4)

*A network trained only on X-ray powder patterns simulated from 154,385 open Materials Project structures, with ten
kinds of instrument and sample imperfection randomised, was scored once on three frozen benchmarks of real patterns.
It identified the extinction group (the symmetry family that decides which reflections are absent) far better than
an input-blind prior, and far better than the same network trained on clean simulations. Most RRUFF test patterns
(213 of 325, by a formula mapping made after the results) are of compounds among the training structures, so the
study mostly tests reading real patterns of known compounds; on the other 112 the gain over the prior is about half
as large as on the familiar ones. The plan was committed before any model was trained or any real pattern was read.*

**Verdict: H1 Supported, H2 Supported; H3 names two factors (background and noise), by the preregistered rule.**
- **H1 Supported.** Arm A (all ten factors randomised) reaches 85.2% Top-5 extinction-group accuracy on RRUFF-325.
  The bundled input-blind prior reaches 43.7%. The difference is 41.5 points (paired bootstrap 95% CI 35.4 to
  47.4), against a bar of at least 10 points with a lower bound above 0.
  - Resampling the 168 minerals instead of the 325 patterns (post-result, D5) gives 32.8 to 50.0.
  - The prior is a demanding comparator. On RRUFF-325 its top five groups are the benchmark's own five most common,
    so it scores what the benchmark's label histogram scores, the best any fixed ranking can do in-sample (D1); the
    leave-one-out version scores 38.2% (S7).
  - **Compound overlap (exploratory, after the results, D6).** 213 of the 325 patterns (106 of 168 minerals) are of
    compounds whose formula and extinction group occur among the training structures. On those, A beats the prior
    by 50.7 points (mineral-clustered 95% CI 40.0 to 60.8); on the other 112 patterns (63 minerals), by 24.1 (9.2 to
    38.7). H1's rule would be met on either subset.
- **H2 Supported.** Arm A beats arm B (the same network trained on ideal simulations) by 40.9 Top-5 points (35.1 to
  46.8; clustered by mineral, 33.4 to 48.4), against a bar of 5. Arm B scores 44.3%, about the same as the prior.
  H2 is less exposed to the overlap than H1, but not free of it: the gap is 30.4 points (18.1 to 42.9) on patterns
  without a training match and 46.5 (37.1 to 55.7) on matched ones (difference 16.1, 0.3 to 31.2, borderline; D6).
- **H3: two factors matter under both versions.** Switching off background lowers Top-5 by 8.9 points (95% CI 5.2
  to 12.9), and switching off Poisson noise by 7.1 (3.1 to 11.4). Preferred orientation matters at the 95% level
  only (4.9, 1.2 to 8.6). The other seven factors show no loss that clears the 3-point bar.
  - **Seed variance (D6).** These intervals resample patterns for three fixed trained seeds. The reviewer's
    two-level bootstrap, which also resamples seeds, keeps background robust (99.5%: 3.1 to 16.3). Noise holds at
    95% (3.1 to 15.7) but is borderline at 99.5% (1.2 to 20.0 with seeds paired, −0.3 to 21.5 unpaired). Preferred
    orientation does not hold (0.0 to 9.8): two of its three paired seed differences are under the 3-point bar.
  - **Single models (exploratory).** Every seed pair favours dropping crystallite-size broadening (C6) or range
    truncation (C10): mean single-seed Top-5 86.1% and 85.2% against A's 81.7%. Averaging seeds helps A by 3.5 points
    but C6 by only 0.1.
- **On the secondary benchmarks A also clears the prior, but on opXRD-98 only through familiar compounds.** On
  RRUFF-473 arm A scores 82.9% against the prior's 51.4%. On opXRD-98, a small laboratory set, it scores 55.1%
  against 29.6% (formula-clustered 95% CI of the difference 5.9 to 48.3; two compounds supply 31 of its 98
  patterns). On the 76 opXRD-98 patterns without a training match, A beats the prior by only 10.5 points (−2.7 to
  27.9; D6). A ranking by opXRD-98's own label frequencies would score 66.3%, above arm A; 20 of its patterns are
  one compound.

## In plain terms

X-ray powder diffraction is the standard way to fingerprint a crystalline material. Software can learn to read the
patterns, but there are too few labelled real patterns to train on, so it learns from computer simulations. A
recent study found that on real laboratory data the best published models did no better than always guessing the
most common answers.

We tested a simple remedy. We simulated patterns from about 154,000 known crystal structures, and made each one
deliberately imperfect, the way real instruments and samples are. The imperfections were drawn at random: background
glow, counting noise, crystals lying in preferred directions, and seven others. Then we asked the trained model to
name the symmetry family of real patterns it had never seen.

On the main real test set, the model's five best guesses contained the right answer 85% of the time. A blind guess
using the five most common answers managed 44%. The same model trained on clean, perfect simulations also managed
only 44%. So the imperfections are what made the difference. The background and the counting noise mattered most.

There is an important catch. Most test minerals are among the known structures the model was trained on: a check
made after the results found this for about two in three test patterns. The model saw only simulated versions of
them, never the real patterns, but this mostly tests reading real measurements of familiar materials. On the
unfamiliar ones its lead over the blind guess was about half as large. One published model trained to reduce that
overlap scores far lower, so the numbers cannot be compared directly.

## What was asked

**Background.**
- InformedXRD (Friedman et al., arXiv 2611.01525; ledger A1, A2) released frozen benchmarks of real powder patterns.
  It found that an input-blind frequency predictor matches leading published models on aggregate Top-k accuracy.
- Its final calibrated checkpoint scores 10.46% Top-1 and 43.69% Top-5 on RRUFF-325. Its preferred-orientation-only
  model reaches 13.54% Top-1 there (A2).
- Baggett et al. (PRX Intelligence 2026; A6) report about 10% end-to-end Top-1 on their real benchmark, against 67%
  for a decoder that is told which reflections are absent. They chose a synthetic curriculum to reduce overlap
  between training and test compounds.
- Earlier augmentation work, before the blind-baseline check, trained on ICSD structures. Salgado et al. (npj Comput.
  Mater. 2023; A7) reached up to 66% space-group accuracy on 908 RRUFF patterns after varying peak shapes and noise.
  Models trained on less varied simulations scored far lower. Szymanski et al. (2021; A11) augmented simulations for
  phase identification.
- opXRD (Hollarek et al.; A9) notes that simulation-trained models fail most on noisy, high-background patterns.

The open questions were two. Does randomised simulation from *open* structures learn anything beyond the label prior
on InformedXRD's frozen benchmarks? And which nuisance factor matters?

**Hypotheses (preregistered, `plan.md` section 2).** An arm's statistic averages the softmax of its three seeds. Each
interval comes from a paired bootstrap over test patterns (10,000 resamples).
- **H1.** Δ1 = Top-5(A) − Top-5(prior) on RRUFF-325. Supported if Δ1 ≥ 0.10 and the lower bound > 0. Refuted if the
  upper bound < 0.10.
- **H2.** Δ2 = Top-5(A) − Top-5(B) on RRUFF-325. Supported if Δ2 ≥ 0.05 and the lower bound > 0. Refuted if the upper
  bound < 0.05.
- **H3.** For each factor k, Δ3k = Top-5(A) − Top-5(C_k). Factor k "matters" if Δ3k ≥ 0.03 and the lower bound > 0,
  at 95%. A Bonferroni version uses 99.5%.

## Data and method

**Training structures (A5).**
- All 154,387 Materials Project structures from the keyless OPTIMADE endpoint (2026-12-05). 154,385 are usable; two
  giant cells overflow a field and are dropped (D3).
- Labels come from spglib space groups (symprec 0.1), mapped to the 99 extinction groups with InformedXRD's table
  (A12).
- Peaks come from pymatgen's `XRDCalculator` (Cu Kα1, 3-100°), keeping the 512 strongest per structure. 44,625
  structures lost weaker peaks this way.
- A formula-grouped 5% split (7,902 structures) is used only for synthetic monitoring (S8).

**Arms (12 × 3 seeds = 36 runs).**
- **A:** ten factors randomised per pattern:
  1. instrument profile (pseudo-Voigt width and shape);
  2. Cu Kα2;
  3. zero shift;
  4. background (polynomial plus an amorphous hump);
  5. March-Dollase-like preferred orientation (applied with one listed member of each reflection family, D6);
  6. crystallite-size broadening;
  7. an impurity phase;
  8. Poisson counting noise;
  9. a lattice scale of 0.97 to 1.01, for the DFT lattice bias;
  10. a truncated measured range.
- **B:** ideal simulation.
- **C1-C10:** arm A with one factor switched off.
- Ranges are in `plan.md` section 1. Every arm uses the same draws per seed, apart from the switched-off factor (D2).

**Training.**
- A 1D residual CNN (`code/train.py`), trained with AdamW for 40,000 steps of 256 freshly rendered patterns on the
  GPU (`code/render.py`).
- The final checkpoint is used, with no selection.
- All 36 runs finished uncapped (G2, `results/tables/coverage.json`).

**Test sets and baselines (A4).**
- The test sets are InformedXRD's frozen payloads (Hugging Face revision ad3f2c9f): RRUFF-325 (primary), RRUFF-473
  and opXRD-98.
- The baseline is the bundled `ext_group_priors` file, ranked once for every pattern.
- The gate (D1) reproduced the published checkpoint (10.46/43.69) and the oracle (12.6/43.7) exactly. It also found
  that the bundled prior's top five groups are RRUFF's own five most common, because its training corpus was sampled
  at RRUFF frequencies (A3, A12). H1 kept this harder comparator.
- S11 adds the training-frequency prior from our own training split.

**Scoring.** `code/evaluate.py` ran once, at 2026-12-06 23:12, after all training.
- It saves every seed's probabilities (D4; archived to Git LFS as `archive/eval_probs_main.tar.zst`).
- `code/g3_checks.py` recomputes every accuracy from those files with independent code, and all 78 match.

## Results

### Primary and H2 (RRUFF-325, 325 patterns of 168 minerals)

| Comparison | Top-5 | Difference (95% CI, patterns) | Clustered by mineral (post-result) | Verdict |
|---|---|---|---|---|
| H1: A against the bundled prior | 85.2% against 43.7% | 41.5 (35.4 to 47.4) | 32.8 to 50.0 | Supported |
| H2: A against B (ideal simulation) | 85.2% against 44.3% | 40.9 (35.1 to 46.8) | 33.4 to 48.4 | Supported |

![Top-5 by arm](results/figures/fig1_top5_by_arm.png)

*Figure 1. Top-5 extinction-group accuracy on the three real benchmarks for the two input-blind priors, arm B, arm
A and the ten leave-one-factor-out arms. Each arm averages three seeds.*

### H3: which factors matter (RRUFF-325, Top-5)

| Arm (factor switched off) | Top-5 | A minus arm, points (95% CI) | Matters at 95% | Matters at 99.5% |
|---|---|---|---|---|
| C4 background | 76.3% | 8.9 (5.2 to 12.9) | yes | yes |
| C8 Poisson noise | 78.2% | 7.1 (3.1 to 11.4) | yes | yes |
| C5 preferred orientation | 80.3% | 4.9 (1.2 to 8.6) | yes | no (−0.3 to 10.5) |
| C2 Cu Kα2 | 82.5% | 2.8 (−0.6 to 6.2) | no | no |
| C1 instrument profile | 84.6% | 0.6 (−2.2 to 3.4) | no | no |
| C9 lattice scale | 85.5% | −0.3 (−3.1 to 2.5) | no | no |
| C3 zero shift | 86.2% | −0.9 (−3.4 to 1.5) | no | no |
| C6 crystallite size | 86.2% | −0.9 (−3.7 to 1.8) | no | no |
| C7 impurity phase | 86.2% | −0.9 (−4.3 to 2.5) | no | no |
| C10 measured range | 86.8% | −1.5 (−4.6 to 1.5) | no | no |

![H3 factors](results/figures/fig2_h3_factors.png)

*Figure 2. Top-5 lost when each factor is switched off, with 95% (dark) and 99.5% (pale) intervals. The dashed line
is the 3-point bar.*

### Secondary analyses (reported, not confirmatory)

| Analysis | Result |
|---|---|
| S1 Top-1, RRUFF-325 | A 59.1% against the prior's 12.6% (46.5 points, 40.3 to 52.6) and B's 15.4% (43.7, 37.8 to 49.8) |
| S2 RRUFF-473 (473 patterns) | Top-5: A 82.9%, B 45.7%, prior 51.4%. A minus prior 31.5 (26.6 to 36.4). Top-1: A 56.4%, prior 12.9% |
| S3 opXRD-98 (98 patterns, 10-80°) | Top-5: A 55.1%, B 9.2%, prior 29.6%. A minus prior 25.5 (14.3 to 36.7; clustered by formula, 5.9 to 48.3, D6). Top-1: A 35.7%, prior 18.4%. This benchmark's own label histogram would score 66.3% (S7), lifted by 20 patterns of one compound |
| S4 strata, RRUFF-325 | True group among the prior's top 5 (142 patterns): A 93.7%, prior 100% by construction. Outside it (183): A 78.7%, prior 0% |
| S5 published checkpoint | 10.46% Top-1, 43.69% Top-5 on RRUFF-325 (reproduced exactly) |
| S6 seeds, arm A Top-5 | 80.3-83.4% (RRUFF-325), 79.1-81.6% (RRUFF-473), 53.1-55.1% (opXRD-98); arm B 38.8-45.8% on RRUFF-325 |
| S7 oracle prior, leave-one-out | 12.6% / 38.2% on RRUFF-325 |
| S8 synthetic validation, mean of seeds | A 58.0% / 84.9%; B 80.7% / 94.0% (B's own easier recipe) |
| S9 hop distance of the top-1 guess on the extinction-group graph | A 0.98 against the prior's 1.85 (RRUFF-325); 2.41 among A's errors |
| S10 calibration (ECE, 15 bins) | 0.149 (RRUFF-325), 0.126, 0.140 |
| S11 training-frequency prior | RRUFF-325 Top-5 26.8%; A minus it 58.5 (52.9 to 64.0) |

Further observations (descriptive):
- **Clean simulation fails on real data.** On the synthetic validation set, arm B scores best (94.0% Top-5). On real
  data it falls to about the prior's level (44.3%), and on opXRD-98 to 9.2%.
- **Background and noise matter on RRUFF, but probably not by matching real backgrounds.** They are the two factors
  whose removal costs most on RRUFF-325, and on RRUFF-473 too (9.9 and 9.3 points, no intervals computed). Yet
  RRUFF-325 patterns are essentially background-subtracted (median intensity 0.3% of each pattern's maximum; 26% of
  values exactly zero), while on opXRD-98, which has real backgrounds (median 3.2%), switching off background costs
  only 4.1 points (−2.0 to 10.2) and switching off noise 5.1 (0.0 to 10.2). The benefit is more likely robustness or
  regularisation. opXRD reports that simulation-trained models fail most on noisy, high-background patterns (A9);
  this study does not confirm that diagnosis (D6).
- **Position factors cost nothing measurable here.** Switching off zero shift or lattice scaling did not lower Top-5.
  The Xtalyst preprint found that correcting peak-position drift helped its retrieval pipeline (A10). The two
  measures differ, so this is not a contradiction, but it does not support drift as the main gap for this
  classifier.
- **Top-1 and single models point to two factors that hurt.** Several C arms beat A at Top-1 on RRUFF-325: no
  crystallite-size broadening 65.8%, no zero shift 62.8%, no impurity 61.8%, against 59.1% (no intervals; not
  preregistered, D5). Per seed pair, C arm minus A: the crystallite-size reversal holds in every pair (+16.3, +11.7 and
  +10.8 points); the impurity one does not (+12.9, −5.8, +5.5). On single models, dropping crystallite size or range truncation raises
  Top-5 in every seed pair (D6). One possible cause, untested: the renderer cuts each peak at ±3°, which turns the
  broad tails of very small crystallites into step edges (7-11% of peak height at 5 nm, 2-3% at 10 nm; reviewer's check).

## What this does and does not show

**It shows:**
- On InformedXRD's frozen RRUFF benchmarks, a CNN trained only on randomised simulations from open structures
  clears the input-blind prior by a wide margin. On RRUFF-325 the prior scores what the benchmark's own label
  histogram scores.
- The gain comes from the randomisation. With the same structures, network and budget, clean simulations score about
  the same as the prior (44.3% against 43.7%).
- Background and counting noise are the factors whose removal costs most.

**It does not show:**
- That the model can identify new materials. Most RRUFF-325 patterns (213 of 325) are of compounds among the
  training structures, by a formula mapping made after the results (D6). On the rest, A's gain over the prior is
  about half as large (24.1 points against 50.7), and on opXRD-98's unmatched compounds it is 10.5 (−2.7 to 27.9).
  Of the three hand-traced minerals, quartz and microcline are in training; beryl's only structure is in the held-out
  validation split, and A still ranks its group first (`results/plausibility.md`).
- That this recipe beats the published models like for like. InformedXRD's and Baggett et al.'s models used
  different training corpora, and Baggett et al. deliberately reduced train-test overlap. The H2 contrast is the
  fairer comparison, though it too is larger on familiar compounds (D6).
- That the probabilities can be taken at face value. Calibration error is 0.13 to 0.15.
- That the ranking of the less important factors is stable. Seven of ten factors sit within about ±3 points, and
  preferred orientation's place depends on the training seeds (D6).

## Limits

- **Compound overlap** (plan G1 point 3; counted in D6). The overlap set is the same for every arm, but its benefit
  is not: matching a real pattern to simulations of the same compound is what randomisation enables. It inflates
  H1 and the absolute accuracies most, and the H2 contrast less. The RRUFF mapping is from ideal end-member formulas
  (138 of 168 minerals); "no match" does not mean a new structure type.
- **Three seeds.** The preregistered intervals resample patterns only; seed-to-seed spread is large (arm A Top-5
  80.3-83.4%, C8 67.1-75.4%). D6 reports a two-level sensitivity check.
- **Patterns of the same mineral.** RRUFF-325 has up to 5 patterns per mineral. The preregistered intervals treat
  patterns as independent. Mineral-clustered intervals (D5) are wider, but they leave every verdict unchanged.
- **Small, mineral-heavy benchmarks.** RRUFF-325 covers 45 extinction groups. opXRD-98, the one laboratory set,
  has 98 patterns.
- **Labels from two sources.** Training labels come from spglib on DFT-relaxed structures; test labels are RRUFF's
  reported space groups, as mapped by InformedXRD. Mismatches between the two would lower every arm's score, not
  raise it.
- **One network and one budget.** Factor effects could differ for other architectures or longer training.
- **Dropped from the lead's design** (plan section 5): the formula-held-out analysis (the RRUFF payload has no
  formulas; D6's exploratory overlap split stands in for it) and the opXRD extension (Zenodo blocked).

## Deviations

From `deviations.md`:
- **D1 (before training).** The gate reproduced the published scores exactly. It found that the bundled prior equals
  RRUFF's own label histogram. The plan had said it came from ICSD; it comes from a RRUFF-frequency synthetic corpus.
  H1 kept this harder comparator, and S11 (a training-frequency prior) was added.
- **D2 (before training).** Implementation choices: area-normalised profiles, how Scherrer broadening is combined,
  pairing of draws across arms, and renderer checks against pymatgen sticks.
- **D3 (before scoring).** The peak build dropped 2 giant cells. Runs went 2 at a time instead of 4, because 4
  saturated the GPU. No run was scored.
- **D4 (before scoring).** Evaluation also saves every seed's probabilities for review without the model weights.
- **D5 (after scoring).** Mineral-clustered bootstrap, hand traces showing the compound overlap, and descriptive
  Top-1 by factor. Verdicts are unchanged.
- **D6 (after scoring; prompted by the independent review).** Beryl corrected (validation split, not training); the
  compound overlap counted (`code/d6_overlap.py`); seed-level sensitivity for H3 and the single-model pattern; the
  background-matching claim withdrawn; formula-clustered opXRD interval; renderer notes; G2 regenerated. No verdict
  tag changes.
- **D7 (2026-12-08 18:54; after the confirmation pass).** One sign convention in the Top-1 bullet; three wording edits. No
  verdict changes.

## Review

- **Independent review:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh agent, 2026-12-08 18:30 NZDT: publish with
  edits, the edits required (`review/review.md`). H1-H3 reproduced exactly from the raw files with independent code;
  no leakage found. The fixes are in D6; the lab recomputed the overlap split with its own code
  (`code/d6_overlap.py`) and checked every quoted per-seed number against `results/tables/eval_per_seed.csv`.
  The reviewer is the same model as the lab agent, so the review is independent in context only.
- **Confirmation pass** by the same reviewer (Claude Opus 5.5), 2026-12-08 18:51 NZDT: publish with edits
  (`review/confirmation.md`). All 11 findings resolved; a sign-convention fix in the Top-1 bullet and three optional
  wording edits, applied as D7. No verdict changed.

## How to reproduce

```
venv/bin/python -I code/fetch_mp.py            # Materials Project via OPTIMADE -> data/raw/mp/
venv/bin/python -I code/build_peaks.py         # peak lists -> data/peaks/all.npz
venv/bin/python -I code/gate_reproduce.py      # gate (D1): indexing, published scores, oracle
venv/bin/python -I code/check_render.py        # renderer checks (D2)
venv/bin/python -I code/run_all.py             # 36 runs, 2 at a time (train.py), ~30 h on one A100
venv/bin/python -I code/gates.py               # G2 coverage
venv/bin/python -I code/evaluate.py --tag main # single real-data scoring
venv/bin/python -I code/g3_checks.py           # G3: recomputation, traces, clustered bootstrap
venv/bin/python -I code/figures.py
venv/bin/python -I code/d6_overlap.py          # D6: compound overlap (uses the reviewer's RRUFF formula mapping)
```

Without a GPU, every statistic can be recomputed from `archive/eval_probs_main.tar.zst` (Git LFS) with
`code/g3_checks.py`. Packages are pinned in `code/requirements.txt` (torch 2.9.1 from the CUDA 12.8 index).

Gates:
- G2: `results/tables/coverage.json`.
- G3: `results/plausibility.md` and `results/tables/g3_checks.json`.
- G6: `results/attribution_ledger.csv`.
- G4 and G7: not applicable, as there is no labelled sample.
