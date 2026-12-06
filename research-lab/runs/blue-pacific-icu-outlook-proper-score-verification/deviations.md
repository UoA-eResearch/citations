# Deviations from plan.md (commit 127cf680)

## D1 (2026-12-07 09:07 NZDT, before any truth data; before the synthetic check's real run)

The synthetic check (plan section 4) was changed in two ways after a 10-dataset timing run on the parsed structure.
No precipitation file has been downloaded.

1. **Bug fix.** The "ICU-like" forecast added ρ times the *realised* residual to its mean. That leaks the whole
   residual, which can be recovered exactly by dividing by ρ, so even ρ = 0.1 gave ΔRPSS of about 0.10. The
   forecast now sees a noisy signal correlated ρ with the residual. The noise is built like the residual (regional
   and group AR(1) parts, three-month sums), so the signal has the same overlap between consecutive issues.
   - Check on 15 datasets: pooled ΔRPSS is 0.000, 0.005, 0.019, 0.044, 0.078 and 0.125 at ρ = 0, 0.1, 0.2, 0.3,
     0.4 and 0.5.
2. **Scenarios.** Scenario A, the (ρ ≥ 0.2, shrink) pair with pooled ΔRPSS nearest 0, cannot be built.
   - Blending toward 1/3 does not lower ΔRPSS here: at ρ = 0.2 it is 0.019 with no shrink and 0.022 with shrink 0.2.
   - It is replaced by three scenarios (no shrink): the ρ whose pooled ΔRPSS is nearest 0.005, 0.02 (the H1 decision
     boundary) and 0.04.
   - The widening rule is unchanged, but it now applies if coverage is below 0.90 in *any* of the three.

## D2 (2026-12-07 09:19 NZDT, before any truth data): dry run of score.py on synthetic truth; expected precision

This is not a change to any rule. It records what the pipeline does on synthetic truth with a known answer, as
METHODS asks, before the real truth is downloaded.
- **Input.** The structure from the parsed rows only (4,347 rows, 199 issues; the frozen table will differ
  slightly). Synthetic three-month totals for every group, start month and year from 1979 to 2025. The script is in
  the job's scratch space and its outputs were deleted afterwards; it is described here in full.
- **"Signal" truth:** 1.5 × (a per-group loading drawn from N(0, 0.8²)) × Niño 3.4 at M−2, plus 4 × (the ICU row's
  p_above − p_below) where a row exists, plus N(0, 1) noise. Result: RPSS_ICU 0.26 and RPSS_ENSO 0.105. Both are
  clearly positive, so the season, year and predictor alignment in score.py is right: a misalignment would remove
  the skill.
- **"Null" truth:** N(0, 1) noise only.
  - RPSS_ENSO is −0.025, the expected small penalty for fitting noise.
  - RPSS_ICU is −0.136: confident forecasts are penalised when there is no skill.
  - Observed near-normal frequency is 0.331, as expected (about 1/3).
  - The H1 interval is −0.20 to −0.03, a half-width of about 0.09.
- **Expected precision (plan section 4).** The half-width is above 0.05 even with group outcomes independent within
  an issue; real rainfall anomalies correlate across groups, which widens it.
  - H1 can be Supported only if ΔRPSS is below about −0.07, and Refuted only if it is above about 0.11.
  - **An Inconclusive H1 is therefore the likely outcome, and the report will say so.** This was written before any
    precipitation data were read.

## D3 (2026-12-07 09:30 NZDT, before any truth data): S9 implemented; truth years; hand-trace script

- **S9 (NMME comparator) is now implemented.** The plan listed it, but no code existed.
  - `code/nmme.py` downloads CPC's real-time NMME seasonal tercile probabilities (forecasts, not truth). They start
    at initial condition January 2019.
  - ICU issue M is paired with initial condition M−1 and the season starting in M (lead 1). That run is released
    around the 8th-11th of M−1, so it was available before the bulletin was written.
  - The raw probabilities are primary and CPC's adjusted ones a sensitivity check. Group values are cell means,
    as for truth.
  - `code/score.py` scores both kinds on the same rows: ICU against NMME and NMME against the ENSO baseline, with
    block-bootstrap intervals. The structure was checked on one probe file: seven seasonal targets, the target coded
    as the season's first month, and probabilities as fractions that sum to 1.
- **`code/truth.py` fetches GPCP for 1979-2023 only.** The last scored season ends in November 2022. An incomplete
  year listing is now an error, so a missing month is never read as an empty one.
- **`code/hand_trace.py` (G3).** It recomputes one row from the raw GPCP files with separately written code: cell
  lookup, season totals, terciles, the training set, a Newton-method logit (score.py uses BFGS) and the RPS terms.
  It then compares the result with score.py's output.

## D4 (2026-12-07 10:35 NZDT, before any truth data): transcription outcome, adjudication tools, completeness check, duplicate rule

**Pass A.** The model read all 179 table pages. It returned rows for 175. On 4 pages (issues 111, 139, 166, 183) it
reasoned until it hit its 16,000-token limit and returned nothing.

