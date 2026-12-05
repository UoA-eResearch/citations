# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do New Zealand's lines companies over-forecast peak demand? Five-year network forecasts ran a median 2.6% high and substation forecasts 6.2% high, both below the bars set in advance; in an exploratory check, plans written in 2022-2024 overshot more | Table 1 H1 2.6%, H2 6.2%; Table 3 / E7 (exploratory label in title) | Supported | Rewritten from 'plans written since 2022 have overshot more' (unlabelled exploratory; included the 2025 plan's 4.1%) |
| 2 | standfirst | New Zealand's 29 electricity distributors ("lines companies") publish forecasts of their networks' peak demand every year, in asset management plans that set out the network investment they intend. | [A7] clauses 11.8 and 11.9 | Supported |  |
| 3 | standfirst | This study checks a decade of those forecasts against the peaks the same companies later disclosed as realised. | plan.md section 0; Table 1 | Supported |  |
| 4 | standfirst | It covers whole networks and their zone substations (about 480 usable forecast-outcome pairs per plan year), all from the Commerce Commission's open information disclosure data. | coverage.json; substation pairs per vintage 451-502 (analysis S3 counts) | Supported |  |
| 5 | standfirst | The plan was committed before any demand value was read, and the analysis code before it ran. | git 643e4e2c (plan) and 57b2e323 (code) precede analysis.json | Supported |  |
| 6 | verdict | **Verdict: H1 Refuted.** | analysis.json H1 verdict | Supported |  |
| 7 | verdict | **The hypothesis.** In plans of 2013-2021, five-year-ahead forecasts of network peak demand exceed the realised peak by a median of at least 5%, with a 95% interval excluding zero. | plan.md section 1 | Supported |  |
| 8 | verdict | **The result.** The median over-forecast is **2.6%** (95% interval 1.0% to 4.0%; log ratio 0.0256, interval 0.0104 to 0.0397), across 256 forecast-outcome pairs from 29 distributors. | analysis.json H1: 0.0256 [0.0104, 0.0397], n 256, 29 EDBs | Supported |  |
| 9 | verdict | **Why Refuted.** The whole interval lies below the 5% bar (log 0.0488), so the rule set in advance says Refuted. | 0.0397 < 0.0488 | Supported |  |
| 10 | verdict | Forecasts did run high on average, by less than predicted: 64% of pairs over-forecast. | H1 share_over 0.6406; CI excludes 0 | Supported |  |
| 11 | verdict | **H2 Refuted.** | analysis.json H2 verdict | Supported |  |
| 12 | verdict | **The hypothesis.** The implied five-year zone-substation forecast (utilisation +5 × firm capacity +5) exceeds the peak reported five years later by a median of at least 8%. | plan.md section 1 | Supported |  |
| 13 | verdict | **The result.** The median is **6.2%** (4.4% to 7.5%; log 0.0600, interval 0.0429 to 0.0727) over 4,321 matched pairs. 96.6% of substations were matched to the plan five years later. | analysis.json H2: 0.0600 [0.0429, 0.0727], n 4,321, match 0.966 | Supported |  |
| 14 | verdict | **Why Refuted.** The interval's upper end lies below the 8% bar (log 0.0770). | 0.0727 < 0.0770 | Supported |  |
| 15 | verdict | This is the narrowest call in the study: a wider 98.5% interval (exploratory, D3) still ends at log 0.0754. | explore_checks E5 H2 upper 0.0754 | Exploratory-labelled | Added '(exploratory, D3)' |
| 16 | verdict | **H3 Supported.** | analysis.json H3 verdict | Supported |  |
| 17 | verdict | **The hypothesis.** The over-forecast is at least 5 points larger at substations the distributor flagged as capacity-constrained within five years. | plan.md section 1 | Supported |  |
| 18 | verdict | **The result.** The median over-forecast is 10.8% at flagged substations and 5.2% at unflagged ones: a gap of | H3 medians 0.103 / 0.0511 -> 10.8% / 5.2% | Supported |  |
| 19 | verdict | **5.2 log points** (95% interval 3.0 to 7.0). | H3 diff 0.0519 [0.0301, 0.0704] | Supported |  |
| 20 | verdict | **Caution.** The flag mostly marks substations whose own forecast exceeds their firm capacity. | E3_H3_within_util5_ge_1: 545 of 793 flagged pairs have utilisation +5 >= 1 | Supported |  |
| 21 | verdict | Some gap of this kind is expected even if forecasts were merely noisy (regression to the mean); the study did not estimate how large. | Reasoning; not quantified | Supported | Rewritten from 'A gap like this is expected even if...' to 'Some gap of this kind is expected...; the study did not estimate how large' |
| 22 | verdict | In exploratory checks (D3) the gap is 4.7 points where firm capacity was unchanged, and 3.4 points (interval −2.0 to 6.9) where the distributor added no new substation (Figure 3, and *What this does and does not show*). | E2: S6 0.0469, S7 0.0341 [-0.0197, 0.0693] | Exploratory-labelled | Rewritten: cited Figure 3 for a transfer claim it does not show; now gives the E2 numbers labelled exploratory |
| 23 | verdict | **Exploratory: plans written in 2022-2025 overshot more** (D3, after the results). | D3 | Exploratory-labelled |  |
| 24 | verdict | At one to four years ahead, their median over-forecast was **4.1% to 8.8%**, against 0.7% to 2.1% for plans of 2013-2021 at the same horizons. | E4 h1-h4: new 4.1-8.8%, old 0.7-2.1% | Exploratory-labelled |  |
| 25 | verdict | For the same target year, the plans of 2022-2024 forecast higher than those of 2020-2021. | E7: 2025 and 2026 targets, plans 2022-2024 vs 2020-2021 | Exploratory-labelled | Rewritten from 'the later plans forecast higher' (the 2025 plan was lower than 2024's) |
| 26 | verdict | The 2026 peak was over-forecast by 3.1% in the 2021 plan, but by 8.1%, 10.0% and 9.5% in the plans of 2022, 2023 and 2024. | E7 2026: 3.1, 8.1, 10.0, 9.5 | Exploratory-labelled |  |
| 27 | verdict | The network forecasts in every plan from 2022 to 2026, and the substation forecasts from 2022-2024, are frozen and hashed, so they can be scored as each year's figures arrive (S8). | prospective_seal.json note: 12c 2022-2026, 12b 2022-2024 | Supported | Rewritten: substation forecasts are frozen only for 2022-2024 (D1.3) |
| 28 | plain terms | New Zealand's 29 lines companies publish plans, usually every year, that forecast the highest load their networks will have to carry over the next few years. | 12c vintages per EDB 14 (Powerco 11, Nelson 13) | Supported | Rewritten from 'Every year, each ... publishes' to 'usually every year' |
| 29 | plain terms | Those forecasts are part of the case for building new substations and lines. | [A7] clauses 11.8, 11.9 | Supported |  |
| 30 | plain terms | We found no published check of whether they come true. | SCOPING.md novelty searches | Supported |  |
| 31 | plain terms | We took every plan from 2013 to 2021 and compared each forecast of the peak five years ahead with the peak the same company later reported. | H1 pairs: 259 attempted over vintages 2013-2021 | Supported |  |
| 32 | plain terms | Before looking, we set two bars. | plan.md section 1 | Supported |  |
| 33 | plain terms | Network-wide forecasts should prove at least 5% too high on average. | plan.md H1 | Supported |  |
| 34 | plain terms | Forecasts for individual substations, the local hubs that step voltage down for a town or suburb, should prove at least 8% too high. | plan.md H2 | Supported |  |
| 35 | plain terms | Forecasts did run high, but by less than that: - forecasts for whole networks were about 2.6% above what happened; - forecasts for substations were about 6.2% above what happened. | Table 1 | Supported |  |
| 36 | plain terms | Both are above zero by more than chance would explain, but below the bars, so the study counts both predictions as wrong. | H1, H2 lower bounds > 0; verdicts Refuted | Supported |  |
| 37 | plain terms | One effect also passed its bar: forecasts for substations the companies said would run out of spare capacity overshot about 5 points more than the rest. | H3 Supported, diff 5.2 points | Supported |  |
| 38 | plain terms | Part of that may be expected anyway: a forecast that happens to come out high is the one most likely to raise a capacity warning. | Reasoning (regression to the mean); Figure 3 | Supported | Rewritten from 'That is partly what you would expect anyway' to 'Part of that may be expected anyway' |
| 39 | plain terms | One pattern we did not test for stands out. | D3 | Exploratory-labelled |  |
| 40 | plain terms | Plans written in 2022-2024 overshot the 2025 and 2026 peaks by about 7-10%. | E7: 2022-2024 plans 6.7-10.0% for 2025-2026 | Exploratory-labelled | Rewritten from 'since 2022 ... 7-10%' (the 2025 plan overshot 2026 by 4.1%) |
| 41 | plain terms | Plans written a year or two earlier had overshot the same peaks by 1-3%. | E7: 2020-2021 plans 0.9-3.1% | Exploratory-labelled |  |
| 42 | plain terms | We have locked in today's forecasts so the next five years can test this. | S8 seal | Supported |  |
| 43 | plain terms | This does not show that the companies forecast badly on purpose: the rules don't say whether a forecast should be a best guess or a cautious planning figure. | [A8] | Supported |  |
