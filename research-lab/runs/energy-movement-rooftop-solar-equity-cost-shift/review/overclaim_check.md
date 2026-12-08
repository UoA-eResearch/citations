# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Who has rooftop solar in New Zealand, and who pays for it? | Title is a question; answered by H1 and H2 | Supported |  |
| 2 | plain terms | Rooftop solar lowers a household's power bill partly by cutting what it pays for the local poles and wires, mostly charged per unit of electricity. | plan section 0 (mechanism) | Supported |  |
| 3 | plain terms | The network company still collects the total revenue the regulator allows, so what solar homes stop paying is, in effect, recovered from everyone else. | plan section 0 (revenue cap) | Supported |  |
| 4 | plain terms | We asked two questions. | Structure sentence | Supported |  |
| 5 | plain terms | First, who has solar? | Structure sentence | Supported |  |
| 6 | plain terms | We counted the Electricity Authority's records of home solar in almost every neighbourhood and compared more and less deprived areas (NZDep2023 index), allowing for district and how rural an area is. | method; coverage.json | Supported |  |
| 7 | plain terms | Homes in the least deprived fifth of neighbourhoods are about 2.4 times as likely to have solar as homes in the most deprived fifth. | Table 1: RR(Q1/Q5) 2.41 (2.08 to 3.02), per-household rate ratio | Supported |  |
| 8 | plain terms | Each of the four ways we tried of counting the streets where counts are hidden for privacy gave the same answer. | results/summary.json H1.s1 lower/calib/upper all Supported (same count per hidden street) | Supported |  |
| 9 | plain terms | Much of the gap goes with home ownership and detached houses: once they are allowed for, it shrinks from 2.4 to about 1.3. | S4: RR(Q1/Q5) 2.41 -> 1.34 after owned share and separate-house share, same 1,879 units; descriptive | Supported | rewritten from 'Home ownership explains much of the gap' (S4 adds housing type too and is descriptive) |
| 10 | plain terms | Second, how big is the shift onto households without solar? | Structure sentence | Supported |  |
| 11 | plain terms | We used each network's published charges, the solar capacity on its network, and how much sunshine a typical panel turns into power there. | Data and method: r_e (Schedule 8), K_e (EA region file), Y_e (PVGIS-ERA5, modelled) | Supported |  |
| 12 | plain terms | Assuming a household uses 40% of its own solar output, the shift is about $10 a year per non-solar household nationally. | Table 3: national C $10.10 at s = 0.40; s is an assumption | Supported |  |
| 13 | plain terms | It is under $10 in only 13 of 29 networks, so our prediction that it would be small almost everywhere was wrong. | results/summary.json H2 counts 0.4 = 13 of 29 | Supported |  |
| 14 | plain terms | In a few networks it is $20 to $60 a year. | Table 4: five EDBs between $22.83 and $60.03 at s = 0.40 | Supported |  |
| 15 | plain terms | The amounts are modest. | Table 3 and S8: national $10.10 a year; S8 nets of −$9.62 to +$1.60 a household | Supported |  |
| 16 | plain terms | Spread evenly, households in the most deprived fifth of areas pay about $4 a year on average, and those in the least deprived fifth gain about $7. | results/summary.json S8_balanced_D8 Q5 +4.16, Q1 -6.56 | Exploratory-labelled |  |
| 17 | plain terms | This is a revenue transfer, not a full cost-benefit account. | What it does not show: H2 measures a revenue transfer | Supported |  |
| 18 | plain terms | Solar may also save networks money, and that is not counted here. | What it does not show: network cost savings not counted | Supported |  |
| 19 | Verdict | **H1 Supported, not fragile.** Residential rooftop solar per household is 2.41 times as common in the least deprived fifth of neighbourhoods (NZDep2023 quintile 1) as in the most deprived fifth (quintile 5). | h1_rr.csv mid rr 2.405 | Supported |  |
| 20 | Verdict | The 95% CI is 2.08 to 3.02 (TA cluster bootstrap). | h1_rr.csv mid ci 2.081-3.018 (TA cluster bootstrap) | Supported |  |
| 21 | Verdict | That allows for district and for how urban or rural an area is. | model: TA fixed effects + IUR2023 class (plan H1) | Supported |  |
| 22 | Verdict | Every treatment of suppressed street counts gives Supported: lower 2.88, calibrated 2.53, upper 2.19. | h1_rr.csv lower 2.88, calib 2.53, upper 2.19; all lower bounds > 1.5 rule | Supported |  |
| 23 | Verdict | **H2 Refuted** (not fragile under the preregistered Tasman check; the s = 0.25 leg is thin). | results/summary.json H2 verdict Refuted, D5b fragile false; results/tables/d8_review.json counts_yield085_westpower_mean_kw 0.25 = 25 | Supported |  |
| 24 | Verdict | The rule needed the network revenue avoided by residential solar to be under $10 a year per non-solar residential connection in at least 25 of the 29 distribution businesses (EDBs). | plan.md H2 rule | Supported |  |
| 25 | Verdict | Only **13 of 29** are under $10 at the central self-consumption share of 0.40, and 20 at 0.25. | results/summary.json H2 counts 13 / 20 | Supported |  |
| 26 | Verdict | The median across EDBs is $11.59 a year at 0.40. | results/summary.json H2 median_C 0.4 = 11.59 | Supported |  |
| 27 | Verdict | The EDBs run from $1.81 (Electricity Invercargill) to $60.03 (Westpower). | s11_edb_table.csv min 1.81 Invercargill, max 60.03 Westpower | Supported |  |
| 28 | Verdict | Nationally, the transfer is $19.7 million a year: $10.03 per non-solar residential connection. | results/summary.json H2 national_AR 0.4 19.66M, national_C 10.03 | Supported |  |
| 29 | Verdict | Splitting or not splitting the shared Tasman region does not change the verdict, and no preregistered sensitivity (S6) reaches 25 EDBs at s = 0.40, where 13 of 29 are far from 25. | results/summary.json D5b verdicts Refuted; S6 max at 0.4 = 16 | Supported |  |
| 30 | Verdict | The s = 0.25 leg is thinner: 20 of 29, 24 with the preregistered yield × 0.85 sensitivity, and 25 if D6's Westpower figure is added to that, which the rule would call Inconclusive (D8, post-result). | results/tables/d8_review.json counts_by_share 0.25 = 20; counts_yield085 24; counts_yield085_westpower_mean_kw 25 -> Inconclusive | Exploratory-labelled |  |
| 31 | Verdict | Corrected after review (D8): a parser error gave Network Waitaki a variable rate about three times too high. | results/tables/d8_review.json waitaki r 0.0447 (was 0.1411 in data/v1_pre_d8/tables/edb.csv) | Supported |  |
| 32 | Verdict | Fixing it moves one EDB under $10 at each share; the verdict is unchanged. | results/summary.json H2 counts vs data/v1_pre_d8/summary.json (19/12/7 -> 20/13/8) | Supported |  |
| 33 | Verdict | **Who bears it, by area** (S8, descriptive). | S8, labelled descriptive | Exploratory-labelled |  |
| 34 | Verdict | The transfer runs from more deprived to less deprived areas. | s8_incidence.csv: Q5 pays, Q1-Q4 gain | Exploratory-labelled |  |
| 35 | Verdict | If the avoided revenue is re-spread evenly over residential connections, balanced within each EDB (D8, post-result): | results/tables/d8_review.json S8_balanced | Exploratory-labelled |  |
| 36 | Verdict | households in quintile-5 areas, on average, pay a net $4.16 a year; | results/tables/d8_review.json S8_balanced midpoint Q5 +4.16 | Exploratory-labelled |  |
| 37 | Verdict | households in quintile-1 areas, on average, gain a net $6.56 a year. | results/tables/d8_review.json S8_balanced midpoint Q1 -6.56 | Exploratory-labelled |  |
| 38 | Verdict | The preregistered formula does not balance (it collects $16.6 million and credits $22.0 million on a $19.7 million transfer) and gave +$1.60 and −$9.62. | results/tables/d8_review.json S8_preregistered_totals paid 16.62M, saved 21.98M, AR 19.66M; results/summary.json S8_net_per_household +1.60/-9.62 | Supported |  |
| 39 | Abstract | New Zealand's Electricity Authority publishes residential solar installations by street. | A1 | Supported |  |
| 40 | Abstract | We joined the snapshot of 4 December 2026 to NZDep2023 deprivation, 2023 Census households and tenure for 1,880 harmonised SA2 neighbourhood units (1.78 million households). | h1_raw_by_quintile.csv: 1,880 units, 1,780,215 households; A1 snapshot (EA modified 2026-12-04) | Supported |  |
| 41 | Abstract | **H1.** A negative binomial model with territorial-authority (TA) fixed effects, urban-rural class and a log-households offset gives RR(Q1/Q5) = 2.41 (TA cluster bootstrap 95% CI 2.08 to 3.02). | h1_rr.csv mid | Supported |  |
| 42 | Abstract | The preregistered rule's verdict is Supported, and it holds under all four treatments of suppressed street counts. | h1_rr.csv four treatments, all Supported | Supported |  |
| 43 | Abstract | **H2.** Network revenue avoided by self-consumed solar is AR = s × r × K × Y. | plan H2 formula | Supported |  |
| 44 | Abstract | It is computed from DY2025 residential variable line charges (Commerce Commission information disclosures), the EA's residential solar capacity by network region, and PVGIS-ERA5 yields. | A6, A2, A8 | Supported |  |
| 45 | Abstract | Spread over non-solar residential connections, it is under $10 a year in 13 of 29 EDBs at s = 0.40 and 20 at s = 0.25, so the verdict is Refuted. | results/summary.json H2 counts 13 / 20, verdict Refuted | Supported |  |
| 46 | Abstract | **Secondaries.** | heading | Supported |  |
| 47 | Abstract | Adding home ownership and separate-house share lowers RR(Q1/Q5) to 1.34. | Results: RR 1.34 (1.08 to 1.66) on 1,879 units | Supported |  |
| 48 | Abstract | A model with tenure and housing type but no NZDep fits better than an NZDep-only model (AIC lower by 722). | results/summary.json S4_tenure aic_tenure_only 15,186 vs nzdep_only 15,908 | Supported |  |
| 49 | Abstract | Under DY2022 rates, before the low-fixed-charge phase-out, the national avoided revenue would have been 12% higher in nominal terms; part of that difference comes from parsing the two years by different rules (S7). | results/summary.json S7 ratio 0.895 (1/0.895 = 1.117); review/reviewer_checks/s7_parser_and_s_band.txt | Supported |  |
| 50 | What this shows, and what it does not | **It shows:** | heading | Supported |  |
| 51 | What this shows, and what it does not | Rooftop solar in New Zealand is concentrated in less deprived neighbourhoods, by about 2.4 to 1 between the extreme fifths. | h1_rr.csv 2.41 | Supported |  |
| 52 | What this shows, and what it does not | This holds within districts and urban-rural classes, and under every treatment of suppressed counts. | h1_rr.csv TA FE + IUR; four treatments | Supported |  |
| 53 | What this shows, and what it does not | The gradient is smooth across the deprivation deciles. | s3_decile_rr.csv monotone 2.87 to 1.10 | Supported |  |
| 54 | What this shows, and what it does not | Home ownership and detached housing account for much of it. | log RR 0.877 -> 0.293 with tenure + housing | Supported |  |
| 55 | What this shows, and what it does not | Under DY2025 tariffs, the network revenue avoided by self-consumed solar is about $10 a year per non-solar residential connection nationally. | s11_edb_table.csv national $10.10 | Supported |  |
| 56 | What this shows, and what it does not | It is over $10 in 16 of 29 networks and $20-60 in five. | results/tables/s11_edb_table.csv C_0.4 >= 10 for 16 EDBs; >= 20 for five | Supported |  |
| 57 | What this shows, and what it does not | Spread evenly, the transfer runs from more deprived areas to less deprived ones. | s8_incidence.csv | Supported |  |
| 58 | What this shows, and what it does not | **It does not show:** | heading | Supported |  |
| 59 | What this shows, and what it does not | **That solar households cause a net cost to others.** H2 measures a revenue transfer. | plan H2 definition | Supported |  |
| 60 | What this shows, and what it does not | Solar can lower network costs (peak demand, losses, deferred upgrades), and that is not counted. | not modelled; A9 (Concept 2017) | Supported |  |
| 61 | What this shows, and what it does not | Exports, the 2A peak-export rebate and battery behaviour are not modelled. | A13; not modelled | Supported |  |
| 62 | What this shows, and what it does not | Avoided revenue overstates the true cost shift wherever solar defers investment. | reasoning; hedged | Supported |  |
| 63 | What this shows, and what it does not | **The rate solar actually avoids.** r_e averages every per-kWh component, including controlled and off-peak load. | build.py edb_year: r_e = energy share x group revenue / energy | Supported |  |
| 64 | What this shows, and what it does not | Self-consumed solar displaces daytime use. | mechanism | Supported |  |
| 65 | What this shows, and what it does not | Under time-of-use tariffs daytime is often priced below the average (Vector's off-peak and summer components are about 1.8c/kWh against an r_e of 3.5c; reviewer's figures), so AR is probably overstated there. | review/review.md finding 4 (reviewer's figures) | Supported |  |
| 66 | What this shows, and what it does not | Where hot water is controlled, the uncontrolled rate solar displaces is above the average (Westpower about 12.5-13.2c against 11.6c). | review/review.md finding 4 (reviewer's figures) | Supported |  |
| 67 | What this shows, and what it does not | This bears directly on the thin s = 0.25 leg. | results/tables/d8_review.json counts_by_share 0.30/0.35 = 18/14 | Supported |  |
| 68 | What this shows, and what it does not | **Who finally pays.** C_e assumes the whole transfer falls on non-solar residential connections. | method: C_e = AR/(N - S) | Supported |  |
| 69 | What this shows, and what it does not | Under the revenue cap it is recovered across all consumer classes, and partly from solar households' own fixed charges, so C_e is an upper figure for the burden per residential connection (plan section 0). | plan section 0 | Supported |  |
| 70 | What this shows, and what it does not | **The self-consumption share.** It is assumed (0.40, band 0.25-0.60), not observed. | plan (s = 0.40, 0.25-0.60) | Supported |  |
| 71 | What this shows, and what it does not | H2's rule spans the band for that reason. | plan H2 rule | Supported |  |
| 72 | What this shows, and what it does not | **Household-level patterns.** Everything is by area. | method | Supported |  |
| 73 | What this shows, and what it does not | A deprived area can contain owners with solar, and a wealthy one renters without. | ecological caveat | Supported |  |
| 74 | What this shows, and what it does not | No individual-level data are used or implied. | method (area data only) | Supported |  |
| 75 | What this shows, and what it does not | **Causes.** NZDep, tenure and housing type overlap. | S4 coefficients | Supported |  |
| 76 | What this shows, and what it does not | S4 is descriptive. | plan S4 | Supported |  |
| 77 | What this shows, and what it does not | **Exact counts.** About 29,000 streets read "3 or less". | build_summary.json street_suppressed_rows_all 29,349 | Supported |  |
| 78 | What this shows, and what it does not | The synthetic check found that the midpoint treatment pulls the RR toward 1 (by about 7% at a true RR of 2.0 on the units analysed). | results/tables/d8_review.json synthetic_rule_units rel_bias_rr2_mid -0.069 | Supported |  |
| 79 | What this shows, and what it does not | The true gradient may therefore be somewhat steeper than 2.41; the lower treatment gives 2.88. | h1_rr.csv lower 2.88; hedged 'may' | Supported |  |
| 80 | What this shows, and what it does not | **The future.** Network pricing is changing in 2026-27, so these are DY2025 rates. | A12, A13 | Supported |  |
| 81 | What this shows, and what it does not | **Coverage (G2).** | heading | Supported |  |
| 82 | What this shows, and what it does not | Of 2,395 SA2 records, 2,269 have covariates. 126 are dropped: 125 have no NZDep decile and 1 has no households. | coverage.json sa2_covariates 2,395 / 2,269 / 126 (125 + 1) | Supported |  |
| 83 | What this shows, and what it does not | H1 uses 1,880 of 1,980 harmonised units: 99 have no NZDep decile and 1 has no households. | results/tables/coverage.json harmonised_units 1,880/1,980 (99, 1) | Supported |  |
| 84 | What this shows, and what it does not | 36 of 35,973 residential street rows carry an SA2 code in neither the 2018 nor the 2023 boundaries. | coverage.json street_rows_res 36 of 35,973 | Supported |  |
| 85 | What this shows, and what it does not | 32 SA2s overlap no EDB polygon. 39 SA2s take an EDB by the TA rule (Nelson City or Tararua). | coverage.json sa2_to_edb: dropped 32, TA rule 39 | Supported |  |
| 86 | What this shows, and what it does not | Two EDBs (Nelson Electricity and Network Tasman) take a split of the Tasman region. | coverage.json edb_rates fallback 2 | Supported |  |
| 87 | What this shows, and what it does not | Only 12 of 100,079 midpoint installations fall outside the analysis set. | plausibility.md (12 of 100,079) | Supported |  |
| 88 | What this shows, and what it does not | **Plausibility (G3)** is in `results/plausibility.md`: expected ranges written before the run, three hand traces from raw files (all matched), and invariants. | results/plausibility.md | Supported |  |
| 89 | What this shows, and what it does not | All but two quantities fell in their expected ranges. | plausibility.md table | Supported |  |
| 90 | What this shows, and what it does not | The analysis-set count fell outside because harmonised units replaced SA2s (D4). | plausibility.md; D4 | Supported |  |
| 91 | What this shows, and what it does not | C_e at s = 0.40 fell outside at both ends: Electricity Invercargill ($1.81) below and Westpower ($60.03) above. | plausibility.md C_e row: 1.81 and 60.03 outside $2-40 (D7) | Supported |  |
| 92 | What this shows, and what it does not | Both are traced in `results/plausibility.md`. | plausibility.md trace 2 (Westpower) and C_e row | Supported |  |
| 93 | What this shows, and what it does not | G3 missed two problems the review found: Network Waitaki's energy share of 1.00 and S8's unbalanced totals (D8). | review/review.md G3; deviations D8 | Supported |  |
| 94 | What this shows, and what it does not | Two invariants now check them (Σ paid = Σ saved = AR in the balanced S8; every energy share between 0 and 1). | results/plausibility.md section 4 additions; d8_review.json | Supported |  |
| 95 | H2: the avoided network revenue | **Table 3.** Number of EDBs (of 29) with C_e under $10 a year. | table caption | Supported |  |
| 96 | H2: the avoided network revenue | All values after the D8 fix to Network Waitaki's rate; the first version (19 / 12 / 7, median $11.84) is in `data/v1_pre_d8/` and `deviations.md`. | data/v1_pre_d8/summary.json H2 | Supported |  |
| 97 | H2: the avoided network revenue | The rule needs at least 25 at s = 0.40 and 0.60 for Supported; fewer than 25 at s = 0.40 and 0.25 gives Refuted. | plan.md H2 rule | Supported |  |
| 98 | H2: the avoided network revenue | **Figure 2** (`results/figures/f2_cost_shift_by_edb.png`) shows C_e for every EDB, with s = 0.40 as the dot and the 0.25-0.60 band as the bar. | figure caption | Supported |  |
| 99 | H2: the avoided network revenue | High values come from high uptake (Top Energy 8.9% of residential connections, Centralines 7.3%), high variable rates (Westpower $0.116/kWh, Aurora and OtagoNet $0.112), or both. | results/tables/s11_edb_table.csv S/N and r for Top Energy, Centralines, Westpower, Aurora, OtagoNet | Supported |  |
| 100 | H2: the avoided network revenue | The lowest come from low uptake and low rates (Electricity Invercargill 1.3%, Vector 2.7% at $0.035/kWh). | results/tables/s11_edb_table.csv Electricity Invercargill, Vector | Supported |  |
| 101 | H2: the avoided network revenue | **Table 4.** C_e at s = 0.40 by EDB, with its inputs (from `results/tables/s11_edb_table.csv`). | table caption | Supported |  |
| 102 | H2: the avoided network revenue | **Westpower (D6, post-result check, not preregistered).** The EA region file gives Westpower's residential segment 40.5 kW per installation, against 6.1 kW nationally, so some large systems are probably labelled residential. | results/tables/edb.csv Westpower K/S = 40.5; national 6.13 | Supported |  |
| 103 | H2: the avoided network revenue | The confirmatory number keeps the file as published. | plan: K_e as published | Supported |  |
| 104 | H2: the avoided network revenue | At 6.1 kW per installation, Westpower's C_e would be $5.66, $9.05 and $13.57 at s = 0.25, 0.40 and 0.60. | deviations D6 (6.1 kW) | Exploratory-labelled |  |
| 105 | H2: the avoided network revenue | The H2 counts would then be 21 and 14 at s = 0.25 and 0.40 (20 and 13 before the D8 fix). | results/tables/d8_review.json counts_westpower_mean_kw 21 / 14 | Exploratory-labelled |  |
| 106 | H2: the avoided network revenue | The verdict does not change. | results/tables/d8_review.json counts_westpower_mean_kw verdict Refuted | Exploratory-labelled |  |
| 107 | H2: the avoided network revenue | (Recomputed at the national mean of 6.13 kW, D8 gives $5.68, $9.09 and $13.64.) | results/tables/d8_review.json westpower_C_at_mean_kw 5.68 / 9.09 / 13.64 | Exploratory-labelled |  |
| 108 | H2: the avoided network revenue | **S6, preregistered sensitivities.** Number of EDBs under $10 at s = 0.25 / 0.40 / 0.60: | heading | Supported |  |
| 109 | H2: the avoided network revenue | DY2026 rates, scaled (DY2025 rate × the change in residential revenue per kWh to DY2026): 19 / 10 / 7. | results/summary.json S6 DY2026 scaled 19/10/7 | Supported |  |
| 110 | H2: the avoided network revenue | Distribution-only rates (no transmission): 21 / 16 / 8. | results/summary.json S6 distribution-only 21/16/8 | Supported |  |
| 111 | H2: the avoided network revenue | Yield × 0.85 (east- or west-facing or flatter roofs): 24 / 15 / 9. | results/summary.json S6 yield x 0.85 24/15/9 | Supported |  |
| 112 | H2: the avoided network revenue | Strict residential classifier: 16 / 11 / 6. | results/summary.json S6 strict 16/11/6 | Supported |  |
| 113 | H2: the avoided network revenue | None reaches 25 at s = 0.40. | results/summary.json S6 max at 0.4 = 16 | Supported |  |
| 114 | H2: the avoided network revenue | The s = 0.25 leg is close (D8, post-result): | heading (D8) | Exploratory-labelled |  |
| 115 | H2: the avoided network revenue | yield × 0.85 gives 24 there, and 25 with D6's Westpower figure, which the rule would call Inconclusive; | results/tables/d8_review.json counts_yield085 0.25 = 24; counts_yield085_westpower_mean_kw 0.25 = 25 | Exploratory-labelled |  |
| 116 | H2: the avoided network revenue | with Westpower at the national mean size, a uniform 11.5% cut in every avoided rate also reaches 25 (30% without that change); | results/tables/d8_review.json uniform_cut_to_25_at_s025 0.115 / 0.30 | Exploratory-labelled |  |
| 117 | H2: the avoided network revenue | at s = 0.30 and 0.35, 18 and 14 EDBs are under $10. | results/tables/d8_review.json counts_by_share 0.30 = 18, 0.35 = 14 | Exploratory-labelled |  |
| 118 | H2: the avoided network revenue | **S7, the low-fixed-charge phase-out.** The phase-out began on 1 April 2022. | S7 definition; 2022 phase-out start | Supported |  |
| 119 | H2: the avoided network revenue | Here the same solar stock is priced at two years' rates, with s = 0.40, in nominal dollars: | plan S7 | Supported |  |
| 120 | H2: the avoided network revenue | national AR under DY2022 rates: $22.0 million a year; | results/summary.json S7 AR_DY2022 21.96M | Supported |  |
| 121 | H2: the avoided network revenue | under DY2025 rates: $19.7 million (ratio 0.90). | results/summary.json S7 AR_DY2025 19.66M, ratio 0.895 | Supported |  |
| 122 | H2: the avoided network revenue | Networks moved revenue from per-kWh to fixed charges, so solar now avoids less of it, despite the general rise in line charges. | interpretation of S7 | Supported |  |
| 123 | H2: the avoided network revenue | Part of the fall is the parser: DY2022 is read with the D2 rule and DY2025 with D5a. | deviations D2, D5a | Supported |  |
| 124 | H2: the avoided network revenue | On the 25 EDBs the reviewer could parse both ways, one rule gives a fall of about 7% (reviewer's re-check after the D8 fix, `review/reviewer_checks/s7_parser_postfix.txt`). | review/reviewer_checks/s7_parser_postfix.txt dy2022_over_d2_2025 1.073 (reviewer's re-check) | Supported |  |
| 125 | H2: the avoided network revenue | **S8, incidence by area** (s = 0.40, avoided revenue re-spread evenly over residential connections). | heading | Supported |  |
| 126 | H2: the avoided network revenue | Net transfer per household a year (paid minus saved): Negative means the area's households, on average, save more through their own solar than they pay towards others'. | table definition | Supported |  |
| 127 | H2: the avoided network revenue | **The preregistered formula does not balance.** Over the analysis-set units in these EDBs, households (1.78 million) are fewer than residential connections (2.05 million), and midpoint installations (100,031) exceed the EA's residential count (89,298). | results/tables/d8_review.json S8_preregistered_totals households 1,778,397, N 2,049,953, mid 100,031, S 89,298 | Supported |  |
| 128 | H2: the avoided network revenue | So it collects $16.6 million and credits $22.0 million on a $19.7 million transfer. | results/tables/d8_review.json S8_preregistered_totals paid 16.62M, saved 21.98M, AR 19.66M | Supported |  |
| 129 | H2: the avoided network revenue | The balanced row rescales what is paid and what is saved to each EDB's AR. | d8_review.py balanced S8 definition | Exploratory-labelled |  |
| 130 | H2: the avoided network revenue | With the calibrated counts it runs from −$6.93 to +$4.35. | results/tables/d8_review.json S8_balanced calibrated -6.93 to +4.35 | Exploratory-labelled |  |
| 131 | H2: the avoided network revenue | In it, quintiles 3 and 4 are net payers. | results/tables/d8_review.json S8_balanced midpoint Q3 +0.87, Q4 +2.78 | Exploratory-labelled |  |
| 132 | H2: the avoided network revenue | This is descriptive: | caveat | Supported |  |
| 133 | H2: the avoided network revenue | households and ICPs differ; | caveat | Supported |  |
| 134 | H2: the avoided network revenue | solar counts by SA2 are suppressed; | caveat | Supported |  |
| 135 | H2: the avoided network revenue | the even re-spread is an assumption about how networks recover revenue. | caveat | Supported |  |
| 136 | H2: the avoided network revenue | **S9, against Concept Consulting (2017).** Avoided line-charge revenue per solar installation is $138, $220 and $330 a year at s = 0.25, 0.40 and 0.60. | results/summary.json S9 137.6 / 220.1 / 330.2 | Supported |  |
| 137 | H2: the avoided network revenue | Concept reported that solar cut a household's bill by about $450 a year while saving networks about $200, leaving about $250 to be recovered from others. | attribution_ledger A9 (RNZ 2017) | Supported |  |
| 138 | H2: the avoided network revenue | The quantities differ: | caveat | Supported |  |
| 139 | H2: the avoided network revenue | Concept's figure covers the whole bill and nets off a network saving. | A9 | Supported |  |
| 140 | H2: the avoided network revenue | Ours counts line charges only and nets nothing off. | method | Supported |  |
| 141 | H2: the avoided network revenue | Our $220 is the line-charge part of the bill saving, before any network saving. | results/summary.json S9 0.4 = 220 | Supported |  |
| 142 | H2: the avoided network revenue | Concept's 2017 systems were also smaller than today's 6.1 kW average. | review/review.md 8.5; results/tables/edb.csv national kW per installation 6.13 | Supported |  |
