# Does NOAA's four-month coral heat-stress outlook beat persistence at Pacific island reefs? Not shown: Brier skill −0.18 (95% CI −0.64 to +0.17) against a persistence-plus-ENSO baseline, 2019-2026

*NOAA Coral Reef Watch issues a weekly Four-Month Coral Bleaching Heat Stress Outlook. This study scored 380 of those
outlooks, issued from April 2019 to August 2026, at 35 Pacific island reef regions against what the regions'
satellite heat-stress records then showed. The comparison was a simple statistical forecast that uses only
the heat stress at issue, the El Niño state, the season and each region's past record. The plan was committed before any primary-sample outlook
was downloaded, and the scoring code before it ran.*

**Verdict: H1 Inconclusive. H2 (prospective) Pending, to be scored in about July 2027.**

- **Primary (H1).** The outlook's Brier skill score against the persistence-plus-ENSO baseline was **−0.181**.
  - 95% CI −0.639 to +0.169, from a block bootstrap over issue weeks (blocks of 52 issues).
  - The sample was 380 weekly issues and 35 stations, or 12,389 issue-station pairs. In 25.2% of them the region
    reached Alert Level 1 or higher during the four-month window.
  - Negative means the outlook scored worse than the baseline. Supported needed the upper bound below +0.05;
    Refuted needed the lower bound above +0.05. The interval contains +0.05, so H1 is Inconclusive.
  - 11.3% of bootstrap replicates reach +0.05 or more, and 82.4% are at or below 0.
- **The intervals are too narrow, and that does not change the verdict.** In the synthetic check, intervals of this
  kind covered the truth 81-87% of the time, not 95% (D4). Widened ×1.75, the factor that restored at least 95%
  coverage in the synthetic histories, the interval runs from −0.982 to +0.432. That is still Inconclusive, so the
  verdict is not fragile under the rule fixed before the run (D3).
- **Calibration explains most of the gap.**
  - Against these regional station records, the outlook gives high probabilities too often. When it said 90%, an
    event followed in 67% of pairs; when it said 50%, in 28%. The size depends on how grid cells are mapped to
    regions: with the centroid cell, 90% forecasts verified 75%.
  - The baseline errs the other way. Trained on 1985 onward, when events were rarer, its 50% forecasts verified 71%
    of the time.
  - Both rank pairs well, and almost equally: ROC AUC 0.901 for the outlook and 0.914 for the baseline (difference
    −0.014, −0.034 to +0.011).
  - Brier scores: outlook 0.131, baseline 0.111, a climatology of past seasons 0.174.
- **Against climatology** the outlook gains +0.243 (−0.109 to +0.489). The baseline gains +0.360 (0.299 to 0.410).
  The climatology is each station-season's base rate from 1985 to the year before issue (mean 0.117 over the
  pairs), well below the 2019-2026 event rate of 0.252, so it is an easy reference.
- **Exploratory, after the results (D5).**
  - E1 re-reads each outlook probability through a table of how often it verified in the reprocessed 2011-2019
    outlooks. Recalibrated this way, the outlook scores **+0.029 (−0.126 to +0.155)** against the baseline,
    roughly level.
  - E2 recalibrates both forecasts on the primary pairs themselves, an upper bound that no forecaster could have
    issued. On that bound the outlook still scores slightly below the baseline (−0.073).
- **Patterns (secondary, not confirmatory):**
  - The outlook's point estimates fall with lead time: −0.05 in the first month of the window and −0.47 in the
    third and fourth. The third- and fourth-month intervals exclude 0 (upper bounds −0.02), but widened ×1.75 for
    their known under-coverage they reach +0.31 and +0.32.
  - Its point estimate was better than the baseline's when El Niño was under way at issue (+0.46). That rests on 49
    issues, too few for an interval.
  - In the 2023-25 global bleaching event it scored +0.15 (−0.37 to +0.48).
  - At the two Hawaiian stations it scored −0.81 (−2.44 to −0.07; widened, up to +0.48).

## In plain terms

