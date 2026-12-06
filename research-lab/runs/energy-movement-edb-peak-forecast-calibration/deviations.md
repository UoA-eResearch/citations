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
