# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Does NOAA's four-month coral heat-stress outlook beat persistence at Pacific island reefs? Not shown: Brier skill −0.18 (95% CI −0.64 to +0.17) against a persistence-plus-ENSO baseline, 2019-2026 | H1 summary.json primary_set: bss −0.1812, lo −0.639, hi 0.1694; 380 issues IC 2019-04-28 to 2026-08-16 | Supported |  |
| 2 | standfirst | NOAA Coral Reef Watch issues a weekly Four-Month Coral Bleaching Heat Stress Outlook. | A1, A14; product page (A2) | Supported |  |
| 3 | standfirst | This study scored 380 of those outlooks, issued from April 2019 to August 2026, at 35 Pacific island reef regions against what the regions' satellite heat-stress records then showed. | coverage.json issues 380 ok; issues.json IC 2019-04-28 to 2026-08-16 (issued 2 days later); 35 stations (A5) | Supported |  |
| 4 | standfirst | The comparison was a simple statistical forecast that uses only the heat stress at issue, the El Niño state, the season and each region's past record. | plan.md section 0 features 1-9 (station features, RONI, season, station-season base rate) | Supported |  |
| 5 | standfirst | The plan was committed before any primary-sample outlook was downloaded, and the scoring code before it ran. | git: plan 6880f3b3 before downloads (D1); code frozen e772c56a before primary scoring 2e770766 | Supported |  |
| 6 | verdict | **Verdict: H1 Inconclusive. | primary_set lo −0.639 < 0.05 < hi 0.1694 | Supported |  |
| 7 | verdict | H2 (prospective) Pending, to be scored in about July 2027.** | plan.md H2; prospective window ends by 2027-06, station data then | Supported |  |
| 8 | verdict | **Primary (H1).** The outlook's Brier skill score against the persistence-plus-ENSO baseline was **−0.181**. | results/tables/primary/summary.json primary_set bss −0.1812 | Supported |  |
| 9 | verdict | 95% CI −0.639 to +0.169, from a block bootstrap over issue weeks (blocks of 52 issues). | primary_set lo −0.639, hi 0.1694; block 52 (synthetic_check.json chosen_block) | Supported |  |
| 10 | verdict | The sample was 380 weekly issues and 35 stations, or 12,389 issue-station pairs. | primary_set n_issues 380, n_pairs 12389 | Supported |  |
| 11 | verdict | In 25.2% of them the region reached Alert Level 1 or higher during the four-month window. | primary_set event_rate 0.2522 | Supported |  |
| 12 | verdict | Negative means the outlook scored worse than the baseline. | definition BSS = 1 − BS(outlook)/BS(baseline); bs_a 0.1314 > bs_b 0.1112 | Supported |  |
| 13 | verdict | Supported needed the upper bound below +0.05; Refuted needed the lower bound above +0.05. | plan.md section 1 | Supported |  |
| 14 | verdict | The interval contains +0.05, so H1 is Inconclusive. | primary_set interval −0.639 to 0.169 contains 0.05 | Supported |  |
| 15 | verdict | 11.3% of bootstrap replicates reach +0.05 or more, and 82.4% are at or below 0. | primary_set share_ge_005 0.1126, share_le_0 0.8239 | Supported |  |
| 16 | verdict | **The intervals are too narrow, and that does not change the verdict.** In the synthetic check, intervals of this kind covered the truth 81-87% of the time, not 95% (D4). | synthetic_check.json L=52: A1 0.8675, A0 0.8075 | Supported |  |
| 17 | verdict | Widened ×1.75, the factor that restored at least 95% coverage in the synthetic histories, the interval runs from −0.982 to +0.432. | synthetic_widen.json k_95 1.75; primary_set lo_w −0.9824, hi_w 0.4323 | Supported |  |
| 18 | verdict | That is still Inconclusive, so the verdict is not fragile under the rule fixed before the run (D3). | lo_w −0.982 < 0.05 < hi_w 0.432; D3 rule | Supported |  |
| 19 | verdict | **Calibration explains most of the gap.** | S4_murphy reliability outlook 0.0257 vs baseline 0.0117 (gap 0.014) against Brier gap 0.0202; E1 exploratory +0.029 | Supported |  |
| 20 | verdict | The outlook gives high probabilities too often. | S4_murphy p_o bins: observed below forecast for every bin 0.2-1.0; mean p_o 0.349 vs event rate 0.252 | Supported |  |
| 21 | verdict | When it said 90%, an event followed in 67% of pairs; when it said 50%, in 28%. | S4_murphy p_o bins 0.9 obs 0.670, 0.5 obs 0.283 | Supported |  |
| 22 | verdict | The baseline errs the other way. | S4_murphy p_b bins: observed above forecast in bins 0.1-0.8 (e.g. 0.5 obs 0.710); mean p_b 0.174 | Supported |  |
| 23 | verdict | Trained on 1985 onward, when events were rarer, its 50% forecasts verified 71% of the time. | fits train_rate 0.110-0.132 (2019-2026 fits); p_b bin 0.5 obs 0.710 | Supported |  |
| 24 | verdict | Both rank pairs well, and almost equally: ROC AUC 0.901 for the outlook and 0.914 for the baseline (difference −0.014, −0.034 to +0.011). | S3_auc auc_a 0.9006, auc_b 0.9144, diff −0.0137 (−0.0339 to 0.0108) | Supported |  |
| 25 | verdict | Brier scores: outlook 0.131, baseline 0.111, a climatology of past seasons 0.174. | primary_set bs_a 0.1314, bs_b 0.1112; S1 bs_b 0.1737 | Supported |  |
| 26 | verdict | **Against climatology** the outlook gains +0.243 (−0.109 to +0.489). | S1_outlook_vs_climatology bss 0.2434 (−0.109 to 0.4894) | Supported |  |
| 27 | verdict | The baseline gains +0.360 (0.299 to 0.410). | S1_baseline_vs_climatology bss 0.3595 (0.2987 to 0.4096) | Supported |  |
| 28 | verdict | **Exploratory, after the results (D5).** | deviations.md D5 item 3 (post hoc) | Exploratory-labelled |  |
| 29 | verdict | E1 re-reads each outlook probability through a table of how often it verified in the reprocessed 2011-2019 outlooks. | exploratory.json E1_secondary_table; code/exploratory.py | Exploratory-labelled |  |
| 30 | verdict | Recalibrated this way, the outlook scores **+0.029 (−0.126 to +0.155)** against the baseline, roughly level. | exploratory.json E1 bss 0.0294 (−0.1257 to 0.1550) | Exploratory-labelled |  |
| 31 | verdict | E2 recalibrates both forecasts on the primary pairs themselves, an upper bound that no forecaster could have issued. | exploratory.json E2_oracle (in-sample) | Exploratory-labelled |  |
| 32 | verdict | On that bound the outlook still scores slightly below the baseline (−0.073). | E2_oracle bss_recal_outlook_vs_recal_baseline −0.0728 | Exploratory-labelled |  |
| 33 | verdict | **Patterns (secondary, not confirmatory):** | label for the bullets that follow (secondaries S5-S8) | Supported |  |
| 34 | verdict | The outlook's deficit grows with lead time: −0.05 in the first month of the window and −0.47 in the third and fourth. | S5_by_lead 1 bss −0.0511; 3 −0.4718; 4 −0.4674 | Supported |  |
| 35 | verdict | It scored better than the baseline when El Niño was under way at issue (+0.46). | S6_enso el_nino bss 0.4576, n_issues 49 (secondary; point only, D5) | Supported |  |
| 36 | verdict | That is a point estimate from 49 issues, too few for an interval. | S6_enso el_nino n_issues 49 < block 52 (D5 item 1) | Supported |  |
| 37 | verdict | In the 2023-25 global bleaching event it scored +0.15 (−0.37 to +0.48). | S7 bss 0.1517 (−0.3699 to 0.4754) | Supported |  |
| 38 | verdict | At the two Hawaiian stations it scored −0.81 (−2.44 to −0.07). | S8_hawaii bss −0.8102 (−2.4422 to −0.0721) | Supported |  |
| 39 | plain terms | Coral reefs bleach when the sea stays unusually warm for weeks. | background: Liu et al. 2018 (A7, A14), DHW accumulates heat stress over 12 weeks (A4 description page) | Supported |  |
| 40 | plain terms | Every week, the United States agency NOAA publishes a forecast of where reefs are likely to face bleaching-level heat over the next four months. | A1 weekly issues; A2 four-month window (98-126 days, D4) | Supported |  |
| 41 | plain terms | Reef managers use it to plan monitoring and protection. | A14 (Liu et al. 2018 abstract: early warning to managers to guide management, protection and monitoring) | Supported |  |
| 42 | plain terms | We asked whether that forecast beat a much simpler one. | plan.md H1 | Supported |  |
| 43 | plain terms | The simple forecast looks only at how hot a reef region already is, the state of El Niño, the time of year and the region's own past record. | plan.md section 0 baseline features 1-9 | Supported |  |
| 44 | plain terms | We scored both against what the regions' satellite temperature records later showed, at 35 Pacific island reef regions, for 380 weekly forecasts from 2019 to 2026. | truth = CRW Regional Virtual Station BAA (A4); 35 stations, 380 issues | Supported |  |
| 45 | plain terms | On average the simple forecast scored better, but the margin is uncertain. | primary_set bss −0.181 with interval −0.639 to 0.169 | Supported |  |
| 46 | plain terms | We could not rule out that NOAA's forecast is slightly better, so the test is inconclusive. | primary_set hi 0.1694; share_ge_005 0.1126 | Supported |  |
| 47 | plain terms | The clearest finding is about how to read the forecast. | framing sentence; backed by rows 48-50 | Supported |  |
| 48 | plain terms | NOAA's forecast rarely misses a heat event: fewer than 3 in 100 came when it had given no chance at all. | pairs.csv: 89 of 3,125 events had p_o = 0 (2.8%) | Supported |  |
| 49 | plain terms | But it gives high chances too often. | S4_murphy p_o bins observed below forecast from 0.2 up | Supported |  |
| 50 | plain terms | When it said 90%, heat came about two times in three; when it said 50%, a little more than one time in four. | S4_murphy p_o 0.9 obs 0.670; 0.5 obs 0.283 | Supported |  |
| 51 | plain terms | The simple forecast had the opposite problem. | S4_murphy p_b bins observed above forecast | Supported |  |
| 52 | plain terms | It learned from earlier decades, when heat events were rarer, so it gave chances that were too low. | fits train_rate 0.110-0.132 vs primary event rate 0.252 | Supported |  |
| 53 | plain terms | NOAA's forecast scored better than the simple one when El Niño was already under way and during the record 2023-25 bleaching years, though these smaller samples are less certain. | S6 el_nino +0.458 (point only); S7 +0.152 (−0.370 to 0.475); hedged as less certain; secondary | Supported |  |
| 54 | plain terms | It did worse further ahead and around Hawai'i. | S5 lead 3 −0.472 (−1.147 to −0.023), lead 4 −0.467 (−1.168 to −0.018); S8 −0.810 (−2.442 to −0.072) | Supported |  |
| 55 | plain terms | This checks heat forecasts, not bleaching itself. | truth is satellite heat stress (A4, A8); Limits | Supported |  |
| 56 | plain terms | We are also scoring this summer's forecasts, frozen now, once the results are in (about July 2027). | plan.md H2; issues IC 2026-12-06 to 2027-02-28; scored ~July 2027 | Supported |  |
| 57 | What this does and does not show | **It shows** that over 2019-2026 at Pacific island reef regions, the outlook as issued did not clearly beat a statistical forecast built from information available at issue. | primary/summary.json primary_set bss -0.18 (-0.64 to 0.17); H1 Inconclusive | Supported |  |
| 58 | What this does and does not show | The point estimate favours the simple forecast, but the data cannot exclude a modest advantage for the outlook. | primary/summary.json upper 0.17 (widened 0.43) | Supported |  |
| 59 | What this does and does not show | **It shows** that the outlook's probabilities ran high, as issued (2019-2026) and in the reprocessed 2011-2019 files. | primary/summary.json S4 p_o bins obs < mean_p from 0.2 up; exploratory.json E1 secondary table | Supported |  |
| 60 | What this does and does not show | Its 0.5-0.9 forecasts verified at roughly 0.28-0.67 as issued. | primary/summary.json S4 bins 0.5 -> 0.283, 0.9 -> 0.670 | Supported |  |
| 61 | What this does and does not show | A user who reads the 90% map as "very likely" gets about two chances in three. | primary/summary.json S4 bin 0.9 obs 0.670 | Supported |  |
| 62 | What this does and does not show | **It shows** that the outlook and the baseline rank pairs almost equally well (AUC 0.90 and 0.91). | primary/summary.json S3 auc 0.901 vs 0.914 | Supported |  |
| 63 | What this does and does not show | Most of the Brier gap is calibration, not information. | row 64 | Supported |  |
| 64 | What this does and does not show | Reliability accounts for 0.014 of the 0.020 gap in Brier score (S4). | primary/summary.json S4 reliability 0.0257 - 0.0117 = 0.014; Brier 0.1314 - 0.1112 = 0.020 | Supported |  |
| 65 | What this does and does not show | A recalibration table built from the 2011-2019 outlooks brings the outlook level with the baseline (E1, exploratory). | exploratory.json E1 bss +0.03 (-0.13 to 0.16); labelled E1 exploratory | Exploratory-labelled |  |
| 66 | What this does and does not show | Even with both perfectly recalibrated in-sample, the baseline keeps a small edge (E2). | exploratory.json E2 recal vs recal -0.073; labelled E2 | Exploratory-labelled |  |
| 67 | What this does and does not show | **It does not show** that the outlook is useless. | heading | Supported |  |
| 68 | What this does and does not show | Its point estimate beat climatology (+0.24, interval −0.11 to 0.49), it rarely missed an event, and its point estimates were positive when El Niño was under way (+0.46, 49 issues) and in the 2023-25 event (+0.15). | primary/summary.json S1 0.243 (-0.109 to 0.489); bin 0.0 obs 0.015; S6 el_nino 0.458 (49 issues); S7 0.152 (D6) | Supported |  |
| 69 | What this does and does not show | Those subsets are small and were not the preregistered test. | primary/summary.json S6 49 issues, S7 131; plan (secondaries) | Supported |  |
| 70 | What this does and does not show | **It does not show** anything about bleaching itself. | heading | Supported |  |
| 71 | What this does and does not show | The truth is satellite heat stress from Coral Reef Watch's 5 km product suite, built on the CoralTemp sea-surface temperature dataset (Skirving et al. 2020, doi:10.3390/rs12233856), not observed bleaching. | A15 (Skirving 2020 abstract); A8 (5 km products) | Supported |  |
| 72 | What this does and does not show | **It does not show** that the baseline would have done as well operationally. | heading | Supported |  |
| 73 | What this does and does not show | It is fitted on the current version of the station series, which may have been revised since the outlooks were issued (G1). | G1 audit in plan | Supported |  |
| 74 | What this does and does not show | Any such revision favours the baseline. | reasoning: revision adds information after issue | Supported |  |
| 75 | Limits | **Regional stations against 0.5-degree cells.** The station alert level and P_O both use 90th-percentile constructions, but over different pixels at different resolutions (5 km against about 55 km). | method (5 km stations vs 0.5-degree outlook cells) | Supported |  |
| 76 | Limits | The cell-mapping variants (S10) range from −0.08 to −0.31, and none changes the reading. | primary/summary.json S10 -0.080, -0.110, -0.315; all Inconclusive | Supported |  |
| 77 | Limits | **Interval coverage.** The block bootstrap under-covers in synthetic histories with this sample's length (81-87%). | synthetic_check.json block 52: A1 0.8675, A0 0.8075 | Supported |  |
| 78 | Limits | The ×1.75 widening addresses this, and the verdict holds under both. | synthetic_widen.json k 1.75; widened -0.98 to 0.43 still Inconclusive | Supported |  |
| 79 | Limits | **Ten-point probability steps** limit the reliability analysis to 11 levels. | outlook issued in 10-point steps (bins 0.0-1.0) | Supported |  |
| 80 | Limits | **One period.** 2019-2026 includes a strong La Niña run (221 of 380 issues) and the 2023-25 global event. | primary/summary.json S6 la_nina 221 issues of 380 | Supported |  |
| 81 | Limits | Results may not carry over to other periods. | hedged | Supported |  |
| 82 | Limits | **Missing days.** Pairs touching station gaps are left out (683 for gaps in the window, 228 for missing features). | coverage.json pairs drop 683 + 228 | Supported |  |
| 83 | Limits | The gaps look like station outages; whether they relate to heat stress was not checked. | not checked, stated as such (D6) | Supported |  |
| 84 | Limits | **Baseline training.** The baseline learned from 1985 onward and underforecast in a warmer period. | primary/summary.json fits 1985-to-year-before; S4 p_b obs > mean_p in every bin; plausibility.md | Supported |  |
| 85 | Limits | A baseline trained on recent years only might have scored better. | hedged 'might' | Supported |  |
| 86 | Limits | That was not tested, and it would favour the baseline further. | reasoning; not tested | Supported |  |
| 87 | Limits | **Alert Level 1 may not be the right ecological threshold everywhere.** This is a question of interpretation, not of scoring. | interpretation note | Supported |  |
