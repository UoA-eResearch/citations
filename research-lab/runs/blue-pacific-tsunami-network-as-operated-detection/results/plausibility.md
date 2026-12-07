# Plausibility gate (G3)

Written 2026-12-07 before report.md. The numbers come from `results/tables/` (analysis.json, avail_summary.json,
explore.json, validation_summary_*_2m.json, hand_trace_summary.json, invariants.json).

## 1. Headline numbers against expectation

| Quantity | Value | Expected range and source | Plausible? | Notes |
|---|---|---|---|---|
| Share of designed station-days reporting (at least 48 of 96 slots), NOAA, by year | 0.69 to 0.82 | Roughly 0.6 to 0.95. The lead cites the NRC finding that 30% or more of DARTs were inoperable at times (unverified here: G6 A3). The scoping probes found multi-month gaps in single station-years | yes | Partner buoys 0.70 to 0.96 and GeoNet 0.77 to 1.00 (S8). Shares are descriptive, not a ranking |
| Median as-designed detection time, all sources and days | 69.5 min | 40 to 120 min before the NZ network, when the nearest buoys sat 500 to 1,500 km from the trenches at about 200 m/s, plus 15 min. 15 to 50 min after it, with NZ buoys within 10 to 40 min of the Tonga-Kermadec sources. The pooled median should lie between | yes | By era (E5): 81.0 min before 2019-12-13, 37.5 min from 2020 |
| R (H1) | 1.080 (1.058 to 1.141) | Above 1 by construction (invariant 3). Small if outages rarely hit the nearest station, or if a second station sits close behind it | yes | |
| Mean minutes lost | 14.8 | Expected heavy-tailed, with years dominated by long outages of the buoys nearest Tonga | yes | 2016: 80.5 min. 54401 reported on 6 of 366 designed days, 51425 on 114 and 51426 on 110 (E6, coverage_detail.json) |
| H2 blind share | 17.6% (17.3 to 17.9; month-block 14.2 to 21.3) | Bounded above by the down share of the station within 30 min, about 15 to 25% for the NZ near-trench buoys (E6, E7), and lowered when a second station is also within 30 min | yes | 65% of blind source-days have one of three NZ buoys as the designed nearest station (E4). Only NZ buoys sit within 30 min of most trench sources |
| Validation, blind visual picks | median absolute error 3.95% (n = 9) | Linear long-wave travel times are typically within a few per cent of observed arrivals. The model is expected to run slightly early in the far field, since a picked onset lags the theoretical front | yes | Median signed error −15.2 min. Outlier: 51425 in 2021 (model 162 against 278 min) |
| Validation, v2 code picks | 14.5% (n = 4) | | no | Three of the four picks are on square instrument glitches that the blind picker flagged without seeing the picks (D7). The model is not at fault: on those buoys the visual picks agree with it within 2.5 to 4% |
| 1 arc-minute grid against 2 arc-minute | modelled times change by under 1 min | Open-ocean paths are insensitive to grid resolution | yes | |

## 2. Three units traced end to end

`code/hand_trace.py`, seed 20261207. Each trace re-reads the day's rows from the raw NDBC or GeoNet files, counts the
15-minute slots by hand, applies the installed, not-archived and 48-slot rules, and takes the minimum travel time
plus 15 min.

| Unit | Raw input | Intermediate values | Output | Matches the pipeline? |
|---|---|---|---|---|
| A. TON22 (southern Tonga-Kermadec), 2018-03-06: nearest designed station reporting | NDBC 51426, 51425 and 55012 rows for 2018-03-06 | Slots by hand: 51426 96, 51425 96, 55012 0. Travel times 94.8, 175.1 and 257.7 min | T_designed = T_operated = 109.8 min | yes; 0 slot mismatches across all designed stations |
| B. SOL13 (Solomon-Bougainville), 2019-07-13: nearest designed station down | NDBC 52406, 55012 and 55023 rows | 52406: 0 slots (down), 60.5 min. 55012: 96 slots, 62.5 min | T_designed 75.5, T_operated 77.5 min | yes; 0 mismatches |
| C. NEW13 (New Hebrides), 2022-04-05: a day in a not-archived partner station-year (55015 in 2022) | 55015 has no archived values in 2022 | 55015 is excluded from both networks that day. Nearest: NZK 96 slots, 22.1 min | T_designed = T_operated = 37.1 min | yes; 0 mismatches |

An earlier selection rule for A ("every designed station reporting") found no such day in 2016-2025: some buoy is
always down. A was redefined as above before the trace was read.

## 3. Invariants asserted in code

| Invariant | Where asserted | Holds? |
|---|---|---|
| Designed station-days = installed − not archived (169,413 = 171,292 − 1,879) | code/invariants.py:24 | yes |
| Operated ⊆ designed; slots within 0 to 96 | code/invariants.py:27 | yes |
| No NaN in either detection-time array | code/invariants.py:32 | yes |
| T_operated ≥ T_designed on every source-day | code/invariants.py:33 | yes |
| The designed network is never empty (T_designed finite everywhere); no operated source-day is infinite | code/invariants.py:34 (and invariants.json) | yes (0 infinite) |
| 6,077 = 59 sources × 103 station positions travel times, all finite and positive | code/invariants.py:41, 43 | yes |
| Source-days in H1 = 59 × 3,653 = 215,527 | code/invariants.py:47 | yes |
| avail_summary totals reconcile with the station-day arrays (169,413 designed; 131,946 reporting) | code/invariants.py:53 | yes |
| H2 counts recomputed (77,826 eligible; 13,689 blind) | code/invariants.py:57-58 | yes |
| Trench pieces join (gap under 60 km) when chaining PB2002 segments | code/sources.py (chain) | yes |
| Coverage stages resolve every unit (no unresolved) | tools/coverage.py via code/coverage_build.py | yes |

## 4. Synthetic check of the bootstrap (exploratory, added after the main run)

`code/synthetic_check.py` (committed 67b1bbf3 before it ran). It uses the real designed network and travel times,
and simulates outages per station as a two-state Markov chain matched to each station's real down share and mean
outage spell. It draws 200 ten-year panels with B = 500.

| Quantity | Value |
|---|---|
| True R (60 pooled panels) | 1.0597 |
| Mean replicate R | 1.0674 (slightly above the true value: the ratio of two medians from one panel is biased up by about 0.008) |
| Coverage of the nominal 95% month-block interval | 0.89 |
| Mean interval width | 0.0802 |

The month-block interval is somewhat too narrow. Widening H1's interval by 1.23, the factor that turns 89% coverage
into 95% under normality, gives 1.053 to 1.154. The upper bound stays below 1.25, so H1 is
Refuted either way. The simulation keeps stations independent of each other. Outages with a common cause (a
servicing cruise missed, a satellite link down) would widen the real interval further, and the synthetic check
cannot speak to that.
