Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Review: Māori place-name propagation to OpenStreetMap (`ancestral-maori-placename-orthography-propagation`)

Fresh agent, 2026-12-08, from 23:05 NZDT. Independent in context only (same model as the lab agent). Every number I
quote is in a file under `review/reviewer_checks/`, with the script beside its JSON or text output. The scripts
re-implement the day-d state, the fidelity classes and the name-level rule without importing `analyse.py`,
`names.py` or `match.py`. Files hold counts only, with no mapper names or changeset ids. I made one OSM API request
(a changeset download, finding 1); its raw file is in the git-ignored `data/reviewer_fetch/`.

## Verdict: publish with edits (required)

The numbers reproduce exactly from the raw histories. My independent code gives the same state for all 995 names
at all five time points, and the preregistered rule does give Refuted (P180 0.603, 196 of 325). Three things must
change before publication.

1. **The H1 denominator leaves out 46 names without saying so.** 45 are streams, and none of them had any matched
   OSM element until after day 180. Counting them as not exact gives **0.528 (0.472 to 0.583): Inconclusive**.
2. **The Kaplan-Meier check does not "agree".** The plan's risk set gives 50.6% (45.0 to 56.3%). The lead's own
   hypothesis used this estimator, and on it the result would be Inconclusive.
3. **The verdict needs context.** The interval says nothing about the dependence that matters (one changeset). P180
   is mostly set by how many of the names are streams.

H1 should be published as **"Refuted by the preregistered rule, fragile"**, with both sensitivities beside it. The
remaining findings are wording, completeness and gate fixes.

## Findings

### 1. Major: 46 names (45 streams) are outside the H1 denominator because their OSM elements did not yet exist, and the report never says so

- **Evidence** (`recompute.json`, `late_and_km.json`, `changeset_ops.txt`):
  - **The 46 names.** 371 R names matched an OSM element, but only 325 had a matched element existing at day 180.
    The other 46 (45 Stream, 1 Scientific Reserve) have only elements created after day 180:
    - 236 elements, 232 of them carrying the exact official name from version 1;
    - 49 creating changesets, with 232 of the 236 elements created in May to August 2026;
    - all 46 names exact at the snapshot.
  - **What the plan says.** Plan section 1 defines the denominator as names with a matched element existing at day
    180, so 0.603 follows the plan. But the 46 are exactly the slow names: on day 180 their official names were not
    on the map at all.
  - **Counted as not exact:** **196 of 371 = 0.528 (25 km cell bootstrap 0.472 to 0.583; 56 cells), Inconclusive**
    under the plan's rule. Adding the 5 unmatched names gives 196 of 376 = 0.521 (0.467 to 0.575).
  - **New mapping, not lost history.** One OSM API request (the changeset that created one of these streams,
    2026-06-15) shows 53 nodes and 5 named stream ways created and nothing deleted. That stream was newly drawn, not
    redrawn over deleted ways, so at least there the cause is mapping coverage, not survivorship. Other changesets
    were not checked.
  - **Not disclosed.**
    - The report's Limits say only that "names the matcher could not link to any element (5 in R, 60 in P) are
      outside H1".
    - The 46 appear nowhere; the S2 table shows 325 against 371 without explanation.
    - The title ("Do newly official Māori place names reach OpenStreetMap within 180 days? Yes for 60%") reads as a
      claim about the names reaching the map. H1 measures spelling among features already mapped by day 180.
  - **The G1 audit missed it.** Plan section 4 considers elements deleted before the extract, but not this
    selection on elements existing by day 180. The G2 file has no stage for this drop either (finding 9).
- **Fix.**
  - Keep Refuted as the rule's verdict, but label it **fragile** in the title, verdict bullets, "In plain terms" and
    the lead's `verdict_note`.
  - Beside H1, add: "46 further names, 45 of them streams, had no matched OSM element until after day 180 (most were
    first drawn in May to August 2026, already with the official name). By the plan's rule they are outside the
    denominator; counting them as not exact gives 52.8% (47.2 to 58.3%), Inconclusive."
  - Rephrase the title to say "of names already on the map".
  - Add the 46 to Limits, and log a post-result D-entry.

### 2. Major: the Kaplan-Meier risk set omits 54 names with no element at day −1, so "agrees" is not supported

