# Plan (preregistration): do New Zealand's lines companies over-forecast peak demand?

Lead: `energy-movement-edb-peak-forecast-calibration`. Written 2026-12-05 (NZDT). Committed before any forecast or
realised demand value in the Commerce Commission data was read, and before the analysis code exists.

## What had been seen before this plan

- **The scout's notes** (leads.json): row counts per schedule, the field names and NZIER's comparison against
  Transpower's forecasts. No accuracy figures.
- **Me** (2026-12-05):
  - **Novelty searches** (web and OpenAlex). No ex-post accuracy check of NZ distributors' peak forecasts was found.
    Some asset management plans (AMPs) say qualitatively that recent peaks came in below forecast: Top Energy
    2024, and a short-term decline at Powerco in 2025.
  - **From the consolidated parquet (`EDB_ID_Full_2026-09-01`, sha256 in `results/raw_sha256.txt`), structure only:**
    - the schema;
    - schedule names;
    - section, category and description names, with row counts and year ranges per field;
    - the 29 EDB names and their 12c vintage counts (14 each, except Powerco 11 and Nelson Electricity 13, to 2025);
    - the distinct text options of the 12b constraint-cause field;
    - one substation name, printed as part of a field listing.

    **No numeric value from 9e, 12b or 12c was printed or summarised.**
  - **The ID determination**, consolidated in December 2021 and in August 2026: the definitions of current year,
    disclosure year, maximum coincident system demand, current peak load, installed firm capacity (+5 years),
    utilisation (+5 years), the constraint-cause options, and AMP clause 11.8 on demand forecasts.

## 0. Data and definitions

- **Source.** The Commerce Commission consolidated EDB information disclosure parquet, in long format: `edb`,
  `disc_yr`, `schedule`, `section`, `category`, `sub_category`, `description`, `fcast_yr`, `value`, `text_input`.
- **Years.** A disclosure year (DY) ends on 31 March. For an AMP vintage v (`disc_yr` = v in 12b and 12c), the
  "current year" CY is the disclosure year in which the AMP was prepared, DY v. Horizon h means CY+h
  (`fcast_yr` − `disc_yr`).

**Network level (H1).**
- **Forecast** F(e, v, h): 12c(ii), category "Maximum coincident system demand (MW)", description "Maximum coincident
  system demand", for EDB e, vintage v and horizon h.
- **Realised** A(e, y): 9e(ii), category "Maximum coincident system demand", description "Maximum coincident system
  demand", for disclosure year y.
- **Pairs.** Each pair is (e, v, h) with target y = v + h, so A(e, v+h) must be disclosed (y ≤ 2026). The primary set
  is h = 5 and v = 2013-2021.
- **Error.** The log ratio r = ln(F / A). Positive means over-forecast.

**Substation level (H2, H3).**
- **Forecast.** For each zone substation s of EDB e in vintage v (2013-2021, using the pre-2025 field names), the
  implied +5-year peak load P̂(s, v) = "Utilisation of Installed Firm Capacity +5 years %" × "Installed Firm Capacity
  +5 years (MVA)".
- **Realised.** P(s, v+5) = "Current Peak Load (MVA)" for target vintages 2018-2024, or "Current peak load (MVA)" for
  2025-2026, at the same substation in vintage v+5.
- **Error.** r = ln(P̂ / P).
- **Utilisation units.** Utilisation is stored as a proportion. A value above 3 is read as a percentage and divided
  by 100. Such conversions are counted in coverage.
- **Matching substations across vintages,** within the same EDB:
  1. Normalise the name: lower-case; strip punctuation and the words "zone", "substation", "zone substation" and
     "sub"; expand st→street, rd→road, ave→avenue, mt→mount, nth→north, sth→south; collapse whitespace.
  2. Match exact normalised names.
  3. Pair the remaining names one-to-one, greedily, by rapidfuzz `token_set_ratio` ≥ 90 within the EDB.

  The match rate is reported. Names are the only matching input, so no value informs the match.

**Constraint flag (H3)**, from "Installed Firm Capacity Constraint +5 years (cause)" in vintage v.
- **Constrained:** any value naming a cause (transformer, subtransmission, ancillary, Transpower, other, or a
  combination).
- **Unconstrained:** "No constraint within +5 years".
- **Unknown:** blank, "0" or "[Select one]". These are excluded from H3 and counted.

**Exclusions** (each counted in coverage).
- The forecast or realised value is missing or ≤ 0.
- |r| > ln 3, read as a probable entry error. Primary analyses exclude these; sensitivity S1 includes them.
- *Network level:* pairs whose window [v, v+h] contains a year-on-year change of more than 25% in the EDB's 9e total
  ICP count, read as a boundary change.
- *Substation level:* firm capacity +5 = 0 (no firm capacity, so the implied peak is undefined).

## 1. Hypotheses and decision rules

Every statistic is the median of r over all eligible pairs, pooled. CIs come from a bootstrap that resamples EDBs,
clustered, with replacement (2,000 resamples, seed 20261205, percentile interval).

**H1 (network; scouted).** For h = 5 and vintages 2013-2021, the median r ≥ ln 1.05 = 0.0488, and the 95% CI
excludes zero.
- **Supported** if median ≥ 0.0488 and the CI lower bound > 0.
- **Refuted** if the CI upper bound < 0.0488.
- **Inconclusive** otherwise.

