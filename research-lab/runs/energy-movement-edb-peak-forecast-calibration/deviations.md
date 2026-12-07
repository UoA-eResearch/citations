# Deviations from plan.md

## D1 (2026-12-05 14:36 NZDT; before any demand value was read; from field names and row counts only)

1. **Boundary-change flag.** The plan's "9e total ICP count" does not exist as one field. 9e "Connections total"
   counts new connections in the year, and Schedule 8 splits ICPs by price component. The flag instead uses a
   year-on-year change of more than 25% in 9e(ii) "Total energy delivered to ICPs". This is an energy value, used
   only as a structural flag.
2. **Which 9e row.** 9e repeats maximum coincident system demand for sub-networks of some EDBs (for example
   Aurora: All, Dunedin, Central Otago). The `network = 'All'` row is used. If an EDB-year has no 'All' row but
   exactly one row, that row is used. Otherwise the year is ambiguous and dropped (counted).
3. **The prospective freeze (S8) cannot include 2025-26 substations.** Those vintages use the 2024 targeted-review
   fields, which have no "utilisation +5 years", so no implied +5-year peak can be formed. S8 freezes 12c for
   2022-2026 and the 12b implied peaks for 2022-2024 only.
4. **Synthetic check** (`code/synthetic_checks.py`). The EDB-clustered bootstrap covers the true pooled median in
   92.7% of 300 worlds, and the true difference of medians in 93% of 200. That is slightly below nominal with 29
   clusters, so read the CIs as slightly narrow.
5. **Duplicated 12b rows.** Where a substation field repeats within an EDB-vintage, the first row is kept and the
   rest are counted.
6. **Names that collide after normalisation** within an EDB-vintage are treated as ambiguous and left unmatched
   (counted).
7. **Environment.** pyproj was added for converting the substation layer from NZTM to WGS84 (S5 centroids). The
   venv was built with `uv`.

## D2 (2026-12-05 14:35-14:45 NZDT; code fixes)

1. **Before any result.** `build_pairs.py` stopped at the 12b query with a DuckDB parse error: a column alias
   (`name`) lacked `AS`. `AS` was added to both aliases in that query and nothing else changed. The network section
   had loaded into memory, but nothing was printed or written before the crash.
2. **After the results; gate code only.** `gates.py` combined pyarrow masks with `&`, which ChunkedArrays do not
   support. They are now combined with `pyarrow.compute.and_kleene`. The hand traces themselves are unchanged.
3. **Reporting note.** At h = 5 the target year is always the plan year plus 5, so the S3 "by target year" medians
   repeat the "by vintage" medians shifted by five years. The report shows them once.
4. **Boundary flag.** It flagged no pair: no EDB's delivered energy changed by more than 25% from one year to the
   next. All three H1 drops are 12c forecasts recorded as 0 (Unison vintages 2013 and 2014, The Power Company 2019).

## D3 (2026-12-05 14:40-14:48 NZDT; AFTER the confirmatory results; exploratory, no verdict changes)

`code/explore_checks.py` → `results/tables/explore_checks.json`.

- **E1. H2 and H3 without targets 2025-2026.** In those years the realised value is the 2024-review field "Current
  peak load", defined as the peak "forecasted for the current year". This definition had been read before the plan,
  but its consequence was not handled there.
- **E2. H3 within the S6 subset (firm capacity unchanged) and the S7 subset (no new substation in the EDB window).**
  These are where load moved to new assets is a less likely explanation.
- **E3. Median r by forecast utilisation (+5) band, and H3 within utilisation below and at or above 100%.** The
  constraint flag mostly means forecast load above firm capacity, so a selection effect on the forecast's own error
  (regression to the mean) predicts a gap even with unbiased forecasts.
- **E4. Network r at h = 1-4, vintages 2013-2021 against 2022-2025.** Prompted by the S8 medians.
- **E5. 98.5% intervals for H1-H3.** The synthetic check found about 93% coverage. No verdict changes at 98.5%:
  H1 upper 0.0449 < 0.0488, H2 upper 0.0754 < 0.0770, H3 lower 0.0205 > 0.
