# Do the Island Climate Update's rainfall outlooks beat an ENSO-only forecast? Yes: ΔRPSS 0.083 (95% CI 0.045 to 0.121) over 5,245 island-group outlooks from 2001 to 2022, though the margin depends on the tercile base and comes mostly from the years after the bulletin moved to averaged model guidance

*The Island Climate Update (ICU) is a monthly bulletin of three-month rainfall outlooks for about 20 to 30 Pacific
island groups. NIWA produced it from 2000, and Earth Sciences New Zealand has done so since July 2025. This study
scored every outlook table published from November 2001 to September 2022: 231 issues and 5,245 island-group
forecasts. It used a proper score, the ranked probability skill score (RPSS), against satellite-gauge rainfall
(GPCP v2.3), and compared the outlooks with a simple forecast that knows only the ENSO state at issue time. The plan
was committed before any rainfall data were downloaded. The forecast table was transcribed, cross-checked, audited
and frozen (SHA-256 86c5dbc4…) before truth was fetched.*

**Verdict: H1 Refuted (not robust to one preregistered sensitivity), H2 Inconclusive, H3 Supported.**

- **Primary (H1).** The outlooks scored **0.083** RPSS points higher than the ENSO-only baseline (95% CI 0.045 to
  0.121). The outlooks' RPSS was 0.120 and the baseline's 0.037.
  - The hypothesis was that the outlooks add less than 0.02 over ENSO alone. Supported needed the whole interval
    below 0.02; it lies wholly above, so H1 is **Refuted**.
  - The same holds with CMAP rainfall as truth (0.088, 0.050 to 0.123), without the "climatology" rows, without the
    five issues whose season statement conflicts, and with each alternative baseline (ordinal, RONI, and the M−1
    Niño 3.4 value as an upper bound on ENSO-only skill). It also holds with the intervals widened by 1.2, the
    largest factor the synthetic check suggested (0.038 to 0.128).
- **Not robust to the tercile base (S7).** If category boundaries come only from years before each forecast
  (expanding window) instead of 1991-2020, ΔRPSS falls to 0.046 (0.0197 to 0.071; CMAP 0.044, 0.013 to 0.073).
  The lower bound is then just below the 0.02 bar, and H1 would be Inconclusive. S7 is a preregistered secondary
  analysis without its own verdict, but the reader should know the margin depends on this choice.
- **H2 (over-use of near-normal).** The mean issued near-normal probability, 0.341, exceeds the observed
  near-normal frequency, 0.338, by 0.003 (−0.024 to 0.032). The interval straddles the 0.03 bar, so H2 is
  **Inconclusive**: there is no sign of over-use on average. Strong near-normal calls (above 0.5; 295 rows)
  verified only 37% of the time (Figure 2).
- **H3 (skill against equal odds).** RPSS 0.120 (0.076 to 0.166); **Supported**. CMAP gives 0.126 (0.077 to
  0.179).
- **Where the added skill comes from** (secondary strata, no verdicts):
  - **Era.** The gain is small in the PDF triple tables of 2001-2016 (0.016, −0.022 to 0.051) and before issue 107
    (August 2009; 0.030, −0.017 to 0.072). From issue 107 onward it is 0.110 (0.064 to 0.155).
  - The plan chose issue 107 as the first bulletin to describe its probabilities as averages of global climate
    models. In fact the PDF bulletins say so from issue 95 (August 2008); this was found after the results (D5).
    Split at issue 95 instead (exploratory), the gain is 0.022 (−0.028 to 0.069) before and 0.108 (0.063 to 0.152)
    after.
  - **Place.** Skill is highest near the equator, where ENSO dominates rainfall (Figure 3).
- **Against a current multi-model forecast (S9, 2019-2022, 42 issues).** The outlooks (RPSS 0.236) scored below
  CPC's raw NMME tercile probabilities (0.305): −0.069 (−0.110 to −0.027). They were level with CPC's adjusted NMME
  probabilities (0.233): 0.002 (−0.052 to 0.055). Half of the 42 issues (21) were written during the 2020-2022 La
  Niña, so the period is not typical of the whole record.
