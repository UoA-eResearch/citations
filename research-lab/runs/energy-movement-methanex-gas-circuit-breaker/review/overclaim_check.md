# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | How big was New Zealand's gas "circuit breaker"? Methanex released 6.6 PJ in the 2024 dry winter, just under the 7 PJ mark, and across dry spells power stations took up about a quarter of each day's change | Table 1 H1 release 6.61 PJ; H3 pooled 0.26 (0.09-0.46); 7 PJ per A5 | Supported | rewritten from '...and power stations took up about a quarter of each day's change' (read as 2024-specific) |
| 2 | standfirst | When hydro lakes run low, New Zealand leans on gas-fired power stations. | EA Review of winter 2024 s4 and 5.65-5.68 (A1, A3); Fig 1 | Supported |  |
| 3 | standfirst | In the dry winter of 2024 the methanol maker Methanex, the country's largest gas user, stopped production and sold its gas to two electricity generators. | A1 (EA 1.8, 4.6, 9.9) | Supported | rewritten from 'In recent dry spells ... has cut its own use so that power stations could have the gas' (motive and plural not sourced) |
| 4 | standfirst | This study measured that release from Gas Industry Co's daily metering data. | Data section; panel_checks.json | Supported |  |
| 5 | standfirst | It covers every dry episode from 2018 to 2025, defined by national hydro storage, plus the winter of 2024. | episodes.json (5 episodes 2018-2025); Table 1 | Supported |  |
| 6 | standfirst | Each release is compared with 7 PJ, the driest-year liquefied natural gas (LNG) need in the most stressed 2028 scenario of Concept Consulting's modelling for MBIE. | A5 | Supported |  |
| 7 | standfirst | The plan was committed before any daily gas value was read, and the analysis code before it ran. | commits 1cddfff (plan) and 766bc85 (code) precede any analysis output; D1 | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted.** | analysis.json H1.verdict; plan s1 decision rule | Supported |  |
| 9 | verdict | **The hypothesis.** Between 1 July and 31 October 2024, Methanex's gas use fell below its baseline by at least 7 PJ, and power stations took up at least 75% of each day's change. | plan.md s1 H1 | Supported |  |
| 10 | verdict | **The volume arm fails, narrowly.** Methanex used **6.61 PJ** less than its baseline, the median of the 90 days before 1 July (78.0 TJ/day). | analysis.json H1 release_pj 6.6105, baseline 78.03 | Supported |  |
| 11 | verdict | That is below 7 PJ, so H1 is Refuted under its preregistered rule. | plan s1: Refuted if R < 7 PJ | Supported |  |
| 12 | verdict | **The result is sensitive to the baseline.** The three preregistered alternative baselines give 3.8, 11.1 and 12.8 PJ. | analysis.json S1: 3.83, 11.11, 12.77 | Supported |  |
| 13 | verdict | With two of the three, the release exceeds 7 PJ. | S1: 11.11 and 12.77 > 7 | Supported |  |
| 14 | verdict | **The pass-through arm is uninformative on its own.** The estimate is 0.67, with a 95% CI of −0.79 to 1.15. | analysis.json H1 beta 0.671, CI -0.787 to 1.154 | Supported |  |
| 15 | verdict | It is so wide because four days carry 93% of the window's day-to-day variation in Methanex's offtake: 14-15 August, as the plant shut down, and 30-31 October, as it restarted (exploratory, D3). | explore_checks.json top-4 share 0.927; dates 08-14, 08-15, 10-30, 10-31 | Exploratory-labelled |  |
| 16 | verdict | **H2 Supported.** | analysis.json H2.verdict | Supported |  |
| 17 | verdict | No other storage-defined dry episode with a computable baseline released more than 7 PJ. | analysis.json H2 max_other_release_pj 2.83 | Supported |  |
| 18 | verdict | The largest, February to June 2021, released 2.8 PJ. | Table 1, 2021 episode 2.83 PJ | Supported |  |
| 19 | verdict | The January 2018 episode begins on the first day of the data and has no baseline (D2). | D2; coverage.json | Supported |  |
| 20 | verdict | **H3 Refuted.** | analysis.json H3.verdict | Supported |  |
| 21 | verdict | Pooled over all five dry episodes, the same-day pass-through is **0.26 (95% CI 0.09 to 0.46)**, below the hypothesised 0.5. | analysis.json H3 beta 0.264, CI 0.094-0.462 | Supported |  |
| 22 | verdict | In other words, on average a one-unit fall in Methanex's daily gas use came with about a quarter of a unit more gas burned at power stations that day. | H3 coefficient interpretation (regression in first differences, conditional on dF and weekday) | Supported | rewritten to add 'on average' and 'daily' |
| 23 | plain terms | New Zealand's electricity relies on hydro lakes. | Background; EA review s4 | Supported |  |
| 24 | plain terms | In dry years, gas-fired power stations make up the shortfall, but by these data the country's gas fields produced about two fifths less in 2025 than in 2018. | panel yearly mean F 408.1 (2018) vs 251.7 (2025): -38% | Supported | rewritten from 'producing less every year' (F rose in 2019, 2020, 2023) |
| 25 | plain terms | The largest gas user, the methanol maker Methanex, has acted as a safety valve: in August 2024 it stopped production and sold its gas to two power companies. | A1 | Supported |  |
| 26 | plain terms | Modelling for the Government on a liquefied gas import terminal found that in its most stressed 2028 scenario, the driest year would need 7 petajoules (PJ) of imported gas. | A5, A10 (MBIE note: modelling on an LNG import terminal) | Supported | rewritten from 'The Government is weighing a terminal' (tense not sourced) |
| 27 | plain terms | We asked how much gas Methanex freed up in dry spells since 2018, and how much power stations used. | study scope | Supported |  |
| 28 | plain terms | We compared Methanex's daily metered gas use with its usual level over the previous three months. | plan s0 primary baseline (90 days) | Supported |  |
| 29 | plain terms | From July to October 2024, Methanex used 6.6 PJ less than that level, just under 7 PJ. | Table 1 H1 6.61 PJ | Supported |  |
| 30 | plain terms | But the answer depends on what counts as "usual": three other reasonable choices give 3.8, 11.1 and 12.8 PJ. | S1 3.83, 11.11, 12.77 | Supported |  |
| 31 | plain terms | In three earlier dry spells, in 2018, 2020 and 2021, Methanex released at most 2.8 PJ. | Table 1: 1.13, 1.09, 2.83 PJ | Supported |  |
| 32 | plain terms | Power stations did not burn the freed gas one for one. | Table 2 H1: Methanex -54.8, power +4.9; H3 0.26 | Supported |  |
| 33 | plain terms | Across the five dry spells, when Methanex's use fell on a given day, power stations' use rose on average by only about a quarter as much. | H3 0.26 (0.09-0.46) | Supported | rewritten to add 'on average' |
| 34 | plain terms | Over July to October 2024, Methanex used 55 terajoules (TJ) a day less than in the three months before, and power stations only 5 TJ a day more. | Table 2 H1 row: -54.8 and +4.9 TJ/day | Supported |  |
| 35 | plain terms | Falling field production absorbed about 20 TJ a day. | Table 2 H1 row: field -20.4 TJ/day | Supported |  |
| 36 | plain terms | The rest went to other users, gas storage or pipeline stock, which these data do not separate. | Table 2 residual +29.5; A4 (storage injection) | Supported | rewritten to add pipeline stock |
| 37 | plain terms | So the 2024 release was about the size of the modelled import need, but most of it did not turn straight into electricity. | Table 1 (6.61 vs 7 PJ); Table 2 (+4.9 of 54.8 TJ/day) | Supported | rewritten from 'it did not turn straight into electricity' (some did) |
| 38 | Key results | **Table 1. | Table 1 caption | Supported |  |
| 39 | Key results | Release and pass-through by window.** Baseline = median Methanex offtake over the 90 days before the window. | plan section 1 baseline definition; analysis.json baseline_kind primary 90-day median | Supported |  |
| 40 | Key results | Release = Σ(baseline − offtake) over the window, net. | plan release definition; hand_traces h1 release_equals_days_x_mean_gap | Supported |  |
| 41 | Key results | Pass-through = same-day β with 95% week-block bootstrap CI. ![Daily gas use by Methanex and by power stations, 2018-2026](results/figures/fig1_daily_2018_2026.png) *Figure 1. | plan; analysis.json beta_ci (2,000 week-block resamples) | Supported |  |
| 42 | Key results | Seven-day means of daily gas use by Methanex (blue) and gas-fired power stations (orange). | fig1 caption; figures.py | Supported |  |
| 43 | Key results | Grey bands: the five storage-defined dry episodes. | fig1; episodes.json (5 episodes) | Supported |  |
| 44 | Key results | Dashed box: the H1 window.* ![The 2024 window](results/figures/fig2_2024_window.png) *Figure 2. | fig1/fig2 captions | Supported |  |
| 45 | Key results | Daily gas use, 2 April to 31 October 2024, with the preregistered baseline (dashed). | fig2; baseline 78.0 (analysis.json H1) | Supported |  |
| 46 | Key results | The H1 release is the area between the dashed line and the blue curve. | fig2; release = area (hand_traces) | Supported |  |
| 47 | Key results | Vertical line: 13 August 2024.* | fig2 caption | Supported |  |
| 48 | Key results | **Table 2. | Table 2 caption | Supported |  |
| 49 | Key results | Where the gas went: mean daily change in the window against the 90 days before (TJ/day, S6).** The residual is field production minus Methanex minus power stations. | analysis.json mass_balance_change; d_residual = dF - dM - dG | Supported |  |
| 50 | Key results | It includes other industrial and retail users and net injection into the Ahuroa gas store, which the workbook does not separate. | workbook columns (panel_checks.json): no storage or other-user columns | Supported |  |
| 51 | Key results | **The 2024 release in more detail.** | heading, no claim | Supported |  |
| 52 | Key results | **Around the deal (S2).** Over the 28 days before 13 August 2024, Methanex averaged 59.1 TJ/day and power stations 95.2 TJ/day. | analysis.json S2 before M 59.10, G 95.24 | Supported |  |
| 53 | Key results | Over the 28 days from 13 August, the figures were 2.9 and 109.1 TJ/day. | analysis.json S2 after M 2.87, G 109.08 | Supported |  |
| 54 | Key results | The ratio of the power-station rise to Methanex's fall is 0.25 (95% CI −0.24 to 0.74). | analysis.json S2 ratio 0.246, CI -0.242 to 0.745 | Supported |  |
| 55 | Key results | **The Electricity Authority's account matches.** | A3, A4 | Supported |  |
| 56 | Key results | Huntly's gas use rose from 40-50 TJ/day to about 60 TJ/day after the deal. | A3 (EA winter 2024 review) | Supported |  |
| 57 | Key results | Kupe outages on 27 August and 17-20 September cut it again. | A3 | Supported |  |
| 58 | Key results | Contact began injecting gas into Ahuroa storage after 13 August, and Nova by the end of August. | A4 | Supported |  |
| 59 | Key results | **Lags do not change the picture (S3).** Adding Methanex's changes on the two previous days gives a summed pass-through of 0.29 (−0.93 to 1.15). | analysis.json S3 beta_sum 0.290, CI -0.926 to 1.154 | Supported |  |
| 60 | Key results | **In electricity terms (S5).** At an assumed 7 to 11 GJ of gas per MWh, the 6.61 PJ would generate about 600 to 940 GWh. | analysis.json S5 H1 gwh_at_11 601, gwh_at_7 944; range labelled an assumption | Supported |  |
| 61 | Key results | This range is an assumption, not an estimate. | plan S5 (assumed heat rates) | Supported |  |
| 62 | Key results | It is not a measured contribution to supply, because most of the gas was not burned on the day it was released. ![Release by window](results/figures/fig3_release_by_window.png) *Figure 3. | analysis.json H1 dM -54.8 vs dG +4.9 TJ/day | Supported |  |
| 63 | Key results | Net release by window, with the three alternative baselines for H1 (dots) and the 7 PJ line.* ![Pass-through](results/figures/fig4_passthrough.png) *Figure 4. | fig3; S1 alternatives | Supported |  |
| 64 | Key results | Same-day pass-through with 95% week-block bootstrap intervals, and the preregistered thresholds.* | fig4 | Supported |  |
| 65 | Key results | **Timing (S7, descriptive).** The search starts 30 days before each episode. | analysis.json S7; plan S7 search window 30 d | Supported |  |
| 66 | Key results | In each of the four episodes with a baseline, Methanex's offtake first fell below 80% of its baseline before the episode began: 29, 17, 7 and 18 days before the episodes of October 2018, August 2020, February 2021 and July 2024. | analysis.json S7 days_from_start -29, -17, -7, -18 | Supported |  |
| 67 | Key results | The first figure is close to the search limit. | 29 of 30 days | Supported |  |
| 68 | Key results | These first dips include short trips. | panel.csv: 2024 dip 2 days; S7 first dates | Supported |  |
| 69 | Key results | In 2024 it was two days below the mark, 21 and 22 June, after which offtake recovered to its baseline by 25 June. | panel.csv M 2024-06-21 53.6, 06-22 44.9, 06-25 78.7 vs baseline 78.6 (D4) | Supported |  |
| 70 | Key results | S7 therefore says little about whether the releases were timed to storage. | rows 67-69 | Supported |  |
| 71 | What this does and does not show | **The volume answer is an accounting identity, and it is only as good as its baseline.** | heading; release = baseline minus offtake | Supported |  |
| 72 | What this does and does not show | The preregistered baseline, the median over 2 April to 30 June 2024, is 78.0 TJ/day. | analysis.json H1 baseline 78.03, 90 days to 30 Jun | Supported |  |
| 73 | What this does and does not show | Methanex was already well below its January to March level by then. | analysis.json S1 q1_2024_median 128.1 vs 78.0 | Supported |  |
| 74 | What this does and does not show | A baseline from before the cutback (January to March 2024, 128.1 TJ/day) gives 12.8 PJ. | analysis.json S1 q1_2024 release 12.77 | Supported |  |
| 75 | What this does and does not show | The same months of 2023 give 11.1 PJ. | analysis.json S1 same_months_2023 11.11 | Supported |  |
| 76 | What this does and does not show | Counting only use below a 50 TJ/day floor gives 3.8 PJ. | analysis.json S1 floor_50 3.83 | Supported |  |
| 77 | What this does and does not show | "Refuted" is therefore a statement about the preregistered baseline. | plan H1 rule; S1 | Supported |  |
| 78 | What this does and does not show | It does not mean the release was clearly smaller than the modelled need. | S1: 2 of 3 alternatives exceed 7 PJ | Supported |  |
| 79 | What this does and does not show | **The same-day pass-through answers a narrower question than "where did the gas go".** | heading | Supported |  |
| 80 | What this does and does not show | A pass-through well below 1 is consistent with the gas being stored, sold to other users, or offsetting falling field production. | analysis.json H1 mass balance: dF -20.4, residual +29.5; hedged 'consistent with' | Supported |  |
| 81 | What this does and does not show | The Electricity Authority reports storage injections from mid-August 2024. | A4 | Supported |  |
| 82 | What this does and does not show | It does not show that the released gas was wasted, nor that it failed to help electricity supply later. | scope statement; no test of later use | Supported |  |
| 83 | What this does and does not show | Most single-window intervals are too wide to separate 0.2 from 1, including the 2024 winter's. | analysis.json H1 CI -0.79 to 1.15; 2018 episodes -0.87 to 1.22, -0.76 to 1.20; Jul-Aug 2024 -0.47 to 1.29 (D4) | Supported |  |
| 84 | What this does and does not show | The 2020 and 2021 episodes' intervals exclude 1, and the pooled estimate is the most informative. | analysis.json 2020 -0.23 to 0.86, 2021 -0.03 to 0.37; H3 pooled 0.09 to 0.46 (D4) | Supported |  |
| 85 | What this does and does not show | **Storage-defined episodes miss releases made outside a dry spell.** | rows 86-88 (D4 item 3) | Supported |  |
| 86 | What this does and does not show | Methanex was idle from 14 May to 26 June 2025, and from 5 May to 22 June 2026. | panel.csv M < 1 TJ/day 2025-05-14..06-26 (44 d), 2026-05-05..06-22 (49 d); D3 item 3; plausibility note 3 | Supported |  |
| 87 | What this does and does not show | In May and June 2025, national storage stayed above its 10th percentile for the date. | storage_daily.csv: 0 of 61 days below p10 in May-Jun 2025 (D4) | Supported |  |
| 88 | What this does and does not show | So H2's episode rule, fixed in the lead before this study, does not count that release. | episodes.json (no 2025 episode); lead's rule | Supported |  |
| 89 | What this does and does not show | 2026 has no open daily storage series yet. | storage_daily.csv ends 2025-12-31 (HMD release used) | Supported |  |
| 90 | What this does and does not show | The May to June 2026 release, 3.6 PJ, is reported descriptively. | analysis.json S4 release 3.60; labelled descriptive | Exploratory-labelled |  |
| 91 | What this does and does not show | **What "national storage" means here.** | heading | Supported |  |
| 92 | What this does and does not show | It is the sum of seven lakes' active storage, converted with the HMD's own ratio of scheme storage energy to scheme volume (2000-2025 medians). | specific_energy.json; A9; storage.py | Supported |  |
| 93 | What this does and does not show | It is not the market operator's official series, and the percentile threshold depends on that construction. | construction stated; percentile on own series | Supported |  |
| 94 | What this does and does not show | **Metering.** | heading | Supported |  |
| 95 | What this does and does not show | The workbook has no blank cells, so a meter outage recorded as zero cannot be told apart from a true zero. | panel_checks.json missing_cells 0 for all columns (D2) | Supported |  |
| 96 | What this does and does not show | Long zero runs match known events (D2). | D2; plausibility note 3 | Supported |  |
| 97 | What this does and does not show | Field production is metered at welded points and is lower than gross production (`results/plausibility.md`). | plausibility note 1; A8 (112 PJ gross) | Supported |  |
| 98 | What this does and does not show | **The 7 PJ figure is a modelling output, not a target.** | heading; A5 | Supported |  |
| 99 | What this does and does not show | It comes from a draft slide pack for one stressed 2028 scenario. | A5 (MBIE 32086 slide pack) | Supported |  |
| 100 | What this does and does not show | That scenario assumes high demand, committed renewables only, two Rankine units and no Tariki storage. | A5 | Supported |  |
| 101 | What this does and does not show | The same model can call on Methanex diversion only while Methanex operates. | A6 | Supported |  |
| 102 | What this does and does not show | The study compares magnitudes. | method: release vs 7 PJ comparison | Supported |  |
| 103 | What this does and does not show | It does not test the model. | plan section 0 | Supported |  |
| 104 | What this does and does not show | **No causal claim.** The study measures what Methanex gave up and what power stations took up. | method | Supported |  |
| 105 | What this does and does not show | It does not estimate what would have happened without the 2024 deal. | no counterfactual model in plan | Supported |  |
| 106 | What this does and does not show | **Out of scope.** Concept's scenarios assume Methanex leaves New Zealand in 2027 or 2028. | A7 | Supported |  |
| 107 | What this does and does not show | Whether the circuit breaker exists after that is outside the data. | data end 2026-12-03 (panel_checks) | Supported |  |
