# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | What causes national internet blackouts in Pacific island countries? Of 11 since 2022 in countries on a single cable, 5 have no publicly reported cause, so whether most start on land stays open; 5 of the 6 with a reported cause did | analysis.json H1: 11 single-cable, 5 code 8, 5 of 6 on land | Supported |  |
| 2 | standfirst | This study built an open ledger of near-total national internet blackouts in 22 Pacific island countries and territories, February 2022 to November 2026. | events.csv (22 events, Feb 2022-Nov 2026); plan.md sections 2.2-2.3 | Supported |  |
| 3 | standfirst | It used three public measurement signals from Georgia Tech's IODA platform and a fixed, preregistered detection rule, then looked up the cause of each blackout in public reports. | plan.md 2.2-2.4; codebook.md | Supported |  |
| 4 | standfirst | Two independent coders did the lookups and an adjudicator settled disagreements. | coding_agreement.json; D3, D4 | Supported |  |
| 5 | standfirst | The plan, the cable panel and the detector were committed before any signal for the window was downloaded, and the event table was frozen before any cause was searched. | plan.md 9dbce1a9 and D1 before IODA fetch; D3 events.csv SHA before coding | Supported |  |
| 6 | verdict | **Verdict: H1 Inconclusive, H2 Inconclusive.** | analysis.json H1, H2 verdicts | Supported |  |
| 7 | verdict | **Primary (H1).** The detector found **11 blackouts** in country-months served by a single international submarine cable. | analysis.json H1 coded 11 | Supported |  |
| 8 | verdict | **5 of the 11 (45%)** had no public source naming a cause. | analysis.json H1 unknown 5, share 0.4545 | Supported |  |
| 9 | verdict | The plan made H1 Inconclusive if more than 40% were unknown, or if fewer than 10 had an infrastructure cause (codes 1-5). | plan.md section 1 H1 rules (a), (b) | Supported |  |
| 10 | verdict | Only 6 did, so H1 is **Inconclusive** on both counts. | analysis.json H1 coded_1_5 6 | Supported |  |
| 11 | verdict | **Of the 6 with a reported cause, 5 started on land:** | analysis.json H1 on_land 5 of 6 | Supported |  |
| 12 | verdict | Vanuatu, March 2023: two blackouts during Cyclones Judy and Kevin (hazard damage to land plant); | cause_codes.csv E004, E005 code 5 | Supported |  |
| 13 | verdict | Vanuatu, December 2024: two blackouts after the earthquake, when the cable landing station lost power; | cause_codes.csv E013, E014 code 2; ledger A3 | Supported |  |
| 14 | verdict | Cook Islands, November 2023: a grid failure. | cause_codes.csv E009 code 3; ledger A4 | Supported |  |
| 15 | verdict | The sixth, Palau in July 2023, came while damaged cable plant at Piti, Guam, was repaired. | cause_codes.csv E008; ledger A5 | Supported |  |
| 16 | verdict | It is coded a cable fault, though the sources do not say whether the damage was at sea or in the shore end. | cause_codes.csv E008 note; ledger A5 caveat | Supported |  |
| 17 | verdict | The on-land share is **0.83** (5 of 6; Wilson 95% CI 0.44 to 0.97). | analysis.json H1 on_land_share 0.8333 ci 0.4365-0.9699 | Supported |  |
| 18 | verdict | These 6 events come from 3 countries, and a country-cluster bootstrap runs from 0 to 1 (S2). | analysis.json S2 cluster_bootstrap_ci95 [0,1]; countries VU, CK, PW | Supported |  |
| 19 | verdict | Weighted by hours, the on-land share is 0.40, because Palau's 83-hour blackout is the longest event (S1). | analysis.json S1 share 0.3957; E008 83 h | Supported |  |
| 20 | verdict | **Secondary (H2).** | heading | Supported |  |
| 21 | verdict | Single-cable country-months had 0.022 blackouts each (11 in 507). | analysis.json H2 single 11/507 = 0.0217 | Supported |  |
| 22 | verdict | Country-months with two or more cables had 0.014 (8 in 585). | analysis.json H2 multi 8/585 = 0.0137 | Supported |  |
| 23 | verdict | The rate ratio is **1.59, with a 95% CI of 0.16 to infinity** (country-cluster bootstrap; 1,796 of 5,000 resamples drew no multi-cable blackout). | analysis.json H2 rr 1.5865, ci [0.1622, inf], bootstrap_infinite 1796 | Supported |  |
| 24 | verdict | The bar was a ratio of 2 with a lower bound above 1, so H2 is | plan.md H2 rule | Supported |  |
| 25 | verdict | **Inconclusive**. | analysis.json H2 verdict | Supported |  |
| 26 | verdict | All 8 multi-cable blackouts were on Guam during three typhoons. | events.csv E006-E007, E017-E022 GU multi; cause_codes notes (Mawar, Sinlaku, Bavi) | Supported |  |
| 27 | verdict | **Coding.** The two coders agreed on 19 of 22 events (86%, Cohen's kappa 0.79). | coding_agreement.json 0.8636, kappa 0.7891 | Supported |  |
| 28 | verdict | The adjudicator decided the other 3. | coding_agreement.json disagreements 3; D4 | Supported |  |
| 29 | verdict | **Across all 22 blackouts (exploratory).** | heading, labelled exploratory | Exploratory-labelled |  |
| 30 | verdict | 14 have a reported cause. 13 of those started on land: 10 storm or cyclone damage, 2 landing-station failures and 1 grid failure. | cause_codes.csv: 14 non-8; codes 5 x10, 2 x2, 3 x1 | Exploratory-labelled |  |
| 31 | verdict | 1 was the Palau cable plant. | cause_codes.csv E008 code 1 | Exploratory-labelled |  |
| 32 | verdict | The other 8, in the Marshall Islands (4), Tuvalu (2), Nauru (1) and Vanuatu (1), had no public report of an outage at all. | cause_codes.csv code 8 x8 (MH 4, TV 2, NR 1, VU 1), outage_confirmed no | Exploratory-labelled |  |
| 33 | plain terms | Many Pacific island countries reach the internet through one undersea cable, and governments are paying for second cables. | context (lead gap; second-cable projects) | Supported |  |
| 34 | plain terms | A second cable is a backup if the first one breaks at sea. | definition of redundancy | Supported |  |
| 35 | plain terms | It is less of a backup against problems on land, such as a power cut, a fire at the building where the cable comes ashore, or cyclone damage, unless it comes ashore somewhere else with its own power. | context; landing-station/power single points (ledger A3, A4) | Supported |  |
| 36 | plain terms | We used three public measures of each country's internet: whether its networks are visible on the internet, whether its computers answer automated checks, and how much Google traffic comes from it. | plan.md 2.2 signals bgp, ping-slash24, gtr | Supported |  |
| 37 | plain terms | We counted a blackout when at least two fell to half their usual level or lower for two hours or more. | plan.md 2.3 rule | Supported |  |
| 38 | plain terms | Across 22 countries and territories, from February 2022 to November 2026, this happened 22 times, in 7 of them. | events.csv 22 events; S6 7 countries | Supported |  |
| 39 | plain terms | We then searched news, government and company statements for the cause of each. | codebook.md | Supported |  |
| 40 | plain terms | In countries on a single cable there were 11 blackouts. | analysis.json H1 coded 11 | Supported |  |
| 41 | plain terms | Five of them had a reported cause on land: two during cyclones in Vanuatu, two after the 2024 Vanuatu earthquake, when the cable station lost power, and one during a power cut in the Cook Islands. | cause_codes.csv E004, E005, E013, E014, E009 | Supported |  |
| 42 | plain terms | One, in Palau, came while damaged cable equipment was repaired. | cause_codes.csv E008 | Supported |  |
| 43 | plain terms | For the other five we found no report of a cause, so the test we set in advance cannot be decided. | analysis.json H1 verdict | Supported |  |
| 44 | plain terms | The count leaves out slowdowns. | known_events_check.json; plan.md 2.3 | Supported |  |
| 45 | plain terms | When the Manatua cable failed in August 2026, Niue and the Cook Islands kept a slower service under contingency arrangements, so it never counted as a blackout. | ledger A6; known_events_check.json CK 0.588 | Supported |  |
| 46 | plain terms | Slowdowns matter too, and this study does not measure them. | scope statement | Supported |  |
| 47 | What this does and does not show | **It counts blackouts, not slowdowns.** The rule needs two signals at half their usual level or lower for two hours. | plan.md 2.3 | Supported |  |
| 48 | What this does and does not show | After the Manatua cable fault of August 2026, providers in Niue and the Cook Islands kept services running under contingency arrangements, with slower speeds (Niue government; PINA). | ledger A6 | Supported |  |
| 49 | What this does and does not show | Its deepest point in the Cook Islands was 0.59 of the usual level on the second-lowest signal (exploratory, D4). | known_events_check.json CK 2026-08 lowest_second_signal 0.588 | Exploratory-labelled |  |
| 50 | What this does and does not show | It never counted. | events.csv has no CK/NU event in Aug 2026 | Supported |  |
| 51 | What this does and does not show | Vanuatu's cable connection was restored about 10 days after the December 2024 earthquake (Lowy Institute). | ledger A3 | Supported |  |
| 52 | What this does and does not show | The detected blackout lasted 30 hours, after which routes and probing recovered past half while Google traffic stayed mostly at 10 to 30% of normal for days (Figure 2). | events.csv E013 30.17 h; fig2 | Supported |  |
| 53 | What this does and does not show | So the ledger answers "what causes near-total blackouts?", not "what causes lost capacity?". | follows from rule | Supported |  |
| 54 | What this does and does not show | Whether a second cable would have avoided those slowdowns is outside what this study measures. | scope statement | Supported |  |
| 55 | What this does and does not show | **H1 could not be decided.** Too many single-cable blackouts have no public cause. | analysis.json H1 unknown 45% | Supported |  |
| 56 | What this does and does not show | The 5 unknowns are in the Marshall Islands (4) and Vanuatu (1). | cause_codes.csv E001, E010, E011, E015, E016 | Supported |  |
| 57 | What this does and does not show | No source even confirms an outage at those times. | cause_codes.csv outage_confirmed no for all five | Supported |  |
| 58 | What this does and does not show | Some may be real blackouts that went unreported. | hedged possibility | Supported |  |
| 59 | What this does and does not show | Others may come from noisy signals in very small networks. | hedged possibility; plan.md 6 limits | Supported |  |
| 60 | What this does and does not show | The 0.83 share rests on 6 events in 3 countries and should not be read as a measured proportion. | analysis.json S2 [0,1] | Supported |  |
| 61 | What this does and does not show | **Storms dominate the causes that are known.** | cause_codes.csv: 10 of 14 attributable are code 5 | Supported |  |
| 62 | What this does and does not show | Ten of the 14 attributable blackouts came with cyclones or typhoons: two in Vanuatu and eight on Guam, which has several cables. | cause_codes.csv code 5: VU 2, GU 8 | Supported |  |
| 63 | What this does and does not show | On Guam, which has several cables, typhoon damage and power loss still took the network down (descriptive). | cause_codes.csv E006-E007, E017-E022 notes; cable_panel GU multi | Supported |  |
| 64 | What this does and does not show | **H2 is uninformative.** There are 19 cable-served blackouts in all, and the multi-cable ones all come from one island. | analysis.json H2 events single 11, multi 8 (all GU) | Supported |  |
| 65 | What this does and does not show | The interval for the ratio is unbounded above. | analysis.json H2 ci upper inf | Supported |  |
| 66 | What this does and does not show | **No causal claim.** The study records what happened and what public sources said caused it. | study design | Supported |  |
| 67 | What this does and does not show | It does not estimate how many blackouts a second cable would have prevented. | study design | Supported |  |
| 68 | What this does and does not show | **Coverage limits.** | heading | Supported |  |
| 69 | What this does and does not show | The window starts in February 2022, when IODA's probing series begin for these countries. | ledger A7; SCOPING.md | Supported |  |
| 70 | What this does and does not show | It misses both Tonga cable faults (2019 and 2022), both at sea; S5 shows their effect. | analysis.json S5; plan.md section 0 | Supported |  |
| 71 | What this does and does not show | Tokelau's, Pitcairn's and Wallis and Futuna's signals are thin, so blackouts there could be missed. | coverage_signals.csv TK 0.55, PN 0.70, WF 0.80; synthetic_recall TK 0.13 | Supported |  |
| 72 | What this does and does not show | **Cable status is TeleGeography's.** | heading; plan.md 2.1 | Supported |  |
| 73 | What this does and does not show | It lists Tonga on two international cables (the Tonga Cable and Hawaiki) for the whole window, so Tonga counts as multi-cable. | cable_panel.csv TO hawaiki;tonga-cable, multi all months | Supported |  |
| 74 | What this does and does not show | Under the plan that record stands. | plan.md 2.1 | Supported |  |
| 75 | What this does and does not show | It lists no retirement dates. | plan.md 2.1 | Supported |  |
| 76 | What this does and does not show | **The coders are language-model agents searching the open web.** The codebook, the 7-day evidence rule, two independent coders, blind adjudication and the source checks in the ledger are the safeguards. | plan.md 2.4; codebook.md; ledger | Supported |  |
| 77 | What this does and does not show | Two sources the coders cited for Vanuatu were closed to the lab's checks (HTTP 401 and 403); the claim rests on the Lowy Institute article. | ledger A3 caveat; raw fetch 401/403 | Supported |  |
