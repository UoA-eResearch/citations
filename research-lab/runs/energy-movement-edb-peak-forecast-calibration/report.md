# Do New Zealand's lines companies over-forecast peak demand? Five-year network forecasts ran a median 2.6% high and substation forecasts 6.2% high, both below the bars set in advance

*New Zealand's 29 electricity distributors ("lines companies") publish forecasts of their networks' peak demand every
year, in asset management plans that set out the network investment they intend. This study checks a decade of those
forecasts against the peaks the same companies later disclosed as realised. It covers whole networks and their zone
substations (about 480 usable substation pairs and up to 29 network pairs per plan year), all from the Commerce Commission's open information disclosure data. The plan was
committed before any demand value was read, and the analysis code before it ran.*

**Verdict: H1 Refuted.**

- **The hypothesis.** In plans of 2013-2021, five-year-ahead forecasts of network peak demand exceed the realised peak
  by a median of at least 5%, with a 95% interval excluding zero.
- **The result.** The median over-forecast is **2.6%** (95% interval 1.0% to 4.0%; log ratio 0.0254, interval
  0.0104 to 0.0391), across 258 forecast-outcome pairs from 29 distributors. (The first version had 256: Powerco's
  plans of 2017 and 2018 were dropped by a field-name filter, fixed after the review, D5.)
- **Why Refuted.** The whole interval lies below the 5% bar (log 0.0488), so the rule set in advance says Refuted.
  Forecasts did run high on average, by less than predicted: 64% of pairs over-forecast.

**H2 Refuted.**

- **The hypothesis.** The implied five-year zone-substation forecast (utilisation +5 × firm capacity +5) exceeds the
  peak reported five years later by a median of at least 8%.
- **The result.** The median is **6.2%** (4.4% to 7.5%; log 0.0600, interval 0.0429 to 0.0727) over 4,321 matched
  pairs. 96.6% of substations were matched to the plan five years later.
- **Why Refuted.** The interval's upper end lies below the 8% bar (log 0.0770), and a wider 98.5% interval
  (exploratory, D3) still ends at log 0.0754. On the subset with no new substation in the distributor's window (S7),
  the interval reaches 8.1%, so there H2 would not be refuted.

**H3 Supported.**

- **The hypothesis.** The over-forecast is at least 5 points larger at substations the distributor flagged as
  capacity-constrained within five years.
- **The result.** The median over-forecast is 10.8% at flagged substations and 5.2% at unflagged ones: a gap of
  **5.2 log points** (95% interval 3.0 to 7.0).
- **Only just.** The rule set in advance needs the point estimate at or above 5 points and the interval above zero,
  so H3 is Supported, but by 0.19 points (5.19 against 5.00), and the interval is as consistent with a 3-point gap
  as with a 7-point one. Leaving out Orion NZ or WEL Networks, either one of 28 distributors, puts the point
  estimate just below the bar (4.99 and 4.96; D5).
- **Caution.** The flag mostly marks substations whose own forecast exceeds their firm capacity. Some gap of this kind is
  expected even if forecasts were merely noisy (regression to the mean); the study did not estimate how large. In
  exploratory checks (D3) the gap is 4.7 points where firm capacity was unchanged, and 3.4 points (interval −2.0 to
  6.9) where the distributor added no new substation (Figure 3, and *What this does and does not show*).

**Exploratory: plans written in 2022-2025 overshot more** (D3, after the results; target years 2023-2026 only).

- At one to four years ahead, their median over-forecast was **4.2% to 8.8%**, against 0.7% to 1.9% for plans of
  2013-2021 at the same horizons.
- For the same target year, the plans of 2022-2024 forecast higher than those of 2020-2021. The 2026 peak was over-forecast by 3.1% in the 2021
  plan, but by 8.1%, 10.0% and 9.2% in the plans of 2022, 2023 and 2024. For the 2024 peak the gap was smaller
  (3.4% and 4.6% for the plans of 2022 and 2023, against −0.5% for 2020 and 2021).
- The network forecasts in every plan from 2022 to 2026, and the substation forecasts from 2022-2024, are frozen and
  hashed, so they can be scored as each year's figures
  arrive (S8).

## In plain terms

New Zealand's 29 lines companies publish plans, usually every year, forecasting the highest load their networks
will carry over the next few years. Those forecasts help justify new substations and lines.
We found no published check of whether they come true.

We took every plan from 2013 to 2021 and compared each forecast of the peak five years ahead with the peak the same
company later reported. Before looking, we set two bars. Network-wide forecasts should prove at least 5% too high on
average. Forecasts for individual substations, the local hubs that step voltage down for a town or suburb, should prove
at least 8% too high.

Forecasts did run high, but by less than that:
- forecasts for whole networks were about 2.6% above what happened;
- forecasts for substations were about 6.2% above what happened.