**Agreement.**
- Image tables (32 issues): pass A and the blind pass B agree on all 885 rows.
- Text tables (147 issues): pass A and the text parse agree on 3,240 rows, with 103 disagreements.

**Adjudication.** I settled each disagreement by viewing the printed table, cropped from the page by
`code/table_crop.py`. Decisions are recorded in `code/adjudication_decisions.py`, which takes numbers from the
readings themselves, never from typed values.
- 87 rows went to the parse: 83 rows pass A lacked (82 of them on its four empty pages, each checked in full) and all
  4 numeric disagreements.
- 16 rows went to pass A. The parse had dropped them: tall rows whose numbers sit below the name, FSM rows when FSM
  also appears in the SST table, and one misspelt label.

**New completeness check (G2): `code/row_count_check.py`.** Two readings that agree cannot reveal a row both
missed.
- For every text-PDF issue, the check counts the probability rows printed inside the rainfall table: triples, or
  numbered text rows for the 2016-2022 column tables. It compares that count with kept plus excluded rows.
- It found one row both readings missed: issue 183 prints FSM 60:30:10 as a 22nd row. That row was added after
  viewing the page (`ADDITIONS`).
- After the merge, all 147 issues balance.
- For the 52 HTML issues, the table rows with triples also balance. Issues 95-106 print an SST table with triples as
  well, and issue 65 prints New Caledonia without numbers.

**Duplicate rule (not in the plan).** Issue 38 prints Tuamotu Islands twice, with different numbers (20:40:40 and
25:50:25). There is no single forecast to score, so both rows are excluded. An identical repeat would keep one row.

**Frozen table.**
- 5,245 rows from 231 issues (14 to 264): pdf_triple 2,091, pdf_image 882, html 1,024, pdf_text 1,248.
- 23 rows excluded: 20 with printed sums outside 95-105 (all confirmed by both readings), 2 duplicates, 1 printed
  without numbers.
- 87 rows rescaled; 257 rows labelled climatology.
- The text-season statement differs from M..M+2 in 5 issues (24, 72, 198, 226, 258); those are scored as usual and
  dropped in S11.

**Other.**
- `code/finalize_outlooks.py` now writes the excluded rows to `data/outlooks_excluded.csv`.
- NMME files were prefetched against the provisional table (forecasts only). `code/nmme.py` is re-run on the
  frozen table.

**Synthetic check on the frozen table** (500 simulations, 1,000 bootstrap draws each;
`results/tables/synthetic_check.json`). Coverage of the nominal 95% interval:

| Scenario | Coverage | Median half-width |
|---|---|---|
| near_0.005 | 0.922 | 0.007 |
| boundary_0.02 | 0.900 | 0.014 |
| near_0.04 | 0.902 | 0.020 |

- None is below 0.90, so under the preregistered rule the intervals are not widened (factor 1.0).
- The boundary scenario sits exactly at the threshold, and the Monte Carlo standard error is about 0.013. The report
  will say that the intervals probably under-cover somewhat (90-92% rather than 95%).
- The report will also give the factors that would reach 95% (1.10 to 1.20) as a sensitivity.

**G4 audit.** An independent subagent, briefed only by `code/audit_brief.md`, checked a seeded sample of 306 rows
against the printed bulletins: 88 image rows (10%) and 218 parsed rows (5%). It found **0 mismatches**, against an
abort threshold of 2%. I recomputed the matches from its file and got the same result. The audit is in
`results/tables/g4_audit*.{json,csv}`.

**Freeze.** `data/outlooks_final.csv` is frozen; its SHA-256 is in plan section 9, and a copy is in
`results/tables/`. Truth (GPCP, CMAP) is downloaded only after this commit.

## D5 (2026-12-07 11:29 NZDT, after the results): the issue-107 era split rests on a wrong premise

**What.** Plan section 3 (S3) splits the record at issue 107 (August 2009), described as "the first issue stating
that the probabilities are derived from the average of several global climate models", with "earlier PDFs" saying
"interpretation of several global climate models". While checking that sentence for the report, I searched the
archived files of issues 80-112 for both phrases (a regex match only; nothing else was read or displayed). The result:
- The PDF bulletins say "averages of several global climate models" from **issue 95 (August 2008)**; issues 80-85
  say "interpretation".
- The HTML outlook pages of issues 86-106 keep the "interpretation" wording, and the scoring used those pages for
  issues up to 106. That is where the 107 boundary came from.
- So the wording changed in August 2008, not August 2009. Whether the method changed then, or only the wording,
  the bulletins do not say.

**What changes.**
- The preregistered S3 split at 107 is kept and reported as planned, but the report no longer calls 107 the
  start of model averaging.
- An exploratory split at issue 95 is added (`code/explore_split95.py`, `results/tables/explore_split95.json`),
  labelled post-result. GPCP: before 95, ΔRPSS 0.022 (−0.028 to 0.069), 80 issues; from 95, 0.108 (0.063 to
  0.152), 151 issues. Issues 95-106 alone (12 issues) are too few for an interval.
- No verdict changes: S3 is secondary, and H1 is pooled over all issues.