**H2 (substation; scouted).** For vintages 2013-2021, the median r ≥ ln 1.08 = 0.0770, and the CI lower bound > 0.
- **Supported** if both hold.
- **Refuted** if the CI upper bound < 0.0770.
- **Inconclusive** otherwise.

**H3 (substation; scouted).** The median r at constrained substations minus the median r at unconstrained ones is at
least 0.05 (about 5 percentage points).
- **Supported** if the difference ≥ 0.05 and the CI lower bound > 0.
- **Refuted** if the CI upper bound < 0.05.
- **Inconclusive** otherwise.
- The bootstrap resamples EDBs, and both medians are recomputed in each resample.

## 2. Secondary analyses (reported, not confirmatory)

- **S1, entry errors.** H1 and H2 including |r| > ln 3.
- **S2, horizon profile.** The network median r for h = 0 to 5, each over all vintages with a realised target (h = 0
  is a nowcast and should sit near zero).
- **S3, by vintage and target year.** Medians of r by vintage, and by target year (weather and COVID-era years).
  Also H1 excluding target years 2020 and 2021.
- **S4, per-EDB.** Each EDB's median network r at h = 5. Count how many EDBs over-forecast against how many
  under-forecast, with a sign test.
- **S5, weather.**
  - Each EDB's centroid is the mean coordinate of its zone substations in the Commission's 2026 geospatial layer.
  - Winter (June-August) heating degree days (base 18 °C) come from Open-Meteo ERA5 daily mean temperature for
    target years 2013-2026.
  - The network r is regressed on the target year's HDD anomaly (against the 2013-2026 mean at that centroid).
  - The intercept is reported as an HDD-normalised median-equivalent; the regression uses least absolute
    deviations (median regression).
- **S6, unchanged capacity.** H2 restricted to substations where firm capacity +5 equals current firm capacity. This
  removes any ambiguity over whether utilisation +5 is measured against current or future capacity.
- **S7, transfers.** H2 excluding EDB-vintage windows in which the EDB has at least one new substation name in v+5
  with no match in v (load may have moved to a new substation).
- **S8, prospective freeze.**
  - All 12c forecasts and 12b implied +5 peaks for vintages 2022-2026 are written to
    `results/tables/prospective_frozen.csv`, with sha256 recorded in `results/tables/prospective_seal.json` and
    committed.
  - Horizons already realised (targets 2023-2026) are scored descriptively. Targets 2027-2031 are scored as each 9e
    and 12b disclosure arrives, expected each year from August 2027 to August 2031 for 9e.
- **S9, magnitude beside pattern.** The median absolute r, and the share of pairs with |r| > 10%.

## 3. Checks (G2, G3)

- **G2.** `coverage.json`: 12c vintages and pairs formed, with drop reasons; 9e years; 12b substations per vintage;
  matches (exact or fuzzy); unmatched; each exclusion.
- **G3.** `results/plausibility.md`, with expected ranges written before `analyse.py` runs (below), three hand traces
  from the raw parquet, and invariants.
  - **Expected ranges:** a network maximum demand of 10-2,000 MW per EDB (Vector largest); a substation peak of
    0.5-80 MVA; a network h = 0 median |r| below 0.05; an H1 median between −0.10 and +0.20.
  - **Invariants:** r recomputed two ways; every pair's target ≤ 2026; no pair used twice; matched substation
    pairs are one-to-one within each EDB-vintage pair.
- **Synthetic check** (`code/synthetic_checks.py`, before real data). It simulates 29 EDBs with EDB-level random
  biases and 9 vintages, plus within-EDB correlated errors, and checks that the cluster bootstrap for a pooled
  median covers the true median about 95% of the time. It also checks the H3 difference-of-medians bootstrap.

## 4. Leakage and analyst-freedom audit (G1)

- No model is trained. The freedom lies in the matching rules, the exclusions and the horizons; all are fixed here.
- Matching uses names only.
- **Not fixed by data:**
  - the ln 3 entry-error rule;
  - the 25% ICP jump rule;
  - the utilisation >3 rule.

  Each is reported with and without, where feasible: S1 for entry errors; boundary changes are counted.
- Any change is a D-entry with an NZ timestamp, marked before or after the results it touches.

## 5. Gates

- **G2, G3:** as above.
- **G4:** there is no classifier. The substation matcher is the closest thing to a validation step, so 50 fuzzy
  matches (or all, if fewer) are listed with both names in `results/tables/fuzzy_matches.csv` for the reviewer to
  judge.
- **G5, G6:** the overclaim check, and the ledger covering the definitions, NZIER, the AMP statements and the
  Commission's AMP review.
- **G7:** no labels, so it does not apply.

## 6. Interpretation guard written in advance

- The determination asks for forecasts "based on objective and reasonable assumptions" and for AMPs to say how far
  uncertain large loads are included (clause 11.8.2). It does not say whether a forecast is an expected (P50) value
  or a prudent planning value.
- A Supported H1 or H2 therefore shows that forecasts exceeded outcomes. It does not show that the excess was an
  error rather than deliberate prudence. The report must say so.

## 7. Compute and stopping rule

- A 15 MB parquet, CPU only, a few minutes. Open-Meteo: 29 requests.
- **Stopping rule:** if fewer than 60% of vintage-v substations can be matched in v+5, H2 and H3 are reported as
  Inconclusive with the match rate as the reason.
- **Target:** a reviewed report before the VM ends on 2026-12-09.