Coral reefs bleach when the sea stays unusually warm for weeks. Every week, the United States agency NOAA publishes a
forecast of where reefs are likely to face bleaching-level heat over the next four months. Reef managers use it to
plan monitoring and protection.

We asked whether that forecast beat a much simpler one, which looks only at how hot a reef region already is, the
state of El Niño, the time of year and the region's own past record. We scored both against what the regions' satellite
temperature records later showed, at 35 Pacific island reef regions, for 380 weekly forecasts from 2019 to 2026.

On average the simple forecast scored better, but the margin is uncertain. NOAA's forecast may still be
slightly better, so the test is inconclusive.

The clearest finding is about how to read the forecast. NOAA's forecast rarely misses a heat event: fewer than 3 in
100 came when it had given no chance at all. But against these regional station records it gives high chances too often. When it said 90%,
heat came about two times in three; when it said 50%, a little more than one time in four. The simple forecast had the opposite problem. It
learned from earlier decades, when heat events were rarer, so it gave chances that were too low.

NOAA's forecast had the better average score when El Niño was already under way and during the record 2023-25
bleaching years, but neither difference is clear from chance. It averaged worse further ahead and around Hawai'i,
but not clearly so once the known uncertainty in these estimates is allowed for.

This checks heat forecasts, not bleaching itself. We will also score this summer's forecasts, exactly as issued, once
the results are in (about July 2027).

## What was asked

**H1 (primary, retrospective).** Over the primary sample, is the outlook's Brier skill score (BSS) against the
baseline below +0.05? Supported if the 95% interval's upper bound is below +0.05, Refuted if its lower bound is
above +0.05, Inconclusive otherwise.

**H2 (prospective).** The same statistic and rule for issues whose initial-condition Sunday falls between
2026-12-06 and 2027-02-28. It is scored with the same code once station data cover every window, in about July 2027.

**Why this question.** The only published evaluation of this outlook found high hit rates and low miss rates over
most reef areas in 2011-2015, with high false-alarm rates in some regions (Liu et al. 2018). That analysis was
qualitative, compared with CRW's own satellite products. It used no proper score and no reference forecast. Other
work has scored different systems in hindcast:
- a 108-member Japanese ensemble for Degree Heating Weeks (Doi et al. 2025);
- the Bureau of Meteorology's ACCESS-S1 forecasts for Australia (Spillman & Smith 2021);
- statistical early predictors for Curaçao (Galochkina et al. 2026) and three Florida sites (Arcodia et al. 2025).

None scored this operational outlook as issued against a persistence-plus-ENSO reference at Pacific island reefs. The
reference is pitched at persistence plus ENSO, not climatology, because ENSO-driven skill against climatology is
expected in the tropical Pacific.

## Data and method

- **Outlooks.** CRW's Four-Month Outlook, version 5.
  - Ten files per weekly issue give the alert level reached at each probability from 10% to 100%, on a 0.5-degree
    grid.
  - The archive is "as issued" only from the issue with initial condition 2019-04-28. Earlier files were all
    written in July-August 2019, so the primary sample starts there (SCOPING.md; a correction to the lead, which
    assumed January 2018).
  - One issue (IC 2019-08-11) was written 268 days late and is excluded by the 14-day rule. Fifteen end after the
    station data do.
  - Every issue's four-month window follows one rule (D4). It starts 8 days after the initial-condition Sunday and
    ends on the last Sunday of the fourth calendar month, so windows run 98-126 days.
- **Forecast probability.** For each grid cell, the probability is the highest level (10%, 20%, ... 100%) at which
  the outlook shows Alert Level 1 or higher in the window, or 0 if none does. A station's probability P_O is the 90th
  percentile over the valid cells inside its polygon. This mirrors the stations' own 90th-percentile construction.
  Nauru's polygon holds no cell, so it uses the nearest one.
