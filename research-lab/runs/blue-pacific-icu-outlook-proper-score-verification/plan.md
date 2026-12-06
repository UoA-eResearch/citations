# Preregistration: do the Island Climate Update's issued seasonal rainfall outlooks beat ENSO alone?

Lead: `blue-pacific-icu-outlook-proper-score-verification` (Blue Pacific Horizons). Plan written 2026-12-07
(NZDT), before any precipitation (truth) data were downloaded. The ICU forecast archive was crawled, hashed and
parsed first (SCOPING.md); that is the intended order, because forecasts alone reveal no outcome.

## 0. Question and definitions

Every month from 2000, the Island Climate Update (ICU; NIWA, since 1 July 2025 Earth Sciences New Zealand) gave
Pacific Island meteorological services a three-month rainfall outlook for each island group. For most of its life
the outlook was a table of tercile probabilities, such as "Tonga 20:30:50": a 20% chance of below-normal rainfall,
30% near-normal and 50% above-normal.

The question is whether those issued probabilities told islands more than they could have known from the state of
ENSO (El Niño-Southern Oscillation) alone at the time of issue.

- **Row.** One island group in one issue, with three printed probabilities (below, normal, above), for the
  three-month target season stated in that issue.
- **Issue month M and target season.** Every issue is scored for months M to M+2. That is the ICU's convention:
  it matches the file names (e.g. "ICU_JAS_2019" for the July issue) and the headline outlook statement.
  - In four issues (24, 72, 226, 258) the page's season statements contradict each other. For example, issue 226's
    table heading says "June – August 2019" while its outlook text and file name say July-September. M to M+2 is
    used there too, and S11 drops these issues.
- **Scored set.** Every row from issue 14 (November 2001) to 264 (September 2022), the last issue with an island-group
  tercile table, that passes the rules in section 2 and whose target season is covered by the truth data.

## 1. Hypotheses

**H1 (primary).** Pooled over the scored set, the ranked probability skill score (RPSS) of the issued probabilities
is less than 0.02 above the RPSS of an ENSO-conditioned baseline. The baseline uses only the Niño 3.4 value known
at issue time. Both RPSS are measured against equal-odds climatology.

- Statistic: ΔRPSS = RPSS_ICU − RPSS_ENSO = (ΣRPS_ENSO − ΣRPS_ICU) / ΣRPS_clim, with each sum over all scored rows.
- 95% CI: paired moving-block bootstrap over issues (section 4).
- **Supported** if the upper bound is below 0.02.
- **Refuted** if the lower bound is above 0.02.
- **Inconclusive** otherwise.

**H2.** The issued outlooks over-use the near-normal category. The mean issued near-normal probability exceeds the
observed near-normal frequency by more than 0.03.
- **Supported** if the 95% CI of the difference lies wholly above 0.03.
- **Refuted** if it lies wholly below 0.03.
- **Inconclusive** otherwise.

**H3.** The outlooks have positive skill against equal-odds climatology: RPSS_ICU > 0.
- **Supported** if the 95% CI lies wholly above 0.
- **Refuted** if it lies wholly below 0.
- **Inconclusive** otherwise.

## 2. Data and rules (frozen)

**Forecasts.**
- **Source.** `data/archive/` (SHA-256 per file in `data/archive/MANIFEST.tsv`; the manifest's own hash is in
  section 9). It is parsed by `code/parse_outlooks.py`; the census is `results/tables/format_census.json`.
- **Text tables are parsed directly.** There are three layouts:
  - HTML tables, 2002-2009 (52 issues);
  - PDF text with "group 20:30:50 (Above) confidence" rows, 2001-2016 (103 issues);
  - PDF text with three integer columns, 2016-2022 (44 issues).
  A text parse is accepted only if every parsed name maps to a canonical group. Otherwise the issue is transcribed
  from its page image instead; that happened twice (issues 15 and 16), where prose beside the table broke the parse.
- **Image tables** are transcribed twice, blind, from the page rendered at 200 dpi. There are 32 issues: 28
  whose table is an embedded image, 2 whose table is drawn as vector shapes with no text (177, 178), and issues 15
  and 16.
  - Pass A: the lab's multimodal vLLM model (`nemotron_3_nano_omni`), with a fixed prompt (`code/transcribe.py`).
  - Pass B: independent Claude subagents that read crops of the same rendered page and see neither pass A nor any
    parsed table.
  - Any row where A and B differ (group, any probability) is settled by the agent reading the image. Every such
    decision is logged in `data/transcription_adjudication.csv`.
