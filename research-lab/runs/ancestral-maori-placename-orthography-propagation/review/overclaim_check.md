# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do newly official Māori place names reach OpenStreetMap within 180 days? Yes for 60% (95% CI 55 to 65%), but one bulk edit made most of the change, and streams lagged until long after day 180 | results/summary.json H1 (0.603, CI 0.549-0.655); S6 top_changeset_names 151 of 172; results/tables/exploratory_concentration.json E3 streams d180 10/133 | Supported |  |
| 2 | standfirst | New Zealand's Geographic Board makes hundreds of Māori place names official each year, many with macrons that mark long vowels. | results/tables/cohort_summary.json: 995 official macronised names cite 2025-26 notices | Supported |  |
| 3 | standfirst | This study asked whether the exact official spelling reaches OpenStreetMap (OSM), the volunteer-built open world map, within 180 days of the Gazette notice. | background description of OSM (ODbL, community-edited); ledger A4 | Supported |  |
| 4 | standfirst | It followed 376 names gazetted from 2025 to 7 June 2026 through the full edit history of every matched map element. | cohort_summary.json R 376; A5 histories 1,797 fetched | Supported |  |
| 5 | standfirst | It also took a baseline for 619 names gazetted since (mostly the Far North notice of 17 November 2026), which will be scored after 16 May 2027. | cohort_summary.json P 619; 2026-ln6468 602 names, 2026-11-17 (A3); day 180 2027-05-16 | Supported |  |
| 6 | standfirst | It compared Wikidata, GeoNames and Overture Maps at one date. | results/summary.json S1 | Supported |  |
| 7 | standfirst | The plan was committed before any platform's name for a cohort feature was read. | git log: plan.md 6c6ea29a before cohort matching f65561cf/bb81e1bb | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted. | results/summary.json H1 verdict Refuted | Supported |  |
| 9 | verdict | H2 Pending (prospective, scored after 2027-05-16).** | plan.md H2; analyse.py prospective assertion | Supported |  |
| 10 | verdict | **Primary (H1).** 180 days after gazettal, **60.3%** of the retrospective-cohort names with a matched OSM element carried the exact official form (196 of 325; 95% CI 54.9% to 65.5%, bootstrap over 54 map cells of 25 km). | results/summary.json H1 n 325, exact 196, lo 0.549, hi 0.655, clusters 54 | Supported |  |
| 11 | verdict | The hypothesis was that fewer than half would. | plan.md section 1 H1 | Supported |  |
| 12 | verdict | The whole interval lies above 50%, so H1 is Refuted. | results/summary.json H1 lo 0.549 >= 0.5 | Supported |  |
| 13 | verdict | **One edit did most of it** (post-result, exploratory). 172 names became exact between gazettal and day 180. | results/summary.json S6 names_adopted_by_180 172; labelled exploratory | Exploratory-labelled |  |
| 14 | verdict | **151** of them changed in a single OSM changeset on 2025-11-16, 24 days after the Hawke's Bay notice that holds 329 of the 376 names. | results/summary.json S6 top_changeset_names 151; date from the changeset timestamp (2025-11-16); notice 2025-ln5442 2025-10-23, 329 names (A2) | Supported |  |
| 15 | verdict | Five mappers made all 172 changes. | results/summary.json S6 users 5 | Supported |  |
| 16 | verdict | Leaving out the names that changeset made exact, 45 of the 325 names (14%) were exact at day 180. | results/tables/exploratory_concentration.json E2_exact_d180_without_largest_changeset 45 of 325 | Exploratory-labelled |  |
| 17 | verdict | **Streams lagged.** Only **10 of 133** stream names (7.5%) were exact at day 180, against **186 of 192** (96.9%) for every other feature type. | results/summary.json S3 water-flow 10/133; results/tables/exploratory_concentration.json E3 other features d180 186/192 | Supported |  |
| 18 | verdict | Streams were named later: 117 of the 125 stream names adopted by the extract changed after day 180, mostly from May to August 2026, in 102 smaller changesets. | aggregate check of data/name_states_full.csv: 125 stream adoptions, 117 after day 180, 102 changesets, 113 in May-Aug 2026 | Supported |  |
| 19 | verdict | By the extract of 4 December 2026, 173 of 178 matched stream names were exact. | results/tables/exploratory_concentration.json E3 streams snap 173/178 | Supported |  |
| 20 | verdict | **By the end, OSM had caught up:** 365 of 371 matched names (98.4%) were exact on 4 December 2026. | results/summary.json S2 snap 365/371 | Supported |  |
| 21 | verdict | **The other platforms differ a lot** (S1, all 3,031 official macronised names, at one date): | results/summary.json S1 ALL | Supported |  |
| 22 | verdict | Wikidata English labels were exact for 68.3% of names with an item (1,847 of 2,704). | results/summary.json S1 ALL wikidata_en exact 1847; items 2704 | Supported |  |
| 23 | verdict | GeoNames' main name was exact for 0.7% (16 of 2,318 matched); 95.0% were unmacronised. | results/summary.json S1 ALL geonames_name exact 16, unmacronised 2201, matched 2318 | Supported |  |
| 24 | verdict | Overture Maps had a matching name for only 360 names; 187 of those (51.9%) were exact. | results/summary.json S1 ALL overture exact 187, matched 360 | Supported |  |
| 25 | verdict | **H2 baseline.** Of the 619 names gazetted since 8 June 2026, 559 matched an OSM element. | results/summary.json H2_baseline matched 559 of 619 | Supported |  |
| 26 | verdict | On 4 December 2026, 17 days after the Far North notice, 328 of them (58.7%) were already exact, but only 2 of 192 streams. | results/summary.json H2_baseline snap 328/559; P streams 2/192 (name_states.csv) | Supported |  |
| 27 | plain terms | When the New Zealand Geographic Board makes a Māori place name official, it publishes the exact spelling, macrons included. | A2, A3: Gazette notices of approved official names; A1 Gazetteer names with macrons | Supported |  |
| 28 | plain terms | We asked whether that spelling reaches the free, open databases that maps and apps can draw on, and how fast. | statement of the question (plan.md opening); no factual claim | Supported |  |
| 29 | plain terms | We took 376 names made official between early 2025 and June 2026. | cohort_summary.json R 376; notice dates 2025-04 to 2026-05 | Supported |  |
| 30 | plain terms | Most came from one list of Hawke's Bay names published in October 2025. | A2: 329 of 376 from 2025-ln5442 (Hawke's Bay Region), 2025-10-23 | Supported |  |
| 31 | plain terms | We found each one in OpenStreetMap, the volunteer world map, and read the full edit history of every matching map feature. | match.py; A5 histories (371 of 376 matched) | Supported |  |
| 32 | plain terms | We then checked what each name looked like 180 days after it became official. | analyse.py d180 state | Supported |  |
| 33 | plain terms | About 60% carried the exact official spelling by then. | results/summary.json H1 p180 0.603 | Supported |  |
| 34 | plain terms | We had predicted fewer than half, so our prediction was wrong. | plan.md H1 | Supported |  |
| 35 | plain terms | But the speed came from very few people: one map edit, made 24 days after the list came out, updated 151 names at once. | results/summary.json S6 top changeset 151; 2025-11-16 is day 24 after 2025-10-23; trace 1 | Supported |  |
| 36 | plain terms | It included only 3 stream names. | aggregate check: 3 water-flow names in the largest changeset | Supported |  |
| 37 | plain terms | Only about 1 in 13 stream names was right at 180 days, and most were fixed months later. | results/summary.json S3 water-flow 10/133 = 1 in 13.3 | Supported |  |
| 38 | plain terms | By December 2026 nearly all were right. | results/tables/exploratory_concentration.json E3 streams snap 173/178 | Supported |  |
| 39 | plain terms | Other databases vary. | results/summary.json S1 | Supported |  |
| 40 | plain terms | Wikidata had about two thirds of all official macronised names exactly right. | results/summary.json S1 ALL wikidata_en 1847/2704 = 68.3% | Supported |  |
| 41 | plain terms | GeoNames, another open place-name database, had almost none. | results/summary.json S1 ALL geonames 16/2318 | Supported |  |
| 42 | plain terms | So the official spelling did reach OpenStreetMap, but in this group of names it depended on a handful of mappers, and streams waited a long time. | results/summary.json H1, S2 snap; S6 5 mappers; S3 streams | Supported |  |
| 43 | What this does and does not show | **It shows:** | heading | Supported |  |
| 44 | What this does and does not show | For names gazetted from 2025 to mid-2026, most matched OSM features carried the exact official spelling within 180 days. | H1 60.3% of names exact at day 180 (verdict); 248 of 473 elements | Supported |  |
| 45 | What this does and does not show | By December 2026 almost all did. | exploratory_concentration.json E3 snapshot: streams 173/178, other 192/193 | Exploratory-labelled |  |
| 46 | What this does and does not show | The fast part of that came from very few edits: one changeset made 151 of the 172 changes before day 180. | exploratory_concentration.json E2 151 of 172 | Exploratory-labelled |  |
| 47 | What this does and does not show | Streams were the exception at day 180. | exploratory_concentration.json E3 streams d180 10/133 | Exploratory-labelled |  |
| 48 | What this does and does not show | They caught up later. | exploratory_concentration.json E3 streams snapshot 173/178 | Exploratory-labelled |  |
| 49 | What this does and does not show | GeoNames carries almost none of the official macronised spellings; Wikidata carries about two thirds. | S1: GeoNames 16 of 2,318; Wikidata 1,847 of 2,704 (68.3%) | Supported |  |
| 50 | What this does and does not show | **It does not show:** | heading | Supported |  |
| 51 | What this does and does not show | **How OSM handles official names in general.** The cohort is dominated by one notice, and that notice by one mapper's edit. | A2: 329 of 376 R names; exploratory_concentration.json E2 151 of 172 | Supported |  |
| 52 | What this does and does not show | The bootstrap over map cells does not capture that dependence. | method: cluster bootstrap on 25 km cells | Supported |  |
| 53 | What this does and does not show | Each name stays at its location, but the edit that changed most of them was a single event. | exploratory_concentration.json E2 | Supported |  |
| 54 | What this does and does not show | Another region, or a year in which nobody runs such an update, could look very different. | hedged 'could' | Supported |  |
| 55 | What this does and does not show | H2's Far North cohort is a second test, on a different notice and region. | A3 (2026-ln6468, Far North) (D9) | Supported |  |
| 56 | What this does and does not show | **That the map is wrong where it is not exact.** An unnamed or unmacronised map feature was not checked against local usage. | not checked; scope statement | Supported |  |
| 57 | What this does and does not show | Local or iwi usage may differ from the gazetted spelling; this was not checked. | not checked, stated as such (D9) | Supported |  |
| 58 | What this does and does not show | **What happens on other platforms over time.** S1 is one date per platform. | S1 single dates (A7, A8, A9) | Supported |  |
| 59 | What this does and does not show | **Anything about the communities named.** It measures databases, not people. | method | Supported |  |
| 60 | What this does and does not show | The names belong to hapū and iwi of Hawke's Bay (including Wairoa) and Te Tai Tokerau, who may value these figures as a check on how their restored names travel. | A2, A3 (regions); care note | Supported |  |
| 61 | What this does and does not show | The New Zealand Geographic Board and the OSM and Wikidata communities may value them too. | care note; hedged 'may' | Supported |  |
| 62 | Limits | **Matching.** Names the matcher could not link to any element (5 in R, 60 in P) are outside H1 and H2. | cohort.csv vs cohort_matches.csv: 5 R, 60 P; coverage osm_match dropped 65 | Supported |  |
| 63 | Limits | The pilot near misses suggest the matcher also misses some true elements of matched names. | g7_pilot.json near misses; hedged 'suggest' | Supported |  |
| 64 | Limits | If missed elements are less often exact (for example unlinked stream ways), P180 is an upper bound for those names. | conditional statement | Supported |  |
| 65 | Limits | **The 50% element rule.** A name with two stream ways, one exact and one unnamed, counts as exact. | plan H1 rule | Supported |  |
| 66 | Limits | At day 180, 248 of the 473 elements (52%) were exact, against 60% of names, so the name-level rule gives a somewhat higher share. | Results: 248 of 473 at day 180; H1 60.3% (D9) | Supported |  |
| 67 | Limits | **One 25 km cell holds many names.** The cluster bootstrap allows for spatial dependence, not for one edit touching names in many cells (above). | method; exploratory_concentration.json E2 | Supported |  |
| 68 | Limits | **Absent names.** An element with no name tag counts as not exact (plan section 0). | plan section 0 | Supported |  |
| 69 | Limits | For streams this mixes "mapped but unnamed" with "named wrongly". | plan section 0; stream elements | Supported |  |
| 70 | Limits | Both mean the official name is not on the map. | definition | Supported |  |
| 71 | Limits | **GeoNames and Overture** are matched by name and distance only. | A8, A9; method (name and distance) | Supported |  |
| 72 | Limits | Overture's coverage of natural features is thin, so its share rests on 360 names. | S1: Overture 360 names | Supported |  |
| 73 | Limits | **The pilot is non-macron names.** Precision on macron names was checked separately by the cohort audit. | g7_pilot.json, g7_cohort.json | Supported |  |
