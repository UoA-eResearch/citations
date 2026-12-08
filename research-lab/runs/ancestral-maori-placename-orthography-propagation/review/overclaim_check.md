# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do newly official Māori place names reach OpenStreetMap within 180 days? Of names already on the map, 60% were exact (95% CI 55 to 65%), a fragile result: one bulk edit made most of the change, and streams lagged until long after day 180 | results/summary.json H1 196/325 = 0.603 (0.549-0.655); results/tables/d10_sensitivity.json A 0.528 Inconclusive | Supported |  |
| 2 | standfirst | New Zealand's Geographic Board makes hundreds of Māori place names official each year, many with macrons that mark long vowels. | results/tables/cohort_summary.json: 995 official macronised names cite 2025-26 notices | Supported |  |
| 3 | standfirst | This study asked whether the exact official spelling reaches OpenStreetMap (OSM), the volunteer-built open world map, within 180 days of the Gazette notice. | background description of OSM (ODbL, community-edited); ledger A4 | Supported |  |
| 4 | standfirst | It followed 376 names gazetted from 2025 to 7 June 2026 through the full edit history of every matched map element. | cohort_summary.json R 376; A5 histories 1,797 fetched | Supported |  |
| 5 | standfirst | It also took a baseline for 619 names gazetted since (mostly the Far North notice of 17 November 2026), which will be scored after 16 May 2027. | cohort_summary.json P 619; 2026-ln6468 602 names, 2026-11-17 (A3); day 180 2027-05-16 | Supported |  |
| 6 | standfirst | It compared Wikidata, GeoNames and Overture Maps at one date. | results/summary.json S1 | Supported |  |
| 7 | standfirst | The plan was committed before any platform's name for a cohort feature was read. | git log: plan.md 6c6ea29a before cohort matching f65561cf/bb81e1bb | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted by the preregistered rule, but fragile. | results/summary.json H1 verdict Refuted; results/tables/d10_sensitivity.json A and KM_plan Inconclusive | Supported |  |
| 9 | verdict | H2 Pending (prospective, scored after 2027-05-16).** | plan.md H2; analyse.py prospective assertion | Supported |  |
| 10 | verdict | **Primary (H1).** 180 days after gazettal, **60.3%** of the retrospective-cohort names with a matched OSM element carried the exact official form (196 of 325; 95% CI 54.9% to 65.5%, bootstrap over 54 map cells of 25 km). | results/summary.json H1 n 325, exact 196, lo 0.549, hi 0.655, clusters 54 | Supported |  |
| 11 | verdict | The hypothesis was that fewer than half would. | plan.md section 1 H1 | Supported |  |
| 12 | verdict | The whole interval lies above 50%, so H1 is Refuted. | results/summary.json H1 lo 0.549 >= 0.5 | Supported |  |
| 13 | verdict | **Fragile (D10, after the result).** | heading (D10) | Supported |  |
| 14 | verdict | **Names not yet on the map.** 46 further names, 45 of them streams, had no matched OSM element until after day 180 (most were first drawn in May to August 2026, already with the official name). | results/tables/d10_sensitivity.json late_names 46 (45 Stream), all exact at snapshot; reviewer late_and_km.json (creation dates) | Exploratory-labelled |  |
| 15 | verdict | By the plan's rule they are outside the denominator; counting them as not exact gives 52.8% (196 of 371; 47.4% to 57.9%), Inconclusive. | results/tables/d10_sensitivity.json A 196/371 = 0.528 (0.474-0.579) Inconclusive | Exploratory-labelled |  |
| 16 | verdict | **The lead's estimator.** The Kaplan-Meier risk set as the plan words it (every matched name not exact the day before its notice) gives 50.6% adopted by day 180 (179 of 354; 45.0% to 56.0%), Inconclusive under the lead's wording. | results/tables/d10_sensitivity.json KM_plan 179/354 = 0.506 (0.450-0.560); lead hypothesis wording in leads.json | Exploratory-labelled |  |
| 17 | verdict | The code had used only names with an element that day: 57.3%. | results/tables/d10_sensitivity.json KM_lab 172/300 = 0.573 | Supported |  |
| 18 | verdict | **What the interval means.** It treats names as the sampling unit. | plan.md H1 (cell bootstrap over names) | Supported |  |
| 19 | verdict | It does not reflect that one changeset made 151 of the 172 adoptions, or that the result is set mainly by the share of water-flow names (7.5% exact) against other features (96.9%). | results/summary.json S6 151 of 172; results/tables/d10_sensitivity.json water_flow_split 10/133 vs 186/192 | Supported |  |
| 20 | verdict | Read P180 as a description of these notices' names, not as an estimate of how OSM handles official names. | interpretation of 18-19 | Supported |  |
| 21 | verdict | **One edit did most of it** (post-result, exploratory). 172 names became exact between gazettal and day 180. | results/summary.json S6 names_adopted_by_180 172; labelled exploratory | Exploratory-labelled |  |
| 22 | verdict | **151** of them changed in a single OSM changeset on 2025-11-16, 24 days after the Hawke's Bay notice that holds 329 of the 376 names. | results/summary.json S6 top_changeset_names 151; date from the changeset timestamp (2025-11-16); notice 2025-ln5442 2025-10-23, 329 names (A2) | Supported |  |
| 23 | verdict | Five mappers made all 172 changes. | results/summary.json S6 users 5 | Supported |  |
| 24 | verdict | Among the other 174 names, 45 (26%) were exact at day 180, 17 of them already before their notice. | results/summary.json H1 196 exact; S6 151; 196-151 = 45 of 325-151 = 174; 17 exact at day -1 (S2) | Exploratory-labelled |  |
| 25 | verdict | **Streams lagged.** Only **10 of 133** water-flow names (130 streams and 3 waterfalls; 7.5%) were exact at day 180, against **186 of 192** (96.9%) for every other feature type. | results/tables/d10_sensitivity.json water_flow_split 10/133 (130 Stream, 3 Waterfall) vs 186/192 | Supported |  |
| 26 | verdict | Most stream ways already carried the name without macrons; the macrons, and the streams not yet drawn, came months after day 180: 163 of 171 stream adoptions came after day 180, mostly from May to August 2026, in many smaller changesets (reviewer's count). | review/reviewer_checks/late_and_km.json, stream_changesets.json (163 of 171 after day 180); reviewer's count | Exploratory-labelled |  |
| 27 | verdict | By the extract of 4 December 2026, 173 of 178 matched stream names were exact. | results/tables/exploratory_concentration.json E3 streams snap 173/178 | Supported |  |
| 28 | verdict | **By the end, OSM had caught up:** 365 of 371 matched names (98.4%) were exact on 4 December 2026. | results/summary.json S2 snap 365/371 | Supported |  |
| 29 | verdict | **The other platforms differ a lot** (S1, all 3,031 official macronised names, at one date): | results/summary.json S1 ALL | Supported |  |
| 30 | verdict | Wikidata English labels were exact for 68.3% of names with an item (1,847 of 2,704). | results/summary.json S1 ALL wikidata_en exact 1847; items 2704 | Supported |  |
| 31 | verdict | GeoNames' main name was exact for 0.7% (16 of 2,318 matched); 95.0% were unmacronised. | results/summary.json S1 ALL geonames_name exact 16, unmacronised 2201, matched 2318 | Supported |  |
| 32 | verdict | Overture Maps had a matching name for only 360 names; 187 of those (51.9%) were exact. | results/summary.json S1 ALL overture exact 187, matched 360 | Supported |  |
| 33 | verdict | **H2 baseline.** Of the 619 names gazetted since 8 June 2026, 559 matched an OSM element. | results/summary.json H2_baseline matched 559 of 619 | Supported |  |
| 34 | verdict | On 4 December 2026, 17 days after the Far North notice, 328 of them (58.7%) were already exact, but only 2 of 192 streams. | results/summary.json H2_baseline snap 328/559; P streams 2/192 (name_states.csv) | Supported |  |
| 35 | plain terms | When the New Zealand Geographic Board makes a Māori place name official, it publishes the exact spelling, macrons included. | A2, A3: Gazette notices of approved official names; A1 Gazetteer names with macrons | Supported |  |
| 36 | plain terms | We asked whether that spelling reaches the free, open databases that maps and apps can draw on, and how fast. | statement of the question (plan.md opening); no factual claim | Supported |  |
| 37 | plain terms | We took 376 names made official between early 2025 and June 2026. | cohort_summary.json R 376; notice dates 2025-04 to 2026-05 | Supported |  |
| 38 | plain terms | Most came from one list of Hawke's Bay names published in October 2025. | A2: 329 of 376 from 2025-ln5442 (Hawke's Bay Region), 2025-10-23 | Supported |  |
| 39 | plain terms | We found each one in OpenStreetMap, the volunteer world map, and read the full edit history of every matching map feature. | match.py; A5 histories (371 of 376 matched) | Supported |  |
| 40 | plain terms | We then checked what each name looked like 180 days after it became official. | analyse.py d180 state | Supported |  |
| 41 | plain terms | Of the names already on the map by then, about 60% carried the exact official spelling. | results/summary.json H1 0.603 | Supported |  |
| 42 | plain terms | We had predicted fewer than half, so by our rule the prediction was wrong. | plan.md H1 rule; summary.json H1 lo 0.549 >= 0.5 | Supported |  |
| 43 | plain terms | The result is fragile: 46 more names, almost all streams, were not on the map at all until later; counting them, the share is about 53%, too close to half to call. | results/tables/d10_sensitivity.json late_names 46; A 0.528 (0.474-0.579) Inconclusive | Exploratory-labelled |  |
| 44 | plain terms | But the speed came from very few people: one map edit, made 24 days after the list came out, updated 151 names at once. | results/summary.json S6 top changeset 151; 2025-11-16 is day 24 after 2025-10-23; trace 1 | Supported |  |
| 45 | plain terms | It included only 3 stream names. | aggregate check: 3 water-flow names in the largest changeset | Supported |  |
| 46 | plain terms | Only about 1 in 13 stream names was right at 180 days, and most were fixed months later. | results/summary.json S3 water-flow 10/133 = 1 in 13.3 | Supported |  |
| 47 | plain terms | By December 2026 nearly all were right. | results/tables/exploratory_concentration.json E3 streams snap 173/178 | Supported |  |
| 48 | plain terms | Wikidata had about two thirds of all official macronised names exactly right. | results/summary.json S1 ALL wikidata_en 1847/2704 = 68.3% | Supported |  |
| 49 | plain terms | GeoNames, another open place-name database, had almost none. | results/summary.json S1 ALL geonames 16/2318 | Supported |  |
| 50 | plain terms | So the official spelling did reach OpenStreetMap, but in this group of names it depended on a handful of mappers, and streams waited a long time. | results/summary.json H1, S2 snap; S6 5 mappers; S3 streams | Supported |  |
| 51 | What this does and does not show | **It shows:** | heading | Supported |  |
| 52 | What this does and does not show | For names gazetted from 2025 to mid-2026 that were already on the map at day 180, most carried the exact official spelling. | results/summary.json H1 0.603 | Supported |  |
| 53 | What this does and does not show | Counting the 46 names not yet drawn, it was about half (52.8%), and the verdict is fragile. | results/tables/d10_sensitivity.json A 0.528 | Exploratory-labelled |  |
| 54 | What this does and does not show | By December 2026 almost all did. | exploratory_concentration.json E3 snapshot: streams 173/178, other 192/193 | Exploratory-labelled |  |
| 55 | What this does and does not show | The fast part of that came from very few edits: one changeset made 151 of the 172 changes before day 180. | exploratory_concentration.json E2 151 of 172 | Exploratory-labelled |  |
| 56 | What this does and does not show | Streams were the exception at day 180. | exploratory_concentration.json E3 streams d180 10/133 | Exploratory-labelled |  |
| 57 | What this does and does not show | They caught up later. | exploratory_concentration.json E3 streams snapshot 173/178 | Exploratory-labelled |  |
| 58 | What this does and does not show | GeoNames carries almost none of the official macronised spellings; Wikidata carries about two thirds. | S1: GeoNames 16 of 2,318; Wikidata 1,847 of 2,704 (68.3%) | Supported |  |
| 59 | What this does and does not show | **It does not show:** | heading | Supported |  |
| 60 | What this does and does not show | **How OSM handles official names in general.** The cohort is dominated by one notice, and that notice by one mapper's edit. | A2: 329 of 376 R names; exploratory_concentration.json E2 151 of 172 | Supported |  |
| 61 | What this does and does not show | The bootstrap over map cells does not capture that dependence. | method: cluster bootstrap on 25 km cells | Supported |  |
| 62 | What this does and does not show | Each name stays at its location, but the edit that changed most of them was a single event. | exploratory_concentration.json E2 | Supported |  |
| 63 | What this does and does not show | Another region, or a year in which nobody runs such an update, could look very different. | hedged 'could' | Supported |  |
| 64 | What this does and does not show | H2's Far North cohort is a second test, on a different notice and region. | A3 (2026-ln6468, Far North) (D9) | Supported |  |
| 65 | What this does and does not show | **That the map is wrong where it is not exact.** An unnamed or unmacronised map feature was not checked against local usage. | not checked; scope statement | Supported |  |
| 66 | What this does and does not show | Local or iwi usage may differ from the gazetted spelling; this was not checked. | not checked, stated as such (D9) | Supported |  |
| 67 | What this does and does not show | **What happens on other platforms over time.** S1 is one date per platform. | S1 single dates (A7, A8, A9) | Supported |  |
| 68 | What this does and does not show | **Anything about the communities named.** It measures databases, not people. | method | Supported |  |
| 69 | What this does and does not show | The names belong to hapū and iwi of Hawke's Bay (including Wairoa) and Te Tai Tokerau, who may value these figures as a check on how their restored names travel. | A2, A3 (regions); care note | Supported |  |
| 70 | What this does and does not show | The New Zealand Geographic Board and the OSM and Wikidata communities may value them too. | care note; hedged 'may' | Supported |  |
| 71 | Limits | **Names not yet on the map.** 46 R names (45 streams, 1 reserve) had matched elements only after day 180; by the plan's denominator they are outside H1 (above, D10). | results/tables/d10_sensitivity.json late_names 46 (45 Stream, 1 Scientific Reserve) | Supported |  |
| 72 | Limits | **Matching.** Names the matcher could not link to any element (5 in R, 60 in P) are outside H1 and H2. | cohort.csv vs cohort_matches.csv: 5 R, 60 P; coverage osm_match dropped 65 | Supported |  |
| 73 | Limits | The pilot near misses suggest the matcher also misses some true elements of matched names. | g7_pilot.json near misses; hedged 'suggest' | Supported |  |
| 74 | Limits | If missed elements are less often exact (for example unlinked stream ways), P180 is an upper bound for those names. | conditional statement | Supported |  |
| 75 | Limits | Matching uses the extract's current name tags, so a stream way unnamed today is not a candidate; this can only lower P180, by at most the 10 water-flow names exact at day 180 (P180 at least 186 of 325, 0.572). | results/tables/d10_sensitivity.json water_flow_split 10 exact; 186/325 = 0.572 | Supported |  |
| 76 | Limits | One false match was found after review: the locality Karamū also matches the Hastings city node through an alternate-name tag. | review/reviewer_checks/altname_matches.json (reviewer) | Supported |  |
| 77 | Limits | Karamū is exact at day 180 either way, so no statistic changes. | review/reviewer_checks/altname_matches.json: exact by the half rule either way | Supported |  |
| 78 | Limits | The G7 labellers applied the matcher's own rule, so precision 1.00 measures rule compliance; it cannot detect a different feature with the same name nearby. | G7 labeller prompt restates the matcher rule; reviewer finding 9 | Supported |  |
| 79 | Limits | The extract result (365 of 371 names exact) bounds that error. | results/summary.json S2 snapshot 365/371 | Supported |  |
| 80 | Limits | **The 50% element rule.** A name with two stream ways, one exact and one unnamed, counts as exact. | plan H1 rule | Supported |  |
| 81 | Limits | At day 180, 248 of the 473 elements (52%) were exact, against 60% of names, so the name-level rule gives a somewhat higher share. | Results: 248 of 473 at day 180; H1 60.3% (D9) | Supported |  |
| 82 | Limits | **One 25 km cell holds many names.** The cluster bootstrap allows for spatial dependence, not for one edit touching names in many cells (above). | method; exploratory_concentration.json E2 | Supported |  |
| 83 | Limits | **Absent names.** An element with no name tag counts as not exact (plan section 0). | plan section 0 | Supported |  |
| 84 | Limits | For streams this mixes "mapped but unnamed" with "named wrongly". | plan section 0; stream elements | Supported |  |
| 85 | Limits | Both mean the official name is not on the map. | definition | Supported |  |
| 86 | Limits | **GeoNames and Overture** are matched by name and distance only. | A8, A9; method (name and distance) | Supported |  |
| 87 | Limits | Overture's coverage of natural features is thin, so its share rests on 360 names. | S1: Overture 360 names | Supported |  |
| 88 | Limits | **The pilot is non-macron names.** Precision on macron names was checked separately by the cohort audit. | g7_pilot.json, g7_cohort.json | Supported |  |
| 89 | Primary (H1) and time course (S2) | ![Share of names exact in OSM by day after the notice](results/figures/f1_osm_exact_over_time.png) *Figure 1. | figure caption | Supported |  |
| 90 | Primary (H1) and time course (S2) | Share of retrospective-cohort names whose matched OSM elements carry the exact official form, by day after the Gazette notice. | figure caption | Supported |  |
| 91 | Primary (H1) and time course (S2) | Denominator: names with at least one matched element existing that day. | figure caption; plan.md H1 denominator | Supported |  |
| 92 | Primary (H1) and time course (S2) | Dashed line: H1's 50% threshold.* | figure caption | Supported |  |
| 93 | Primary (H1) and time course (S2) | Of the 300 names that had an element but were not exact the day before their notice, the Kaplan-Meier estimate of adoption by day 180 is 57.3%; 294 of the 300 were exact by the extract date. | results/summary.json S2 km_n 300, km_adopted_by_180 0.573; results/tables/d10_sensitivity.json KM_lab | Supported |  |
| 94 | Primary (H1) and time course (S2) | The plan's risk set also includes the 54 matched names with no element that day: 179 of 354, 50.6% (45.0% to 56.0%; no name is censored before day 180, so this is a plain share; D10). | results/tables/d10_sensitivity.json KM_plan 179/354 = 0.506 (0.450-0.560) | Exploratory-labelled |  |
| 95 | Primary (H1) and time course (S2) | The table's denominator rises from 325 at day 180 to 371 at the extract because 46 names (45 streams) had no matched element until after day 180. | results/tables/d10_sensitivity.json late_names 46; coverage.json h1_denominator_R | Supported |  |
| 96 | Primary (H1) and time course (S2) | At day 180, the 473 matched elements of the 325 names read: | results/summary.json S2 element classes at day 180 (473 elements) | Supported |  |
| 97 | Primary (H1) and time course (S2) | exact 248; | results/summary.json S2 classes exact 248 | Supported |  |
| 98 | Primary (H1) and time course (S2) | unmacronised 177; | results/summary.json S2 classes unmacronised 177 | Supported |  |
| 99 | Primary (H1) and time course (S2) | absent 35 (mapped but unnamed); | results/summary.json S2 classes absent 35 | Supported |  |
| 100 | Primary (H1) and time course (S2) | other 13. | results/summary.json S2 classes other 13 | Supported |  |
| 101 | Primary (H1) and time course (S2) | No element used a double-vowel form. | results/summary.json S2 classes: no double-vowel | Supported |  |
| 102 | By feature group (S3) and by how the mat | **By match route** (a name can match by more than one route): | heading | Supported |  |
| 103 | By feature group (S3) and by how the mat | names with an element carrying the Gazetteer ID: 189 of 291 exact (64.9%); | results/summary.json match_rates / S3 by route: 189/291 | Supported |  |
| 104 | By feature group (S3) and by how the mat | names matched through Wikidata: 6 of 29 (20.7%); | results/summary.json S3 by route: 6/29 | Supported |  |
| 105 | By feature group (S3) and by how the mat | names with at least one element matched by name and place: 14 of 134 (10.4%), mostly streams (only 5 names were matched by name and place alone). | results/summary.json S3 by route 14/134; review/reviewer_checks/checks3.json (5 by name and place alone) | Supported |  |
| 106 | Who made the changes (S6, counts only) | 172 names became exact between their notice and day 180, through 13 changesets by 5 mappers. | results/summary.json S6 172 names, 13 changesets, 5 mappers | Supported |  |
| 107 | Who made the changes (S6, counts only) | The largest changeset changed 151 of the 172. ![Streams against other features](results/figures/f2_streams_vs_other.png) *Figure 2 (exploratory, not preregistered). | results/summary.json S6 largest changeset 151; figure caption | Supported |  |
| 108 | Who made the changes (S6, counts only) | The same shares, split into streams and every other feature group.* | figure caption | Supported |  |
| 109 | Exploratory checks (after the result; no | **E1, by notice:** | heading | Exploratory-labelled |  |
| 110 | Exploratory checks (after the result; no | the Hawke's Bay notice: 164 of 283 names with an element at day 180 (58.0%); | results/tables/exploratory_concentration.json E1 Hawke's Bay 164/283 | Exploratory-labelled |  |
| 111 | Exploratory checks (after the result; no | the 11 other notices together: 32 of 42 (76.2%). | results/tables/exploratory_concentration.json E1 other notices 32/42 | Exploratory-labelled |  |
| 112 | Exploratory checks (after the result; no | **E2, one changeset.** | heading | Exploratory-labelled |  |
| 113 | Exploratory checks (after the result; no | The changeset of 2025-11-16 accounts for 151 of the 196 exact names at day 180. | results/tables/exploratory_concentration.json E2 151 of 196 | Exploratory-labelled |  |
| 114 | Exploratory checks (after the result; no | The other 45 include the 17 names that were exact before their notice. | results/tables/exploratory_concentration.json E2; S2 17 exact at day -1 | Exploratory-labelled |  |
| 115 | Exploratory checks (after the result; no | It changed 3 stream names. | results/tables/exploratory_concentration.json E2 3 stream names | Exploratory-labelled |  |
| 116 | Exploratory checks (after the result; no | The rest were hills and other relief (70), localities (35), coastal features (28) and others. | results/tables/exploratory_concentration.json E2 by group | Exploratory-labelled |  |
| 117 | Exploratory checks (after the result; no | **E3, streams** (Figure 2): | heading | Exploratory-labelled |  |
| 118 | Exploratory checks (after the result; no | **Streams:** exact for 2 of 132 the day before the notice, 6 at day 30, 10 at day 180, and 173 of 178 by the extract. | results/tables/exploratory_concentration.json E3 streams 2/132, 6, 10, 173/178 | Exploratory-labelled |  |
| 119 | Exploratory checks (after the result; no | **Other features:** 15 of 185, 173, 186 and 192 of 193 at the same points. | results/tables/exploratory_concentration.json E3 other 15/185, 173, 186, 192/193 | Exploratory-labelled |  |
| 120 | Exploratory checks (after the result; no | At day 180 most existing stream elements were unmacronised (172 of 276) and few unnamed (34); 46 stream names had no element yet (reviewer's counts). | review/reviewer_checks/late_and_km.json, checks3.json (reviewer's counts: 172 of 276 unmacronised, 34 unnamed) | Exploratory-labelled |  |
| 121 | Exploratory checks (after the result; no | Hand trace 2 in `results/plausibility.md` shows one stream mapped years earlier without a name that received the official name many months after the notice. | results/plausibility.md hand trace 2 | Exploratory-labelled |  |
| 122 | Exploratory checks (after the result; no | **E4, all adoptions.** All 294 R-cohort adoptions up to the extract came from 110 changesets by 6 mappers. | results/tables/exploratory_concentration.json E4 294 adoptions, 110 changesets, 6 mappers | Exploratory-labelled |  |
| 123 | Other platforms at one date (S1) | **Wikidata.** The R cohort's items carried the exact English label by December 2026. | results/summary.json S1 R Wikidata 336/340 | Supported |  |
| 124 | Other platforms at one date (S1) | The P cohort's, three weeks after the Far North notice, mostly did not yet (465 of 487 unmacronised). | results/summary.json S1 P Wikidata 465 of 487 unmacronised | Supported |  |
| 125 | Other platforms at one date (S1) | **GeoNames** is unmacronised almost everywhere (2,201 of 2,318 matched names, 95.0%). | results/summary.json S1 all GeoNames 2,201 of 2,318 unmacronised | Supported |  |
| 126 | Other platforms at one date (S1) | This matches the lead's scouting pilot. | lead scouting pilot (leads.json gap) | Supported |  |
| 127 | Other platforms at one date (S1) | GeoNames carries these names without macrons whenever they were made official (for example 3 of 316 names gazetted in 2019 are exact; reviewer's count), so this is not a lag. | review/reviewer_checks/s1_geonames_by_year.json (3 of 316 in 2019; reviewer's count) | Supported |  |
| 128 | Other platforms at one date (S1) | **Overture** has no matching feature for most of these names: 2,671 of 3,031 have none within 5 km. | results/summary.json S1 Overture 2,671 of 3,031 none within 5 km | Supported |  |