- **Cross-check of every PDF text table.** Pass A also reads the page of each PDF-text issue (147 issues). Any row
  where pass A and the text parse differ is settled the same way and logged in the same file. HTML tables have no
  page image; they get the audit below.
- **Prompt pilot (before the full pass).** The first prompt described only the column layout. On the first page
  (issue 14) the model spent its whole token budget reasoning and returned nothing. The prompt was then rewritten to
  describe both layouts and to ignore the SST table beside the rainfall table, and piloted on seven pages:
  - issues 14, 110 and 250 agreed with their text parse on every row (19/19, 20/20, 29/29);
  - issues 15, 177 and 218 gave complete tables.
  The full pass re-read every page with the rewritten prompt, which has not changed since.
- **Audit (G4).**
  - Image rows: a seeded random 10% of final image-era rows is checked against the image.
  - Parsed rows: a seeded 5% of HTML and PDF-text rows is checked against the source.
  - If either audit finds an error rate above 2%, the extraction is stopped and redesigned, and that is logged as a
    deviation before any score is computed.
- **Group names.** Raw names map to canonical groups through `code/geometry.py` `ALIASES`, matched on letters only.
  A name with no alias is listed and its rows are excluded. No alias is added after truth data are read.
- **Probabilities.**
  - Rows summing to 100 are used as printed.
  - Rows summing to 95-105 (other than 100) are rescaled to sum to 1 and flagged.
  - Rows outside 95-105, or missing a number, are excluded.
- **"Climatology" rows.** Rows whose label is "Climatology", or whose text says no guidance was offered, are scored
  as issued in H1. S6 removes them.
- **Not opened.** The archive's forecast-validation, monthly-climate and water-watch pages (observed rainfall) are
  never opened by any code or by the agent.

**Geometry.** `code/geometry.py`: 108 points for 29 canonical groups, plus 4 composites:
- Vanuatu = North + South;
- Kiribati Western = Gilbert;
- Kiribati Eastern = Line Islands, as the Nov 2018 table lists Eastern beside a separate Central (Phoenix) group;
- "Society & Tuamotu Islands", one row in the 2001-02 tables = Society + Tuamotu.

Spelling variants printed in the tables (e.g. "Papua New Guniea", "Nothern Cook Islands") are aliased by hand, from
the census, before any truth is read. All points were checked against Natural Earth 10m (SCOPING.md). A
group's grid value is the mean, over the unique truth-grid cells containing any of its points, of the cell's
three-month total.

**Truth (primary): GPCP v2.3 monthly, 2.5°** (NCEI `global-precipitation-climatology-project-gpcp-monthly`).
- **Season value.** The three-month total for each group and target season.
- **Category.**
  - Terciles come from the same group and season over 1991-2020 (30 values).
  - The lower boundary is the mean of the 10th and 11th smallest values; the upper is the mean of the 20th and 21st.
  - Below is ≤ lower, above is ≥ upper, and near-normal lies between.
- **Coverage.** Target seasons not fully covered by the final GPCP files at download time are excluded and counted.

**ENSO predictor.**
- **Index.** The CPC ERSSTv5 Niño 3.4 monthly anomaly (1991-2020 base; `ersst5.nino.mth.91-20.ascii`).
- **Month.** For issue month M, the value for month M−2: the latest full month published before the bulletin was
  written in month M−1.

**ENSO baseline (primary).** For each scored row (group g, target season starting in month M of year Y):
- **Training data.** Every year t from 1979 to Y−1, for target seasons starting in months M−1, M and M+1. That is
  three seasons per year, each with its own predictor (Niño 3.4 two months before its start) and its own category.
  All of these seasons ended before the issue was written.
- **Model.** Multinomial logistic regression of category on the standardised predictor, with an L2 penalty
  (λ = 1.0) on the two slopes and unpenalised intercepts. It is refitted for every issue and group, which makes it an
  expanding window.
- **Output.** The fitted probabilities at that issue's predictor value.

**Climatology reference.** 1/3, 1/3, 1/3.

**Score.**
- RPS = Σ_{k=1,2} (F_k − O_k)², where F_k is the cumulative forecast probability and O_k the cumulative observed
  indicator.
- RPSS_X = 1 − ΣRPS_X / ΣRPS_clim.