Both are above zero by more than chance would explain, but below the bars, so both predictions count as wrong. One effect only
just passed its bar: forecasts for substations the companies said would run out of spare capacity overshot about 5
points more than the rest. Dropping either of two companies would tip it under. Part of it may be expected anyway: a
forecast that happens to come out high is the one most likely to raise a capacity warning.

One pattern we did not set out to test stands out. Plans written in 2022-2024 overshot the 2025 and 2026 peaks by
about 7-10%, where plans written a year or two earlier had overshot them by 1-3%. We have locked in today's forecasts
so the next five years can test this.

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
  and 335 fuzzy matches (token-set ratio ≥ 90, one-to-one). 221 substations were unmatched. The independent reviewer
  judged 33 of the 335 fuzzy rows wrong, mostly a whole substation matched to part of it after a split (G4, D5).
- **Exclusions.** Pairs were dropped where firm capacity +5 was zero or missing (1,742 zero, 90 missing; these are
  mostly single-transformer sites), where a value was missing or not positive (61), or where the forecast was more
  than three times, or less than a third of, the outcome (103 entry errors, kept in S1).
- **The percent rule.** Utilisation +5 values above 3 were read as percentages and divided by 100, as the plan set
  out. After the review, 62 of the 114 converted values (Powerco 60, Vector 2) turned out to read better as
  proportions, judged against each substation's own current peak with no realised value used. Converting them made
  61 of the 103 entry errors, so most entry errors come from the rule, not from the distributors (D5; Table 2b).

**Statistic.** The pooled median of ln(forecast ÷ realised), reported as a percentage, e^r − 1. The 95% intervals come
from a bootstrap that resamples whole distributors (2,000 resamples, seed 20261205).
- **Synthetic check** (D1.4). With 29 clusters, the interval covered the true value in 93% of simulated worlds, so it
  is slightly narrow.
- **Robustness of the verdicts.** None changes with 98.5% intervals (E5): H1 upper end log 0.0446, H2 upper 0.0754,
  H3 lower 0.0205.

## Key results

**Table 1. Confirmatory results (plans of 2013-2021, five years ahead).**

| | Pairs (distributors) | Median over-forecast | 95% interval | Bar | Verdict |
|---|---|---|---|---|---|
| H1 network peak | 258 (29) | 2.6% | 1.0% to 4.0% | ≥ 5% | Refuted |
| H2 zone-substation peak | 4,321 (28) | 6.2% | 4.4% to 7.5% | ≥ 8% | Refuted |
| H3 flagged minus unflagged substations | 793 vs 3,521 (28) | 5.2 points | 3.0 to 7.0 | ≥ 5 points | Supported (only just) |

**Magnitude beside pattern (S9).**
- **Network.** The typical miss in either direction is 5.1% (median absolute log ratio), and 30% of pairs miss by
  more than 10%.
- **Substations.** The typical miss is 12.2%, and 56% of pairs miss by more than 10%.

So a single substation forecast is a rough guide at best. The bias in the medians is small next to the scatter around
them.

**Table 2. Secondary analyses (preregistered).**

| | Median over-forecast | 95% interval | Pairs |
|---|---|---|---|
| S1 H2 including entry errors, as preregistered (most made by the percent rule; see Table 2b) | 5.9% | 4.3% to 7.1% | 4,424 |
| S2 network, 1 year ahead | 1.4% | 0.6% to 2.3% | 375 |
| S2 network, 2 years ahead | 2.7% | 1.4% to 3.8% | 345 |
| S2 network, 3 years ahead | 2.3% | 1.2% to 3.9% | 316 |
| S2 network, 4 years ahead | 2.0% | 0.7% to 3.8% | 287 |
| S3 H1 without target years 2020-2021 | 2.7% | 1.3% to 4.4% | 200 |
| S5 H1 intercept after winter heating-degree-day adjustment | 2.9% | 1.5% to 5.2% | 240 |
| S6 H2 where firm capacity +5 equals current firm capacity | 5.6% | 4.2% to 7.1% | 3,502 |
| S7 H2 without distributor windows that gained a new substation | 5.7% | 3.8% to 8.1% | 1,047 |

Notes on the secondaries:
- **S2 (horizon).** The bias is already present one year ahead (1.4%), reaches about its five-year size by two
  years ahead (2.7%) and grows little after that (Figure 1).
- **S3 (plan year).** At five years ahead, the median by plan year ranges from −1.4% (2017) to 3.6% (2019); 8 of the
  9 plan years are positive.
- **S4 (distributors).**
  - 20 distributors over-forecast on median and 9 under-forecast (sign test p = 0.06; Figure 2).
  - The largest medians run from Counties Energy (+15.9%) to Scanpower (−14.6%). Each rests on at most nine pairs.