- **E6. Firm-capacity drop split.** 1,742 zero (single-transformer, "N" security substations) and 90 missing.
- **E7. The same target year forecast by successive vintages (2024, 2025, 2026).** Added after E4 was seen, to tell
  a shared target-year shock from a change between plan vintages.

## D4 (2026-12-07 07:13 NZDT; after the results, before the independent review; wording only, no verdict changes)

G5 was extended to "Key results" and "What this does and does not show", because both earlier reviews in this lab
found disputed sentences outside the default sections. Every number in those sections was checked against
`results/tables/report_numbers.json`, `coverage_build.json`, `edb_centroids.json` and `data/network_pairs.csv`.
Two sentences changed:
1. **S2.** "The bias appears by two years ahead" understated it. One year ahead it is already 1.4% (0.6 to 2.3), and
   by two years ahead it is 2.7%. Reworded.
2. **Excluded substations.** "About 29% of matched pairs were single-transformer sites with no firm capacity +5" is
   now exact: 1,832 of 6,317, with a zero (1,742) or missing (90) firm capacity +5. A zero usually marks a
   single-transformer site.

Confirmed in the same pass:
- Buller's realised peaks (9.7 to 11.5 MW for 2013-2025, 7.66 MW for 2026), and that it enters H1 once (plan 2021);
- 27 of 29 distributors have a weather centroid;
- the S4 extremes, the E2, E3, E4 and E7 figures, and the S9 magnitudes.
3. **H3 scope heading.** "The H3 gap is mostly mechanical, or at least cannot be told apart from mechanics"
   claimed more than the study measured. The verdict block says the size of the mechanical part was not estimated,
   and below 100% utilisation the gap is still 4.7 points (1.7 to 8.0). It now reads "The H3 gap cannot be told
   apart from mechanics". Also "exactly this pattern" became "this kind of pattern".

## D5 (2026-12-08 03:19 NZDT; after the results and after the independent review; a re-run and new sensitivities, no verdict changes)

The independent review (Claude Opus 5.5, `review/review.md`, 2026-12-08) asked for one re-run and several
sensitivities. The first-version outputs are kept in `results/v1_before_D5/` (tables, coverage, the freeze and its
seal) and `data/v1_before_D5/` (the pair files, git-ignored).

1. **Powerco's 12c forecasts for plan years 2017, 2018 and 2024 were dropped (fixed; re-run).** `build_pairs.py`
   kept only rows described exactly as "Maximum coincident system demand". Powerco stores its 2017 plan as
   "Maximum coincident system demand [MW]" and its 2018 and 2024 plans as "Sch 12c Maximum coincident system demand
   [MW]" (6 rows each; no standard row exists for those plan years). The plan's note that Powerco "has 11 vintages"
   missing misread this: the vintages are present under other names. The filter now accepts all three descriptions
   (`build_pairs.py` and the hand-trace reader in `gates.py`), and every script downstream was re-run.
   - **Coverage.** H1 now attempts 261 pairs (29 × 9), not 259; 258 are usable.
   - **H1.** n 258, median log ratio 0.0254 (95% interval 0.0104 to 0.0391), still 2.6%; Refuted, unchanged.
   - **H2 and H3** are unchanged (12b is unaffected).
   - **Secondaries and exploratory results** that use 12c moved slightly (S2, S3, S5, E4, E5, E7); the report quotes
     the new values. S5's slope moved from 0.6 to 1.4 log points per 100 heating degree days (interval −0.9 to 4.8).
   - **The prospective freeze was re-sealed.** It now includes Powerco's 2024 plan: 3,102 rows, sha256
     f852823610d5ae4429ca627d22ad0c2629d31d6087390e43dfe96bc6e2a9a550 (first version 3,096 rows, dcf43ff4...e34e59c,
     kept in `results/v1_before_D5/`). Re-freezing is harmless: no target year from 2027 on has been disclosed, and
     the forecasts are already public.
   - **G3.** The hand-trace sample is drawn at random from the H1 rows, so one of the three network traces changed
     (Firstlight Network became Electra); it was re-read from the raw file and matches exactly.