- **Transcription quality.**
  - Two independent readings agreed on all 885 image-table rows. The text tables were cross-checked by a second
    reading, and 103 disagreements were settled by viewing the page.
  - A printed-row count found one row both readings had missed.
  - An independent audit of 306 sampled rows found no errors.
- **Interval coverage.** On synthetic data the nominal 95% intervals covered 90-92% of the time (D4), so they are
  probably a little narrow. That does not change H1, but it matters for S7.

## In plain terms

Every month the Island Climate Update tells Pacific island meteorological services how likely the next three months
are to be drier than usual, about normal, or wetter than usual, for each island group. This study asked a simple
question: are those odds better than what you could get just from knowing whether El Niño or La Niña is under way?

To find out, I collected every outlook table the bulletin published from late 2001 to late 2022. That is 231
issues and 5,245 forecasts. Each forecast was checked against satellite and rain-gauge records of the rain that
actually fell. The score used rewards confident forecasts that turn out right and penalises confident forecasts
that turn out wrong. It was compared with a simple forecast built only from the El Niño index known when each
bulletin was written.

The bulletin's outlooks were clearly better than that simple forecast. On a scale where "always say equal odds"
scores 0 and a perfect forecast scores 100, the outlooks scored about 12 over the whole period and the simple
forecast about 4. Most of the improvement came from late 2008, when the bulletin began averaging several global
climate models. The outlooks are most skilful near the equator (Kiribati, Nauru), where El Niño and La Niña drive
rainfall most strongly. In 2019-2022 the outlooks did about as well as an adjusted version of the US multi-model forecast, but
not as well as its raw version.

Two cautions. First, the margin over the simple forecast shrinks to the edge of the study's threshold when
"normal" is defined using only the years before each forecast. Second, the outlooks did not lean too much on
"normal" overall, but when they forecast "normal" strongly they were usually wrong. The study says nothing about
how the outlooks were used.

## What was asked

The ICU has been the main regional seasonal outlook for Pacific Island meteorological services since 2000. Its
published verification is its own: hit rates and "strike rates" quoted in the bulletin. The 2006 review of the first
64 outlooks scored the category given the highest probability, which could be a pair of terciles such as "average or
above", so random forecasts would be right about half the time; it reported a mean hit rate of about 60%. No
proper-score verification of the outlooks as issued was found (see `lit_against` in the lead).

- **H1 (primary).** Pooled over all scored rows, RPSS(ICU) − RPSS(ENSO baseline) is below 0.02. The baseline is a
  multinomial logistic regression of the observed tercile on the Niño 3.4 value two months before the season
  starts. That value was published before the bulletin. The baseline is refitted for each row on all earlier seasons
  from 1979, with an L2 penalty.
- **H2.** The issued near-normal probability exceeds the observed near-normal frequency by more than 0.03.
- **H3.** RPSS(ICU) > 0.

Each has Supported / Refuted / Inconclusive rules fixed in `plan.md` section 1. The statistic is
ΔRPSS = (ΣRPS_ENSO − ΣRPS_ICU) / ΣRPS_clim over all rows. Intervals come from a paired circular block bootstrap over
issues (block length 12, 10,000 draws).

## Data and method

- **Forecasts.** All ICU issues from the NIWA archive: 1,499 files, of which 1,463 were fetched and 36 failed or
  were missing (`results/tables/archive_manifest.tsv`). 231 issues have an outlook table.
  - 18 issues before issue 265 have no table.
  - From issue 265 (October 2022) the outlooks are maps only, which are out of scope.
- **Transcription** (plan section 2; D4):
  - HTML tables (52 issues, 2002-2009) were parsed from the page.
  - PDF text tables (147 issues) were parsed from the PDF text and cross-checked by an independent model reading of
    the page image (pass A).
  - Image-only tables (32 issues) were read twice, blind: pass A, and pass B by separate readers.
  - **Agreement.** All 885 image rows agreed. Of the text rows, 3,240 agreed and 103 disagreed. The disagreements
    were settled by viewing the printed table: 87 went to the parse and 16 were rows the parse had dropped.
  - **Completeness.** A printed-row count for every PDF issue found one row both readings missed (issue 183, FSM). It
    was added after viewing the page.
  - **Exclusions.** Rows whose printed numbers sum outside 95-105 were excluded (20 rows, all confirmed by both
    readings), as were a group printed twice with different numbers (issue 38, 2 rows) and one row printed without
    numbers.
  - **Audit (G4).** An independent auditor checked a seeded sample of 306 rows against the bulletins and found 0
    errors.
  - The frozen table has 5,245 rows (`results/tables/outlooks_final.csv`).
