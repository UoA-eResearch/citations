# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Who has rooftop solar in New Zealand, and who pays for it? | Title is a question; answered by H1 and H2 | Supported |  |
| 2 | plain terms | Rooftop solar lowers a household's power bill partly by cutting what it pays for the local poles and wires. | Data and method: AR_e = s × r_e × K_e × Y_e (variable line charges avoided by self-consumption) | Supported |  |
| 3 | plain terms | In most networks, most of those charges are levied per unit of electricity used. | Data and method, r_e: energy share median 0.62, above half in 20 of 29 EDBs | Supported | rewritten from 'Those charges are mostly levied per unit of electricity used' (true for most networks, not all) |
| 4 | plain terms | The network company still collects the total revenue the regulator allows it. | Revenue-cap regulation (plan.md H2 definition); stated as the study's framing | Supported |  |
| 5 | plain terms | So what solar homes stop paying is, in effect, recovered from everyone else through slightly higher charges. | Same framing; 'in effect' and the transfer caveat in What it does not show | Supported |  |
| 6 | plain terms | We asked two questions. | Structure sentence | Supported |  |
| 7 | plain terms | First, who has solar? | Structure sentence | Supported |  |
| 8 | plain terms | We counted the Electricity Authority's records of home solar installations in almost every neighbourhood of New Zealand and compared more and less deprived areas, using the standard deprivation index (NZDep2023). | 1,880 of 1,980 harmonised units (100 without NZDep decile or households); NZDep2023 deciles | Supported | rewritten from 'every neighbourhood ... richer and poorer areas' (NZDep measures deprivation, not wealth; 100 units dropped) |
| 9 | plain terms | We allowed for district and for how rural an area is. | H1 model: TA fixed effects and urban-rural class | Supported |  |
| 10 | plain terms | Homes in the least deprived fifth of neighbourhoods are about 2.4 times as likely to have solar as homes in the most deprived fifth. | Table 1: RR(Q1/Q5) 2.41 (2.08 to 3.02), per-household rate ratio | Supported |  |
| 11 | plain terms | Every way of handling the streets where counts are hidden for privacy gave the same answer. | Table 1: all four treatments Supported (2.19 to 2.88) | Supported |  |
| 12 | plain terms | Much of the gap goes with home ownership and detached houses: once they are allowed for, it shrinks from 2.4 to about 1.3. | S4: RR(Q1/Q5) 2.41 -> 1.34 after owned share and separate-house share, same 1,879 units; descriptive | Supported | rewritten from 'Home ownership explains much of the gap' (S4 adds housing type too and is descriptive) |
| 13 | plain terms | Second, how big is the shift onto households without solar? | Structure sentence | Supported |  |
| 14 | plain terms | We used each network's published charges, the solar capacity on its network, and how much sunshine a typical panel turns into power there. | Data and method: r_e (Schedule 8), K_e (EA region file), Y_e (PVGIS-ERA5, modelled) | Supported |  |
| 15 | plain terms | Assuming a household uses 40% of its own solar output, the shift is about $10 a year per non-solar household nationally. | Table 3: national C $10.10 at s = 0.40; s is an assumption | Supported |  |
| 16 | plain terms | It is under $10 in only 12 of 29 networks, so our prediction that it would be small almost everywhere was wrong. | Table 3: 12 of 29 at s = 0.40; H2 Refuted | Supported |  |
| 17 | plain terms | In a few networks it is $20 to $60 a year. | Table 4: five EDBs between $22.83 and $60.03 at s = 0.40 | Supported |  |
| 18 | plain terms | The amounts are modest. | Table 3 and S8: national $10.10 a year; S8 nets of −$9.62 to +$1.60 a household | Supported |  |
| 19 | plain terms | Spread evenly, they run from more deprived areas to less deprived ones. | S8: net per household −$9.62 (Q1) to +$1.60 (Q5) under an even re-spread | Supported | rewritten from 'they run in one direction: from poorer areas to better-off ones' (depends on the even re-spread; deprivation, not income) |
| 20 | plain terms | This is a revenue transfer, not a full cost-benefit account. | What it does not show: H2 measures a revenue transfer | Supported |  |
| 21 | plain terms | Solar may also save networks money, and that is not counted here. | What it does not show: network cost savings not counted | Supported |  |
| 22 | Verdict | **H1 Supported, not fragile.** Residential rooftop solar per household is 2.41 times as common in the least deprived fifth of neighbourhoods (NZDep2023 quintile 1) as in the most deprived fifth (quintile 5). | h1_rr.csv mid rr 2.405 | Supported |  |
| 23 | Verdict | The 95% CI is 2.08 to 3.02 (TA cluster bootstrap). | h1_rr.csv mid ci 2.081-3.018 (TA cluster bootstrap) | Supported |  |
| 24 | Verdict | That allows for district and for how urban or rural an area is. | model: TA fixed effects + IUR2023 class (plan H1) | Supported |  |
| 25 | Verdict | Every treatment of suppressed street counts gives Supported: lower 2.88, calibrated 2.53, upper 2.19. | h1_rr.csv lower 2.88, calib 2.53, upper 2.19; all lower bounds > 1.5 rule | Supported |  |
| 26 | Verdict | **H2 Refuted, not fragile.** The rule needed the network revenue avoided by residential solar to be under $10 a year per non-solar residential connection in at least 25 of the 29 distribution businesses (EDBs). | plan H2 rule | Supported |  |
| 27 | Verdict | Only **12 of 29** are under $10 at the central self-consumption share of 0.40, and 19 at 0.25. | s11_edb_table.csv C_0.4 under 10: 12; C_0.25: 19 | Supported |  |
| 28 | Verdict | The median across EDBs is $11.84 a year at 0.40. | s11_edb_table.csv C_0.4 median 11.84 | Supported |  |
| 29 | Verdict | The EDBs run from $1.81 (Electricity Invercargill) to $60.03 (Westpower). | s11_edb_table.csv min 1.81 Invercargill, max 60.03 Westpower | Supported |  |
| 30 | Verdict | Nationally, the transfer is $19.8 million a year: $10.10 per non-solar residential connection. | s11_edb_table.csv sum AR_0.4 19.8M / (N - S) = 10.10 | Supported |  |
| 31 | Verdict | Splitting or not splitting the shared Tasman region does not change the verdict. | Results D5b rows: unsplit 11 or 12 of 29 at s = 0.40 | Supported |  |
| 32 | Verdict | Neither does any of the preregistered sensitivities (S6): none reaches 25 EDBs at s = 0.40. | Results S6 table: max at s = 0.40 below 25 | Supported |  |
| 33 | Verdict | **Who bears it, by area** (S8, descriptive). | S8, labelled descriptive | Exploratory-labelled |  |
| 34 | Verdict | The transfer runs from more deprived to less deprived areas. | s8_incidence.csv: Q5 pays, Q1-Q4 gain | Exploratory-labelled |  |
| 35 | Verdict | If the avoided revenue is re-spread evenly over residential connections: | S8 method | Exploratory-labelled |  |
| 36 | Verdict | households in quintile 5 pay a net $1.60 a year; | s8_incidence.csv Q5 net +1.596 | Exploratory-labelled |  |
| 37 | Verdict | households in quintile 1 gain a net $9.62 a year. | s8_incidence.csv Q1 net -9.615 | Exploratory-labelled |  |
| 38 | Abstract | New Zealand's Electricity Authority publishes residential solar installations by street. | A1 | Supported |  |
| 39 | Abstract | We joined the snapshot of 4 December 2026 to NZDep2023 deprivation, 2023 Census households and tenure for 1,880 harmonised SA2 neighbourhood units (1.78 million households). | h1_raw_by_quintile.csv: 1,880 units, 1,780,215 households; A1 snapshot (EA modified 2026-12-04) | Supported |  |
| 40 | Abstract | **H1.** A negative binomial model with territorial-authority (TA) fixed effects, urban-rural class and a log-households offset gives RR(Q1/Q5) = 2.41 (TA cluster bootstrap 95% CI 2.08 to 3.02). | h1_rr.csv mid | Supported |  |
| 41 | Abstract | The preregistered rule's verdict is Supported, and it holds under all four treatments of suppressed street counts. | h1_rr.csv four treatments, all Supported | Supported |  |
| 42 | Abstract | **H2.** Network revenue avoided by self-consumed solar is AR = s × r × K × Y. | plan H2 formula | Supported |  |
| 43 | Abstract | It is computed from DY2025 residential variable line charges (Commerce Commission information disclosures), the EA's residential solar capacity by network region, and PVGIS-ERA5 yields. | A6, A2, A8 | Supported |  |
| 44 | Abstract | Spread over non-solar residential connections, it is under $10 a year in 12 of 29 EDBs at s = 0.40 and 19 at s = 0.25, so the verdict is Refuted. | s11_edb_table.csv | Supported |  |
| 45 | Abstract | **Secondaries.** | heading | Supported |  |
| 46 | Abstract | Adding home ownership and separate-house share lowers RR(Q1/Q5) to 1.34. | Results: RR 1.34 (1.08 to 1.66) on 1,879 units | Supported |  |
| 47 | Abstract | A tenure-only model fits better than an NZDep-only model (AIC lower by 722). | Results: AIC 15,908 vs 15,186 | Supported |  |
| 48 | Abstract | Under DY2022 rates, before the low-fixed-charge phase-out, the national avoided revenue would have been 11% higher in nominal terms. | Results: DY2022 $22.0M vs $19.8M = +11% | Supported |  |
| 49 | What this shows, and what it does not | **It shows:** | heading | Supported |  |
| 50 | What this shows, and what it does not | Rooftop solar in New Zealand is concentrated in less deprived neighbourhoods, by about 2.4 to 1 between the extreme fifths. | h1_rr.csv 2.41 | Supported |  |
| 51 | What this shows, and what it does not | This holds within districts and urban-rural classes, and under every treatment of suppressed counts. | h1_rr.csv TA FE + IUR; four treatments | Supported |  |
| 52 | What this shows, and what it does not | The gradient is smooth across the deprivation deciles. | s3_decile_rr.csv monotone 2.87 to 1.10 | Supported |  |
| 53 | What this shows, and what it does not | Home ownership and detached housing account for much of it. | log RR 0.877 -> 0.293 with tenure + housing | Supported |  |
| 54 | What this shows, and what it does not | Under DY2025 tariffs, the network revenue avoided by self-consumed solar is about $10 a year per non-solar residential connection nationally. | s11_edb_table.csv national $10.10 | Supported |  |
| 55 | What this shows, and what it does not | It is over $10 in most networks and $20-60 in five. | s11_edb_table.csv 17 of 29 over $10; 5 at $22.8-60.0 | Supported |  |
| 56 | What this shows, and what it does not | Spread evenly, the transfer runs from more deprived areas to less deprived ones. | s8_incidence.csv | Supported |  |
| 57 | What this shows, and what it does not | **It does not show:** | heading | Supported |  |
| 58 | What this shows, and what it does not | **That solar households cause a net cost to others.** H2 measures a revenue transfer. | plan H2 definition | Supported |  |
| 59 | What this shows, and what it does not | Solar can lower network costs (peak demand, losses, deferred upgrades), and that is not counted. | not modelled; A9 (Concept 2017) | Supported |  |
| 60 | What this shows, and what it does not | Exports, the 2A peak-export rebate and battery behaviour are not modelled. | A13; not modelled | Supported |  |
| 61 | What this shows, and what it does not | Avoided revenue overstates the true cost shift wherever solar defers investment. | reasoning; hedged | Supported |  |
| 62 | What this shows, and what it does not | **The self-consumption share.** It is assumed (0.40, band 0.25-0.60), not observed. | plan (s = 0.40, 0.25-0.60) | Supported |  |
| 63 | What this shows, and what it does not | H2's rule spans the band for that reason. | plan H2 rule | Supported |  |
| 64 | What this shows, and what it does not | **Household-level patterns.** Everything is by area. | method | Supported |  |
| 65 | What this shows, and what it does not | A deprived area can contain owners with solar, and a wealthy one renters without. | ecological caveat | Supported |  |
| 66 | What this shows, and what it does not | No individual-level data are used or implied. | method (area data only) | Supported |  |
| 67 | What this shows, and what it does not | **Causes.** NZDep, tenure and housing type overlap. | S4 coefficients | Supported |  |
| 68 | What this shows, and what it does not | S4 is descriptive. | plan S4 | Supported |  |
| 69 | What this shows, and what it does not | **Exact counts.** About 29,000 streets read "3 or less". | build_summary.json street_suppressed_rows_all 29,349 | Supported |  |
| 70 | What this shows, and what it does not | The synthetic check found that the midpoint treatment pulls the RR toward 1 (by about 6% at a true RR of 2.0). | synthetic_summary_sa2023.json mid rel_bias -0.062 at 2.0 | Supported |  |
| 71 | What this shows, and what it does not | The true gradient may therefore be somewhat steeper than 2.41; the lower treatment gives 2.88. | h1_rr.csv lower 2.88; hedged 'may' | Supported |  |
| 72 | What this shows, and what it does not | **The future.** Network pricing is changing in 2026-27, so these are DY2025 rates. | A12, A13 | Supported |  |
| 73 | What this shows, and what it does not | **Coverage (G2).** | heading | Supported |  |
| 74 | What this shows, and what it does not | Of 2,395 SA2 records, 2,269 have covariates. 126 are dropped: 125 have no NZDep decile and 1 has no households. | coverage.json sa2_covariates 2,395 / 2,269 / 126 (125 + 1) | Supported |  |
| 75 | What this shows, and what it does not | 36 of 35,973 residential street rows carry an SA2 code in neither the 2018 nor the 2023 boundaries. | coverage.json street_rows_res 36 of 35,973 | Supported |  |
| 76 | What this shows, and what it does not | 32 SA2s overlap no EDB polygon. 39 SA2s take an EDB by the TA rule (Nelson City or Tararua). | coverage.json sa2_to_edb: dropped 32, TA rule 39 | Supported |  |
| 77 | What this shows, and what it does not | Two EDBs (Nelson Electricity and Network Tasman) take a split of the Tasman region. | coverage.json edb_rates fallback 2 | Supported |  |
| 78 | What this shows, and what it does not | Only 12 of 100,079 midpoint installations fall outside the analysis set. | plausibility.md (12 of 100,079) | Supported |  |
| 79 | What this shows, and what it does not | **Plausibility (G3)** is in `results/plausibility.md`: expected ranges written before the run, three hand traces from raw files (all matched), and invariants. | results/plausibility.md | Supported |  |
| 80 | What this shows, and what it does not | All but two quantities fell in their expected ranges. | plausibility.md table | Supported |  |
| 81 | What this shows, and what it does not | The analysis-set count fell outside because harmonised units replaced SA2s (D4). | plausibility.md; D4 | Supported |  |
| 82 | What this shows, and what it does not | C_e at s = 0.40 fell outside at both ends: Electricity Invercargill ($1.81) below and Westpower ($60.03) above. | plausibility.md C_e row: 1.81 and 60.03 outside $2-40 (D7) | Supported |  |
| 83 | What this shows, and what it does not | Both are traced in `results/plausibility.md`. | plausibility.md trace 2 (Westpower) and C_e row | Supported |  |