2. **New checks** (`code/review_checks.py` -> `results/tables/review_checks.json`; exploratory, computed with the
   study's own code, no verdict depends on them):
   - H3 leaving out one distributor at a time: 0.0496 to 0.0537. Leaving out Orion NZ (0.0499) or WEL Networks
     (0.0496) puts the point estimate below the 0.05 bar.
   - The "utilisation +5 above 3 is a percentage" rule (plan section 4): 114 values were converted. 62 of them (Powerco
     60, Vector 2; 56 at flagged substations) give an implied forecast closer to the substation's own current peak if
     read as proportions; the comparison uses no realised value. Read that way, H2 is 0.0606 (0.0431 to 0.0739; n
     4,382) and H3 0.0528 (0.0303 to 0.0708). 61 of the 103 "entry errors" disappear, so most entry errors were made
     by the rule, not by the distributors. S1 including entry errors becomes 0.0606 (H2) and 0.0527 (H3).
   - Fuzzy matches decided by a tied score (a name with another candidate at the same score; flagged mechanically in
     `build_pairs.py`, matches unchanged): 25 of the 335 fuzzy rows, 14 of them in H2. Without them, H2 is 0.0594
     and H3 0.0507.
   - Realised peaks that repeat the same substation's figure in the previous year's disclosure: 591 of the 4,321 H2
     pairs (13.7%; 24.7% for target year 2023). Without them, H2 is 0.0576 and H3 0.0535.
   - The utilisation +5 denominator: for 443 pairs where firm capacity +5 exceeds current firm capacity by more than
     20%, the implied five-year growth in peak is +0.080 (log) with firm capacity +5 as denominator, and −0.395 with
     current capacity, against +0.053 where capacity is unchanged. The +5 reading is closer for 18 of 23
     distributors. With current capacity everywhere, H2 would be 0.036.
   - Base-year network peaks: the sum of the 29 distributors' 9e peaks is 6,733 MW (2021), 7,004 (2022), 6,808
     (2023), 7,069 (2024), 6,902 (2025) and 6,928 (2026). Plans of 2022 and 2024 were written after the two highest
     peaks in the series.
3. **The reviewer's fuzzy-match audit (G4).** The reviewer judged all 335 fuzzy rows by hand: 33 wrong (9.9%; mostly
   a whole substation matched to part of it after a split, because token-set ratio scores a subset name 100 against
   every superset) and 9 doubtful. 23 of the wrong rows are in H2; without them the reviewer finds H2 0.0600 and H3
   0.0512. This is the reviewer's judgement, reported as such; the mechanical tie flag in item 2 is the study's own.
4. **Wording.** H3 is now described as Supported by the preregistered rule but only just (0.0519 against 0.05); "the
   narrowest call in the study" (said of H2) is removed; the exploratory recent-plan finding leaves the title; Table 3
   gains the 2024 target row; "rules out a single cold or warm year" now covers the target year only; the Figure 3 and
   Figure 4 captions were aligned with D4 and with the 2024 row; S1 is relabelled; S7's interval reaching the 8% bar is
   stated; the stale-repeat and denominator results are added; "about 480 usable pairs per plan year" now says
   substation pairs; `norm_name` also drops "zs" (not listed in the plan; harmless).
5. **D2.1 timing.** The crashing run (DuckDB alias error) came before the code commit 57b2e323 (14:36:14); the
   committed code lacks the `AS` fix, which was made immediately after; the outputs are stamped 14:36:41. The crash
   printed nothing, so no result was seen before the fix.

## D6 (2026-12-08 08:04 NZDT; after the confirmation pass; wording only, no number or verdict changes)

The confirmation pass (Claude Opus 5.5, same reviewer resumed, 2026-12-08 07:58) recommended publishing. Its
remaining points, applied:
1. The report's review line now states the confirmation result.
2. `results/plausibility.md`: a repeated "(258 after D5)" removed; the network entry-error count reads "0 of 258"
   (it said 261, the pre-D5 denominator).
3. At publication, the lead's headline and verdict note keep H3 as "Supported, only just" and the 2022-2024
   overshoot labelled exploratory.