- **Evidence** (`late_and_km.json`, `km_ci.json`):
  - **The code's risk set is narrower than the plan's.** `analyse.py` puts a name in the Kaplan-Meier set only if
    `m1_state == "not"`, that is, it had an existing element at day −1. Plan S2 says "among names not exact at day
    −1", and plan section 0 classes an element that did not exist as `absent`, which is not exact. So 54 matched R
    names with no element at day −1 are left out, and deviations.md does not record it.
  - **By day 180 the estimate is a plain proportion.** No R name is censored before day 180 (minimum follow-up 200
    days).
    - Lab risk set: 172 of 300 = 57.3% (Wilson 51.7 to 62.8%).
    - Plan's risk set: **179 of 354 = 50.6% (Wilson 45.4 to 55.7%; cell bootstrap 45.0 to 56.3%)**.
  - **The lead's test.** The lead's hypothesis used this estimator ("Kaplan-Meier estimate of adoption by day 180,
    hypothesis rejected if the lower 95% bound is at or above 50%"). On the plan's risk set it would not be rejected.
    The report says "The Kaplan-Meier figure is S2 and agrees: 57.3%".
- **Fix.**
  - Report both risk sets and delete "agrees".
  - Say that with every name not exact at day −1 the estimate is 50.6% (45.0 to 56.3%), which would be Inconclusive
    under the lead's wording.
  - Log a post-result D-entry, and take this into account when choosing the `verdict_tag` (AGENTS.md judges it
    against the lead's own hypothesis).

### 3. Moderate: the interval tells us almost nothing about how OSM behaves; P180 is mostly the stream share

- **Evidence** (`recompute.json`, `summary.json`):
  - **Clustering adds nothing.** The 25 km cell bootstrap (0.549 to 0.655) equals the Wilson interval for
    independent names (0.549 to 0.655) to three decimals. The dependence is not spatial: one changeset made 151 of
    the 172 adoptions by day 180.
  - **The stream share decides the verdict.** At day 180, 10 of 133 stream names were exact, against 186 of 192
    names in every other group. So P180 ≈ 0.97 − 0.89 × (stream share of the denominator):
    - with 133 of 325 names streams, it is 0.60;
    - with the 46 late names added (mostly streams), it is 0.53.

    The verdict turns on how many streams the notice held and whether they were mapped by day 180. It is not a
    sampling quantity.
  - **A notice-level bootstrap is no remedy.** There are 12 notices, one holding 283 of the 325 names; its
    percentile interval (0.577 to 0.862) means nothing.
  - **Where it is said.** The report covers some of this under "does not show", which is good, but not where the
    verdict is.
- **Fix.** Add a sentence under the verdict: "The interval treats names as the sampling unit. It does not reflect
  that one changeset made 151 of the 172 adoptions, or that the result is set mainly by the share of streams (7.5%
  exact) against other features (96.9%). Read P180 as a description of these notices' names, not as an estimate of
  how OSM handles official names."

### 4. Minor: E2's "45 of the 325" is worded as leaving names out, but keeps them in the denominator

- **Evidence** (`checks3.json`):
  - 45 = 196 − 151, and 17 of the 45 were already exact before their notice.
  - "Leaving out the names that changeset made exact, 45 of the 325 names (14%)" keeps the 151 names in the
    denominator as not exact. That is an unknowable counterfactual: another mapper might have made the same edits.
  - Actually leaving them out gives 45 of 174 (25.9%).
- **Fix.** "That changeset accounts for 151 of the 196 names exact at day 180 (77%). Among the other 174 names, 45
  (26%) were exact, 17 of them already before their notice." Re-label G5 row 16.

### 5. Minor: "names matched by name and place only: 14 of 134" is wrong

- **Evidence** (`checks3.json`): 134 is the number of denominator names with *any* element matched by name and
  place. Only 5 names (1 exact) were matched by name and place alone.
- **Fix.** "names with at least one element matched by name and place: 14 of 134 (10.4%), mostly streams".

### 6. Minor: the stream-adoption sentences undercount and misdescribe the usual pattern

- **Evidence** (`late_and_km.json`, `checks3.json`, `stream_changesets.json`, `hand_traces.txt`):
  - **"117 of the 125 stream names ... changed after day 180, ... in 102 smaller changesets."**
    - The 125 counts only streams with an element at day −1. Including the 46 with no element then, 163 of 171
      stream adoptions came after day 180.
    - The 102 changesets are behind all 125 stream adoptions; 96 are behind the 117 after day 180.
  - **E3's "usual pattern".** E3 says hand trace 2 "shows the usual pattern: a stream mapped years earlier without a
    name receives the official name". At day 180, most existing stream elements were unmacronised (172 of 276) and
    few were unnamed (34). And 46 stream names had no matched element at all.
- **Fix.** Restate both sentences with these counts. A plain version: "Most stream ways already carried the name
  without macrons; the macrons, and the streams not yet drawn, came months after day 180."

### 7. Minor: one false match, through an alternate-name tag

- **Evidence** (`altname_matches.json`):
  - The locality Karamū matches its own hamlet node (identifier route).
  - It also matches the Hastings city node 3.5 km away, by name and place through an alternate-name tag; that
    node's current `name` is "Hastings".
  - At day 180 the name is exact by the half rule either way, so no statistic changes. Only 3 R matches come
    through alternate-name tags.
- **Fix.** Mention it beside the cohort audit; the audit's sample of 150 did not include it.

### 8. Minor: two preregistered secondaries (S4, S5) are silently missing, and D8 misstates why

- **Evidence.**
  - Plan section 2 preregisters S4 (Wikidata label lag) and S5 (OSM exactness of older cohorts by Gazette year).
    Neither appears in the report or the code, and the report's "What was asked" lists only S1, S2, S3, S6 and S7.
  - D8 says the label history was not fetched and that "No preregistered statistic uses it". S4 does.
- **Fix.** Add a D-entry recording that S4 and S5 were not done, and correct D8. List both as not done in the report.

### 9. Minor (gates)

- **G1.** The leakage audit misses the selection on elements existing by day 180 (finding 1).
  - Matching also uses the extract's *current* name tags. A stream way that is unnamed today is not a candidate
    at all, so its day-180 state never enters.
  - This can only lower P180, and by at most the 10 streams exact at day 180: at worst P180 = 186 of 325 = 0.572.
    The bound follows from the counts; the extract was not re-queried.
  - The report's conditional "upper bound" sentence covers this, but should give the bound.
- **G2.** `coverage.json` has stages for the cohorts, the pilot match and the cohort match. It lacks:
  - the "elements to histories" stage that plan section 7 lists (in fact complete: 1,797 of 1,797, errors.tsv
    empty);
  - any record of the 46 names dropped for having no element at day 180.

  Add both.
- **G3.** Three traces and the invariants are present and hold. My own traces (`hand_traces.txt`) agree:
  - a stream whose six elements were all created after day 180;
  - a seven-element stream with one unnamed way at day 180;
  - a long stream renamed from an older name to its official name 14 days after its notice;
  - a hill changed on 2025-11-16;
  - a waterfall exact by the half rule (one exact element, one unmacronised);
  - a hill whose OSM name is a different name.
- **G4 / G7.** Two blind labellers, with agreement reported (pilot kappa 0.98; cohort 150 of 150).
  - The labeller rule restates the matcher's own rule ("same" if the names agree apart from spelling marks, the
    classes fit and the distance fits). 146 of the 150 cohort pairs have identical folded names.
  - So precision 1.00 measures rule compliance. It cannot detect a different feature with the same name within
    5 km.
  - The worrying version of that error is attaching a nearby, correctly unmacronised feature of the same name. The
    snapshot result (365 of 371 names exact) bounds it, and the report could say so.
  - The denominators are judgeable.
- **G5.**
  - D9 says G5 was extended to "Results", but `overclaim_check.md` has no Results rows (standfirst 6, title 1,
    verdict 19, plain terms 16, "does / does not show" 19, Limits 12). The sentences in findings 2, 5, 6 and 10 were
    therefore never checked.
  - Rows to re-label:
    - 1, 10, 12 and 34: Partially supported, because the denominator is undisclosed (finding 1);
    - 16: Overstated (finding 4);
    - 18: Partially supported (finding 6);
    - 62: incomplete (finding 1).
- **G6.** `attribution.py check` passes (9 claims). Spot checks:
  - A2 and A3 (notice titles and publication dates, 23 Oct 2025 and 17 Nov 2026, from the saved pages): agree;
  - 329 and 602 names per notice: agree;
  - A2's 165 streams: agrees;
  - A6 (176 against 15 identifier hits): agrees;
  - A5 (1,797 histories, no errors): agrees.

### 10. Minor: GeoNames "reflects the database's coverage more than a lag" uses the wrong word

- **Evidence** (`s1_geonames_by_year.json`, `s1_spot.txt`).
  - "Not a lag" is supported: names made official years ago are just as unmacronised. Among matched names, exact
    were:
    - 2019: 3 of 316;
    - 2021: 0 of 323;
    - before 2017: 6 of 176.
  - But "coverage" is the wrong word: GeoNames *covers* 2,318 of the 3,031 names, and simply carries them without
    macrons.
  - Eight spot checks across Wikidata, GeoNames and Overture classify as `analyse.py` does.
  - The 5 km rule is fair for point features. Long streams whose GeoNames point lies more than 5 km from the
    Gazetteer point fall into "no match", which affects the counts of names matched but not the exact shares.
- **Fix.** "GeoNames carries these names without macrons whenever they were made official (e.g. 3 of 316 names
  gazetted in 2019 are exact), so this is not a lag."

