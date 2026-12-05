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