## 3. Secondary analyses (all labelled secondary; no verdicts)

- S1. RPSS_ENSO against climatology, with its CI.
- S2. Reliability diagrams per category (bins 0-0.2, 0.2-0.3, 0.3-0.4, 0.4-0.5, 0.5-1), plus Murphy decomposition
  (reliability, resolution, uncertainty) of the Brier score for each category.
- S3. Strata of ΔRPSS, H2 and H3, each with a bootstrap CI:
  - era: HTML, PDF triple text, PDF column text, PDF image. Also before against after issue 107 (August 2009), the first
    issue stating that the probabilities are derived from the average of several (or a number of) global climate
    models. Earlier PDFs say "derived from the interpretation of several global climate models";
  - ENSO phase at issue: Niño 3.4 (M−2) ≥ 0.5, ≤ −0.5, or between;
  - target-season start: Dec-Feb, Mar-May, Jun-Aug, Sep-Nov;
  - region: Melanesia (PNG, Solomon Islands, Vanuatu, New Caledonia, Fiji); Micronesia (FSM, Palau, Marshall
    Islands, Nauru, Guam, Northern Marianas, Kiribati Gilbert/Western); western Polynesia (Tonga, Niue, Samoa,
    American Samoa, Wallis & Futuna, Tuvalu, Tokelau); eastern Polynesia (Cook Islands, French Polynesia
    archipelagos, Pitcairn, Kiribati Phoenix/Line/Eastern).
- S4. Per-group RPSS for the ICU and the baseline (descriptive; no CI ranking).
- S5. Truth from CMAP (NOAA PSL, standard monthly, 2.5°) instead of GPCP, same rules.
- S6. H1 without the "Climatology" or no-guidance rows.
- S7. Expanding-window terciles: category boundaries from 1979 to Y−1 only, for both ICU and baseline scoring.
- S8. Baseline variants:
  - ordinal (proportional-odds) logistic;
  - RONI (CPC `RONI.ascii.txt`, the three-month value ending M−2) in place of Niño 3.4;
  - the M−1 Niño 3.4 value, an upper bound on what ENSO alone could give, since that value was not published at
    issue time.
- S9. NMME comparator (CPC real-time tercile probabilities, regridded to the same groups), only if at least 24 table
  issues have target seasons from January 2019 onward. `code/nmme.py`: ICU issue M is paired with the NMME run of
  initial condition M−1 (released around the 8th-11th of M−1, before the bulletin is written) and the season
  starting in month M (lead 1). The raw probabilities (`prob.seas`) are used; the adjusted ones (`prob.adj.seas`)
  are a sensitivity check. NMME files start at initial condition January 2019, so issues from February 2019 to
  September 2022 qualify (D3).
- S10. Transcription and parsing audit results (G4).
- S11. H1 without the four issues whose season statements conflict.

## 4. Inference

- **Bootstrap.** Issues are ordered by issue number. Each replicate resamples circular blocks of 12 consecutive
  issues (ceil(n/12) blocks), keeps every row of each chosen issue, and recomputes the statistic from summed RPS.
  B = 10,000; percentile CI; seed 20261207.
- **Synthetic check (before the deciding analysis; `code/synthetic_check.py`; no truth data read).**
  - Data: 500 datasets with the real scored structure (issues, groups, target seasons and the real Niño 3.4
    series). Outcomes are synthetic: a monthly latent anomaly per group, made of an ENSO loading drawn per group from
    N(0, 0.6²), plus a regional AR(1) factor and a group AR(1) factor (φ = 0.5, equal variance, so the non-ENSO
    correlation within a region is 0.5).
  - Seasons: three-month sums, so consecutive issues overlap as in the real data.
  - Forecasts: Gaussian tercile probabilities. The "ENSO" forecast knows the ENSO part. The "ICU-like" forecast also
    sees a noisy signal correlated ρ with the rest, built with the same dependence structure (D1).
  - Scenarios (D1): three values of ρ (no shrink), whose pooled ΔRPSS is nearest 0.005, 0.02 (the H1 decision
    boundary) and 0.04. Each scenario's population ΔRPSS is pooled over 200 further datasets, and coverage is the
    share of the 500 CIs (B = 1,000 each) that contain it.
  - Rule: if coverage is below 0.90 in any scenario, the H1 CI is widened (on the ΔRPSS scale, around the
    estimate) by the smallest factor in 1.00-3.00 (steps of 0.05) that restores 0.95. That is logged as a D-entry
    before the real analysis. `code/score.py` applies the factor.
