# Do New Zealand's lines companies over-forecast peak demand? Five-year network forecasts ran a median 2.6% high and substation forecasts 6.2% high, both below the bars set in advance; in an exploratory check, plans written in 2022-2024 overshot more

*New Zealand's 29 electricity distributors ("lines companies") publish forecasts of their networks' peak demand every
year, in asset management plans that set out the network investment they intend. This study checks a decade of those
forecasts against the peaks the same companies later disclosed as realised. It covers whole networks and their zone
substations (about 480 usable forecast-outcome pairs per plan year), all from the Commerce Commission's open information disclosure data. The plan was
committed before any demand value was read, and the analysis code before it ran.*

**Verdict: H1 Refuted.**

- **The hypothesis.** In plans of 2013-2021, five-year-ahead forecasts of network peak demand exceed the realised peak
  by a median of at least 5%, with a 95% interval excluding zero.
- **The result.** The median over-forecast is **2.6%** (95% interval 1.0% to 4.0%; log ratio 0.0256, interval
  0.0104 to 0.0397), across 256 forecast-outcome pairs from 29 distributors.
- **Why Refuted.** The whole interval lies below the 5% bar (log 0.0488), so the rule set in advance says Refuted.
  Forecasts did run high on average, by less than predicted: 64% of pairs over-forecast.

**H2 Refuted.**

- **The hypothesis.** The implied five-year zone-substation forecast (utilisation +5 × firm capacity +5) exceeds the
  peak reported five years later by a median of at least 8%.
- **The result.** The median is **6.2%** (4.4% to 7.5%; log 0.0600, interval 0.0429 to 0.0727) over 4,321 matched
  pairs. 96.6% of substations were matched to the plan five years later.
- **Why Refuted.** The interval's upper end lies below the 8% bar (log 0.0770). This is the narrowest call in the
  study: a wider 98.5% interval (exploratory, D3) still ends at log 0.0754.

**H3 Supported.**

- **The hypothesis.** The over-forecast is at least 5 points larger at substations the distributor flagged as
  capacity-constrained within five years.
- **The result.** The median over-forecast is 10.8% at flagged substations and 5.2% at unflagged ones: a gap of
  **5.2 log points** (95% interval 3.0 to 7.0).
- **Caution.** The flag mostly marks substations whose own forecast exceeds their firm capacity. Some gap of this kind is
  expected even if forecasts were merely noisy (regression to the mean); the study did not estimate how large. In
  exploratory checks (D3) the gap is 4.7 points where firm capacity was unchanged, and 3.4 points (interval −2.0 to
  6.9) where the distributor added no new substation (Figure 3, and *What this does and does not show*).

**Exploratory: plans written in 2022-2025 overshot more** (D3, after the results).

- At one to four years ahead, their median over-forecast was **4.1% to 8.8%**, against 0.7% to 2.1% for plans of
  2013-2021 at the same horizons.
- For the same target year, the plans of 2022-2024 forecast higher than those of 2020-2021. The 2026 peak was over-forecast by 3.1% in the 2021
  plan, but by 8.1%, 10.0% and 9.5% in the plans of 2022, 2023 and 2024.
- The network forecasts in every plan from 2022 to 2026, and the substation forecasts from 2022-2024, are frozen and
  hashed, so they can be scored as each year's figures
  arrive (S8).

## In plain terms

New Zealand's 29 lines companies publish plans, usually every year, that forecast the highest load their networks
will have to carry over the next few years. Those forecasts are part of the case for building new substations and lines.
We found no published check of whether they come true.

We took every plan from 2013 to 2021 and compared each forecast of the peak five years ahead with the peak the same
company later reported. Before looking, we set two bars. Network-wide forecasts should prove at least 5% too high on
average. Forecasts for individual substations, the local hubs that step voltage down for a town or suburb, should prove
at least 8% too high.

Forecasts did run high, but by less than that:
- forecasts for whole networks were about 2.6% above what happened;
- forecasts for substations were about 6.2% above what happened.