- **Truth.** CRW's Regional Virtual Stations: daily 5 km satellite heat stress summarised per reef region.
  - The 35 stations are CRW's Pacific island regions (Melanesia, Micronesia, Polynesia and the US Pacific Remote
    Islands) without Hawai'i, which is a separate stratum. There are 37 such stations in all, not the 50 or more the
    lead assumed.
  - An event is a 7-day maximum Bleaching Alert Area of Alert Level 1 or higher on any day whose 7-day span lies
    inside the window.
  - Pairs with a missing station day in the window are left out (683 pairs). Most of these come from a one-day gap
    on 2025-01-05 at 17 stations and a 22-day gap at the Solomon Islands in October 2025.
- **Baseline.** A logistic regression on information available at issue:
  - Degree Heating Weeks, the alert level, the 28-day mean HotSpot, the 7-day mean SST anomaly, and SST minus the
    station's maximum monthly mean, all at the initial-condition Sunday;
  - CPC's Relative Oceanic Niño Index for the season ending two months earlier;
  - the season (sine and cosine);
  - the station's base rate for that time of year.

  It is refitted each January on weekly pseudo-issues from 1985 to the end of the previous year. Their windows
  follow the same rule as the outlook's.
- **Score.** BSS = 1 − BS(outlook) / BS(baseline) over all pairs.
  - The 95% interval comes from a circular block bootstrap over issue weeks (all stations of an issue together;
    9,999 replicates; seed 20261206).
  - The block length of 52 issues was chosen before the primary run, on synthetic histories built from 2000-2018
    station records (D3, D4). No length reached the planned 93% coverage, so the plan's fallback rule (highest
    minimum coverage) applied.
  - A widening factor of 1.75, also fixed before the run, restores at least 95% coverage in those histories. It is
    applied as a check: if the widened and unwidened intervals give different verdicts, the verdict is labelled
    fragile.

## Results

### Primary

| | Value |
|---|---|
| Issues, stations, pairs | 380 (IC 2019-04-28 to 2026-08-16), 35, 12,389 |
| Event rate | 0.252 (by year 0.146 in 2021 to 0.417 in 2024) |
| Brier score: outlook / baseline / climatology | 0.131 / 0.111 / 0.174 |
| **BSS, outlook vs baseline (H1)** | **−0.181 (−0.639 to +0.169)**; widened ×1.75: −0.982 to +0.432 |
| Bootstrap share ≥ +0.05 / ≤ 0 | 0.113 / 0.824 |
| Two-way bootstrap, issue blocks × stations (S12) | −0.181 (−0.757 to +0.194) |
| **Verdict** | **Inconclusive** (not fragile: the widened interval agrees) |

### Calibration and discrimination (S3, S4)

![Reliability](results/figures/fig1_reliability_primary.png)

| Forecast probability (bin) | Outlook: pairs, observed frequency | Baseline: pairs, observed frequency |
|---|---|---|
| 0 | 5,749, 0.015 | 6,676, 0.033 |
| 0.1 | 614, 0.104 | 1,853, 0.216 |
| 0.3 | 443, 0.194 | 634, 0.497 |
| 0.5 | 353, 0.283 | 348, 0.710 |
| 0.7 | 641, 0.381 | 276, 0.837 |
| 0.9 | 992, 0.670 | 370, 0.922 |
| 1.0 | 1,392, 0.827 | 238, 0.966 |

Selected rows; all 11 bins are in `results/tables/primary/summary.json` (`S4_murphy`).

- **Brier decomposition (11 bins).** Reliability (lower is better): outlook 0.026, baseline 0.012. Resolution
  (higher is better): outlook 0.083, baseline 0.088. Uncertainty: 0.189.
- **Mean probability.** The outlook's mean probability was 0.349 and the baseline's 0.174, against an event rate of
  0.252.
- **Misses and false alarms.** The outlook seldom misses: of 3,125 events, 89 came after an outlook probability of
  0, while 442 came after a baseline probability below 0.1. But of the 3,174 pairs where the outlook gave 0.8 or
  more, 2,193 (69%) were followed by an event.
- **ROC AUC.** Outlook 0.901, baseline 0.914; difference −0.014 (−0.034 to +0.011; 1,999 block replicates).

