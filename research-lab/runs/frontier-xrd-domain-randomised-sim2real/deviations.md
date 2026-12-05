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