Both are above zero by more than chance would explain, but below the bars, so the study counts both predictions as wrong. One effect also passed
its bar: forecasts for substations the companies said would run out of spare capacity overshot about 5 points more than
the rest. Part of that may be expected anyway: a forecast that happens to come out high is the one most likely to raise
a capacity warning.

One pattern we did not test for stands out. Plans written in 2022-2024 overshot the 2025 and 2026 peaks by about 7-10%. Plans written a year or two earlier had overshot
the same peaks by 1-3%. We have locked in today's forecasts so the next five years can test this.

This does not show that the companies forecast badly on purpose: the rules don't say whether a forecast should be a
best guess or a cautious planning figure.

## Data and definitions

**Source.** The Commerce Commission's consolidated EDB information disclosure data, release of 1 September 2026
(2,701,173 rows; sha256 in `results/raw_sha256.txt`).

**Years.** A disclosure year ends on 31 March. In a plan's forecast schedules, the "current year" is the disclosure
year in which the plan was prepared [A3]. A forecast for "current year + h" from the plan of year v is scored against
the value disclosed for year v + h.

**Network level.** The forecast is Schedule 12c(ii) "Maximum coincident system demand". The realised value is the
same quantity in Schedule 9e(ii) [A1]. Both measure the network's coincident peak: GXP demand plus distributed
generation at HV and above, in MW [A2].
- Where a distributor reports several sub-networks, 9e's row for the whole network ("All") is used (D1.2).
- A sanity check follows from the year alignment. At h = 0 the median over-forecast is exactly 0, and half of the
  pairs are within 1% (median absolute log ratio 0.0099). A plan's current-year figure is usually the peak that has
  already happened that winter.

**Substation level.** The forecast is utilisation +5 × firm capacity +5 from Schedule 12b(i) in plan year v [A6].
The realised value is "Current Peak Load", the measured peak in the disclosure year [A5], at the same substation in
the plan of year v + 5.
- **Target years 2025-2026.** The 2024 targeted review renamed this field "Current peak load" and defined it as the
  peak load "forecasted for the current year" [A4]. Excluding those two target years leaves H2 at 5.9% and H3 at
  5.7 points (E1).
- **Matching.** Substations were matched across plan years by normalised name within each distributor: 5,982 exact
  and 335 fuzzy matches (token-set ratio ≥ 90, one-to-one). 221 substations were unmatched.
- **Exclusions.** Pairs were dropped where firm capacity +5 was zero or missing (1,742 zero, 90 missing; these are
  mostly single-transformer sites), where a value was missing or not positive (61), or where the forecast was more
  than three times, or less than a third of, the outcome (103 entry errors, kept in S1).

**Statistic.** The pooled median of ln(forecast ÷ realised), reported as a percentage, e^r − 1. The 95% intervals come
from a bootstrap that resamples whole distributors (2,000 resamples, seed 20261205).
- **Synthetic check** (D1.4). With 29 clusters, the interval covered the true value in 93% of simulated worlds, so it
  is slightly narrow.
- **Robustness of the verdicts.** None changes with 98.5% intervals (E5): H1 upper end log 0.0449, H2 upper 0.0754,
  H3 lower 0.0205.

## Key results

**Table 1. Confirmatory results (plans of 2013-2021, five years ahead).**

| | Pairs (distributors) | Median over-forecast | 95% interval | Bar | Verdict |
|---|---|---|---|---|---|
| H1 network peak | 256 (29) | 2.6% | 1.0% to 4.0% | ≥ 5% | Refuted |
| H2 zone-substation peak | 4,321 (28) | 6.2% | 4.4% to 7.5% | ≥ 8% | Refuted |
| H3 flagged minus unflagged substations | 793 vs 3,521 (28) | 5.2 points | 3.0 to 7.0 | ≥ 5 points | Supported |

