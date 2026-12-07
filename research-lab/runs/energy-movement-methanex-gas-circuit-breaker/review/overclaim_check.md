# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | How big was New Zealand's gas "circuit breaker"? Methanex used 6.6 PJ less gas over July-October 2024, just under the 7 PJ mark, most of it after hydro storage had recovered; across dry spells power stations took up about a quarter of each day's change | Table 1 H1 6.61 PJ < 7; review_checks.json H1_split from_31aug_pj 4.745 of 6.61; H3 0.26 (Table 1) | Supported |  |
| 2 | standfirst | When hydro lakes run low, New Zealand leans on gas-fired power stations. | EA Review of winter 2024 s4 and 5.65-5.68 (A1, A3); Fig 1 | Supported |  |
| 3 | standfirst | In the dry winter of 2024 the methanol maker Methanex, the country's largest gas user, stopped production and sold its gas to two electricity generators. | A1 (EA 1.8, 4.6, 9.9) | Supported | rewritten from 'In recent dry spells ... has cut its own use so that power stations could have the gas' (motive and plural not sourced) |
| 4 | standfirst | This study measured that release from Gas Industry Co's daily metering data. | Data section; panel_checks.json | Supported |  |
| 5 | standfirst | It covers every dry episode from 2018 to 2025, defined by national hydro storage, plus July to October 2024. | episodes.json (5 episodes); plan.md W = 1 Jul-31 Oct 2024 | Supported |  |
| 6 | standfirst | Each release is compared with 7 PJ, the driest-year liquefied natural gas (LNG) need in the most stressed 2028 scenario of Concept Consulting's modelling for MBIE. | A5 | Supported |  |
| 7 | standfirst | The plan was committed before any daily gas value was read, and the analysis code before it ran. | commits 1cddfff (plan) and 766bc85 (code) precede any analysis output; D1 | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted.** | analysis.json H1.verdict; plan s1 decision rule | Supported |  |
| 9 | verdict | **The hypothesis.** Between 1 July and 31 October 2024, Methanex's gas use fell below its baseline by at least 7 PJ, and power stations (the five gas-fired stations the workbook meters) took up at least 75% of each day's change. | plan.md H1; lib.py G_COLS (Huntly, TCC, Stratford peaker, Junction Road, Te Rapa) | Supported |  |
| 10 | verdict | **The volume arm fails, narrowly.** Methanex used **6.61 PJ** less than its baseline, the median of the 90 days before 1 July (78.0 TJ/day). | analysis.json H1 release_pj 6.6105, baseline 78.03 | Supported |  |
| 11 | verdict | That is below 7 PJ, so H1 is Refuted under its preregistered rule. | plan s1: Refuted if R < 7 PJ | Supported |  |
| 12 | verdict | Nearby versions of this baseline (30-, 60- and 120-day medians, and the 90-day mean) give 6.50 to 6.74 PJ; reaching 7 PJ would need a baseline of 81.2 TJ/day (exploratory, D5). | review_checks.json H1_nearby_baselines: 6.501-6.738 PJ; baseline_for_7pj 81.19 | Exploratory-labelled |  |
| 13 | verdict | **Most of it came after the dry spell (exploratory, D5).** 1.87 PJ was released on the 53 days when national storage was below its 10th percentile for the date (to 30 August), and 4.74 PJ (72%) on the 70 days above it, in effect all from 31 August, after storage had recovered (1-8 July contributed −0.003 PJ). | review_checks.json H1_split: below_p10 1.868, above_p10 4.742 (72%), days 53/70, from_31aug 4.745, jul1_8 -0.003 | Exploratory-labelled |  |
| 14 | verdict | **The kind of baseline matters.** The three preregistered alternative baselines give 3.8, 11.1 and 12.8 PJ. | analysis.json S1: 3.83, 11.11, 12.77 PJ | Supported |  |
| 15 | verdict | The two above 7 PJ use Methanex's level before its 2024 cutback, which Methanex attributed to gas supply issues, so they count supply-driven cuts as release. | S1 q1_2024 baseline 128.1 and same_months_2023; EA 4.4 (ledger A11) | Supported |  |
| 16 | verdict | **The pass-through arm is uninformative on its own.** The estimate is 0.67, with a 95% CI of −0.79 to 1.15. | analysis.json H1 beta 0.671, CI -0.787 to 1.154 | Supported |  |
| 17 | verdict | It is so wide because four days carry 93% of the window's day-to-day variation in Methanex's offtake: 14-15 August, as the plant shut down, and 30-31 October, as it restarted (exploratory, D3). | explore_checks.json top-4 share 0.927; dates 08-14, 08-15, 10-30, 10-31 | Exploratory-labelled |  |
| 18 | verdict | Without those four days the estimate is −0.37 (D5). | review_checks.json H1_top4 beta_without_top4 -0.37 | Exploratory-labelled |  |
| 19 | verdict | The level comparison around the deal (S2: 0.25, −0.24 to 0.74) answers the hypothesis's wording more directly. | analysis.json S2 ratio 0.246 (CI -0.24 to 0.74); plan.md H1 wording '75% of the daily reduction' | Supported |  |
| 20 | verdict | **H2 Supported.** | analysis.json H2.verdict | Supported |  |
| 21 | verdict | In no other storage-defined dry episode with a computable baseline did Methanex use more than 7 PJ less than its baseline. | analysis.json H2: max other release 2.83 PJ <= 7 | Supported |  |
| 22 | verdict | The largest shortfall, February to June 2021, was 2.8 PJ. | Table 1 episode 2021: 2.83 PJ | Supported |  |
| 23 | verdict | The January 2018 episode begins on the first day of the data and has no baseline (D2). | D2; coverage.json | Supported |  |
| 24 | verdict | **H3 Refuted (fragile: it rests on the 2021 episode).** | analysis.json H3 CI hi 0.462 < 0.5; review_checks.json H3_sensitivity without_2021-02-23 0.424 (0.059-0.725) | Supported |  |
| 25 | verdict | Pooled over all five dry episodes, the same-day pass-through is **0.26 (95% CI 0.09 to 0.46)**, below the hypothesised 0.5. | analysis.json H3 beta 0.264, CI 0.094-0.462 | Supported |  |
| 26 | verdict | In other words, with that day's change in field production held fixed, a one-unit fall in Methanex's daily gas use came on average with about a quarter of a unit more gas burned at the five metered power stations that day. | analysis.json H3 beta 0.264 with dF in the design (lib.design) | Supported |  |
| 27 | verdict | **Leaving out one episode at a time gives 0.18 to 0.42 (exploratory, D5).** Without the February to June 2021 episode, which supplies 104 of the 248 days, the estimate is 0.42 (0.06 to 0.73), which would be Inconclusive. | review_checks.json H3_sensitivity: leave-one-out 0.178-0.424; without 2021 0.424 (0.059-0.725), 144 of 248 days left | Exploratory-labelled |  |
| 28 | verdict | Without the field-production control the pooled slope is −0.08 (−0.26 to 0.12): when field output falls, Methanex and the power stations both use less. | review_checks.json H3_sensitivity without_field_control -0.080 (-0.258 to 0.119) | Exploratory-labelled |  |
| 29 | plain terms | New Zealand's electricity relies on hydro lakes. | Background; EA review s4 | Supported |  |
| 30 | plain terms | In dry years, gas-fired power stations make up the shortfall, but by these data the country's gas fields produced about two fifths less in 2025 than in 2018. | panel yearly mean F 408.1 (2018) vs 251.7 (2025): -38% | Supported | rewritten from 'producing less every year' (F rose in 2019, 2020, 2023) |
| 31 | plain terms | The largest gas user, the methanol maker Methanex, has acted as a safety valve: in August 2024 it stopped production and sold its gas to two power companies. | A1 | Supported |  |
| 32 | plain terms | Modelling for the Government on a liquefied gas import terminal found that in its most stressed 2028 scenario, the driest year would need 7 petajoules (PJ) of imported gas. | A5, A10 (MBIE note: modelling on an LNG import terminal) | Supported | rewritten from 'The Government is weighing a terminal' (tense not sourced) |
| 33 | plain terms | We asked how much gas Methanex freed up in dry spells since 2018, and how much power stations used. | study scope | Supported |  |
| 34 | plain terms | We compared Methanex's daily metered gas use with its usual level over the previous three months. | plan s0 primary baseline (90 days) | Supported |  |
| 35 | plain terms | From July to October 2024, Methanex used 6.6 PJ less than that level, just under 7 PJ. | Table 1 H1 6.61 PJ | Supported |  |
| 36 | plain terms | Only 1.9 PJ of that came while the hydro lakes were low; most came in September and October, after they had recovered. | review_checks.json H1_split below_p10 1.868 PJ; sep_oct 4.667 PJ | Supported |  |
| 37 | plain terms | Other preregistered ways of defining "usual" give 3.8, 11.1 and 12.8 PJ, but the two larger ones count Methanex's earlier cutbacks, which it put down to gas shortages. | analysis.json S1 3.83/11.11/12.77; EA 4.4 (A11) | Supported |  |
| 38 | plain terms | In three earlier dry spells, in 2018, 2020 and 2021, Methanex cut its use by at most 2.8 PJ. | Table 1: 2018-10 1.13, 2020 1.09, 2021 2.83 PJ | Supported |  |
| 39 | plain terms | Power stations did not burn the freed gas one for one. | Table 2 H1: Methanex -54.8, power +4.9; H3 0.26 | Supported |  |
| 40 | plain terms | Across the five dry spells, allowing for changes in gas-field output, when Methanex's use fell on a given day, power stations' use rose on average by about a quarter as much. | analysis.json H3 0.264 (dF control) | Supported |  |
| 41 | plain terms | That figure leans heavily on the 2021 dry spell. | review_checks.json H3 without 2021: 0.424 | Supported |  |
| 42 | plain terms | So the 2024 release was a little below the modelled import need and came mostly after the dry spell, and power stations used only slightly more gas than in the three months before. | 6.61 < 7 (Table 1); review_checks.json from_31aug 4.745 of 6.61; Table 2 H1 power stations +4.9 TJ/day | Supported |  |
| 43 | Key results | **Table 1. | Table 1 caption | Supported |  |
| 44 | Key results | Release and pass-through by window.** Baseline = median Methanex offtake over the 90 days before the window. | plan section 1 baseline definition; analysis.json baseline_kind primary 90-day median | Supported |  |
| 45 | Key results | Release = Σ(baseline − offtake) over the window, net. | plan release definition; hand_traces h1 release_equals_days_x_mean_gap | Supported |  |
| 46 | Key results | Pass-through = same-day β with 95% week-block bootstrap CI. ![Daily gas use by Methanex and by power stations, 2018-2026](results/figures/fig1_daily_2018_2026.png) *Figure 1. | plan; analysis.json beta_ci (2,000 week-block resamples) | Supported |  |
| 47 | Key results | Seven-day means of daily gas use by Methanex (blue) and gas-fired power stations (orange). | fig1 caption; figures.py | Supported |  |
| 48 | Key results | Grey bands: the five storage-defined dry episodes. | fig1; episodes.json (5 episodes) | Supported |  |
| 49 | Key results | Dashed box: the H1 window.* ![The 2024 window](results/figures/fig2_2024_window.png) *Figure 2. | fig1/fig2 captions | Supported |  |
| 50 | Key results | Daily gas use, 2 April to 31 October 2024, with the preregistered baseline (dashed). | fig2; baseline 78.0 (analysis.json H1) | Supported |  |
| 51 | Key results | The H1 release is the area between the dashed line and the blue curve. | fig2; release = area (hand_traces) | Supported |  |
| 52 | Key results | Vertical line: 13 August 2024.* | fig2 caption | Supported |  |
| 53 | Key results | **Table 2. | Table 2 caption | Supported |  |
| 54 | Key results | Change in mean daily flows: each window against the 90 days before (TJ/day, S6).** Descriptive: the changes include seasonal effects (Table 3). | Table 2 (windows.csv mass_balance_change); Table 3 (review_checks.json jul_oct_vs_prior90_by_year) | Supported |  |
| 55 | Key results | The residual is field production minus Methanex minus the five metered power stations. | analyse.py d_residual = dF - dM - dG | Supported |  |
| 56 | Key results | It includes other industrial users, retail users and net injection into the Ahuroa gas store. | GIC workbook sheets; EA 4.2, 5.65-5.68 (A4) | Supported |  |
| 57 | Key results | The workbook's major-users sheet shows its five other large users up 5.7 TJ/day over the H1 window, mostly Fonterra (+7.2) (exploratory, D5). | review_checks.json major_users_H1 change_total 5.73, Fonterra 7.25 | Exploratory-labelled |  |
| 58 | Key results | **Table 3. | Table 3 header | Supported |  |
| 59 | Key results | The same comparison in every year: 1 July - 31 October against the 90 days before 1 July (TJ/day; exploratory, D5).** In 2023, with no deal, Methanex fell by 64.4 TJ/day and power stations rose by 41.7. | review_checks.json jul_oct_vs_prior90_by_year 2023 dM -64.4, dG +41.7 | Exploratory-labelled |  |
| 60 | Key results | The residual ranges from −3.3 to +43.4 TJ/day. | review_checks.json jul_oct_vs_prior90_by_year d_residual -3.25 (2025) to +43.43 (2022) | Exploratory-labelled |  |
| 61 | Key results | These flows change between the seasons in every year, so Table 2's 2024 row cannot on its own say where the released gas went. | Table 3: dG ranges -34.6 to +41.7 and residual -3.3 to +43.4 across 2018-2025 | Supported |  |
| 62 | Key results | **The 2024 release in more detail.** | heading, no claim | Supported |  |
| 63 | Key results | **Around the deal (S2).** Over the 28 days before 13 August 2024, Methanex averaged 59.1 TJ/day and power stations 95.2 TJ/day. | analysis.json S2 before M 59.10, G 95.24 | Supported |  |
| 64 | Key results | Over the 28 days from 13 August, the figures were 2.9 and 109.1 TJ/day. | analysis.json S2 after M 2.87, G 109.08 | Supported |  |
| 65 | Key results | The ratio of the power-station rise to Methanex's fall is 0.25 (95% CI −0.24 to 0.74). | analysis.json S2 ratio 0.246, CI -0.242 to 0.745 | Supported |  |
| 66 | Key results | **The Electricity Authority's account matches.** | A3, A4 | Supported |  |
| 67 | Key results | Huntly's gas use rose from 40-50 TJ/day to about 60 TJ/day after the deal. | A3 (EA winter 2024 review) | Supported |  |
| 68 | Key results | Kupe outages on 27 August and 17-20 September cut it again. | A3 | Supported |  |
| 69 | Key results | Contact began injecting gas into Ahuroa storage after 13 August, and Nova by the end of August. | A4 | Supported |  |
| 70 | Key results | **Adding lags leaves the estimate uninformative (S3).** Adding Methanex's changes on the two previous days gives a summed pass-through of 0.29 (−0.93 to 1.15), against 0.67 without them. | analysis.json S3 beta_sum 0.29 (-0.93 to 1.15); H1 beta 0.67 | Supported |  |
| 71 | Key results | **In electricity terms (S5).** At an assumed 7 to 11 GJ of gas per MWh, the 6.61 PJ would generate about 600 to 940 GWh. | analysis.json S5 H1 gwh_at_11 601, gwh_at_7 944; range labelled an assumption | Supported |  |
| 72 | Key results | This range is an assumption, not an estimate. | plan S5 (assumed heat rates) | Supported |  |
| 73 | Key results | It is not a measured contribution to supply, because most of the gas was not burned on the day it was released. ![Release by window](results/figures/fig3_release_by_window.png) *Figure 3. | analysis.json H1 dM -54.8 vs dG +4.9 TJ/day | Supported |  |
| 74 | Key results | Net release by window, with the three alternative baselines for H1 (dots) and the 7 PJ line.* ![Pass-through](results/figures/fig4_passthrough.png) *Figure 4. | fig3; S1 alternatives | Supported |  |
| 75 | Key results | Same-day pass-through with 95% week-block bootstrap intervals, and the preregistered thresholds.* | fig4 | Supported |  |
| 76 | Key results | **Timing (S7, descriptive).** The search starts 30 days before each episode. | analysis.json S7; plan S7 search window 30 d | Supported |  |
| 77 | Key results | In each of the four episodes with a baseline, Methanex's offtake first fell below 80% of its baseline before the episode began: 29, 17, 7 and 18 days before the episodes of October 2018, August 2020, February 2021 and July 2024. | analysis.json S7 days_from_start -29, -17, -7, -18 | Supported |  |
| 78 | Key results | The first figure is close to the search limit. | 29 of 30 days | Supported |  |
| 79 | Key results | These first dips include short trips. | panel.csv: 2024 dip 2 days; S7 first dates | Supported |  |
| 80 | Key results | In 2024 it was two days below the mark, 21 and 22 June, after which offtake recovered to its baseline by 25 June. | panel.csv M 2024-06-21 53.6, 06-22 44.9, 06-25 78.7 vs baseline 78.6 (D4) | Supported |  |
| 81 | Key results | S7 therefore says little about whether the releases were timed to storage. | rows 67-69 | Supported |  |
| 82 | What this does and does not show | **The volume answer is an accounting identity, and it is only as good as its baseline.** | heading; release = baseline minus offtake | Supported |  |
| 83 | What this does and does not show | The preregistered baseline, the median over 2 April to 30 June 2024, is 78.0 TJ/day. | analysis.json H1 baseline 78.03, 90 days to 30 Jun | Supported |  |
| 84 | What this does and does not show | Methanex was already well below its January to March level by then. | analysis.json S1 q1_2024_median 128.1 vs 78.0 | Supported |  |
| 85 | What this does and does not show | A baseline from before the cutback (January to March 2024, 128.1 TJ/day) gives 12.8 PJ. | analysis.json S1 q1_2024 release 12.77 | Supported |  |
| 86 | What this does and does not show | The same months of 2023 give 11.1 PJ. | analysis.json S1 same_months_2023 11.11 | Supported |  |
| 87 | What this does and does not show | Counting only use below a 50 TJ/day floor gives 3.8 PJ. | analysis.json S1 floor_50 3.83 | Supported |  |
| 88 | What this does and does not show | Nearby recent-level baselines all give 6.5 to 6.7 PJ (D5). | review_checks.json H1_nearby_baselines 6.50-6.74 PJ | Exploratory-labelled |  |
| 89 | What this does and does not show | The two pre-cutback baselines count as release a cutback that Methanex attributed to gas supply issues (Electricity Authority review, paragraph 4.4). | EA review paragraph 4.4 (ledger A11) | Supported |  |
| 90 | What this does and does not show | "Refuted" is therefore a statement about the preregistered baseline. | plan H1 rule; S1 | Supported |  |
| 91 | What this does and does not show | It does not mean the release was clearly smaller than the modelled need. | S1: 2 of 3 alternatives exceed 7 PJ | Supported |  |
| 92 | What this does and does not show | **Most of the 2024 release came after the storage shortage.** The window was preregistered as July to October. | plan.md W fixed as 1 Jul-31 Oct 2024 | Supported |  |
| 93 | What this does and does not show | National storage was back above its 10th percentile from 31 August, and the Electricity Authority reports higher hydro inflows towards the end of August. | storage_daily.csv last below-p10 day 2024-08-30 (review_checks.json last_day_below); EA 4.6 (A13) | Supported |  |
| 94 | What this does and does not show | About 4.7 of the 6.61 PJ came after that (D5). | review_checks.json from_31aug_pj 4.745 | Exploratory-labelled |  |
| 95 | What this does and does not show | **The same-day pass-through answers a narrower question than "where did the gas go".** | heading | Supported |  |
| 96 | What this does and does not show | A pass-through well below 1 is consistent with the gas being stored, sold to other users, or offsetting falling field production. | analysis.json H1 mass balance: dF -20.4, residual +29.5; hedged 'consistent with' | Supported |  |
| 97 | What this does and does not show | The Electricity Authority reports storage injections from mid-August 2024. | A4 | Supported |  |
| 98 | What this does and does not show | It does not show that the released gas was wasted, nor that it failed to help electricity supply later. | scope statement; no test of later use | Supported |  |
| 99 | What this does and does not show | The H1 slope is set by the four shutdown and restart days. | review_checks.json H1_top4 share 0.927; beta_without_top4 -0.37 | Supported |  |
| 100 | What this does and does not show | It cannot see any uptake during the two months when Methanex sat at zero (62 days below 1 TJ/day, 16 August to 16 October). | review_checks.json days_M_below_1 62 (16 Aug-16 Oct 2024) | Supported |  |
| 101 | What this does and does not show | Most single-window intervals are too wide to separate 0.2 from 1, including the 2024 winter's. | analysis.json H1 CI -0.79 to 1.15; 2018 episodes -0.87 to 1.22, -0.76 to 1.20; Jul-Aug 2024 -0.47 to 1.29 (D4) | Supported |  |
| 102 | What this does and does not show | The 2020 and 2021 episodes' intervals exclude 1, and the pooled estimate is the most informative. | analysis.json 2020 -0.23 to 0.86, 2021 -0.03 to 0.37; H3 pooled 0.09 to 0.46 (D4) | Supported |  |
| 103 | What this does and does not show | **Flow changes are not a gas ledger.** Table 2 compares four months with the three before. | Table 2 definition (windows vs prior 90 days) | Supported |  |
| 104 | What this does and does not show | The same comparison in other years swings widely (Table 3), so it cannot show where the released gas went. | Table 3: residual -3.3 to +43.4, power stations -34.6 to +41.7 TJ/day | Supported |  |
| 105 | What this does and does not show | **Earlier "releases" may be supply shocks.** In the October 2018 episode, field production fell 81.8 TJ/day and power stations' use fell 31.0 (Table 2). | Table 2 episode Oct-Nov 2018: field -81.8, power stations -31.0 | Supported |  |
| 106 | What this does and does not show | H2 is an upper bound, so its verdict is unaffected, but for the earlier episodes the measured quantity is how much Methanex cut its use, not gas offered to generators. | plan.md H2 is an upper bound (release <= 7 PJ); Table 1 | Supported |  |
| 107 | What this does and does not show | **Storage-defined episodes miss releases made outside a dry spell.** | rows 86-88 (D4 item 3) | Supported |  |
| 108 | What this does and does not show | Methanex was idle from 14 May to 26 June 2025, and from 5 May to 22 June 2026. | panel.csv M < 1 TJ/day 2025-05-14..06-26 (44 d), 2026-05-05..06-22 (49 d); D3 item 3; plausibility note 3 | Supported |  |
| 109 | What this does and does not show | In May and June 2025, national storage stayed above its 10th percentile for the date. | storage_daily.csv: 0 of 61 days below p10 in May-Jun 2025 (D4) | Supported |  |
| 110 | What this does and does not show | So H2's episode rule, fixed in the lead before this study, does not count that release. | episodes.json (no 2025 episode); lead's rule | Supported |  |
| 111 | What this does and does not show | 2026 has no open daily storage series yet. | storage_daily.csv ends 2025-12-31 (HMD release used) | Supported |  |
| 112 | What this does and does not show | The May to June 2026 release, 3.6 PJ, is reported descriptively. | analysis.json S4 release 3.60; labelled descriptive | Exploratory-labelled |  |
| 113 | What this does and does not show | **What "national storage" means here.** | heading | Supported |  |
| 114 | What this does and does not show | It is the sum of seven lakes' active storage, converted with the HMD's own ratio of scheme storage energy to scheme volume (2000-2025 medians). | specific_energy.json; A9; storage.py | Supported |  |
| 115 | What this does and does not show | It is not the market operator's official series, and the percentile threshold depends on that construction. | construction stated; percentile on own series | Supported |  |
| 116 | What this does and does not show | **Metering.** | heading | Supported |  |
| 117 | What this does and does not show | The workbook has no blank cells, so a meter outage recorded as zero cannot be told apart from a true zero. | panel_checks.json missing_cells 0 for all columns (D2) | Supported |  |
| 118 | What this does and does not show | Long zero runs match known events (D2). | D2; plausibility note 3 | Supported |  |
| 119 | What this does and does not show | Field production is metered at welded points and is lower than gross production (`results/plausibility.md`). | plausibility note 1; A8 (112 PJ gross) | Supported |  |
| 120 | What this does and does not show | **The 7 PJ figure is a modelling output, not a target.** | heading; A5 | Supported |  |
| 121 | What this does and does not show | It comes from a draft slide pack for one stressed 2028 scenario. | A5 (MBIE 32086 slide pack) | Supported |  |
| 122 | What this does and does not show | That scenario assumes high demand, committed renewables only, two Rankine units and no Tariki storage. | A5 | Supported |  |
| 123 | What this does and does not show | The same model can call on Methanex diversion only while Methanex operates. | A6 | Supported |  |
| 124 | What this does and does not show | The study compares magnitudes. | method: release vs 7 PJ comparison | Supported |  |
| 125 | What this does and does not show | It does not test the model. | plan section 0 | Supported |  |
| 126 | What this does and does not show | **No causal claim.** The study measures how much less gas Methanex used and how power stations' use changed at the same time. | study design: release and flow changes only; no counterfactual model | Supported |  |
| 127 | What this does and does not show | It does not estimate what would have happened without the 2024 deal. | no counterfactual model in plan | Supported |  |
| 128 | What this does and does not show | **Out of scope.** Concept's scenarios assume Methanex leaves New Zealand in 2027 or 2028. | A7 | Supported |  |
| 129 | What this does and does not show | Whether the circuit breaker exists after that is outside the data. | data end 2026-12-03 (panel_checks) | Supported |  |
