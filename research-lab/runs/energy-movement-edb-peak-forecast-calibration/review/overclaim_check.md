# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do New Zealand's lines companies over-forecast peak demand? Five-year network forecasts ran a median 2.6% high and substation forecasts 6.2% high, both below the bars set in advance | analysis.json H1 2.6%, H2 6.2%; both Refuted | Supported |  |
| 2 | standfirst | New Zealand's 29 electricity distributors ("lines companies") publish forecasts of their networks' peak demand every year, in asset management plans that set out the network investment they intend. | [A7] clauses 11.8 and 11.9 | Supported |  |
| 3 | standfirst | This study checks a decade of those forecasts against the peaks the same companies later disclosed as realised. | plan.md section 0; Table 1 | Supported |  |
| 4 | standfirst | It covers whole networks and their zone substations (about 480 usable substation pairs and up to 29 network pairs per plan year), all from the Commerce Commission's open information disclosure data. | 4,321 substation pairs / 9 plan years = 480; network 258 / 9, at most 29 | Supported |  |
| 5 | standfirst | The plan was committed before any demand value was read, and the analysis code before it ran. | git 643e4e2c (plan) and 57b2e323 (code) precede analysis.json | Supported |  |
| 6 | verdict | **Verdict: H1 Refuted.** | analysis.json H1 verdict | Supported |  |
| 7 | verdict | **The hypothesis.** In plans of 2013-2021, five-year-ahead forecasts of network peak demand exceed the realised peak by a median of at least 5%, with a 95% interval excluding zero. | plan.md section 1 | Supported |  |
| 8 | verdict | **The result.** The median over-forecast is **2.6%** (95% interval 1.0% to 4.0%; log ratio 0.0254, interval 0.0104 to 0.0391), across 258 forecast-outcome pairs from 29 distributors. | analysis.json H1 0.0254 [0.0104, 0.0391], n 258, 29 EDBs | Supported |  |
| 9 | verdict | (The first version had 256: Powerco's plans of 2017 and 2018 were dropped by a field-name filter, fixed after the review, D5.) | results/v1_before_D5/analysis.json H1 n 256; D5 item 1 | Supported |  |
| 10 | verdict | **Why Refuted.** The whole interval lies below the 5% bar (log 0.0488), so the rule set in advance says Refuted. | 0.0397 < 0.0488 | Supported |  |
| 11 | verdict | Forecasts did run high on average, by less than predicted: 64% of pairs over-forecast. | H1 share_over 0.6357 (v1 0.6406); CI excludes 0 | Supported |  |
| 12 | verdict | **H2 Refuted.** | analysis.json H2 verdict | Supported |  |
| 13 | verdict | **The hypothesis.** The implied five-year zone-substation forecast (utilisation +5 × firm capacity +5) exceeds the peak reported five years later by a median of at least 8%. | plan.md section 1 | Supported |  |
| 14 | verdict | **The result.** The median is **6.2%** (4.4% to 7.5%; log 0.0600, interval 0.0429 to 0.0727) over 4,321 matched pairs. 96.6% of substations were matched to the plan five years later. | analysis.json H2: 0.0600 [0.0429, 0.0727], n 4,321, match 0.966 | Supported |  |
| 15 | verdict | **Why Refuted.** The interval's upper end lies below the 8% bar (log 0.0770), and a wider 98.5% interval (exploratory, D3) still ends at log 0.0754. | H2 CI upper 0.0727 < 0.0770; E5 98.5% upper 0.0754 | Supported |  |
| 16 | verdict | On the subset with no new substation in the distributor's window (S7), the interval reaches 8.1%, so there H2 would not be refuted. | analysis.json S7 CI upper 0.0780 -> 8.1% > 8% | Supported |  |
| 17 | verdict | **H3 Supported.** | analysis.json H3 verdict | Supported |  |
| 18 | verdict | **The hypothesis.** The over-forecast is at least 5 points larger at substations the distributor flagged as capacity-constrained within five years. | plan.md section 1 | Supported |  |
| 19 | verdict | **The result.** The median over-forecast is 10.8% at flagged substations and 5.2% at unflagged ones: a gap of | H3 medians 0.103 / 0.0511 -> 10.8% / 5.2% | Supported |  |
| 20 | verdict | **5.2 log points** (95% interval 3.0 to 7.0). | H3 diff 0.0519 [0.0301, 0.0704] | Supported |  |
| 21 | verdict | **Only just.** The rule set in advance needs the point estimate at or above 5 points and the interval above zero, so H3 is Supported, but by 0.19 points (5.19 against 5.00), and the interval is as consistent with a 3-point gap as with a 7-point one. | H3 diff 0.05185 vs 0.05 (margin 0.0019); CI 0.0301 to 0.0704 | Supported |  |
| 22 | verdict | Leaving out Orion NZ or WEL Networks, either one of 28 distributors, puts the point estimate just below the bar (4.99 and 4.96; D5). | review_checks.json leave_one_edb_out: Orion 0.0499, WEL 0.0496 | Supported |  |
| 23 | verdict | **Caution.** The flag mostly marks substations whose own forecast exceeds their firm capacity. | E3_H3_within_util5_ge_1: 545 of 793 flagged pairs have utilisation +5 >= 1 | Supported |  |
| 24 | verdict | Some gap of this kind is expected even if forecasts were merely noisy (regression to the mean); the study did not estimate how large. | Reasoning; not quantified | Supported | Rewritten from 'A gap like this is expected even if...' to 'Some gap of this kind is expected...; the study did not estimate how large' |
| 25 | verdict | In exploratory checks (D3) the gap is 4.7 points where firm capacity was unchanged, and 3.4 points (interval −2.0 to 6.9) where the distributor added no new substation (Figure 3, and *What this does and does not show*). | E2: S6 0.0469, S7 0.0341 [-0.0197, 0.0693] | Exploratory-labelled | Rewritten: cited Figure 3 for a transfer claim it does not show; now gives the E2 numbers labelled exploratory |
| 26 | verdict | **Exploratory: plans written in 2022-2025 overshot more** (D3, after the results; target years 2023-2026 only). | labelled D3, after the results | Exploratory-labelled |  |
| 27 | verdict | At one to four years ahead, their median over-forecast was **4.2% to 8.8%**, against 0.7% to 1.9% for plans of 2013-2021 at the same horizons. | report_numbers E4 new 4.2/7.8/8.8/8.1; old 0.7/1.9/1.6/1.5 | Exploratory-labelled |  |
| 28 | verdict | For the same target year, the plans of 2022-2024 forecast higher than those of 2020-2021. | E7: 2025 and 2026 targets, plans 2022-2024 vs 2020-2021 | Exploratory-labelled | Rewritten from 'the later plans forecast higher' (the 2025 plan was lower than 2024's) |
| 29 | verdict | The 2026 peak was over-forecast by 3.1% in the 2021 plan, but by 8.1%, 10.0% and 9.2% in the plans of 2022, 2023 and 2024. | report_numbers E7 2026: 3.1, 8.1, 10.0, 9.2 | Exploratory-labelled |  |
| 30 | verdict | For the 2024 peak the gap was smaller (3.4% and 4.6% for the plans of 2022 and 2023, against −0.5% for 2020 and 2021). | report_numbers E7 2024: 2020 -0.5, 2021 -0.5, 2022 3.4, 2023 4.6 | Exploratory-labelled |  |
| 31 | verdict | The network forecasts in every plan from 2022 to 2026, and the substation forecasts from 2022-2024, are frozen and hashed, so they can be scored as each year's figures arrive (S8). | prospective_seal.json note: 12c 2022-2026, 12b 2022-2024 | Supported | Rewritten: substation forecasts are frozen only for 2022-2024 (D1.3) |
| 32 | plain terms | New Zealand's 29 lines companies publish plans, usually every year, forecasting the highest load their networks will carry over the next few years. | [A7] clauses 11.8, 11.9 | Supported |  |
| 33 | plain terms | Those forecasts help justify new substations and lines. | [A7] AMP purpose; reworded from v1 row (same claim) | Supported |  |
| 34 | plain terms | We found no published check of whether they come true. | SCOPING.md novelty searches | Supported |  |
| 35 | plain terms | We took every plan from 2013 to 2021 and compared each forecast of the peak five years ahead with the peak the same company later reported. | H1 pairs: 259 attempted over vintages 2013-2021 | Supported |  |
| 36 | plain terms | Before looking, we set two bars. | plan.md section 1 | Supported |  |
| 37 | plain terms | Network-wide forecasts should prove at least 5% too high on average. | plan.md H1 | Supported |  |
| 38 | plain terms | Forecasts for individual substations, the local hubs that step voltage down for a town or suburb, should prove at least 8% too high. | plan.md H2 | Supported |  |
| 39 | plain terms | Forecasts did run high, but by less than that: - forecasts for whole networks were about 2.6% above what happened; - forecasts for substations were about 6.2% above what happened. | Table 1 | Supported |  |
| 40 | plain terms | Both are above zero by more than chance would explain, but below the bars, so both predictions count as wrong. | H1 CI 0.0104-0.0391, H2 0.0429-0.0727: above 0, below bars | Supported |  |
| 41 | plain terms | One effect only just passed its bar: forecasts for substations the companies said would run out of spare capacity overshot about 5 points more than the rest. | H3 0.0519 vs 0.05; medians 10.8% vs 5.2% | Supported |  |
| 42 | plain terms | Dropping either of two companies would tip it under. | review_checks.json leave_one_edb_out H3_below_bar: Orion NZ, WEL Networks | Supported |  |
| 43 | plain terms | Part of it may be expected anyway: a forecast that happens to come out high is the one most likely to raise a capacity warning. | E3: 545 of 793 flagged have util5 >= 1; size not estimated (hedged) | Supported |  |
| 44 | plain terms | One pattern we did not set out to test stands out. | E4/E7, D3 | Exploratory-labelled |  |
| 45 | plain terms | Plans written in 2022-2024 overshot the 2025 and 2026 peaks by about 7-10%, where plans written a year or two earlier had overshot them by 1-3%. | E7: 2025 7.0/9.4/6.6, 2026 8.1/10.0/9.2; earlier 0.9-3.1 | Exploratory-labelled |  |
| 46 | plain terms | We have locked in today's forecasts so the next five years can test this. | S8 seal | Supported |  |
| 47 | plain terms | This does not show that the companies forecast badly on purpose: the rules don't say whether a forecast should be a best guess or a cautious planning figure. | [A8] | Supported |  |
| 48 | Key results | **Table 1. | Table 1 caption | Supported |  |
| 49 | Key results | Confirmatory results (plans of 2013-2021, five years ahead).** | Table 1 caption; plan | Supported |  |
| 50 | Key results | **Magnitude beside pattern (S9).** | heading | Supported |  |
| 51 | Key results | **Network.** The typical miss in either direction is 5.1% (median absolute log ratio), and 30% of pairs miss by more than 10%. | report_numbers H1 mabs 5.1, off10 30 | Supported |  |
| 52 | Key results | **Substations.** The typical miss is 12.2%, and 56% of pairs miss by more than 10%. | report_numbers.json H2 mabs 12.2, off10 56 | Supported |  |
| 53 | Key results | So a single substation forecast is a rough guide at best. | H2 off10 56%, mabs 12.2% | Supported |  |
| 54 | Key results | The bias in the medians is small next to the scatter around them. | H1 median 2.6 vs mabs 5.2; H2 6.2 vs 12.2 | Supported |  |
| 55 | Key results | **Table 2. | Table 2 caption | Supported |  |
| 56 | Key results | Secondary analyses (preregistered).** Notes on the secondaries: | plan section 2 secondaries | Supported |  |
| 57 | Key results | **S2 (horizon).** The bias is already present one year ahead (1.4%), reaches about its five-year size by two years ahead (2.7%) and grows little after that (Figure 1). | report_numbers.json S2 h1 1.4 (0.6-2.3), h2 2.7, h3 2.4, h4 2.0, h5 2.6 (D4) | Supported |  |
| 58 | Key results | **S3 (plan year).** At five years ahead, the median by plan year ranges from −1.4% (2017) to 3.6% (2019); 8 of the 9 plan years are positive. | report_numbers S3_vint 2017 -1.4, 2019 3.6; 8 of 9 positive | Supported |  |
| 59 | Key results | **S4 (distributors).** | heading | Supported |  |
| 60 | Key results | 20 distributors over-forecast on median and 9 under-forecast (sign test p = 0.06; Figure 2). | report_numbers.json S4 over 20, under 9, p 0.06 | Supported |  |
| 61 | Key results | The largest medians run from Counties Energy (+15.9%) to Scanpower (−14.6%). | report_numbers.json S4 hi Counties log 0.1476 -> +15.9%, lo Scanpower -0.1582 -> -14.6% | Supported |  |
| 62 | Key results | Each rests on at most nine pairs. | 9 plan years 2013-2021, one H1 pair per distributor per plan | Supported |  |
| 63 | Key results | **S5 (weather).** Colder winters did not detectably lower the ratio: 1.4 log points per 100 heating degree days, interval −0.9 to 4.8. | report_numbers S5 slope 1.4 [-0.9, 4.8] | Supported |  |
| 64 | Key results | The adjustment leaves the bias where it was. | report_numbers.json S5 intercept 2.9 vs H1 2.6 | Supported |  |
| 65 | Key results | **S6 (capacity).** The definition of utilisation +5 does not say whether its denominator is current or future firm capacity [A6]. | A6 | Supported |  |
| 66 | Key results | Where the two are equal, the result barely moves. | report_numbers.json S6 5.6 vs H2 6.2 | Supported |  |
| 67 | Key results | The data favour firm capacity +5 (D5): where it exceeds current capacity by more than 20% (443 pairs), the +5 reading implies five-year growth of 0.080 (log), close to the 0.053 at unchanged-capacity substations, while the current-capacity reading implies a 0.395 fall. | review_checks.json denominator: n 443, 0.0805 / -0.395 / 0.0526 | Supported |  |
| 68 | Key results | The +5 reading fits 18 of 23 distributors better. | review_checks.json denominator 18 of 23 | Supported |  |
| 69 | Key results | With current capacity everywhere, H2 would be 3.7%. | review_checks.json H2_current_capacity_reading 0.0364 | Supported |  |
| 70 | Key results | **S7 (no new substation).** The interval's upper end, 8.1%, reaches past the 8% bar, so on this subset, the one least exposed to load moving to a new site, H2 would not be refuted. | analysis.json S7 CI upper 0.0780 | Supported |  |
| 71 | Key results | E1, S1 and S6 all refute. | E1 upper 7.3%, S1 7.1%, S6 7.1%, all < 8% | Supported |  |
| 72 | Key results | **Table 2b. | table caption | Supported |  |
| 73 | Key results | Sensitivities after the independent review (D5; exploratory, no verdict depends on them).** H3's point estimate falls below 5 points when Orion NZ (4.99) or WEL Networks (4.96) is left out, and in no other row. | review_checks.json: H3 below 0.05 only for Orion, WEL; other rows 5.1-5.3 | Exploratory-labelled |  |
| 74 | Key results | H2 stays below its bar in every row. | review_checks.json: H2 upper ends 7.5-7.7%, LOO points 5.5-6.5% | Supported |  |
| 75 | Key results | **Exploratory checks (D3, after the results; no verdict depends on them).** | D3, labelled in the sentence | Exploratory-labelled |  |
| 76 | Key results | **E3, the H3 gap and forecast utilisation (Figure 3).** | heading; D3 | Exploratory-labelled |  |
| 77 | Key results | The over-forecast rises steadily with the forecast's own utilisation: −0.6% where the forecast was under half of firm capacity, 12.8% where it was over 120%. | report_numbers.json E3 bands -0.6, 3.5, 7.1, 7.7, 9.2, 12.8 (monotone) | Exploratory-labelled |  |
| 78 | Key results | Within substations forecast at or above 100% of firm capacity, flagged and unflagged substations differ by only 2.1 points (−3.6 to 9.2). | report_numbers.json E3_ge1 2.1 (-3.6 to 9.2) | Exploratory-labelled |  |
| 79 | Key results | Below 100%, they differ by 4.7 points (1.7 to 8.0). | report_numbers.json E3_lt1 4.7 (1.7 to 8.0) | Exploratory-labelled |  |
| 80 | Key results | **E2, H3 where load transfers are less likely.** | heading; D3 | Exploratory-labelled |  |
| 81 | Key results | Where firm capacity stayed the same, the gap is 4.7 points (1.5 to 7.4). | report_numbers.json E2_S6 4.7 (1.5 to 7.4) | Exploratory-labelled |  |
| 82 | Key results | In distributor windows with no new substation, it is 3.4 points (−2.0 to 6.9), from only 191 flagged pairs. | report_numbers.json E2_S7 3.4 (-2.0 to 6.9), n_con 191 | Exploratory-labelled |  |
| 83 | Key results | **E4 and E7, recent plans (Figures 1 and 4).** | heading; D3 | Exploratory-labelled |  |
| 84 | Key results | **Table 3. | Table 3 caption | Exploratory-labelled |  |
| 85 | Key results | Network over-forecast by plan era (E4).** The plans of 2022 to 2025 cover target years 2023-2026 only; four years ahead is the 2022 plan alone, and three years ahead two plans. | explore_checks E4 h4 new n 29 (2022 plan), h3 n 58 (2 plans) | Supported |  |
| 86 | Key results | Holding the target year fixed (E7) rules out weather in the target year as the explanation: It does not rule out plans building on a high base year. | reasoning; review finding 5 | Supported |  |
| 87 | Key results | The 29 distributors' combined network peak was 6,733 MW in 2021, 7,004 in 2022, 6,808 in 2023, 7,069 in 2024, 6,902 in 2025 and 6,928 in 2026 (D5), so the plans of 2022 and 2024 were written just after the two highest peaks in the series. | review_checks.json base_year_peaks sum_mw | Supported |  |
| 88 | Key results | The 2023 plan, which overshot most, followed a lower peak, so the base year does not explain the pattern on its own. | base_year_peaks 2023 6,808 < 2022, 2024; E7 2023 plan 9.4/10.0 | Supported |  |
| 89 | What this does and does not show | **Over-forecast is not the same as error.** | heading; A8 | Supported |  |
| 90 | What this does and does not show | Directors certify that the forecasts rest on "objective and reasonable assumptions" [A8]. | A8 | Supported |  |
| 91 | What this does and does not show | Plans must say how far uncertain large projects are built into the forecasts [A7]. | A7 | Supported |  |
| 92 | What this does and does not show | The determination does not say whether a forecast is an expected value or a prudent planning figure [A8]. | A8 | Supported |  |
| 93 | What this does and does not show | A planner who deliberately plans for a cold winter or a large new connection would produce this kind of pattern, so the excess may be by design. | A7, A8; hedged 'may' | Supported |  |
| 94 | What this does and does not show | **The H3 gap cannot be told apart from mechanics.** | verdict H3 caution; E3 (D4 item 3) | Supported |  |
| 95 | What this does and does not show | Substations are flagged largely because their forecast exceeds firm capacity. | explore_checks E3 share_constrained 0.05-0.07 below 0.9, 0.48-0.55 at or above 1.0 | Supported |  |
| 96 | What this does and does not show | Any forecast that came out high by chance is more likely to be flagged and then to fall back (Figure 3). | regression to the mean; E3 Figure 3 | Supported |  |
| 97 | What this does and does not show | A flagged substation is also where a distributor is most likely to shift load to a neighbour or a new site. | hedged reasoning; no transfer data | Supported |  |
| 98 | What this does and does not show | Either way the realised peak falls without the forecast having been wrong about local demand. | follows from rows 81-82 | Supported |  |
| 99 | What this does and does not show | The gap narrows where those routes are less likely (E2, E3). | report_numbers.json E2 4.7 and 3.4, E3_lt1 4.7, vs H3 5.2 | Exploratory-labelled |  |
| 100 | What this does and does not show | The study cannot separate selection, intervention and deliberate inflation. | no data on transfers or intent | Supported |  |
| 101 | What this does and does not show | **The recent-plan overshoot is descriptive.** | heading; D3 | Exploratory-labelled |  |
| 102 | What this does and does not show | It was found after the results and rests on target years 2023-2026, essentially on 2025 and 2026, with few pairs at three and four years ahead. | D3; E4 target years; E7 | Supported |  |
| 103 | What this does and does not show | For the 2024 peak the pattern is weaker (Table 3). | E7 2024 row | Supported |  |
| 104 | What this does and does not show | Its cause is not identified: electrification assumptions, delayed large connections or an economic slowdown that plans of 2022-2024 did not foresee would all fit. | hedged list; not tested | Supported |  |
| 105 | What this does and does not show | The frozen forecasts (S8) let the next five years test it. | prospective_seal.json sha256 dcf43ff4, 3,096 rows | Supported |  |
| 106 | What this does and does not show | **H3 is a narrow pass.** It clears its bar by 0.19 points, and leaving out either of two distributors puts it under (Table 2b). | H3 margin 0.0019; leave_one_edb_out | Supported |  |
| 107 | What this does and does not show | **Most "entry errors" were made by the analysis.** The preregistered rule for utilisation values above 3 turned real proportions into apparent errors (D5). | review_checks.json utilisation_reread: 61 of 103 entry errors fixed by the re-read | Supported |  |
| 108 | What this does and does not show | The confirmatory statistics follow the rule as preregistered; Table 2b shows the re-read, which changes neither verdict. | plan section 4; review_checks.json H2 0.0606, H3 0.0528 | Supported |  |
| 109 | What this does and does not show | **About one in seven substation comparisons may use a stale realised value.** 591 of the 4,321 H2 realised peaks (13.7%) exactly repeat the same substation's figure in the previous year's disclosure (24.7% for target year 2023). | review_checks.json without_repeated_realised: 591 of 4,321 (0.137); 2023 0.247 | Supported |  |
| 110 | What this does and does not show | Without them, H2 is 5.9% and H3 5.3 points (Table 2b). | review_checks.json: H2 0.0576, H3 0.0535 | Supported |  |
| 111 | What this does and does not show | **The substation results describe substations with firm capacity.** About 29% of matched pairs (1,832 of 6,317) had a firm capacity +5 of zero (1,742) or missing (90); a zero usually marks a single-transformer site. | coverage_build H2 drops: firm capacity +5 = 0 or missing 1,832 of 6,317; E6 zero 1,742, missing 90 | Supported |  |
| 112 | What this does and does not show | They were excluded, because the implied forecast is undefined there. | plan H2 definition (utilisation x firm capacity) | Supported |  |
| 113 | What this does and does not show | **Realised values are the distributors' own disclosures, which this study cannot audit.** | heading | Supported |  |
| 114 | What this does and does not show | One value looks odd: Buller Electricity reports 7.66 MW for 2026, against 9.7-11.5 MW in every earlier year. | network_pairs.csv Buller realised 2013-2025 9.705-11.5, 2026 7.66 | Supported |  |
| 115 | What this does and does not show | It enters H1 once and cannot move a median of 258 pairs by more than one rank. | network_pairs.csv Buller 2021->2026 r 0.362 | Supported |  |
| 116 | What this does and does not show | **Two distributors have no weather centroid,** so S5 covers 27 of 29. | A9; edb_centroids.json 27 distributors; S5 n 238 | Supported |  |
| 117 | What this does and does not show | Scanpower has no usable substation pairs. | report_numbers.json H2 edbs 28; A9 | Supported |  |