**Magnitude beside pattern (S9).**
- **Network.** The typical miss in either direction is 5.2% (median absolute log ratio), and 30% of pairs miss by
  more than 10%.
- **Substations.** The typical miss is 12.2%, and 56% of pairs miss by more than 10%.

So a single substation forecast is a rough guide at best. The bias in the medians is small next to the scatter around
them.

**Table 2. Secondary analyses (preregistered).**

| | Median over-forecast | 95% interval | Pairs |
|---|---|---|---|
| S1 H2 including entry errors | 5.9% | 4.3% to 7.1% | 4,424 |
| S2 network, 1 year ahead | 1.4% | 0.6% to 2.3% | 372 |
| S2 network, 2 years ahead | 2.7% | 1.5% to 3.8% | 342 |
| S2 network, 3 years ahead | 2.4% | 1.4% to 3.9% | 314 |
| S2 network, 4 years ahead | 2.0% | 0.7% to 3.9% | 285 |
| S3 H1 without target years 2020-2021 | 2.7% | 1.3% to 4.6% | 198 |
| S5 H1 intercept after winter heating-degree-day adjustment | 2.9% | 1.5% to 5.2% | 238 |
| S6 H2 where firm capacity +5 equals current firm capacity | 5.6% | 4.2% to 7.1% | 3,502 |
| S7 H2 without distributor windows that gained a new substation | 5.7% | 3.8% to 8.1% | 1,047 |

Notes on the secondaries:
- **S2 (horizon).** The bias is already present one year ahead (1.4%), reaches about its five-year size by two
  years ahead (2.7%) and grows little after that (Figure 1).
- **S3 (plan year).** At five years ahead, the median by plan year ranges from −1.1% (2017) to 3.6% (2019); 8 of the
  9 plan years are positive.
- **S4 (distributors).**
  - 20 distributors over-forecast on median and 9 under-forecast (sign test p = 0.06; Figure 2).
  - The largest medians run from Counties Energy (+15.9%) to Scanpower (−14.6%). Each rests on at most nine pairs.
- **S5 (weather).** Colder winters did not detectably lower the ratio: 0.6 log points per 100 heating degree days,
  interval −1.0 to 4.7. The adjustment leaves the bias where it was.
- **S6 (capacity).** The definition of utilisation +5 does not say whether its denominator is current or future firm
  capacity [A6]. Where the two are equal, the result barely moves.

**Exploratory checks (D3, after the results; no verdict depends on them).**

- **E3, the H3 gap and forecast utilisation (Figure 3).**
  - The over-forecast rises steadily with the forecast's own utilisation: −0.6% where the forecast was under half of
    firm capacity, 12.8% where it was over 120%.
  - Within substations forecast at or above 100% of firm capacity, flagged and unflagged substations differ by only
    2.1 points (−3.6 to 9.2).
  - Below 100%, they differ by 4.7 points (1.7 to 8.0).
- **E2, H3 where load transfers are less likely.**
  - Where firm capacity stayed the same, the gap is 4.7 points (1.5 to 7.4).
  - In distributor windows with no new substation, it is 3.4 points (−2.0 to 6.9), from only 191 flagged pairs.
- **E4 and E7, recent plans (Figures 1 and 4).**

**Table 3. Network over-forecast by plan era (E4).**

| Years ahead | Plans 2013-2021 | Plans 2022-2025 (pairs) |
|---|---|---|
| 1 | 0.7% (−0.2% to 1.4%) | 4.1% (2.3% to 6.1%) (115) |
| 2 | 2.1% (0.2% to 3.2%) | 7.4% (4.5% to 9.4%) (86) |
| 3 | 1.7% (0.0% to 3.0%) | 8.8% (3.8% to 11.7%) (58) |
| 4 | 1.5% (0.2% to 3.6%) | 8.1% (4.1% to 11.9%) (29) |

Holding the target year fixed (E7) rules out a single cold or warm year as the explanation:

