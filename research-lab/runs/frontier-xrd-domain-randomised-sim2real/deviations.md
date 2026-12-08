# Deviations from plan.md

Times are NZDT, taken from `date`.

## D1. Gate result and what the baseline prior really is (2026-12-05 15:57, before any model is trained or scored)

**What was done.** The gate in plan.md section 4 ran `code/gate_reproduce.py` (output in
`results/tables/gate_reproduce.json`). It read labels only, no pattern intensities.

**What reproduced exactly:**
- **Label indexing is 1-99.** The checkpoint export's `true_eg` equals `y_test` for all 325 RRUFF-325 patterns, and
  InformedXRD's two lookup tables agree that canonical index i is extinction group i + 1 (99 of 99).
- **The published final calibrated checkpoint** scores 10.46% Top-1 and 43.69% Top-5 on RRUFF-325 from the
  precomputed inference, matching the paper's 10.46/43.69.
- **The oracle prior** (each benchmark's own label frequencies) scores 12.6/43.7 on RRUFF-325 and 12.9/51.4 on
  RRUFF-473, matching the paper's Table 6.

**What did not reproduce.** The bundled prior file (`ext_group_priors.csv`, the plan's baseline) scores **12.6% Top-1
and 43.7% Top-5 on RRUFF-325** and 12.9/51.4 on RRUFF-473. Those are exactly the oracle's numbers: its top-5 groups
(4, 17, 5, 99, 6) are the benchmarks' own five most common groups. The paper's sentence "the deployable prior
reaches 9.7% Top-1 and 27.2% Top-5" does not say which benchmark it refers to. Neither benchmark reproduces it with
the bundled file, and neither does the alternative indexing (2.5/23.4).

**Plan.md section 0 was wrong about the prior's source.** It said the prior comes from the ICSD source corpus; that
came from the lead and the repo's evaluation doc. In fact:
- the paper's Appendix K says it comes from the case study's synthetic training corpus;
- the file implies about 1.89 million training labels, of which 70 of 99 groups were seen;
- the repository's generator for that corpus (`gen_rruff_conditioned.py`) samples extinction groups at RRUFF
  frequencies by default (`EG_SAMPLING_MODE=rruff`).

So the bundled "deployable" prior is close to RRUFF's own label distribution. That explains why it matches the
oracle.

**Decision.** This is made before anything is trained, knowing only the baselines' values.
- **H1 keeps the plan's comparator:** the bundled file, ranked as section 0 specifies. Its RRUFF-325 Top-5 is 43.7%,
  so H1 now asks for at least 53.7%. This is the stricter test. Swapping to an easier comparator after seeing this
  number would be a choice made with the bar in view, so it is not done.
- **The description of the prior is corrected** (above), and the report will say plainly that H1's baseline equals
  the oracle on RRUFF-325.
- **Added secondary S11 (pre-result).** H1's statistic recomputed against a deployable prior from our own training
  data. This is the paper's definition (rank groups by training frequency) applied to the Materials Project training
  split after filtering. It gets the same bootstrap. It is the fair "does the model beat its own training-label
  prior" comparison, and it is reported beside H1, not in place of it.
- **The paper's quoted 9.7/27.2** is mentioned in the report as context only. It cannot be rebuilt, so no interval
  is attached.
- **The gate's other purpose is met.** Indexing is pinned, and the published checkpoint and the oracles reproduce
  to 0.1 points, so the evaluation code is scoring the same labels as the paper.

**Side note.** In the checkpoint export, the `top1_symbol` field disagrees with `top1_candidate_space_groups` (group 4
is shown as "P 42/n - -" with space group 14). Only the integer groups are used here, so this does not affect any
number.

## D2. Implementation choices the plan left open (2026-12-05 16:08, before any arm is trained; only synthetic data used)

**Rendering (`code/render.py`):**
- **Peak profile.** The pseudo-Voigt is area-normalised, so each peak's integrated intensity equals pymatgen's stick
  intensity.
- **Scherrer broadening (factor 6)** joins the instrument profile as FWHM = f_inst + β, with
  η = (η_inst·f_inst + β)/(f_inst + β). The Lorentzian share grows with β.
- **Preferred orientation (factor 5).** The direction is one of the 13 low-index vectors, one per ± pair.
- **Impurity phase (factor 7).** It uses the same draws as the main phase (instrument, shift, lattice scale,
  orientation, size). Each phase is normalised to its own maximum before mixing.
- **Background (factor 4).** Degree 0 is a constant level equal to the drawn height.

**Pairing across arms.**
- Every factor is drawn for every pattern from one generator per seed, then a switched-off factor is overwritten with
  its ideal value. For one seed, every arm sees the same structures, impurity partners and draws.
- Poisson noise uses its own generator, so switching noise off does not shift later draws.
- Model initialisation is the same for every arm with the same seed.

**G3 check of the renderer (`code/check_render.py`).** pymatgen has no profile function, so "against pymatgen's own
profile" (plan section 3) is done in two parts.
- **Against pymatgen's sticks,** for three structures. Rendered maxima must lie within 0.01° of the stick 2θ, and
  isolated-peak area ratios must agree within 5%.
- **Against an independent dense re-implementation** in numpy without the window, to within 0.01 absolute.
- **Fix to the test.** The first isolation rule (no stick within 0.5°) let neighbours' tails into the comparison box
  (errors up to 18%). It was replaced by "no stick carrying ≥ 1% of this one's intensity within 2°". With that rule,
  all three traces pass: positions within 0.005°, ratios within 0.2%, dense difference ≤ 0.0002.

**Speed.** The renderer now evaluates windows only for real peaks. Padded peaks had piled their atomics onto the
grid's edge bins. The output is unchanged (the same checks give the same numbers), and throughput rose from about
1,300 to about 8,900 patterns a second.

**Other choices:**
- **Synthetic validation (S8):** 4,096 patterns from the validation structures, rendered with generator seed 20261205,
  the same for every arm.
- **opXRD-98:** placed on the grid by linear interpolation, then max-normalised again.

**Pilot.** It runs on a partial merge (the first 28 peak shards, 14,000 structures), because the full build was still
running on a shared, busy CPU. Pilot models are never scored on real data.

**Pilot outcome (16:12).** Both arms' training loss fell: A from 3.28 to 1.82, B to 0.003, since B memorises 13,306
fixed patterns. Synthetic validation with each arm's own recipe: A 40.3% Top-1 and 73.8% Top-5, B 44.8% and 75.3%.
Throughput on one process was about 3,200 patterns a second for A and 4,400 for B, so 40,000 steps take about 55 and
40 minutes. The 36 runs fit before the deadline at the planned budget, and the step budget is unchanged. The
`vllm` container will be stopped for the main runs (AGENTS.md section 9) so that 4 runs can share the GPU. It will be
restarted afterwards.

## D3. Main runs launched (2026-12-05 16:53, before any model is scored on real data)

- **Peak build (G2).** 154,387 structures were processed and 154,385 are usable. All 99 extinction groups are
  present.
  - 2 structures failed (mp-1247813 and mp-1247841): their site counts (36,507 and 38,665) overflow the int16 field
    in `build_peaks.py`. These giant cells are dropped and counted, not patched.
  - 44,625 structures had more than 512 peaks over 3-100°, so their weakest peaks were dropped (plan section 0).
  - The median is 256 peaks.
- **Scheduling.** The `vllm` container was stopped at 16:53 so the 36 runs can share the A100, four at a time
  (`code/run_all.py`, in the plan's dropping order). It is to be restarted when the GPU programme ends.
- **Concurrency change (17:00, nothing scored, no run finished).** With 4 runs at once the GPU was saturated: about
  830 patterns a second per arm-A run, against 3,200 alone. A run would then need about 3.4 hours and hit the
  3-hour cap before 40,000 steps. The four runs, 6 minutes old with no output written, were stopped and the scheduler
  restarted at 2 at a time. Total throughput is about the same, and a run should take about 1.8 hours. The aborted
  logs are kept in `logs/aborted_conc4/`. Measured at 2 at a time: 1,664 patterns a second for arm A and 2,066
  for arm B, so a run takes about 1.4-1.7 hours and the 36 runs about 30 hours (to about 23:00 on 2026-12-06).

## D4. Evaluation also saves every seed's probabilities (2026-12-06 20:59, before any model is scored on real data)

`code/evaluate.py` now also writes `data/eval_probs_<tag>.npz`. It holds each seed's softmax output on each of the
three benchmarks, plus the labels. A later bundle archives it to Git LFS.
- **Why.** The Fable review and confirmation now fall on 2026-12-08 22:45 and 2026-12-09 03:45, at the end of the
  VM allocation. A reviewer on another machine must be able to recompute every statistic without the 370 MB of
  model weights or a GPU.
- **No other change.** No statistic, arm average, bootstrap or rule is altered. The script has not yet run on the
  real benchmarks; it runs once, after all 36 runs finish.

## D5. Post-result checks (2026-12-06 23:21, after the single real-data evaluation at 23:12)

No model was retrained and no recipe or rule changed. These checks were added after the results were known.
- **Mineral-cluster bootstrap.** RRUFF-325 holds 325 patterns of 168 minerals, with up to 5 per mineral. The
  preregistered bootstrap resamples patterns, which treats patterns of one mineral as independent. Resampling
  minerals instead (10,000 resamples, seed 20261206; `code/g3_checks.py`) gives H1 0.415 (0.328 to 0.500) and H2
  0.409 (0.334 to 0.484). Both are still Supported, and the report shows these intervals beside the preregistered
  ones.
- **Hand traces and compound overlap.** Three RRUFF-325 minerals were traced: quartz, microcline and beryl. All
  three exist in the Materials Project training set with their true extinction group. The report therefore frames
  H1 as reading real patterns of mostly known compounds (plan G1 point 3), and treats H2 as the contrast that isolates
  randomisation.
- **Top-1 by factor.** The figures and the report also give each leave-one-factor-out arm's Top-1. These are
  descriptive, with no intervals: H3 is defined on Top-5.

## D6. Fixes after the independent review (2026-12-08 18:50 NZDT; AFTER scoring; prompted by the review, Claude Opus 5.5, publish with edits)

The review (`review/review.md`) reproduced H1-H3 exactly with independent code and found no leakage. It asked for
the framing fixes below; no verdict tag changes. First versions are kept: `data/report_v1_pre_d6.md`,
`data/coverage_v1_pre_d6.json`.

1. **Beryl is not in training (correction of D5 and G3).** Its only usable structure, mp-6030 (`Al2Be3O18Si6`),
   hashes into the formula-grouped validation split (train.py: md5(formula) % 20 == 0), checked by the lab.
   `g3_checks.py` had searched all usable structures. Quartz (`O2Si`) and microcline (`AlKO8Si3`) are in the
   training split. The trace table, standfirst, plain terms and "does not show" are corrected; arm A ranks beryl's
   group first without having trained on it.
2. **Compound overlap counted (exploratory).** `code/d6_overlap.py` (lab code) recomputes the match status against
   the training split: opXRD-98 from its manifest's `reduced_formula`; RRUFF-325 from the reviewer's ideal
   end-member formulas (`review/reviewer_checks/overlap.json`, 138 of 168 minerals; 12 spot-checked, all correct).
   Results (`results/tables/d6_overlap.json`, mineral- or formula-clustered bootstrap, 10,000 resamples):
   RRUFF-325 213 matched patterns (106 minerals) A − prior 50.7 (40.0 to 60.8), A − B 46.5 (37.1 to 55.7); 112
   unmatched (63) A − prior 24.1 (9.2 to 38.7), A − B 30.4 (18.1 to 42.9); A − B difference 16.1 (0.3 to 31.2).
   opXRD-98: 22 matched (12 formulas) A − prior 77.3; 76 unmatched (54) A − prior 10.5 (−2.7 to 27.9), A − B 32.9
   (16.7 to 56.5); all 98 formula-clustered A − prior 25.5 (5.9 to 48.3). The reviewer's figures differ by one
   wollastonite pattern (two EGs) and bootstrap seeds. "Cannot be counted" and "flatters every arm equally" are
   replaced.
3. **Seed variance in H3.** The preregistered intervals resample patterns for three fixed seeds. Reported beside the
   preregistered lists, which stand: the reviewer's two-level bootstrap (`review/reviewer_checks/seed_checks.json`)
   keeps background (C4) robust, noise (C8) at 95% but borderline at 99.5% (1.2 paired, −0.3 unpaired), and does not
   keep preferred orientation (C5: 0.0 to 9.8). Per-seed paired differences checked by the lab against
   `results/tables/eval_per_seed.csv` (C5 Top-5 0.9, 8.0, 2.8).
4. **Single models (exploratory).** Every seed pair favours dropping crystallite size (C6: Top-5 −6.2, −1.9, −4.9;
   Top-1 −16.3, −11.7, −10.8) or range truncation (C10: −4.9, −1.5, −4.0); the C7 Top-1 reversal is not
   seed-consistent (−12.9, +5.8, −5.5). The ensemble helps A by 3.5 points and C6 by 0.1.
5. **Background link withdrawn.** RRUFF-325 is essentially background-subtracted (median 0.32% of maximum; 25.8%
   zeros; lab-computed in d6_overlap.json); on opXRD-98 (median 3.2%) switching off background costs 4.1 (−2.0 to
   10.2, eval.json). The report no longer says the H3 ranking confirms opXRD's diagnosis.
6. **Smaller items.** opXRD-98's two dominant compounds (20 and 11 patterns) and their effect on the 66.3% oracle;
   "published models" made singular (Baggett et al.); "in-sample" added to the prior's description; the orientation
   factor called March-Dollase-like (one listed member per reflection family); the ±3° peak window's step edges at
   small crystallite sizes noted as a possible cause of C6's advantage (untested); `code/gates.py` re-run so
   coverage.json lists the scored benchmarks (`tools/coverage.py`'s printer does not read this study's own
   coverage schema; that predates D6).

## D7. Confirmation-pass edits (2026-12-08 18:54 NZDT; AFTER scoring; Claude Opus 5.5, publish with edits)

All 11 review findings resolved (`review/confirmation.md`). Applied: one sign convention (C arm minus A) for the
per-seed Top-1 figures in the Top-1 bullet (crystallite size +16.3, +11.7, +10.8; impurity +12.9, −5.8, +5.5); the
report's review line; "as on the familiar ones" in the standfirst; the A − B gap difference called borderline; the
sentence above the trace table in `results/plausibility.md` now names the split. No verdict changes.