- **S5 (weather).** Colder winters did not detectably lower the ratio: 1.4 log points per 100 heating degree days,
  interval −0.9 to 4.8. The adjustment leaves the bias where it was.
- **S6 (capacity).** The definition of utilisation +5 does not say whether its denominator is current or future firm
  capacity [A6]. Where the two are equal, the result barely moves. The data favour firm capacity +5 (D5): where it
  exceeds current capacity by more than 20% (443 pairs), the +5 reading implies five-year growth of 0.080 (log),
  close to the 0.053 at unchanged-capacity substations, while the current-capacity reading implies a 0.395 fall. The
  +5 reading fits 18 of 23 distributors better. With current capacity everywhere, H2 would be 3.7%.
- **S7 (no new substation).** The interval's upper end, 8.1%, reaches past the 8% bar, so on this subset, the one
  least exposed to load moving to a new site, H2 would not be refuted. E1, S1 and S6 all refute.

**Table 2b. Sensitivities after the independent review (D5; exploratory, no verdict depends on them).**

| | H2 median over-forecast (95% interval) | H3 gap, points (95% interval) | H2 pairs |
|---|---|---|---|
| As reported | 6.2% (4.4% to 7.5%) | 5.2 (3.0 to 7.0) | 4,321 |
| Percent-rule values that read better as proportions, re-read | 6.2% (4.4% to 7.7%) | 5.3 (3.0 to 7.1) | 4,382 |
| S1 with those values re-read (entry errors included) | 6.2% (4.4% to 7.7%) | 5.3 | 4,424 |
| Without fuzzy matches decided by a tied score (14 pairs) | 6.1% (4.4% to 7.5%) | 5.1 (2.8 to 6.8) | 4,307 |
| Without the 23 fuzzy pairs the reviewer judged wrong (reviewer's figures) | 6.2% | 5.1 | |
| Without realised peaks that repeat the previous year's figure | 5.9% (4.3% to 7.5%) | 5.3 (2.9 to 7.5) | 3,730 |
| Leaving out one distributor at a time (range of point estimates) | 5.5% to 6.5% | 4.96 to 5.37 | |

H3's point estimate falls below 5 points when Orion NZ (4.99) or WEL Networks (4.96) is left out, and in no other
row. H2 stays below its bar in every row.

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
| 1 | 0.7% (−0.2% to 1.4%) | 4.2% (2.3% to 6.0%) (116) |
| 2 | 1.9% (0.2% to 3.2%) | 7.8% (4.5% to 9.4%) (87) |
| 3 | 1.6% (0.0% to 2.9%) | 8.8% (3.8% to 11.7%) (58) |
| 4 | 1.5% (0.2% to 3.5%) | 8.1% (4.1% to 11.9%) (29) |

The plans of 2022 to 2025 cover target years 2023-2026 only; four years ahead is the 2022 plan alone, and three years
ahead two plans. Holding the target year fixed (E7) rules out weather in the target year as the explanation:

| Plan year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| Over-forecast of the 2024 peak | 3.6% | −0.5% | −0.5% | 3.4% | 4.6% | — | — |
| Over-forecast of the 2025 peak | — | 2.7% | 0.9% | 7.0% | 9.4% | 6.6% | — |
| Over-forecast of the 2026 peak | — | — | 3.1% | 8.1% | 10.0% | 9.2% | 4.1% |

It does not rule out plans building on a high base year. The 29 distributors' combined network peak was 6,733 MW in
2021, 7,004 in 2022, 6,808 in 2023, 7,069 in 2024, 6,902 in 2025 and 6,928 in 2026 (D5), so the plans of 2022 and
2024 were written just after the two highest peaks in the series. The 2023 plan, which overshot most, followed a
lower peak, so the base year does not explain the pattern on its own.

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
  - It was found after the results and rests on target years 2023-2026, essentially on 2025 and 2026, with few
    pairs at three and four years ahead. For the 2024 peak the pattern is weaker (Table 3).
  - Its cause is not identified: electrification assumptions, delayed large connections or an economic slowdown that
    plans of 2022-2024 did not foresee would all fit.
  - The frozen forecasts (S8) let the next five years test it.
- **H3 is a narrow pass.** It clears its bar by 0.19 points, and leaving out either of two distributors puts it
  under (Table 2b).
- **Most "entry errors" were made by the analysis.** The preregistered rule for utilisation values above 3 turned
  real proportions into apparent errors (D5). The confirmatory statistics follow the rule as preregistered; Table 2b
  shows the re-read, which changes neither verdict.
- **About one in seven substation comparisons may use a stale realised value.** 591 of the 4,321 H2 realised peaks
  (13.7%) exactly repeat the same substation's figure in the previous year's disclosure (24.7% for target year 2023).
  Without them, H2 is 5.9% and H3 5.3 points (Table 2b).
- **The substation results describe substations with firm capacity.** About 29% of matched pairs (1,832 of 6,317) had a firm
  capacity +5 of zero (1,742) or missing (90); a zero usually marks a single-transformer site. They were excluded,
  because the implied forecast is undefined there.
- **Realised values are the distributors' own disclosures, which this study cannot audit.**
  - One value looks odd: Buller Electricity reports 7.66 MW for 2026, against 9.7-11.5 MW in every earlier year.
  - It enters H1 once and cannot move a median of 258 pairs by more than one rank.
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
- **D4, after the results.** Wording only: three sentences in the key results and the scope section were made exact.
- **D5, after the results and the independent review.**
  - Powerco's 12c forecasts for plan years 2017, 2018 and 2024 are stored under two other field names and had been
    dropped. They are now included, H1 has 258 pairs (still 2.6%, Refuted), and the prospective freeze was re-sealed
    with Powerco's 2024 plan. The plan's note that Powerco "has 11 vintages" missing was a misreading. The first
    version's outputs are kept in `results/v1_before_D5/`.
  - New sensitivities (Table 2b), the reviewer's fuzzy-match audit, the base-year and denominator checks, and
    wording: H3 "only just", the recent-plan finding out of the title, the 2024 row in Table 3.
  - D2.1 timing: the crashing run came before the code commit 57b2e323; it printed nothing.

## Gates

- **G1, preregistration.**
  - `plan.md` was committed at 643e4e2c, before any demand value was read.
  - The code, the synthetic check and the expected ranges were committed at 57b2e323, before the code ran.
  - Only field names, row counts, year ranges, EDB names and the constraint vocabulary had been seen.
  - Missed in the leakage audit: H3's grouping (the constraint flag) depends largely on the forecast itself (545 of
    793 flagged pairs forecast utilisation of 100% or more), so H3 selects on the forecast's own error. No mechanical
    baseline was preregistered. Lesson: when a grouping variable is computed from the quantity being scored, simulate
    the gap it produces under unbiased noise before setting the bar.