### Secondary comparisons (reported, not confirmatory)

![BSS across analyses](results/figures/fig2_bss_forest_primary.png)

| Analysis | BSS (95% interval) | Note |
|---|---|---|
| S1 outlook vs climatology | +0.243 (−0.109 to +0.489) | |
| S1 baseline vs climatology | +0.360 (0.299 to 0.410) | |
| S2 Alert Level 2 event (rate 0.145) | −0.017 (−0.384 to +0.218) | |
| S5 lead month 1 | −0.051 (−0.269 to +0.124) | weeks 1-4 of the window; event rate 0.137 |
| S5 lead month 2 | −0.273 (−0.745 to +0.058) | |
| S5 lead month 3 | −0.472 (−1.147 to −0.023) | |
| S5 lead month 4 | −0.467 (−1.168 to −0.018) | 378 issues |
| S6 El Niño at issue (RONI ≥ 0.5) | +0.458, no interval | 49 issues, fewer than one block (D5) |
| S6 ENSO-neutral | −0.657 (−1.380 to +0.078) | 110 issues |
| S6 La Niña at issue (RONI ≤ −0.5) | −0.259 (−0.625 to +0.031) | 221 issues |
| S7 2023-25 global event (IC 2023-01 to 2025-06) | +0.152 (−0.370 to +0.475) | 131 issues, about two and a half blocks |
| S8 Hawai'i (2 stations) | −0.810 (−2.442 to −0.072) | event rate 0.143 |
| S10 maximum over cells | −0.315 (−0.846 to +0.088) | |
| S10 centroid cell | −0.080 (−0.374 to +0.153) | |
| S10 3 × 3 maximum at the centroid | −0.110 (−0.478 to +0.177) | |
| S11 boosted-tree baseline | −0.280 (−0.787 to +0.114) | outlook vs a gradient-boosted baseline |

All intervals carry the coverage caveat above.

### Reprocessed 2011-2019 sample (S9) and exploratory recalibration (E1, E2)

- **S9, the reprocessed sample** (IC 2011-07-03 to 2019-04-21). These are 408 issues whose files were written in
  2019, so they are not as issued; 14,280 pairs with an event rate of 0.198.
  - The outlook scores **−0.230 (−0.683 to +0.041)** against the baseline (widened ×1.75: −1.023 to +0.244).
  - Against climatology: outlook +0.103, baseline +0.271.
  - AUC: outlook 0.870, baseline 0.857.
  - The same overforecasting appears: 0.9 forecasts verified 56%, and 1.0 forecasts 73%.
  - The reprocessed sample therefore agrees with the as-issued one. On its own it would just meet the H1
    "Supported" rule (upper bound +0.041 < +0.05), but not after widening (+0.244); it is the reading that comes
    closest to a verdict other than Inconclusive.
- **E1, out-of-sample recalibration (post hoc, D5).**
  - The table maps each outlook level to its frequency in S9, for example 0.5 → 0.31, 0.9 → 0.56 and 1.0 → 0.73.
    Applied to the primary pairs, it lowers the outlook's Brier score from 0.131 to 0.108.
  - The recalibrated outlook scores **+0.029 (−0.126 to +0.155)** against the baseline, against −0.181 raw.
  - The S9 files were written in July-August 2019, so a forecaster could have built this table only from then on.
    The first three months of the primary sample would not have had it.
- **E2, in-sample bound (post hoc, D5).** The forecasts were recalibrated on the primary pairs themselves: the
  outlook by its 11 levels, the baseline by isotonic regression. Brier scores fall to 0.106 (outlook) and 0.099
  (baseline), a BSS of −0.073. The recalibrated outlook against the raw baseline scores +0.050. Isotonic regression
  on a continuous forecast has more freedom than an 11-level table, which favours the baseline slightly.

### By station (descriptive)

![By station](results/figures/fig3_by_station_primary.png)