- **Target season.** Issue month M to M+2 for every issue (plan section 0). Five issues whose text names a
  different season are dropped in S11.
- **Truth.** GPCP v2.3 monthly precipitation on its 2.5° grid. Each island group is the mean of the grid cells
  containing its reference points (`code/geometry.py`). Three-month totals are classified by terciles of 1991-2020.
  CMAP (NOAA PSL) is the S5 alternative.
- **Baseline predictors.** CPC Niño 3.4 (ERSSTv5, 1991-2020 base) and RONI, both from CPC index files.
- **NMME (S9).** CPC's real-time NMME seasonal tercile probabilities, from initial condition M−1 at lead 1. Raw
  (primary) and adjusted (sensitivity) versions, averaged over each group's 1° cells.
- **Checks.**
  - The synthetic check (D1, D4) found coverage 0.922, 0.900 and 0.902 in the three scenarios; under the plan's rule
    the intervals are not widened.
  - G3: four rows were traced end to end by an independent re-implementation, all matching, and the invariants in
    `code/invariants.py` hold (`results/plausibility.md`).
  - G2 coverage is in `results/tables/coverage.json`.

## Results

### Primary and preregistered sensitivities

| Analysis | Rows | ΔRPSS | 95% CI |
|---|---|---|---|
| **H1, GPCP (primary)** | 5,245 | **0.083** | **0.045 to 0.121** |
| S5 CMAP truth | 5,245 | 0.088 | 0.050 to 0.123 |
| S6 without "climatology" rows | 4,988 | 0.086 | 0.046 to 0.126 |
| S7 expanding-window terciles | 4,727 | 0.046 | 0.0197 to 0.071 |
| S7 with CMAP | 4,727 | 0.044 | 0.013 to 0.073 |
| S11 without season-conflict issues | 5,119 | 0.079 | 0.041 to 0.118 |
| S8 ordinal baseline (RPSS 0.040) | 5,245 | 0.080 | 0.042 to 0.119 |
| S8 RONI baseline (RPSS 0.046) | 5,245 | 0.074 | 0.041 to 0.106 |
| S8 M−1 Niño 3.4, upper bound (RPSS 0.042) | 5,245 | 0.078 | 0.039 to 0.117 |

RPSS of the outlooks 0.120 (0.076 to 0.166; H3 Supported). RPSS of the ENSO baseline 0.037 (−0.010 to 0.084; S1).

![Figure 1](results/figures/fig1_delta_rpss.png)

*Figure 1. Added skill over the ENSO-only baseline (ΔRPSS, 95% intervals). Black: H1. Blue: preregistered
sensitivities. Grey: strata. Dashed: the 0.02 bar.*

### Near-normal use and reliability (H2, S2)

- **H2.** The mean issued near-normal probability is 0.341 and the observed near-normal frequency 0.338 (GPCP), an
  excess of 0.003 (−0.024 to 0.032): Inconclusive. With CMAP the excess is 0.016 (−0.010 to 0.042), also
  Inconclusive.
- **Reliability.** The below- and above-normal probabilities are well calibrated: the reliability terms of the Brier
  score are 0.001 for each, against resolution terms of 0.029 and 0.023. Near-normal probabilities carry almost no
  information (resolution 0.003). In the 295 rows where near-normal was forecast above 0.5, it occurred 37% of the
  time.

![Figure 2](results/figures/fig2_reliability.png)

*Figure 2. Reliability by category (GPCP), with bin counts.*

### Where the added skill comes from (S3, S4; secondary)

