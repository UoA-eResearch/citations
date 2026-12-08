You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/blue-pacific-crw-bleaching-outlook-vs-persistence/ (read-only except your
output in review/).

**The question.** Does NOAA Coral Reef Watch's Four-Month Coral Bleaching Heat Stress Outlook (v5), as issued, beat
a persistence-plus-ENSO statistical baseline at Pacific island reefs?
- **Forecast:** for each 0.5-degree cell, the highest probability level (10%, ..., 100%; ten files per issue) at
  which `CRW_BAA_FourMonth` is at least 3 (Alert Level 1+). The station probability P_O is the 90th percentile
  (numpy "higher") over valid cells inside the station polygon.
- **Truth:** CRW Regional Virtual Station `BAA_7day_max` of at least 3 on a day d with d − 6 at or after
  start_time and d before stop_time.
- **Baseline:** an L2 logistic regression on station features at the IC Sunday, RONI two months earlier, season
  and a station-season base rate. It is refit each January on weekly pseudo-issues from 1985 whose windows end by 1
  January.
- **Statistic:** BSS = 1 − BS(outlook)/BS(baseline). Inference is a circular block bootstrap over issue weeks:
  block 52, 9,999 replicates.
- **Primary sample:** 35 stations (CRW's Pacific island regions without Hawai'i); issues with IC from 2019-04-28
  whose `date_issued` is within 14 days and whose window ends by the station cutoff 2026-12-03.

**Reported.** H1 Inconclusive. BSS −0.181 (95% CI −0.639 to +0.169); widened ×1.75 (D3/D4 check): −0.982 to +0.432.
- 380 issues, 12,389 pairs, event rate 0.252.
- Outlook vs climatology +0.243; baseline vs climatology +0.360.
- AUC 0.901 vs 0.914.
- The outlook overforecasts (a 0.9 forecast verified 67%); the baseline underforecasts.
- Secondaries S1-S12 and S9 (reprocessed 2011-2019 sample).
- Exploratory, post hoc: E1 and E2 recalibration (D5).
- H2 (prospective, IC 2026-12-06 to 2027-02-28) is Pending.

**What to read:**
- SCOPING.md; plan.md (committed 6880f3b3 before any primary-sample download; check in git).
- deviations.md. D1-D4 are claimed to come before any primary result; D5 is post-result. D6 is a pre-review wording
  pass (G5 extended to 87 rows; two sentences corrected; Skirving 2020 added to the ledger as A15). Check it too. Check the commit order:
  plan 6880f3b3 → code and D1-D3 9da34280 → D4 and frozen code e772c56a → expected ranges af1c8933 → primary
  results 2e770766. Check that `code/` at 2e770766 equals e772c56a, and check `results/tables/primary/*` mtimes
  against e772c56a.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/:
  - primary/{summary.json, pairs.csv, issues.json, exploratory.json};
  - secondary/ and pilot/;
  - synthetic_check.json, synthetic_widen.json and their *_v1_fixed112d.json first versions;
  - coverage.json.
- code/: crw_lib.py, baseline.py, score.py, synthetic_check.py, synthetic_widen.py, exploratory.py, hand_trace.py,
  figures.py, fetch.py.
- Data in data/raw/ (git-ignored): outlook NetCDF files by year, station text files, meta/ (polygons, RONI),
  manifests with SHA-256.

**Environment.** `venv/bin/python -I` (numpy, netCDF4, scipy, scikit-learn, matplotlib) and system `python3 -I`.
- Do not pip install. Do not read ~/.config.
- Do not re-download data, except one single request if you must check a source.
- The lab never contacts NOAA or anyone else.

Check at least:
1. **Forecast extraction.**
   - Is "highest probability level with alert level ≥ 3" the right reading of the percentile files?
   - Check the orientation: does the level fall as the probability rises?
   - Is the 90th percentile over cells a fair station mapping, and does the antimeridian handling work (Fiji,
     Wallis and Futuna, Tonga)?
   - Independently recompute P_O and E for at least three pairs from the raw files. Do not reuse crw_lib.
2. **Windows and leakage.**
   - The D4 composite-window rule: check it against the attributes.
   - Does the truth window exactly match what the outlook forecast? Check week 1, the 7-day composite at the start,
     and the exclusive stop.
   - Does any baseline feature or training row use data after the IC Sunday, or after 1 January of the issue year?
   - Is the RONI lag right? NDJ is mapped to January of the next year.
3. **Estimator as coded against plan.md.**
   - The BSS and the bootstrap: circular blocks of whole issues, all stations together.
   - The station-season base rate.
   - Re-implement the primary BSS (and ideally the interval) yourself.
4. **Calibration of the intervals (D3, D4).**
   - Is the synthetic design a fair test?
   - Was the block choice rule followed? L = 52 against 26 is a near tie.
   - Is the ×1.75 widening a sensible, pre-result check?
   - Does any reading of the verdict other than Inconclusive survive?
5. **Interpretation.**
   - Is "calibration explains most of the gap" supported (S4 decomposition, E2)?
   - Are the El Niño, 2023-25 and Hawai'i statements properly hedged?
   - Is the reliability description right?
   - Is the post hoc E1/E2 labelled everywhere it appears?
6. **Report.**
   - Check every number against the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement, especially any implied claim that the
     outlook is useless or that managers should ignore it.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding. G4 and G7 do not apply (no labelled data); say so if you
> agree.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