- **Expected precision.** The synthetic check also reports the CI half-width. If it exceeds 0.05, an Inconclusive
  H1 is likely, and the report says so in advance of the result.

## 5. What has been seen (G1 leakage audit)

- **Forecasts.** The ICU forecast archive (forecasts only) was crawled and parsed before this plan (SCOPING.md),
  which is intended.
- **Observed-rainfall text in probes.**
  - Five probe issues were opened. Issue 314 (December 2026), read in full, describes observed rainfall for
    August-November 2026, after the tercile-table era and outside the scored set.
  - The other probes were grepped for table lines and island names. A few lines of observed-rainfall text may have
    passed by; no table of observed categories was read.
- **Pages viewed during extraction.** The agent viewed issue 177's outlook page (low resolution, to see why it gave
  no text) and the lower half of issue 218's outlook page (to check that pass-B crops are legible). Both show
  forecasts only: outlook maps, the tercile tables and the table note. Adjudication views more outlook pages, and
  only those.
- **In-house skill statements.** Issue 100's outlook page states an in-house hit rate ("56%, 5% lower than the
  long-term average"); the lead's `gap` cites others (about 60%, Burgess 2006).
- **Agent knowledge.** The agent knows the broad ENSO history of 2001-2026 (e.g. El Niño 2015-16 and 2023-24, La
  Niña 2010-12 and 2020-23) and that ENSO drives Pacific rainfall. It has not computed or seen any group-level
  tercile outcome.
- **Tercile base period.** The 1991-2020 base uses years after some issues; S7 removes that.
- **Baseline training.** It uses only seasons that ended before each issue was written.
- **Possible circularity.** The ICU's own probabilities since about 2013 come from global models that themselves
  encode ENSO, so H1 asks whether they add to ENSO, not whether forecasters did.

## 6. Limits stated in advance

- Grid-cell truth at 2.5° is not island rainfall; CMAP (S5) is a second analysis of the same scale. The ICU itself
  verified against station data in its early years and against MSWEP later.
- Island groups and consecutive issues are strongly correlated: the target seasons of consecutive issues overlap by
  two months. The effective sample is far below the row count, and Inconclusive is a likely outcome.
- The ENSO baseline is strong near the equator, so a null result may reflect ENSO predictability rather than a
  weakness in how the outlook is made.
- This verifies a product, not national meteorological services. Results are reported without judgement of any
  service.
- The current (2025-26) bulletin has no tercile table, so this study cannot verify it. The lead's optional
  prospective arm is dropped for that reason.

## 7. Stopping rule and compute

- The scored set is fixed by the census and the rules above.
- Truth is downloaded once, and every statistic is computed once.
- Compute is minutes on CPU. The transcription pass uses the existing vLLM server, with a cap of 3 hours (177 pages: the image tables plus the cross-check of every PDF text table).

## 8. Engagement and care

Earth Sciences New Zealand's ICU team, the SPREP Pacific Meteorological Council and Pacific Island national
meteorological and hydrological services co-produce and receive the ICU, and may value the results. No one is
contacted by the lab. Findings will be framed as product verification.

## 9. Frozen inputs

- `data/archive/MANIFEST.tsv` SHA-256: a1381be17644f1bf3c6b72fc767f9720859587b3f36890e325520a672b5cf5b7 (1,499 files: 1,463 fetched, 30 not found, 6 failed).
- Parsed and transcribed table: `data/outlooks_final.csv` SHA-256 86c5dbc46c3c51a7e7db2d17fe3faef12a0eae5c43cbbb4133692da0dc3a121f (5,245 rows, 231 issues;
  copy in `results/tables/outlooks_final.csv`). It is frozen before truth is downloaded (D4).
- Code: `code/crawl.py`, `code/parse_outlooks.py`, `code/geometry.py`, `code/check_geometry.py`,
  `code/transcribe.py`, `code/finalize_outlooks.py`, `code/truth.py`, `code/score.py` (which contains the ENSO
  baseline) and `code/synthetic_check.py`; added by D3-D4: `code/adjudicate.py`, `code/adjudication_decisions.py`,
  `code/table_crop.py`, `code/row_count_check.py`, `code/audit_strips.py`, `code/nmme.py` and
  `code/hand_trace.py`. All are committed before truth is downloaded.