| Stratum | Issues | Rows | ΔRPSS (95% CI) | RPSS outlooks | RPSS baseline |
|---|---|---|---|---|---|
| HTML pages, 2002-2009 | 52 | 1,024 | 0.081 (0.058 to 0.105) | 0.096 | 0.014 |
| PDF triple tables, 2001-2016 | 103 | 2,091 | 0.016 (−0.022 to 0.051) | 0.067 | 0.051 |
| PDF image tables, 2001-2020 (scattered) | 32 | 882 | 0.153 (0.079 to 0.210) | 0.103 | −0.050 |
| PDF column tables, 2016-2022 | 44 | 1,248 | 0.144 (0.076 to 0.223) | 0.233 | 0.089 |
| Before issue 107 (Aug 2009) | 92 | 1,803 | 0.030 (−0.017 to 0.072) | 0.055 | 0.025 |
| From issue 107 | 139 | 3,442 | 0.110 (0.064 to 0.155) | 0.152 | 0.043 |
| Before issue 95 (Aug 2008; exploratory, D5) | 80 | 1,563 | 0.022 (−0.028 to 0.069) | 0.042 | 0.019 |
| From issue 95 (exploratory, D5) | 151 | 3,682 | 0.108 (0.063 to 0.152) | 0.152 | 0.044 |
| El Niño at issue | 54 | 1,183 | 0.065 (−0.004 to 0.128) | 0.131 | 0.066 |
| La Niña at issue | 66 | 1,595 | 0.070 (0.027 to 0.113) | 0.202 | 0.132 |
| ENSO-neutral at issue | 111 | 2,467 | 0.102 (0.036 to 0.158) | 0.058 | −0.044 |
| Dec-Feb seasons | 59 | 1,345 | 0.017 (−0.058 to 0.077) | 0.111 | 0.094 |
| Jun-Aug seasons | 58 | 1,328 | 0.132 (0.067 to 0.199) | 0.108 | −0.025 |
| Micronesia | 230 | 681 | 0.140 (0.075 to 0.203) | 0.267 | 0.127 |
| Melanesia | 231 | 1,232 | 0.054 (0.011 to 0.100) | 0.096 | 0.042 |

The added skill is smallest where an ENSO-only forecast is already strongest: El Niño and La Niña years, and
December-February. It is largest where the baseline has nothing to work with: ENSO-neutral years and June-August.
The format eras overlap in time (image tables occur throughout), so they are not a clean timeline. The
before-and-after splits are the cleaner contrast: at issue 107 as planned, or at issue 95, where the PDF wording
changed (exploratory). Both give the same picture.

![Figure 3](results/figures/fig3_per_group.png)

*Figure 3. Skill by island group (descriptive; groups added in 2016 are scored over 2016-2022 only).*

### Against NMME, 2019-2022 (S9)

| Comparison (42 issues, 1,203 rows) | GPCP | CMAP |
|---|---|---|
| RPSS: outlooks / raw NMME / ENSO baseline | 0.236 / 0.305 / 0.089 | 0.250 / 0.303 / 0.094 |
| Outlooks − raw NMME | −0.069 (−0.110 to −0.027) | −0.053 (−0.096 to −0.014) |
| Outlooks − adjusted NMME (RPSS 0.233; CMAP 0.234) | 0.002 (−0.052 to 0.055) | 0.016 (−0.039 to 0.062) |
| Raw NMME − ENSO baseline | 0.216 (0.157 to 0.275) | 0.209 (0.171 to 0.241) |

## What this does and does not show

- **It shows** that the probabilities as published carried information beyond the ENSO index known at issue time,
  over two decades and across most island groups, by a margin well above the preregistered 0.02.
- **It does not show** that the forecasters' judgement added skill. The baseline knows only one lagged index. The
  bulletin could use ENSO forecasts, wider sea-surface temperature patterns and, from 2008, averaged model output.
  The comparison is with a simple objective benchmark, not with the models the bulletin drew on. Against raw NMME in
  2019-2022 the outlooks scored lower; against adjusted NMME, level.
- **The size of the margin depends on how "normal" is defined.** With terciles from 1991-2020, the base period
  overlaps the verification years, and a forecaster who knew the period's climate would gain from that. With
  expanding-window terciles (S7) the margin halves and its interval touches the bar. Neither choice is wrong, but
  the verdict is not robust to it.
- **Early outlooks added little.** Until 2008-09 the outlooks were barely better than the ENSO-only benchmark
  (before issue 107: 0.030, −0.017 to 0.072; before issue 95, exploratory: 0.022, −0.028 to 0.069).
