# Do newly official Māori place names reach OpenStreetMap within 180 days? Of names already on the map, 60% were exact (95% CI 55 to 65%), a fragile result: one bulk edit made most of the change, and streams lagged until long after day 180

*New Zealand's Geographic Board makes hundreds of Māori place names official each year, many with macrons that mark
long vowels. This study asked whether the exact official spelling reaches OpenStreetMap (OSM), the volunteer-built open
world map, within 180 days of the Gazette notice. It followed 376 names gazetted from 2025 to 7 June 2026 through the
full edit history of every matched map element. It also took a baseline for 619 names gazetted since (mostly the Far
North notice of 17 November 2026), which will be scored after 16 May 2027. It compared Wikidata, GeoNames and
Overture Maps at one date. The plan was committed before any platform's name for a cohort feature was read.*

**Verdict: H1 Refuted by the preregistered rule, but fragile (Inconclusive on the lead's own wording). H2 Pending (prospective, scored after 2027-05-16).**

- **Primary (H1).** 180 days after gazettal, **60.3%** of the retrospective-cohort names with a matched OSM element
  carried the exact official form (196 of 325; 95% CI 54.9% to 65.5%, bootstrap over 54 map cells of 25 km).
  - The hypothesis was that fewer than half would. The whole interval lies above 50%, so H1 is Refuted.
- **Fragile (D10, after the result).**
  - **Names not yet on the map.** 46 further names, 45 of them streams, had no matched OSM element until after day
    180: their matched elements were created in April to October 2026, mostly May to August, almost all carrying the
    official name from their first version (232 of 236 elements; reviewer's counts). By the plan's rule they are
    outside the denominator; counting them as not exact gives 52.8% (196 of 371; 47.4% to 57.9%), Inconclusive.
  - **The lead's estimator.** The Kaplan-Meier risk set as the plan words it (every matched name not exact the day
    before its notice) gives 50.6% adopted by day 180 (179 of 354; 45.0% to 56.0%), Inconclusive under the lead's
    wording. The code had used only names with an element that day: 57.3%.
  - **What the interval means.** It treats names as the sampling unit. It does not reflect that one changeset made
    151 of the 172 adoptions, or that the result is set mainly by the share of water-flow names (7.5% exact) against
    other features (96.9%). Read P180 as a description of these notices' names, not as an estimate of how OSM handles
    official names.
- **One edit did most of it** (post-result, exploratory). 172 names became exact between gazettal and day 180. **151**
  of them changed in a single OSM changeset on 2025-11-16, 24 days after the Hawke's Bay notice that holds 329 of the
  376 names. Five mappers made all 172 changes. Among the other 174 names, 45 (26%) were exact
  at day 180, 17 of them already before their notice.
- **Streams lagged.** Only **10 of 133** water-flow names (130 streams and 3 waterfalls; 7.5%) were exact at day 180,
  against **186 of 192** (96.9%) for every other feature type. Most stream ways already carried the name without
  macrons; the macrons, and the streams not yet drawn, came months after day 180: 163 of the 171 water-flow adoptions,
  all of them streams, came after day 180, mostly from May to August 2026, in many smaller changesets (reviewer's
  count).
  By the extract of 4 December 2026, 170 of 175 matched stream names were exact (173 of 178 with the waterfalls).
- **By the end, OSM had caught up:** 365 of 371 matched names (98.4%) were exact on 4 December 2026.
- **The other platforms differ a lot** (S1, all 3,031 official macronised names, at one date):
  - Wikidata English labels were exact for 68.3% of names with an item (1,847 of 2,704).
  - GeoNames' main name was exact for 0.7% (16 of 2,318 matched); 95.0% were unmacronised.
  - Overture Maps had a matching name for only 360 names; 187 of those (51.9%) were exact.
- **H2 baseline.** Of the 619 names gazetted since 8 June 2026, 559 matched an OSM element. On 4 December 2026, 17
  days after the Far North notice, 328 of them (58.7%) were already exact, but only 2 of 192 streams and waterfalls.

## In plain terms

When the New Zealand Geographic Board makes a Māori place name official, it publishes the exact spelling, macrons
included. We asked whether that spelling reaches the free, open databases that maps and apps can draw on, and how
fast.

We took 376 names made official between early 2025 and June 2026. Most came from one list of Hawke's Bay names
published in October 2025. We found each one in OpenStreetMap, the volunteer world map, and read
the full edit history of every matching map feature. We then checked what each name looked like 180 days after it
became official.

Of the names already on the map by then, about 60% carried the exact official spelling. We had predicted fewer than
half, so by our rule the prediction was wrong. The result is fragile: 46 more names, almost all streams, were not
on the map at all until later; counting them, the share is about 53%, too close to half to call. But the speed came from very few people: one map edit, made 24 days after the list came out, updated 151 names at
once. It changed no stream names. Only about 1 in 19 stream names was right at 180 days, and
most were fixed months later. By December 2026 nearly all were right.

Wikidata had about two thirds of all official macronised names exactly right. GeoNames, another open place-name
database, had almost none.

So the official spelling did reach OpenStreetMap, but in this group of names it depended on a handful of mappers,
and streams waited a long time.

## What was asked

- **H1.** Among names gazetted from 2025 to 7 June 2026 (cohort R), fewer than half of those with a matched OSM
  element carry the exact official form 180 days after the notice.
  - The statistic is P180: the share of names whose matched elements existing on day 180 are at least half exact.
  - **Supported** if the 95% CI upper bound is below 0.5; **Refuted** if the lower bound is at or above 0.5;
    **Inconclusive** otherwise. The CI is a percentile bootstrap (2,000 replicates) over 25 km NZTM grid cells.
- **H2.** The same rule for names gazetted from 8 June to 6 December 2026 (cohort P), scored after day 180 of the
  last of them (2027-05-16) on a fresh OSM extract. Pending.
- **Secondaries:**
  - S1, other platforms at one date;
  - S2, the time course and a Kaplan-Meier adoption curve;
  - S3, H1 by feature group;
  - S6, how many edits and mappers made the changes, counts only.
  - S7, a Hawaiian replication, was optional and was not done (D8).
  - S4 (Wikidata label lag) and S5 (older cohorts by Gazette year) were preregistered and were not done (D10).

The lead's own wording used a Kaplan-Meier estimate. The plan (`plan.md`) fixed P180 as the primary statistic before
any data were read. The Kaplan-Meier figure is S2. With the plan's risk set it is 50.6% (45.0% to 56.0%), which
would not reject the lead's hypothesis; with the risk set the code used, 57.3% (D10).

## Data and method

- **Names.** The NZ Gazetteer extract of 6 December 2026 has 25,262 official names, 3,031 with a macron. A name is
  in a cohort if it is official, has a macron and cites a 2025 or 2026 Gazette notice. Notice dates come from the
  saved Gazette pages; day 0 is the publication date. 11 undersea names are excluded (no OSM features).
  - R: 376 names, 329 of them from notice 2025-ln5442 (Hawke's Bay Region, 2025-10-23).
  - P: 619 names, 602 from notice 2026-ln6468 (Far North District, 2026-11-17).
- **Matching to OSM** (Geofabrik's NZ extract of 2026-12-04):
  1. **Identifier.** The element's `ref:linz:place_id` equals the name's Gazetteer `name_id` (D3), or its
     `wikidata` tag is the item holding that ID in Wikidata (P5104). Identifier matches more than 50 km away are
     rejected as tagging errors (D4).
  2. **Name and place.** Otherwise, the element's name tags match after folding away macrons, double vowels, case
     and punctuation, it lies within 5 km, and its map class fits the feature type.
  3. A name may match several elements (a stream split into several ways). An element claimed by two names goes to
     the nearer.
- **Fidelity.** Each element's `name` tag on a given day is classed against the official form:
  - exact;
  - double-vowel (aa for ā);
  - unmacronised;
  - other;
  - absent (an element with no name).

  A name is exact on a day if at least half of its matched elements existing that day are exact.
- **History.** The full version history of all 1,797 matched elements comes from the OSM API; none failed.
- **Match audit (G7).** Two independent labellers, blind to the matcher's decisions:
  - **Pilot** (300 non-macron names from 2017-2024, outside every cohort): precision 0.98 (147 of 150 sampled
    matches; Cohen's kappa 0.98). The three errors were identifier collisions; the fix (D3) was made before the
    cohorts were matched.
  - **Pilot near misses:** they judged 16 of the 49 they agreed on to be the same feature, so the matcher misses
    some true matches. It was not tuned on that.
  - **Cohort:** 150 sampled cohort matches, judged by the same labellers. Both called all 150 the same feature
    (precision 1.00, 95% CI 0.975 to 1.00).
- **Other platforms (S1).** Wikidata labels (SPARQL on P5104, 2026-12-05), GeoNames' NZ dump (2026-12-06) and
  Overture Maps release 2026-11-18.0, each matched by folded name within 5 km where no identifier exists.

## Results

### Primary (H1) and time course (S2)

| Day after notice | Names with an element | Exact | Share |
|---|---|---|---|
| −1 | 317 | 17 | 5.4% |
| 30 | 319 | 179 | 56.1% |
| 90 | 319 | 183 | 57.4% |
| **180 (H1)** | **325** | **196** | **60.3%** (CI 54.9 to 65.5) |
| 4 Dec 2026 extract | 371 | 365 | 98.4% |

![Share of names exact in OSM by day after the notice](results/figures/f1_osm_exact_over_time.png)

*Figure 1. Share of retrospective-cohort names whose matched OSM elements carry the exact official form, by day after
the Gazette notice. Denominator: names with at least one matched element existing that day. Dashed line: H1's 50%
threshold.*

- Of the 300 names that had an element but were not exact the day before their notice, the Kaplan-Meier estimate
  of adoption by day 180 is 57.3%; 294 of the 300 were exact by the extract date. The plan's risk set also includes
  the 54 matched names with no element that day: 179 of 354, 50.6% (45.0% to 56.0%; no name is censored before day
  180, so this is a plain share; D10).
- The table's denominator rises from 325 at day 180 to 371 at the extract because 46 names (45 streams) had no matched
  element until after day 180.
- At day 180, the 473 matched elements of the 325 names read:
  - exact 248;
  - unmacronised 177;
  - absent 35 (mapped but unnamed);
  - other 13.

  No element used a double-vowel form.

### By feature group (S3) and by how the match was made

| Group | Names | Exact at day 180 |
|---|---|---|
| Streams and waterfalls (130 streams, 3 waterfalls) | 133 | 10 (7.5%) |
| Hills, ranges, saddles and other relief | 80 | 78 |
| Localities and settlements | 42 | 42 |
| Points, beaches, islands and rocks | 15 | 14 |
| Bays and other coastal water | 15 | 15 |
| Pā and historic sites | 12 | 12 |
| Reserves and forests | 13 | 10 |
| Lakes and wetlands | 11 | 11 |
| Other | 4 | 4 |

- **By match route** (a name can match by more than one route):
  - names with an element carrying the Gazetteer ID: 189 of 291 exact (64.9%);
  - names matched through Wikidata: 6 of 29 (20.7%);
  - names with at least one element matched by name and place: 14 of 134 (10.4%), mostly streams (only 5 names
    were matched by name and place alone).

### Who made the changes (S6, counts only)

- 172 names became exact between their notice and day 180, through 13 changesets by 5 mappers.
- The largest changeset changed 151 of the 172.

![Streams against other features](results/figures/f2_streams_vs_other.png)

*Figure 2 (exploratory, not preregistered). The same shares, split into the water-flow group and every other feature group. The bars labelled "streams" are the water-flow group: 130 streams and 3 waterfalls.*

### Exploratory checks (after the result; not preregistered)

- **E1, by notice:**
  - the Hawke's Bay notice: 164 of 283 names with an element at day 180 (58.0%);
  - the 11 other notices together: 32 of 42 (76.2%).
- **E2, one changeset.**
  - The changeset of 2025-11-16 accounts for 151 of the 196 exact names at day 180.
  - The other 45 include the 17 names that were exact before their notice.
  - It changed no stream names: its 3 water-flow names were waterfalls. The rest were hills and other relief (70), localities (35), coastal features (28)
    and others.
- **E3, streams and waterfalls** (the water-flow group; Figure 2):
  - **Streams and waterfalls:** exact for 2 of 132 the day before the notice, 6 at day 30, 10 at day 180, and 173
    of 178 by the extract. Streams alone: 2 of 129, 3, 7 of 130 and 170 of 175 (D11).
  - **Other features:** 15 of 185, 173, 186 and 192 of 193 at the same points.
  - At day 180 most existing stream elements were unmacronised (172 of 276) and few unnamed (34) (reviewer's counts); 45
    stream names had no element yet (D10). Hand trace 2 in `results/plausibility.md` shows one stream mapped years
    earlier without a name that received the official name many months after the notice.
- **E4, all adoptions.** All 294 R-cohort adoptions up to the extract came from 110 changesets by 6 mappers.

### Other platforms at one date (S1)

| Platform | R (376) | P (619) | All 3,031 official macronised names |
|---|---|---|---|
| Wikidata English label exact, of items | 336 of 340 | 16 of 487 | 1,847 of 2,704 (68.3%) |
| Wikidata Māori label present and exact | 66 | 10 | 361 |
| GeoNames main name exact, of matched | 0 of 332 | 1 of 594 | 16 of 2,318 (0.7%) |
| GeoNames: exact in name or any alternate | 1 | 2 | 24 |
| Overture name exact, of matched | 20 of 28 | 0 of 41 | 187 of 360 (51.9%) |

- **Wikidata.** The R cohort's items carried the exact English label by December 2026. The P cohort's, three weeks
  after the Far North notice, mostly did not yet (465 of 487 unmacronised).
- **GeoNames** is unmacronised almost everywhere (2,201 of 2,318 matched names, 95.0%). This matches the lead's
  scouting pilot. GeoNames carries these names without macrons whenever they were made official (for example 3 of
  316 names gazetted in 2019 are exact; reviewer's count), so this is not a lag.
- **Overture** has no matching feature for most of these names: 2,671 of 3,031 have none within 5 km.

### H2 baseline (P cohort)

- 559 of 619 names matched an OSM element.
- **Day before the notice:** 103 of 558 (18.5%) were already exact.
- **On 4 December 2026,** 17 days after the Far North notice: 328 of 559 (58.7%) were exact.
- **Streams:** 2 of 192 exact on 4 December, against 328 − 2 = 326 of 367 for every other group.
- H2 is scored after 2027-05-16 on a fresh extract, with the same rule (`analyse.py prospective`).

## What this does and does not show

**It shows:**
- For names gazetted from 2025 to mid-2026 that were already on the map at day 180, most carried the exact official
  spelling. Counting the 46 names not yet drawn, it was about half (52.8%), and the verdict is fragile. By December
  2026 almost all did.
- The fast part of that came from very few edits: one changeset made 151 of the 172 changes before day 180.
- Streams were the exception at day 180. They caught up later.
- GeoNames carries almost none of the official macronised spellings; Wikidata carries about two thirds.

**It does not show:**
- **How OSM handles official names in general.** The cohort is dominated by one notice, and that notice by one
  mapper's edit. The bootstrap over map cells does not capture that dependence. Each name stays at its location,
  but the edit that changed most of them was a single event. Another region, or a year in which nobody runs such
  an update, could look very different. H2's Far North cohort is a second test, on a different notice and region.
- **That the map is wrong where it is not exact.** An unnamed or unmacronised map feature was not checked against
  local usage. Local or iwi usage may differ from the gazetted spelling; this was not checked.
- **What happens on other platforms over time.** S1 is one date per platform.
- **Anything about the communities named.** It measures databases, not people. The names belong to hapū and iwi of
  Hawke's Bay (including Wairoa) and Te Tai Tokerau, who may value these figures as a check on how their restored names
  travel. The New Zealand Geographic Board and the OSM and Wikidata communities may value them too.

## Limits

- **Names not yet on the map.** 46 R names (45 streams, 1 reserve) had matched elements only after day 180; by the
  plan's denominator they are outside H1 (above, D10).
- **Matching.** Names the matcher could not link to any element (5 in R, 60 in P) are outside H1 and H2.
  - The pilot near misses suggest the matcher also misses some true elements of matched names.
  - If missed elements are less often exact (for example unlinked stream ways), P180 is an upper bound for those
    names. Matching uses the extract's current name tags, so a stream way unnamed today is not a candidate; this can
    only lower P180, by at most the 10 water-flow names exact at day 180 (P180 at least 186 of 325, 0.572).
  - One false match was found after review: the locality Karamū also matches the Hastings city node through an
    alternate-name tag. Karamū is exact at day 180 either way, so no statistic changes.
  - The G7 labellers applied the matcher's own rule, so precision 1.00 measures rule compliance; it cannot detect a
    different feature with the same name nearby. The extract result (365 of 371 names exact) bounds that error.
- **The 50% element rule.** A name with two stream ways, one exact and one unnamed, counts as exact. At day 180, 248 of the 473 elements (52%) were exact, against
  60% of names, so the name-level rule gives a somewhat higher share.
- **One 25 km cell holds many names.** The cluster bootstrap allows for spatial dependence, not for one edit
  touching names in many cells (above).
- **Absent names.** An element with no name tag counts as not exact (plan section 0). For streams this mixes "mapped
  but unnamed" with "named wrongly". Both mean the official name is not on the map.
- **GeoNames and Overture** are matched by name and distance only. Overture's coverage of natural features is thin,
  so its share rests on 360 names.
- **The pilot is non-macron names.** Precision on macron names was checked separately by the cohort audit.

## Deviations

All are in `deviations.md`, with NZ timestamps.

| | When | What |
|---|---|---|
| D1 | before any cohort match | Pilot pool widened to both 2017-2024 reference formats (page references and notice IDs); undersea notice 2026-ln6418 excluded |
| D2 | before any label | G7 precision rule fixed; Overture places schema has no categories column |
| D3 | after pilot labels, before any cohort match | Identifier route uses `name_id` only (the three pilot errors were `feat_id` collisions) |
| D4 | after the cohort match, before fidelity | Identifier matches beyond 50 km rejected (two cohort elements); audit sample redrawn before labelling |
| D5 | before the deciding run | Mapper names and changeset ids kept out of committed files |
| D6 | before the deciding run | S1 completed as the plan states (Overture; all 3,031 names) |
| D7 | crash fix | The first run stopped at the figure step (matplotlib missing); re-run unchanged |
| D8 | after the result | Wikidata label history and S7 not done; exploratory checks E1-E4 added and labelled |
| D9 | after the result, before review | Wording only: an unsourced claim removed, element and name shares stated |
| D10 | after the result, prompted by review | Denominator and Kaplan-Meier sensitivities (`code/d10_sensitivity.py`); S4 and S5 recorded as not done; wording fixes; H1 labelled fragile |
| D11 | after the confirmation pass | Waterfall correction; stream-only counts; verdict tag Inconclusive on the lead's wording |

## Review

- **Independent review:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh agent, 2026-12-08 23:05 NZDT: publish with
  edits, the edits required (`review/review.md`). It re-implemented the day-by-day name states from the raw histories
  and reproduced all 995 names at all five time points, P180 and the bootstrap; D3 and D4 checked out. It found that
  46 late-mapped names sit outside the H1 denominator without disclosure and that the Kaplan-Meier risk set was
  narrower than planned; both sensitivities read Inconclusive. The fixes are in D10; the lab re-derived both with its
  own code (`code/d10_sensitivity.py`). The reviewer is the same model as the lab agent, so the review is independent
  in context only.
- **Confirmation pass** by the same reviewer, 2026-12-08 23:22 NZDT (`review/confirmation.md`): publish with edits.
  All 11 findings resolved. It found that the 3 water-flow names in the large changeset are waterfalls, not streams,
  and that some counts labelled "stream" included the 3 waterfalls; both corrected, with stream-only counts (D11). It
  recommended the verdict tag Inconclusive, judged against the lead's own wording, which the lab adopted (D11).

## How to reproduce

```
cd research-lab/runs/ancestral-maori-placename-orthography-propagation
python3 -m venv venv && venv/bin/pip install osmium pyproj numpy duckdb matplotlib markdown
# inputs: NZ Gazetteer gaz.csv -> data/raw/gazetteer/gaz_20261206.csv; Gazette notice pages -> data/raw/gazette/;
# Geofabrik new-zealand-261204.osm.pbf -> data/raw/osm/; GeoNames NZ.zip -> data/raw/geonames/
venv/bin/python -I code/fetch_wikidata.py && venv/bin/python -I code/fetch_overture.py
venv/bin/python -I code/cohort.py
venv/bin/python -I code/osm_extract.py
venv/bin/python -I code/match.py pilot && venv/bin/python -I code/match.py cohort
venv/bin/python -I code/history.py results/tables/cohort_matches.csv     # about 30 min at 1 request a second
venv/bin/python -I code/analyse.py          # H1, S1-S6, H2 baseline -> results/summary.json
venv/bin/python -I code/exploratory.py      # E1-E4 (post-result)
venv/bin/python -I code/build_report_html.py
```

The histories change as mappers edit, so a re-run after 2026-12-06 will see later versions. The day-180 states are
fixed by timestamps and should not change unless history is redacted. `results/name_states.csv` holds every name's
state at each time point.

- **Gates:** coverage (G2) in `results/tables/coverage.json`; plausibility, hand traces and invariants (G3) in
  `results/plausibility.md`; attribution (G6) in `results/attribution_ledger.csv`; labeller audits (G7) in
  `results/tables/g7_pilot.json` and `g7_cohort.json`.