- **G2, coverage.** `results/tables/coverage.json` accounts for every stage, including each drop reason.
- **G3, plausibility.** `results/plausibility.md` holds:
  - the expected ranges, written before the run;
  - the observed values, with two exceedances explained;
  - six hand traces re-read from the raw parquet with a different reader, all exact (one network trace was redrawn
    after the D5 re-run);
  - invariants.
- **G4, error audit.**
  - No classifier is involved.
  - The 335 fuzzy substation matches are listed with both names in `results/tables/fuzzy_matches.csv`, now with a
    flag for matches decided by a tied score (25 rows).
  - The independent reviewer judged all 335 by hand: 33 wrong (9.9%) and 9 doubtful. Most of the wrong ones match a
    whole substation to part of it after a split or merge, because token-set ratio scores a subset name 100 against
    every superset. 23 are in the H2 set; without them H2 is unchanged (6.2%) and H3 is 5.1 points (reviewer's
    figures). For later use, a name scoring 100 against two or more candidates should be treated as ambiguous.
- **G5, overclaim check.** `review/overclaim_check.md`.
- **G6, attributions.** `results/attribution_ledger.csv`: 10 claims, checked against the determinations and the
  datasets; quotes are kept in the git-ignored `data/attribution_quotes/`.
- **G7, blind labelling.** Not applicable: nothing was labelled.
- **Independent review.** Reviewed on 2026-12-08 by **Claude Opus 5.5** (`claude-opus-5-5`), a fresh agent. It is the
  same model as the agent that ran the study, so the review is independent in context only. Recommendation: fix
  first, then publish. The fixes are D5: the Powerco re-run and re-seal, the sensitivities in Table 2b, the fuzzy-match
  audit, and wording (H3 "only just", the recent-plan finding out of the title). The confirmation pass by the same
  reviewer (Claude Opus 5.5, 2026-12-08 07:58) found all 11 findings resolved and every changed number matching the
  stored tables, and recommended publishing (`review/confirmation.md`); its two remaining wording points are D6.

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
venv/bin/python -I code/review_checks.py    # D5 sensitivities -> results/tables/review_checks.json
venv/bin/python -I code/build_report_html.py
```

**Scoring the frozen forecasts.** `results/tables/prospective_frozen.csv` holds 3,102 rows, sha256
`f8528236…e2a9a550`; the full hash is in `prospective_seal.json`. (Re-sealed in D5 to add Powerco's 2024 plan; the
first seal, 3,096 rows, is kept in `results/v1_before_D5/`.) It covers:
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
under each bar. The flag sits mostly in the two right-hand bands, so some of the H3 gap is expected even if forecasts
were merely noisy; its size was not estimated. Exploratory (D3).*

![Figure 4](results/figures/fig4_same_target.png)

*Figure 4. The same year's peak (2024, 2025, 2026), as forecast by successive plans. Exploratory (D3).*