- **Truth is area-mean rainfall.** GPCP and CMAP are 2.5° area means, mostly ocean. They are not station rainfall
  on the islands, which the bulletin's users experience. Both forecasts are scored against the same truth, so the
  comparison is fair, but the absolute skill numbers are not island-station skill.

## Limits

- **Category definitions.** The bulletin's own terciles came from whatever base period its producers used at the
  time, which may not be 1991-2020. Scoring against 1991-2020 terciles mis-scores some rows. S7 bounds this one
  way.
- **Interval coverage.** Synthetic coverage was 90-92% rather than 95% (D4). H1 survives widening by 1.2; S7 does
  not.
- **Pre-result precision forecast.** D2 predicted a half-width of about 0.09 and an Inconclusive H1. That came from
  a no-skill synthetic scenario, in which confident forecasts are penalised at random. The real half-width is 0.038.
  That forecast was wrong, and it is recorded unchanged.
- **Out of scope.** Map-only outlooks from October 2022 are not scored, so the 2023-24 El Niño and 2025-26 La Niña
  are not covered.
- **Excluded rows.** 20 printed rows with impossible sums, 2 conflicting duplicates and 1 row printed without
  numbers (0.4% of rows).
- **Dependence.** Groups in one issue share weather. The block bootstrap over issues accounts for that, but not for
  dependence over longer periods than 12 issues.
- **S9 period.** 42 issues, half of them (21) during one long La Niña.

## Deviations

All are in `deviations.md`, with NZ timestamps. D1-D4 came before any truth data was downloaded; D5 came after.
- **D1.** The synthetic check's signal construction was fixed, and three scenarios were set.
- **D2.** Dry run on synthetic truth: H1 likely Inconclusive. This was wrong; see Limits.
- **D3.** S9 was implemented (it had no code); GPCP years were fixed at 1979-2023; the hand-trace script was added.
- **D4.**
  - Transcription outcome and adjudication tools.
  - The printed-row completeness check (one row added).
  - A duplicate rule not in the plan (issue 38).
  - The audit result.
  - The synthetic-check outcome (no widening, at the threshold).
  - The frozen SHA.
  - The plan's S11 names four season-conflict issues; the frozen table has five, and S11 drops all five.
- **D5 (after the results).** The plan's era split at issue 107 assumed it was the first bulletin to describe model
  averaging. The PDF bulletins say so from issue 95; the HTML pages used for issues up to 106 kept the older wording.
  The planned split is reported unchanged, and a split at issue 95 is added, labelled exploratory.

No analysis choice was changed after truth was downloaded. D5 corrects a description and adds one exploratory
split. The NMME rescore added S9 only; every other number was unchanged (checked).

## How to reproduce

```
cd research-lab/runs/blue-pacific-icu-outlook-proper-score-verification
python3 -m venv venv && venv/bin/pip install -r code/requirements.txt
venv/bin/python -I code/crawl.py                 # NIWA archive -> data/archive (MANIFEST.tsv)
python3 -I code/parse_outlooks.py                # text tables + census
venv/bin/python -I code/transcribe.py            # pass A (needs a local vision model endpoint); pass B by blind readers
python3 -I code/adjudicate.py compare            # then view crops (code/table_crop.py), code/adjudication_decisions.py
python3 -I code/adjudicate.py merge && python3 -I code/finalize_outlooks.py && python3 -I code/row_count_check.py
sha256sum data/outlooks_final.csv                # must equal plan.md section 9
venv/bin/python -I code/truth.py enso && venv/bin/python -I code/truth.py gpcp && venv/bin/python -I code/truth.py cmap
venv/bin/python -I code/nmme.py
venv/bin/python -I code/score.py --truth gpcp && venv/bin/python -I code/score.py --truth cmap
venv/bin/python -I code/synthetic_check.py && venv/bin/python -I code/figures.py
venv/bin/python -I code/explore_split95.py      # exploratory, D5
python3 -I code/invariants.py && python3 -I code/coverage_build.py
```

The frozen table is in `results/tables/outlooks_final.csv`. To re-score without re-transcribing, copy it to
`data/outlooks_final.csv`.

Acknowledgement: Island Climate Update content © NIWA / Earth Sciences New Zealand; GPCP v2.3 (NOAA NCEI); CMAP
(NOAA PSL); NMME and Niño 3.4 indices (NOAA CPC).
