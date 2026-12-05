# Plan (preregistration): does NOAA Coral Reef Watch's Four-Month Outlook beat persistence at Pacific island reefs?

Lead: `blue-pacific-crw-bleaching-outlook-vs-persistence` (Blue Pacific Horizons). Written 2026-12-06 NZDT, before
any outlook value at a study station or any station value inside a primary-sample window was looked at. The lead
check, the corrections to the lead and what had been seen are in `SCOPING.md`.

## What had been seen before this plan

See `SCOPING.md`, "What was seen". In short:
- archive listings and upload times;
- the structure of one 2011 file (secondary sample, no values);
- the Fiji header and its January 1985 rows;
- the station polygon file (only one non-Pacific station's current status was printed);
- the last three RONI values (SON 2026 = 2.15).

The literature (Liu et al. 2018) reports favourable hit rates for 2011-2015. The ENSO-skill literature leads one to
expect positive skill against climatology in the tropical Pacific. No result of this study's comparison is known.

## 0. Design

**Units.** Pairs (issue i, station s).
- **Stations:** the 35 non-Hawaiian Regional Virtual Stations (v3) in CRW's Pacific island regions.
  - Melanesia: chesterfield_islands, eastern_new_caledonia, fiji, papua_new_guinea, solomon_islands, vanuatu,
    west_papua, western_new_caledonia.
  - Micronesia: eastern_fsm, gilbert_islands, guam, marshall_islands, nauru, northern_cnmi, palau, phoenix_islands,
    western_fsm.
  - Polynesia without Hawai'i: austral_islands, easter_island, marquesas_islands, northern_cook_islands,
    northern_line_islands, northern_tonga, pitcairn, samoas, society_archipelago, southern_cook_islands,
    southern_line_islands, southern_tonga, tuamotu_archipelago, tuvalu, wallis_futuna.
  - US Pacific Remote Islands: howland_baker, johnston_atoll, wake_atoll.
  - Hawai'i (hawaii, nwhi) is a separate stratum (S8).
  - West Papua and Easter Island are kept because CRW's region field is the rule.
- **Issues (primary sample):** every weekly outlook whose initial-condition (IC) Sunday is on or after 2019-04-28 and
  whose four-month window ends on or before the station-data cutoff.
  - The cutoff is the last date present in all 35 station files at download; the stopping rule is section 6.
  - A file enters only if its `date_issued` attribute is no more than 14 days after its IC Sunday. Files failing
    this are excluded and counted (G2).
  - An issue needs all ten percentile files.

**Forecast (outlook).** For issue i:
- **Grid cells.** C(s) is the set of 0.5 degree valid-water cells (`surface_flag == 0`) whose centres fall inside
  station s's polygon(s). If that set is empty, C(s) is the single valid-water cell nearest the polygon centroid
  (the mean of the polygon vertices).
- **Cell probability.** For each cell c, p_c = max{p in {0.1, 0.2, ..., 1.0} : `CRW_BAA_FourMonth` at level p >= 3},
  and 0 if no level reaches 3. That is, p_c is the largest probability level at which the outlook shows Alert
  Level 1 or higher in the four-month window.
- **Station probability.** P_O(i, s) is the 90th percentile of {p_c : c in C(s)} (numpy `method="higher"`). This
  mirrors the stations' own 90th-percentile construction. With one cell it is that cell's value.
- **Monotonicity check (invariant).** In every cell the alert level must not rise with p. Any violation is counted.
  The cell then uses the largest p that satisfies the rule as written.

**Truth.** W(i) = [start_time, stop_time), the composite window from the file's global attributes.
- E(i, s) = 1 if `BAA_7day_max` >= 3 on any day d with d - 6 >= start_time and d < stop_time. This way the 7-day
  composites lie inside W(i).
- E2(i, s) uses `BAA_7day_max` >= 4 (Alert Level 2 or higher, secondary S2).
- Missing station days in a window leave the pair out. They are counted (G2).

**Baseline (persistence plus ENSO).** P_B(i, s) is an L2-penalised logistic regression (scikit-learn
`LogisticRegression`, C = 1.0, lbfgs, standardised features, max_iter 2000). It uses only what was known at issue.
Station data run to and including the IC Sunday T0; RONI is the season ending two calendar months before T0's month.

Features:
1. DHW(T0);
2. min(`BAA_7day_max`(T0), 4);
3. mean of `90th_HS>0` over T0-27..T0;
4. mean of `SSTA@90th_HS` over T0-6..T0;
5. mean of `SST@90th_HS` over T0-6..T0 minus the station's averaged MMM (header);
6. RONI, as defined above;
7-8. sin and cos of 2 pi x day-of-year(start_time) / 365.25;
9. the station-season base rate: logit of (k + 0.5) / (n + 1). Here k and n count events and pseudo-issues in the
   training set for that station whose window start falls within ±1 calendar month of start_time's month.

Training:
- **Pseudo-issues.** One every Sunday from the first Sunday with 28 valid days of station data, for all 35 stations.
  Window = [T0 + 8 days, T0 + 120 days). That is 112 days, matching the 2011 file; the pilot checks this against the
  primary files' attributes (section 5).
- **Annual refit.** For issues in calendar year Y, the model is fit on pseudo-issues whose window ends on or before
  1 January Y. Every issue in Y has T0 >= 1 January Y, so no training window overlaps an evaluated window's outcome.
- The base-rate feature uses only that training set.

**Climatology (reference for S1).** The station-season base rate of feature 9, as a probability.

**Score.** Brier score BS = mean (P - E)^2 over all primary (i, s) pairs.
- **Primary statistic:** BSS = 1 - BS(outlook) / BS(baseline).

**Inference.** A circular moving-block bootstrap over issue weeks.
- Each block takes consecutive issues with all their stations together, which keeps spatial correlation. 9,999
  replicates, seed 20261206, percentile 95% CI of BSS.
- The block length L (13, 26 or 52 issues) is chosen before the real scoring by the synthetic check in section 3.

## 1. Hypotheses and decision rules

- **H1 (primary, retrospective).** Over the primary sample, the outlook's Brier skill score relative to the
  baseline is less than +0.05.
  - **Supported:** the 95% CI upper bound < 0.05.
  - **Refuted:** the 95% CI lower bound > 0.05.
  - **Inconclusive:** otherwise.
- **H2 (prospective).** The same statistic and rule for issues with IC Sunday from 2026-12-06 to 2027-02-28.
  - It is scored with this code once station data cover every window (about July 2027).
  - Its files must pass the same `date_issued` rule. Their SHA-256 hashes are recorded when fetched.
  - The baseline needs no sealing: it is a deterministic function of pre-issue data and code frozen here.
  - The verdict is Pending until scored. With about 13 issues it may well be Inconclusive; that is accepted.

## 2. Secondary analyses (reported, not confirmatory)

- **S1. Against climatology.** BSS of the outlook against climatology, and of the baseline against climatology.
- **S2. Alert Level 2 event.** The primary comparison for E2, with forecasts built at threshold 4.
- **S3. ROC AUC** of outlook and baseline, with the paired bootstrap difference.
- **S4. Reliability and resolution** (Murphy decomposition, 11 probability bins), with reliability diagrams.
- **S5. By lead.** For lead-months 1-4 (composite weeks 1-4, 5-8, 9-12 and 13-16 after start_time):
  - the outlook probability is the maximum over those weeks of the per-week cell probabilities, using the weekly
    layers `CRW_BAA_Week_02..17` (an approximation, since a union probability is at least the maximum);
  - truth is the event inside those weeks;
  - the baseline is refit for each lead-month window, with the same features.
- **S6. By ENSO phase at issue:** RONI feature >= 0.5, <= -0.5, otherwise neutral.
- **S7. The 4th global bleaching event:** issues with IC from 2023-01-01 to 2025-06-30.
- **S8. Hawai'i stratum** (hawaii, nwhi).
- **S9. Reprocessed secondary sample:** issues from 2011 to 2019-04-21 (files rewritten in 2019), labelled as not
  as-issued.
- **S10. Cell-mapping sensitivity:**
  - the maximum over C(s) instead of the 90th percentile;
  - the nearest valid-water cell to the centroid;
  - the 3 x 3 neighbourhood maximum around it.
- **S11. Baseline sensitivity:** scikit-learn `HistGradientBoostingClassifier` (default settings, random_state 0)
  on the same features and refit schedule.
- **S12. Two-way bootstrap** (blocks of issue weeks x stations) as an inference sensitivity.

## 3. Synthetic check (before any primary-sample scoring)

Purpose: choose L, and see whether the block bootstrap covers a known population BSS. It uses pseudo-issues from
2000-2018 only. These are station truth outside every primary window, and no outlook file is involved.

**Panel.** Pseudo-issues for the 35 stations, 2000-2018 (19 years). Two forecast pairs:
- A1 = the baseline fit on 1985-1999, against B1 = climatology from 1985-1999 (a skilful pair);
- A0 = B1 plus independent noise N(0, 0.05) clipped to [0, 1], against B1 (a pair with known population BSS near 0).

**Population BSS** = the BSS over the full 19-year panel.

**Histories.** 400 per pair. Each draws 7 whole years with replacement and concatenates their issues. Within each
history, the block bootstrap (999 replicates) gives a 95% CI for each L.

**Selection rule:**
- choose the smallest L whose coverage of the population BSS is at least 93% in both pairs;
- if none qualifies, choose the L with the highest minimum coverage, and report that coverage beside every
  interval;
- also report the one-sided miss rates (truth above the upper bound, and below the lower bound).

The outcome is logged as a D-entry before the primary scoring.

## 4. Leakage audit (G1)

Fields that could carry the outcome, and how each is kept out:
- **Outlook files are forecasts.** Their alert levels are CFSv2 predictions made at issue. The risk is a file
  regenerated later with knowledge of outcomes. Mitigation: the `date_issued` rule (14 days) and server times. Files
  written in 2019 for 2011 to April 2019 are excluded from the primary sample.
- **Station data revisions.** Truth and baseline features both come from the current version of the station series
  (CoralTemp v3.1). The outlook was initialised with near-real-time data at the time. If the series has been revised
  since, the baseline gains an edge that an operational persistence forecast would not have had. This cannot be
  removed and is a stated limit. It favours the baseline, so it biases towards H1 Supported.
- **Baseline features stop at T0.** No feature uses a day after the IC Sunday. RONI uses the season ending two
  months before T0's month, which is published before T0. Every training window ends on or before 1 January of the
  issue year.
- **Overlapping windows.** Consecutive issues share most of their window. The bootstrap resamples blocks of issues,
  not single pairs.
- **Station identity and order.** Station order and names carry no outcome. The base-rate feature uses training
  years only.
- **File names.** File names carry the window dates, which are used as design, not as outcome.
- **No LLM- or agent-judged step** is used for labels. Truth is a deterministic threshold on station data.
- Any leak found later becomes a D-entry, with affected numbers recomputed.

## 5. Build, pilot and frozen choices

**Order:**
1. Download all station files (37) and RONI.
2. Download the secondary-sample outlook files (2011 to 2019-04-21).
3. Pilot the full pipeline (cell mapping, probabilities, truth, baseline, scoring) on the 2011 issues only. They are
   part of S9; this is declared.
4. Run the synthetic check (section 3) and log L.
5. Commit the code.
6. Download the primary files, record SHA-256 hashes and `date_issued`, and score.

**Pilot checks:**
- the composite window in the primary files (`start_time` = IC + 8 days and length 112 days?);
- if it differs, pseudo-issue windows follow the primary files' rule, logged as a D-entry before scoring;
- the number of cells in C(s) per station, and which stations fall back to the nearest cell;
- the monotonicity invariant.

## 6. Compute and stopping rule

- CPU only, about 3.5 GB of outlook files, at most two download streams, with pauses.
- The station-data cutoff is fixed by the download date. All 35 station files are downloaded on one day, and the
  cutoff is the earliest last date among them.
- No new data are added after scoring (except the H2 scoring in 2027).
- The study stops after one run of the frozen code on the primary sample.

## 7. Gates

- **G2:** `results/tables/coverage.json` will report:
  - stations;
  - issues listed, downloaded, passing the `date_issued` rule, and with all ten files;
  - pairs scored, and pairs dropped for missing station days;
  - cells per station and nearest-cell fallbacks;
  - monotonicity violations.
- **G3:** `results/plausibility.md` will hold:
  - three hand traces of (issue, station) pairs, from the ten files to P_O, from the station series to E, and the
    baseline features;
  - invariants, including probabilities in [0, 1], P_O in steps of 0.1, and E2 <= E;
  - expected ranges: event base rates by station, the baseline's BSS against climatology on the synthetic panel.
- **G4:** no labelled validation metric; not applicable.
- **G5** and **G6** before review.
- **G7:** not applicable (no labelling).

## 8. Limits stated in advance

- Truth is satellite heat stress from the same CoralTemp family that initialises the outlook. This is a
  verification of the heat-stress forecast, not of bleaching.
- **Regional stations.** One station covers many reef pixels. Both the station's alert level and P_O use
  90th-percentile constructions, but they are not the same pixels or resolution (5 km against 0.5 degree).
- **Coarse probabilities.** Probabilities come in 10% steps, which limits the reliability analysis.
- **Baseline edge from revisions.** Revisions to the station series favour the baseline (G1).
- **Low base rates.** Alert Level 1 is rare outside El Niño years at some stations. Intervals may be wide, and H1
  may be Inconclusive.
- **Primary sample length.** It covers about 7.3 years (2019-2026), including the 2023-25 global event. Results may
  not carry over to other periods.
- **A possible product change.** If CFSv2 is replaced during the sample, this is detected from file metadata and
  reported. Neither the product nor the period is changed after the plan.
