# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Would tilting New Zealand's inflow record toward a trend have forecast dry years better? No: −4.1% (95% CI −15.1 to +4.6), though the winter share of South Island inflow has risen 3.4 points | backtest_results.json H1 R −0.041 [−0.151, +0.046]; H2 Δ 3.40 | Overstated | 'No:' is too flat for a fragile Refuted -> 'Not in 49 years of backtests: −4.1% ...; the South Island's winter share of inflow rose 3.4 points' |
| 2 | standfirst | New Zealand's electricity risk curves model future hydro inflows from the historical inflow record. | ledger A8 (SOSFIP 2026 cl 6.1(c)) | Supported |  |
| 3 | standfirst | This study asked whether a forecast that shifts each past year along a fitted trend would have predicted the next 52 weeks of national inflow energy better than one that counts every past year equally. | plan.md section 0-1 | Supported |  |
| 4 | standfirst | It backtested 2,548 weekly forecasts from 1976 to 2024 on the Electricity Authority's Hydrological Modelling Dataset. | backtest_results.json n_origins 2548; ledger A1 | Supported |  |
| 5 | standfirst | It also asked whether winter's share of South Island inflow has grown. | plan.md H2 | Supported |  |
| 6 | standfirst | The plan and code were committed before any inflow value was looked at. | git: plan cd017ab before fetch; backtest code f3b348c/409b342 before backtest.py ran; build_series printed counts only | Partially supported | -> 'The plan was committed before any inflow data were downloaded, and the backtest code before it ran.' |
| 7 | verdict | **Verdict: H1 Refuted (fragile), H3 Refuted (fragile), H2 Supported.** | backtest_results.json verdict_rule; verdicts.json; D2 widened | Supported |  |
| 8 | verdict | **Primary (H1).** Shifting each past year by a fitted linear trend (ensemble E2) changed the 10%-quantile pinball loss by **−4.1%** relative to the equal-weight record (E0). | backtest_results.json H1 R −0.0409 | Supported |  |
| 9 | verdict | Negative means E2 was worse. | definition R = 1 − ΣL(E2)/ΣL(E0) | Supported |  |
| 10 | verdict | 95% CI −15.1% to +4.6%; 2,548 weekly origins, 1976-2024; national energy inflow over 52 weeks. | backtest_results.json H1 ci95 [−0.1511, +0.0464], n 2548 | Supported |  |
| 11 | verdict | The preregistered bar for Supported was an improvement of at least 5% with an interval above 0. | plan.md section 1 H1 rule | Supported |  |
| 12 | verdict | The interval lies wholly below +5%, so H1 is Refuted. | backtest_results.json H1 upper 0.0464 < 0.05 | Supported |  |
| 13 | verdict | **H3, the 4% alert level.** −6.2% (−18.9% to +3.3%), also Refuted. | backtest_results.json H3 R −0.0621 [−0.1885, +0.0332] | Supported |  |
| 14 | verdict | **Both Refuted verdicts are fragile.** | backtest_results.json verdict_widened Inconclusive for H1 and H3 | Supported |  |
| 15 | verdict | On synthetic histories, the block-bootstrap intervals covered the true value 88.5% of the time, not 95% (D2). | synthetic_check.csv / synthetic_blocks.csv block 3 coverage 0.885 | Supported |  |
| 16 | verdict | Widened by the factor that would correct that (×1.38, fixed before the real run), the intervals reach +8.0% (H1) and +6.9% (H3). | backtest_results.json ci95_widened H1 upper +0.0796, H3 upper +0.0694; WIDEN 1.38 committed in 409b342 before backtest | Supported |  |
| 17 | verdict | Both verdicts then become Inconclusive. | backtest_results.json verdict_widened | Supported |  |
| 18 | verdict | What does not change: the point estimate shows E2 losing, and it sits at the centre of what a world with no trend produces (Figure 1). | synthetic_check.csv null mean R −0.0395 vs real −0.0409; Figure 1 | Supported |  |
| 19 | verdict | **H2.** The May-September share of annual South Island inflow energy rose from **31.0%** (1932-1976) to | backtest_results.json H2 mean_1932_1976 30.98 | Supported |  |
| 20 | verdict | **34.4%** (1981-2025), a difference of **+3.4 points** (95% CI +1.0 to +5.9). | backtest_results.json H2 mean_1981_2025 34.37, Δ 3.40 [1.00, 5.89] | Supported |  |
| 21 | verdict | It clears the 2-point bar, so H2 is Supported. | plan.md H2 rule; Δ ≥ 2 and lower bound > 0 | Supported |  |
| 22 | verdict | Every one of the seven South Island lakes shows a rising winter share, with an interval above zero (Figure 4). | lake_trends.csv share_ci_lo > 0 for TEK PKI OHU HWE WAN TAU MAN | Supported |  |
| 23 | verdict | Annual totals show no clear trend except at Wānaka. | lake_trends.csv: only WAN annual CI excludes 0 | Supported |  |
| 24 | verdict | **Why the trend shift loses.** E2 beat E0 in 35 of 49 origin years. | year_loss_differences.csv: saved_by_E2 > 0 in 35 of 49 | Supported |  |
| 25 | verdict | Three dry years, though, cost it more than it gained in all the others (origin years 1991, 2005 and 2011, whose next 52 weeks came in 13-17% below the long-run mean). | year_loss_differences.csv: worst three −50,548 vs other 46 years net +15,755; outcomes −12.8/−14.7/−16.9% | Partially supported | 'more than it gained in all the others' -> 'more than it gained, net, in all the other years ... about 13-17%'; table cited |
| 26 | verdict | In each, a recent upward slope had lifted E2's dry-year quantile just before a dry year arrived. | year_loss_differences.csv mean slopes +20.7, +12.7, +7.0 | Overstated | slope is a mean over 52 origins, not each -> 'the fitted slope was upward on average (+7 to +21 GWh a year), which lifted E2's low quantile just before a dry year' |
| 27 | verdict | **Other checks agree:** | table of secondaries | Supported |  |
| 28 | verdict | a recent-40-years ensemble (E1) is no better: −1.2% (−5.2% to +1.8%); | backtest_results.json S1 τ0.10 −0.0117 [−0.0516, +0.0178] | Supported |  |
| 29 | verdict | nor are 13- and 26-week horizons; | backtest_results.json S2 h91/h182 τ0.10 E2 and E1 CIs include 0 | Supported |  |
| 30 | verdict | nor are origins from 1990 only: −8.9% (−24.0% to +3.3%); | backtest_results.json S4 τ0.10 −0.0894 [−0.2398, +0.0329] | Supported |  |
| 31 | verdict | nor is either island alone; in the North Island, E2 is worse with an interval below zero. | backtest_results.json S3 SI −0.0255 [−0.1237, +0.0544]; NI −0.0738 [−0.1440, −0.0130] | Supported |  |
| 32 | verdict | **Size of the difference.** For origins in 2024: | backtest_results.json S9 | Supported |  |
| 33 | verdict | E2's 10% quantile of 52-week national inflow is 347 GWh (2.2%) above E0's; | backtest_results.json S9 mean_q E2 16,073 − E0 15,726 = 347 (2.2%) | Supported |  |
| 34 | verdict | for the May-September 2024 window, it is 742 GWh (14.0%) above. | backtest_results.json S9 maysep2024 6,032 − 5,291 = 742 (14.0%) | Supported |  |
| 35 | verdict | **Winter windows on their own** (exploratory, chosen after the results, D3): E2 is no better, at −2.9% (−17.1% to +8.9%). <!-- figures --> ![The real record's skill against synthetic histories](results/figures/fig1_synthetic_vs_real.png) | exploratory_winter.json NZ τ0.10 −0.0287 [−0.1713, +0.0891]; D3 | Exploratory-labelled |  |
| 36 | plain terms | Every week, New Zealand's grid operator estimates the risk of the hydro lakes running too low to keep the lights on. | ledger A8: SOSFIP cl 6.1AA requires the system operator to determine and publish risk curves; weekly cadence not checked | Overstated | drop 'Every week' -> 'New Zealand's grid operator publishes estimates of the risk ...' |
| 37 | plain terms | The rules require that estimate to use the historical record of how much water flowed into the lakes. | ledger A8 | Supported |  |
| 38 | plain terms | A natural way to do that is to treat every past year as equally likely to come round again. | framing; equal weighting stated as this study's reading (A8 conditions) | Supported |  |
| 39 | plain terms | If the climate is shifting, though, old years might mislead, and a forecast that leans the record toward recent trends might do better. | framing of the question | Supported |  |
| 40 | plain terms | We tested that idea on the Electricity Authority's daily inflow data for the nine big storage lakes, back to 1931. | ledger A1 (1931-07-01 start) | Supported |  |
| 41 | plain terms | We pretended to stand at each week from 1976 to 2024 and forecast the next year's inflow using only the years before. | plan.md section 0 origins 1976-2024; members before origin (G3 invariants) | Supported |  |
| 42 | plain terms | We did this two ways: counting every past year equally, and shifting each past year along the trend fitted to the years before it. | plan.md E0 and E2 definitions | Supported |  |
| 43 | plain terms | Then we checked which forecast better captured the low end of what actually happened, the dry years that matter for security of supply. | τ = 0.10 / 0.04 pinball losses | Supported |  |
| 44 | plain terms | The trend-shifted forecast was not better. | backtest_results.json H1 R −0.041 | Supported |  |
| 45 | plain terms | It won in most years, but it was badly wrong in a few dry years, when a run of wet years had pushed its trend line up just before a dry one arrived. | year_loss_differences.csv; 'a run of wet years' not shown | Overstated | -> 'when its fitted trend had risen just before a dry year arrived' |
| 46 | plain terms | Those few years outweighed everything else. | year_loss_differences.csv worst three outweigh the rest | Supported |  |
| 47 | plain terms | The test's uncertainty is larger than its standard intervals suggest, so the honest summary is that the trend shift showed no advantage, not that it can never help. | D2 coverage 88.5%; widened verdicts Inconclusive | Supported |  |
| 48 | plain terms | Separately, the timing of South Island inflows has changed. | backtest_results.json H2 | Supported |  |
| 49 | plain terms | About 34% of each year's inflow now arrives in May to September, against 31% before 1977, and every South Island lake shows the shift. | backtest_results.json H2 period means; lake_trends.csv | Partially supported | 'now arrives ... before 1977' -> 'On average, 34% ... arrived in May to September in 1981-2025, against 31% in 1932-1976' |
| 50 | plain terms | The total amount of water each year has not clearly changed. | lake_trends.csv annual CIs include 0 except Wānaka | Partially supported | -> 'The total amount each year has not clearly changed, except at Lake Wānaka.' |