The outlook scored better than the baseline at 14 of 35 stations. The best were the Austral Islands (+0.66), the
western Federated States of Micronesia (+0.46) and eastern New Caledonia (+0.36). The worst were the northern Cook
Islands (−1.53), Wake Atoll (−1.32) and the Marshall Islands (−1.15). The Marquesas had no event in 380 issues; there
the outlook's false alarms against a baseline near zero give −110, which the figure clips. Station values rest on a
handful of independent seasons each.

## What this does and does not show

- **It shows** that over 2019-2026 at Pacific island reef regions, the outlook as issued did not clearly beat a
  statistical forecast built from information available at issue. The point estimate favours the simple forecast,
  but the data cannot exclude a modest advantage for the outlook.
- **It shows** that the outlook's probabilities ran high against these regional station records, as issued
  (2019-2026) and in the reprocessed 2011-2019 files. Its 0.5-0.9 forecasts verified at roughly 0.28-0.67 as issued. A user who reads the 90% map as "very
  likely" gets about two chances in three.
- **It shows** that the outlook and the baseline rank pairs almost equally well (AUC 0.90 and 0.91). Most of the
  Brier gap is calibration, not information.
  - Reliability accounts for 0.014 of the 0.020 gap in Brier score (S4).
  - A recalibration table built from the 2011-2019 outlooks brings the outlook level with the baseline (E1,
    exploratory).
  - Even with both recalibrated in-sample (E2, exploratory, post hoc), the baseline keeps a small edge (−0.073).
- **It does not show** that the outlook is useless. Its point estimate beat climatology (+0.24, interval −0.11 to 0.49), it rarely missed an
  event, and its point estimates were positive when El Niño was under way (+0.46, 49 issues) and in the 2023-25 event
  (+0.15). Those subsets are small and were not the
  preregistered test.
- **It does not show** anything about bleaching itself. The truth is satellite heat stress from Coral Reef Watch's 5 km product suite, built on the
  CoralTemp sea-surface temperature dataset (Skirving et al. 2020, doi:10.3390/rs12233856), not observed bleaching.
- **It does not show** that the baseline would have done as well operationally. It is fitted on the current version
  of the station series and of the RONI El Niño index, both of which may have been revised since the outlooks were
  issued (G1). Any such revision favours the baseline.
- **It does not show** how much of the overforecasting is forecast error. The baseline is trained on the very station
  series it is scored against, so it learns each region's mapping from conditions at issue to its 5 km,
  90th-percentile alert level; the 0.5-degree outlook cannot. The size of the overforecast also depends on how cells
  are mapped to regions: with the centroid cell, the outlook's 90% forecasts verify about 75% rather than 67%. The
  direction holds under all three mappings.

## Limits

- **Regional stations against 0.5-degree cells.** The station alert level and P_O both use 90th-percentile
  constructions, but over different pixels at different resolutions (5 km against about 55 km). The cell-mapping
  variants (S10) range from −0.08 to −0.31, and none changes the reading.
- **Interval coverage.** The block bootstrap under-covers in synthetic histories with this sample's length
  (81-87%). The ×1.75 widening addresses this, and the verdict holds under both. The block length does not matter
  either: in the reviewer's re-implementation, blocks of 13, 26 and 104 issues and a whole-calendar-year bootstrap
  all give intervals containing +0.05 (blocks of 13: −0.530 to +0.081).
- **Ten-point probability steps** limit the reliability analysis to 11 levels.
- **What CRW's probability means.** The four-month composite at each probability level is the highest of the weekly
  layers in the window (checked by the reviewer in every valid cell of all 396 issues), and each layer's level is
  the one met or exceeded by at least that share of ensemble members, floored to 10% steps. So P_O is the highest
  weekly probability, a lower bound on the ensemble's probability of Alert Level 1 at some time in the window, which
  is the event scored here. The extraction therefore does not create the overforecasting; if anything it understates the outlook.
- **Cells on polygon edges.** Station polygons are 0.025-degree staircases, so some 0.5-degree cell centres fall
  exactly on an edge; the code assigns them by its ray-casting rule. The reviewer's library assigns them differently
  at 24 of 35 stations, changing about 5% of P_O values and moving the BSS from −0.181 to −0.182.
