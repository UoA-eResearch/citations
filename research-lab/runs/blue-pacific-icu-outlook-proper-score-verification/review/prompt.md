You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/blue-pacific-icu-outlook-proper-score-verification/ (read-only except your
output in review/).

**The question.** Do the Island Climate Update's (ICU) published three-month rainfall outlooks for Pacific island
groups carry information beyond an ENSO-only forecast available at issue time?
- **Forecasts:** every tercile table published from issue 14 (Nov 2001) to 264 (Sep 2022), transcribed from the
  NIWA archive.
  - HTML tables were parsed.
  - PDF text tables were parsed and cross-checked by a vision-model reading (pass A).
  - Image-only tables were read twice, blind: pass A, plus pass B by separate subagent readers.
  - Disagreements were settled by viewing page crops; a printed-row count checked completeness.
  - A G4 audit of 306 seeded rows was done by an independent subagent.
  - Frozen as `results/tables/outlooks_final.csv` (SHA-256 in plan.md section 9) before any truth was downloaded.
- **Target season:** issue month M to M+2.
- **Truth:** GPCP v2.3 monthly precipitation, mean of the 2.5° cells containing each group's reference points
  (`code/geometry.py`). Three-month totals classified by 1991-2020 terciles per group and start month. CMAP is the
  S5 check.
- **Baseline:** a multinomial logit of the observed tercile on Niño 3.4 at M−2, L2 λ = 1. It is refit per row on
  all seasons from 1979 that ended before the issue.
- **Statistic:** ΔRPSS = (ΣRPS_ENSO − ΣRPS_ICU)/ΣRPS_clim over all rows. Intervals come from a paired circular
  moving-block bootstrap over issues (block 12, B = 10,000, seed 20261207).
  - **H1:** ΔRPSS < 0.02. Supported if the whole CI is below 0.02, Refuted if the whole CI is above.
  - **H2:** near-normal excess > 0.03.
  - **H3:** RPSS(ICU) > 0.

**Reported.**
- **H1 Refuted:** ΔRPSS 0.083 (0.045 to 0.121); RPSS of the outlooks 0.120, of the baseline 0.037. CMAP gives
  0.088 (0.050 to 0.123).
- **Not robust to S7** (expanding-window terciles): 0.046 (0.0197 to 0.071). The report states this in the verdict
  line.
- **H2 Inconclusive:** 0.003 (−0.024 to 0.032).
- **H3 Supported:** 0.120 (0.076 to 0.166).
- **Strata:** small gain before issue 107 (0.030) and in PDF triple tables (0.016).
- **S9, 2019-22:** the outlooks score below raw NMME (−0.069) and level with adjusted NMME (0.002).
- **Synthetic coverage** 0.90-0.92, so no widening under the plan's rule; H1 survives ×1.2.
- **D5 (post-result):** the plan's issue-107 split rests on a wrong premise, since the PDF wording changed at issue
  95. An exploratory split at 95 is added.

**What to read:**
- plan.md, then deviations.md (D1-D4 claimed before any truth data; D5 after).
- Check the commit order in git: plan 127cf680 → D1/D2 21456b64 → D3 3e9e1272 → D4 freeze 5e28ae99 → scores
  54c9dd05.
  - Check that `logs/truth.log` and the truth files in `data/` postdate 5e28ae99.
  - Check that `code/score.py` at 54c9dd05 equals its version at 5e28ae99, or that every change is in a D-entry.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/:
  - scores_gpcp.json, scores_cmap.json, synthetic_check.json, explore_split95.json;
  - coverage.json, row_count_check.json, transcription_agreement.json, transcription_adjudication.csv;
  - g4_audit*.csv/json, outlooks_final.csv, outlooks_excluded.csv.
- results/hand_traces/.
- code/: score.py, truth.py, geometry.py, nmme.py, synthetic_check.py, hand_trace.py, finalize_outlooks.py,
  adjudicate.py, adjudication_decisions.py, row_count_check.py, explore_split95.py, invariants.py.
- Data in data/ (git-ignored):
  - archive/ (bulletins, MANIFEST.tsv) and pages/ (page images);
  - scored_rows_{gpcp,cmap}.csv;
  - the GPCP, CMAP, NMME and index files fetched by truth.py and nmme.py.

**Environment.** `venv/bin/python -I` (numpy, scipy, netCDF4, matplotlib, shapely) and system `python3 -I`.
- Do not pip install. Do not read ~/.config.
- Do not re-download data, except one single request if you must check a source.
- The lab never contacts NIWA, Earth Sciences New Zealand or anyone else.
- Don't quote bulletin text in your review beyond a few words; paraphrase.

Check at least:
1. **Transcription.** Pick at least 10 rows across eras, including 3 image-table rows, and compare them with the
   page images yourself.
   - Are the adjudication decisions defensible (spot-check five)?
   - Is the row-count completeness check sound, and are the exclusions (sum outside 95-105, the issue-38
     duplicate) rules rather than choices?
2. **Leakage and timing.**
   - Does any baseline training row, index value or tercile boundary use information after the issue date, apart
     from the disclosed 1991-2020 base (S7)?
   - Is Niño 3.4 at M−2 genuinely available before issue? Check the CPC file's timing against the issue dates.
   - Is the target season M..M+2 right for most issues (S11)?
3. **Estimator as coded against plan.md.**
   - Re-implement ΔRPSS (and ideally the interval) from `data/scored_rows_gpcp.csv` with your own code.
   - Recompute RPS for five rows from the raw GPCP files and the frozen table, independently of `truth.py`.
   - Is the area mapping (cells containing reference points) reasonable for each group, including across the
     antimeridian?
4. **Intervals.**
   - Is the synthetic check a fair test of the bootstrap with these data's dependence?
   - With coverage at 0.90, does any reading of H1 other than Refuted survive? The S7 lower bound is 0.0197.
   - Is the report's handling of S7 ("not robust", no verdict change, since S7 is secondary) consistent with the
     plan, or should the headline verdict be Inconclusive?
5. **Interpretation.**
   - The era story. D5 says the issue-107 premise was wrong. Is the exploratory split at 95 labelled everywhere,
     and is the "averaged model guidance" explanation hedged enough? The bulletins don't say the method changed
     with the wording.
   - Is the S9 NMME comparison fair (IC M−1, lead 1, 1° cells averaged per group)?
   - Are the strata described without implying verdicts?
6. **Report.**
   - Check every number against the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement, especially any implied claim about
     forecasters' skill or about the bulletin's usefulness to Pacific services.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator (here, the transcription audit).
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported (here, the two blind
>   transcription passes for image tables).
>
> Report any gate that is missing or hollow as a finding.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