| Plan year | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Over-forecast of the 2025 peak | 0.9% | 7.0% | 9.4% | 6.7% | — |
| Over-forecast of the 2026 peak | 3.1% | 8.1% | 10.0% | 9.5% | 4.1% |

## What this does and does not show

- **Over-forecast is not the same as error.**
  - Directors certify that the forecasts rest on "objective and reasonable assumptions" [A8].
  - Plans must say how far uncertain large projects are built into the forecasts [A7].
  - The determination does not say whether a forecast is an expected value or a prudent planning figure [A8].
  - A planner who deliberately plans for a cold winter or a large new connection would produce this kind of
    pattern,
    so the excess may be by design.
- **The H3 gap cannot be told apart from mechanics.**
  - Substations are flagged largely because their forecast exceeds firm capacity. Any forecast that came out high by
    chance is more likely to be flagged and then to fall back (Figure 3).
  - A flagged substation is also where a distributor is most likely to shift load to a neighbour or a new site. Either
    way the realised peak falls without the forecast having been wrong about local demand.
  - The gap narrows where those routes are less likely (E2, E3).
  - The study cannot separate selection, intervention and deliberate inflation.
- **The recent-plan overshoot is descriptive.**
  - It rests on target years 2023-2026 and on few pairs at three and four years ahead.
  - Its cause is not identified: electrification assumptions, delayed large connections or an economic slowdown that
    plans of 2022-2024 did not foresee would all fit.
  - The frozen forecasts (S8) let the next five years test it.
- **The substation results describe substations with firm capacity.** About 29% of matched pairs (1,832 of 6,317) had a firm
  capacity +5 of zero (1,742) or missing (90); a zero usually marks a single-transformer site. They were excluded,
  because the implied forecast is undefined there.
- **Realised values are the distributors' own disclosures, which this study cannot audit.**
  - One value looks odd: Buller Electricity reports 7.66 MW for 2026, against 9.7-11.5 MW in every earlier year.
  - It enters H1 once and cannot move a median of 256 pairs by more than one rank.
- **Two distributors have no weather centroid,** so S5 covers 27 of 29. Scanpower has no usable substation pairs.

## Deviations (full list in [deviations.md](deviations.md))

- **D1, before any value was read.**
  - The boundary-change flag uses year-on-year jumps in delivered energy, because no total-ICP field exists. It
    flagged no pair.
  - 9e's whole-network row is used.
  - The prospective freeze covers 12b only to 2024, because the 2025-26 fields have no utilisation +5.
  - Records the synthetic coverage check.
- **D2, code fixes.**
  - A DuckDB alias error crashed the build before any output was written.
  - A pyarrow mask error in the gate script was fixed after the results.
- **D3, after the results.** The exploratory checks E1-E7 above, all labelled as such. E7 was added after E4 was
  seen.

## Gates

- **G1, preregistration.**
  - `plan.md` was committed at 643e4e2c, before any demand value was read.
  - The code, the synthetic check and the expected ranges were committed at 57b2e323, before the code ran.
  - Only field names, row counts, year ranges, EDB names and the constraint vocabulary had been seen.
- **G2, coverage.** `results/tables/coverage.json` accounts for every stage, including each drop reason.
- **G3, plausibility.** `results/plausibility.md` holds:
  - the expected ranges, written before the run;
  - the observed values, with two exceedances explained;
  - six hand traces re-read from the raw parquet with a different reader, all exact;
  - invariants.
- **G4, error audit.**
  - No classifier is involved.
  - The 335 fuzzy substation matches are listed with both names in `results/tables/fuzzy_matches.csv` for review.
- **G5, overclaim check.** `review/overclaim_check.md`.
- **G6, attributions.** `results/attribution_ledger.csv`: 10 claims, checked against the determinations and the
  datasets; quotes are kept in the git-ignored `data/attribution_quotes/`.
- **G7, blind labelling.** Not applicable: nothing was labelled.

## How to reproduce