- **Nauru** uses the planned nearest-cell fallback in all 380 issues (the `fallback` column of `pairs.csv`);
  `coverage.json` counts station fallbacks as 0, which is wrong (D7).
- **One period.** 2019-2026 includes a strong La Niña run (221 of 380 issues) and the 2023-25 global event. Results
  may not carry over to other periods.
- **Missing days.** Pairs touching station gaps are left out (683 for gaps in the window, 228 for missing features).
  The gaps look like station outages; whether they relate to heat stress was not checked.
- **Baseline training.** The baseline learned from 1985 onward and underforecast in a warmer period (in every
  probability bin up to 0.9; about right above it). A baseline
  trained on recent years only might have scored better. That was not tested, and it would favour the baseline
  further.
- **Alert Level 1 may not be the right ecological threshold everywhere.** This is a question of interpretation,
  not of scoring.

## Deviations

All are in `deviations.md`.
- **D1, D2 (before any results).** The primary files were downloaded in parallel with the pilot, on four streams,
  because the server was slow. No code read them before the scoring code was committed.
- **D3 (before any results).** The synthetic check found no block length reaching 93% coverage, so the plan's
  fallback rule applied. A ×1.75 widening check and a "fragile" label rule were fixed.
- **D4 (before any results).** The pilot found the window rule (98-126 days, not a fixed 112), which the plan
  anticipated. The baseline's pseudo-windows follow it, and the synthetic check was rerun: block 52 (a near tie with
  26), widening factor 1.75 unchanged.
- **D5 (after the results).**
  - No interval for subsets shorter than one block.
  - More secondary download streams.
  - The exploratory recalibrations E1 and E2.
- **D6 (after the results, before review).** A wording pass: the climatology comparison carries its interval, the
  outage claim is hedged, and one citation is added to the ledger and narrowed.
- **D7 (after the results; prompted by the independent review).** Wording only: the overforecasting is stated
  against these regional station records and its dependence on the cell mapping; subset and lead-time claims carry
  their widened intervals; the H2 forecasts are scored as issued, not frozen now; what CRW's probability means;
  cells on polygon edges; Nauru's fallback; RONI revisions; the stale climatology. No number or verdict changed.

## Review

- **Independent review:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh agent, started 2026-12-08 19:23 NZDT and
  paused by a usage limit from about 19:30 to 22:51: publish with edits (`review/review.md`). It rebuilt the truth
  (12,009 of 12,009 comparable pairs), the window rule (396 of 396 issues), the baseline (to the CSV's rounding) and
  the score (BSS −0.1812) from the raw files with its own code, and confirmed the commit order and code freeze. The
  fixes are in D7; the lab re-checked the reliability figures, widened bounds and S9 bounds against its own tables.
  The reviewer is the same model as the lab agent, so the review is independent in context only.
- **Confirmation pass** by the same reviewer (Claude Opus 5.5), 2026-12-08 23:01 NZDT: publish with edits
  (`review/confirmation.md`). Every new number matched its source; one plain-terms sentence gave the wrong reason
  for the unclear lead-time and Hawai'i results and was corrected, with two optional wording edits, as D8.

## How to reproduce

```
python3 -I code/fetch.py stations; python3 -I code/fetch.py primary      # inputs (open HTTPS, no account)
venv/bin/python -I code/synthetic_check.py; venv/bin/python -I code/synthetic_widen.py
venv/bin/python -I code/score.py primary                                 # results/tables/primary/
python3 -I code/fetch.py secondary; venv/bin/python -I code/score.py secondary   # S9
venv/bin/python -I code/figures.py primary; venv/bin/python -I code/exploratory.py
venv/bin/python -I code/hand_trace.py 20211121 fiji primary              # G3 trace
```

Python 3.12 with numpy, netCDF4, scipy, scikit-learn and matplotlib. Manifests with SHA-256 hashes for every
downloaded file are in `data/raw/manifest_*.tsv` (git-ignored; the files can be downloaded again).
