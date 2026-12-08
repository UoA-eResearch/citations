Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: frontier-xrd-domain-randomised-sim2real

Started 2026-12-08 18:51 NZDT. I checked D6 (commit b996613b) against the files:
- `report.md` and `report.html`;
- `deviations.md` D6;
- `results/plausibility.md`;
- `code/d6_overlap.py` and `results/tables/d6_overlap.json`;
- `results/tables/coverage.json`;
- `review/overclaim_check.md`;
- my own outputs in `review/reviewer_checks/`.

The only file written is this one. The re-checks below were run as inline commands, with no new files.

## Overall call: publish with edits (two small text edits; no further review needed)

Every required edit from the review was made, and every new number I checked matches its source. None of the
remaining points affects a verdict.

## Finding by finding

1. **Beryl: resolved.**
   - The standfirst, plain terms and "does not show" no longer say all three traced minerals are in training.
   - The plausibility.md trace table has a split column ("validation split only", mp-6030) and explains how the error
     arose.
   - D6 item 1 corrects D5, which is left as logged. That is acceptable for a deviations log.
   - Cosmetic leftover: the sentence above the table still reads "whether the mineral's composition is in the
     Materials Project training set".

2. **Overlap counted: resolved.**
   - `d6_overlap.py` is the lab's own implementation. It recomputes the match against the training split, uses my
     formula mapping as input, and treats unmapped minerals as no match.
   - Every reported value matches `d6_overlap.json`:
     - RRUFF-325: 213 matched and 112 unmatched patterns; A − prior 50.7 (40.0 to 60.8) on matched and 24.1 (9.2 to
       38.7) on unmatched.
     - opXRD-98: unmatched 10.5 (−2.7 to 27.9); all 98 patterns, formula-clustered, 5.9 to 48.3.
     - The background levels 0.32%, 25.8% and 3.2%.
   - My own per-pattern recount gives the same 213/112. My earlier 214/111 came from assigning one mineral-level
     status to wollastonite, which has two EGs.
   - "Cannot be counted" is gone. "Dropped from the lead's design" now says the D6 split stands in for the
     formula-held-out analysis.

3. **"Flatters every arm equally": resolved.**
   - Limits, H2, plausibility and "does not show" now say that H2 is less exposed to the overlap, not free of it.
   - The A − B figures match the JSON: 46.5 (37.1 to 55.7) on matched and 30.4 (18.1 to 42.9) on unmatched
     patterns, a difference of 16.1 (0.3 to 31.2).
   - About the 15.6 (−0.4 to 31.0) I quoted, which the brief rightly notes is not in my saved outputs. It came from an
     inline, non-stratified mineral bootstrap, where the subset sizes vary between resamples. The lab's stratified
     version is just as valid.
   - I checked whether reusing one seed for both strata in `d6_overlap.py` creates correlated draws. It does not
     matter: with independent streams the bounds are 0.4-0.6 to 31.4-31.6, and the correlation between the strata is
     about −0.005.
   - The lower bound sits essentially at 0 under every variant, so "borderline" would be the fair word (edit 3,
     optional).

4. **Seed variance in H3: resolved.**
   - The verdict block quotes my two-level bootstrap correctly: C4 99.5% 3.1 to 16.3; C8 95% 3.1 to 15.7; C8 99.5%
     1.2 to 20.0 (paired) and −0.3 to 21.5 (unpaired); C5 0.0 to 9.8.
   - The C5 per-seed differences (0.9, 8.0 and 2.8) match `eval_per_seed.csv`.
   - The preregistered lists are kept as the result, with the sensitivity check beside them. That is the right
     treatment.

5. **Single models: resolved, with one clarity slip (edit 1).**
   - These numbers match `seed_checks.json` and `eval_per_seed.csv`:
     - mean single-seed Top-5: C6 86.1%, C10 85.2%, A 81.7%;
     - ensemble gain: A 3.5, C6 0.1;
     - C6 Top-1 per seed pair: 10.8, 11.7 and 16.3.
   - The lab's C7 value of +5.8 is right (19/325). My review's 5.9 came from a rounded figure.
   - **The slip.** In "Top-1 and single models point to two factors that hurt", the crystallite-size reversal is
     given as C − A (positive means the C arm wins), but the impurity values "−12.9, +5.8, −5.5" are A − C. Within one
     sentence, that reads as the opposite of what is meant.

6. **Background link: resolved.**
   - The bullet now says background and noise matter on RRUFF "probably not by matching real backgrounds", and that
     the study "does not confirm" opXRD's diagnosis.
   - The opXRD losses 4.1 (−2.0 to 10.2) and 5.1 (0.0 to 10.2) match eval.json and my rescore.

7. **opXRD repeats: resolved.**
   - The S3 row and the verdict now give the formula-clustered interval 5.9 to 48.3, the two dominant compounds (20
     and 11 patterns), and note that the 66.3% figure is lifted by the 20 repeats.

8. **"Published models": resolved.** It now reads "One published model". G5 row 48 is backed by A6.

9. **Renderer notes: resolved.**
   - "March-Dollase-like (applied with one listed member of each reflection family)" is in the arms list.
   - The ±3° step-edge note (7-11% at 5 nm, 2-3% at 10 nm) is in, attributed to my check and labelled untested as a
     cause.

10. **coverage.json: resolved.** `benchmarks_scored` now lists 325/473/98. The first version is kept in
    `data/coverage_v1_pre_d6.json`.
    - Non-blocking: I confirmed that `tools/coverage.py` crashes on this study's schema
      (`TypeError: list indices must be integers`). D6 discloses this, and the problem predates D6.
    - A follow-up should either make the study's coverage.json match the tool's schema or make the tool tolerant of
      it. Until then, G2 rests on the JSON content, not the tool's printout.

11. **Items that were already fine: still fine.**
    - "In-sample" and the leave-one-out 38.2% are added.
    - G5 `--verify` passes (66 rows). The new overlap and seed sentences are labelled Exploratory-labelled, and the
      offending sentences were rewritten rather than relabelled.
    - G6 passes (13 claims).
    - report.html was rebuilt: the new figures appear in both md and html, and the meta description is this study's
      own.
    - The first-version report is kept (`data/report_v1_pre_d6.md`).

## New problems introduced by the edits

None of substance. Three small text points:
- the sign-convention slip in finding 5;
- the standfirst says "on the other 112 the gain over the prior is about half as large" without saying compared
  with what (it means compared with the matched patterns: 24.1 against 50.7; against the headline 41.5 it is
  about 58%);
- the "Review" section still says the confirmation pass is pending (routine at publication).

## Edits before publishing

1. **Required (clarity).** In the Top-1 bullet, use one sign convention. For example: "the impurity one does not (C7
   minus A: +12.9, −5.8, +5.5)". Alternatively, give the crystallite-size values as A − C6: −10.8, −11.7, −16.3.
2. **Required (routine).** Update the report's "Review" line: confirmation by Claude Opus 5.5 (`claude-opus-5-5`),
   2026-12-08 18:51 NZDT: publish with edits, applied.
3. **Optional.**
   - Standfirst: "about half as large as on the matched patterns".
   - Call the A − B gap difference (16.1, 0.3 to 31.2) borderline.
   - Fix the plausibility.md sentence above the trace table.