### 11. Minor: report housekeeping

- The report's deviations table misdescribes D1. It says the pilot pool was "restricted to Gazette page-style
  references"; D1 actually widened it to both reference formats. The table also omits D9.
- The brief says the results were uncommitted, but they were committed in the draft (412181ce, 10:02 on
  2026-12-06), after D6 (0a5eb6d1, 09:53:33). `analyse.py` is unchanged since 0a5eb6d1, and the run log starts at
  09:53. Plan.md is unchanged since 6c6ea29a. `exploratory.py` first appears in the draft commit (post-result, as
  D8 says).
- **Mapper identifiability.**
  - No committed file holds a user name, uid or changeset id. I checked the columns of `name_states.csv`, the G7
    TSVs, and the archive's pseudonymised histories (0 of 5,768 versions carry user or uid).
  - But element ids plus timestamps (cohort_matches.csv; hand trace 1 gives a node and its 2025-11-16 version)
    let anyone look up the mapper of the 151-name changeset on the public OSM API. That is inherent to studying
    OSM, and the finding is not stigmatising.
  - No change is needed, beyond not describing the archive as de-identified.

## Checks that passed

- **Day-180 states from the raw histories** (`recompute.json`). My re-implementation reproduces:
  - every one of the 995 names at all five time points (0 mismatches against `name_states.csv`);
  - P180, 196 of 325;
  - the S2 shares (5.4%, 56.1%, 57.4%, 60.3%, 98.4%);
  - the element classes at day 180 (exact 248, unmacronised 177, absent 35, other 13);
  - streams 10 of 133 and other groups 186 of 192;
  - the H2 baseline (328 of 559; 103 of 558; streams 2 of 192).

  A daylight-saving-aware end of the NZ day instead of 11:00 UTC changes nothing. The cell bootstrap reproduces
  (0.547 to 0.655, against the lab's 0.549 to 0.655).
- **D3** (`checks3.json`). `ref:linz:place_id` carries the name_id. Pilot: 176 name_id hits, all within 50 km, and
  15 feat_id hits, all beyond 50 km. Cohort: 697 and 3, split the same way. The fix came from pilot labels and
  distances, before any cohort fidelity was computed.
- **D4** (`checks3.json`). It removed 2 rows, both in the P cohort. P180 with the first-version matches is still 196
  of 325. The rule used distance alone.
- **"Absent" in the denominator** (`recompute.json`). Plan section 0 puts it there, and it is right to do so: an
  unnamed way means the official name is not on that way. Dropping unnamed elements from the element rule gives
  196 of 313 = 0.626 (0.566 to 0.682). Requiring every element to be exact gives 190 of 325; requiring any element
  to be exact gives 196 of 325. None changes the verdict.
- **S6 and E2 counts** (`checks3.json`, counts only):
  - 172 adoptions by day 180, by 13 changesets and 5 mappers; no adoption involved more than one changeset;
  - the largest changeset made 151, all from 2025-ln5442 (relief 70, populated 35, coastal 28, streams 3).
- **Numbers in the report** agree with `summary.json` and the tables. The exceptions are those in findings 2, 4, 5
  and 6.
- **Framing.** No deficit language, no claim about any community, and the "does not show" section names who may
  value the results. The care note is handled well.
- **Report page.** The meta description in `report.html` is this study's own.