```
cd research-lab/runs/energy-movement-edb-peak-forecast-calibration
uv venv venv && VIRTUAL_ENV=$PWD/venv uv pip install -r code/requirements.txt
# data/raw/: EDB_ID_Full.parquet (EDB_ID_Full_2026-09-01 from the Commission's "information disclosed by electricity
#   distributors" page; file names change with each release) and zone_substations_2026.gpkg; check results/raw_sha256.txt
venv/bin/python -I code/synthetic_checks.py
venv/bin/python -I code/build_pairs.py      # pairs, coverage, fuzzy-match list, prospective freeze
venv/bin/python -I code/weather.py          # S5 centroids and winter HDD (Open-Meteo, 27 requests)
venv/bin/python -I code/analyse.py          # H1-H3, S1-S9 -> results/tables/analysis.json
venv/bin/python -I code/gates.py            # G2 coverage, G3 hand traces and invariants
venv/bin/python -I code/explore_checks.py   # E1-E7 (exploratory)
venv/bin/python -I code/figures.py && python3 -I code/numbers.py
venv/bin/python -I code/build_report_html.py
```

**Scoring the frozen forecasts.** `results/tables/prospective_frozen.csv` holds 3,096 rows, sha256
`dcf43ff4…e34e59c`; the full hash is in `prospective_seal.json`. It covers:
- every 12c forecast from plans of 2022-2026;
- the implied five-year substation forecasts from plans of 2022-2024.

Each forecast can be scored against the 9e and 12b values disclosed for its target year, to 2031.

## References

- [A1] Commerce Commission. EDB information disclosure data, consolidated, release of 1 September 2026.
  https://www.comcom.govt.nz/assets/file/0035/366299/EDB_ID_Full_2026-09-01.parquet
- [A2]-[A4], [A7], [A8] Commerce Commission. Electricity Distribution Information Disclosure Determination 2012,
  consolidated 13 August 2026: definitions of maximum coincident system demand, current year, current peak load and
  peak load; Attachment A clause 11.8.2; Schedule 17 director certificate.
  https://www.comcom.govt.nz/assets/Uploads/Electricity-Distribution-Information-Disclosure-Determination-2012-consolidated-13-August-2026.pdf
- [A5], [A6] Commerce Commission. Electricity Distribution Information Disclosure Determination 2012, consolidated
  9 December 2021: definitions of Current Peak Load, Installed Firm Capacity +5 years and Utilisation of Installed Firm
  Capacity +5yrs %.
  https://www.comcom.govt.nz/assets/pdf_file/0024/272931/Electricity-Distribution-Information-Disclosure-Determination-2012-Consolidated-version-9-December-2021.pdf
- [A9] Commerce Commission. EDB zone-substation geospatial layer, 2026.
  https://www.comcom.govt.nz/assets/EDB_ID_zone_substations_geospatial_2026.09.1.gpkg
- [A10] Open-Meteo historical weather API (ERA5 reanalysis). https://archive-api.open-meteo.com/v1/archive

![Figure 1](results/figures/fig1_horizon_profile.png)

*Figure 1. How far network peak-demand forecasts overshot, by years ahead. Medians over distributors and plan years,
with 95% intervals from a bootstrap that resamples distributors. Blue: plans of 2013-2021; orange: plans of 2022-2025
(exploratory, target years 2023-2026 only). Dashed line: the 5% bar for H1.*

![Figure 2](results/figures/fig2_per_edb.png)

*Figure 2. Each distributor's median over-forecast of its network peak five years ahead, plans of 2013-2021. 20
over-forecast and 9 under-forecast (sign test p = 0.06).*

![Figure 3](results/figures/fig3_util5_band.png)

*Figure 3. Substation over-forecast by forecast utilisation +5, with the share of substations flagged as constrained
under each bar. Exploratory (D3).*

![Figure 4](results/figures/fig4_same_target.png)

*Figure 4. The same year's peak, as forecast by successive plans. Exploratory (D3).*
