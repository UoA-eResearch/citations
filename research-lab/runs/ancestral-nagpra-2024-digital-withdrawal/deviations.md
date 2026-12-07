# Deviations from plan.md

## D1 (2026-12-08 04:45 NZDT; before any record of a main-window export or MIA main state was read)

Everything here comes from the pilot (DPLA 2022-01 part 0; MIA state at 2022-01-01), which no analysis uses, and from
download timings. No outcome has been computed for any class.

1. **DPLA scope: object records, not only "physical object".** In the pilot third of the 2022-01 export, records
   typed "physical object" held 1,637 A and 131 B, and only 2 strata had at least 10 of each, so guard (a) would
   almost surely have made H1 Inconclusive by construction. Many museum objects in DPLA are typed "image" (a
   photograph of the object). The primary DPLA scope is now an **object record**: typed "physical object", or a
   record whose first title names an object (a closed list of object nouns: basket, bowl, vessel, mask, moccasins,
   pipe, war club and so on) and is not a photograph of people or places (title words such as group, portrait, view,
   women, village, ceremony, excavation, map), not a natural-history specimen (subjects such as Plantae, Animalia,
   herbarium) and not typed text, sound or moving image (`extract_dpla.py`, `OBJ_TITLE`, `PHOTO_TITLE`,
   `NATHIST`, `NONOBJ_TYPE`). In the pilot this scope gives 18,683 A and 5,777 B records and 15 strata with at least
   10 of each (including Smithsonian units, which are excluded from H1). "Physical object" alone becomes secondary
   S14. MIA's scope is unchanged.
2. **G7 also checks scope.** The labellers also say, for each DPLA record, whether it describes an object (or a
   photograph or scan of one) or something else (a photograph of people or places, a document, a book, a
   specimen). Scope precision is reported; it is not a guard.
3. **Lexicon tuning from the pilot reading** (as section 2.3 planned): "Native American(s)" no longer gives A when an
   "Indians of Mexico / Central America / South America" heading is present (the Smithsonian tags South American
   objects with both); geological and other false names are removed before matching (Navajo sandstone, Apache
   Junction and the like); the A artefact cues after "Indian" exclude words that are as common for South Asian
   objects (dress, shirt, bowl, doll, mask, rug) and any record naming India or its regions; "Maya", "Kuna",
   "Guna", "Wari", "Huari", "Tonga" and "Yap" count only in subject or culture fields or before a people word;
   "Polynesia", "Oceania" and "Oceanic" count only in text, subjects or culture, or for objects in an
   Indigenous-arts department (MIA's continent field alone put modern Australian and New Zealand decorative art in
   B); "&" in department names is read as "and". Frozen `code/lexicon.py` sha256
   1ce154a1dd5646cdfb5a21810ba53e1e9c462fe25d49333cd89ab7d2be8b0a33.
4. **Validation sampling frame.** Strata with at least 10 A and 10 B in-scope records at t0 of window T, *before* the
   whole-collection exclusions (those need the t1 state, which the sampler must not read).
5. **Met placebo pair.** Several pre-2023 pairs are within 30 days of the test length (1,215 days); the rule takes
   the one ending latest: 2019-05-13 to 2022-09-07 (1,213 days). Test pair 2023-06-17 to 2026-10-14. All four files
   were downloaded and match their Git LFS sha256 object ids.
6. **MIA boundaries.** "The last commit on or before the 1st of the month" is implemented as the last commit on
   branch `main` committed at or before 23:59:59 UTC on that day.
7. **Download method.** Inbound from the DPLA bucket runs at about 50 to 300 KB/s per connection here, so
   `fetch_dpla.py` downloads only the byte ranges of the needed column chunks (plus the footer) into sparse local
   copies, with 160 parallel connections, length checks on every range and three ranges re-downloaded and compared
   per file. The extractor reads exactly those leaf columns. The 2025-04 export (S6, t1 only) is fetched with the
   smaller t1 column set (id, provider, dataProvider, thumbnail, type, title, identifier).

## D2 (2026-12-08 07:58 NZDT; after the main-window extraction, before any outcome or t1 comparison was computed)

1. **Validation sampler bug fixed before it produced output.** `validation.py sample` read whole `sourceResource`
   structs, whose unfetched leaves are holes in the sparse files, and failed with a Thrift error. It now reads only
   the leaf columns `fetch_dpla.py` downloaded, and reads ids first to skip row groups with no sampled record. The
   sample itself (rule, quotas, seed) is unchanged: 500 items (160 A, 160 B, 80 C, 100 O predicted; 126 from MIA; this count read "120" until it was checked against `validation.json` on 2026-12-08).
2. **Scope judgement in G7 (implements D1 item 2).** The labeller brief adds a separate Y/N judgement of whether a
   record describes an object; labeller files gain a third column; disagreements on scope are adjudicated like
   class disagreements; `validation.json` reports scope kappa and the object share by source and predicted class.
3. **Synthetic check sizes.** The sizes are the t0 counts of window T's DPLA strata with at least 10 A and 10 B
   object records (Smithsonian units left out, as in H1) plus MIA: 23 strata, before the whole-collection
   exclusions, which need the t1 state. The synthetic check reads no t1 table.

## D3 (2026-12-08 08:03 NZDT; after G7 validation, before any outcome was computed)

1. **G7 result: guard (b) fires.** 500 items, two blind Sonnet 5.5 labellers with opposite class orders, Opus 5.5
   adjudicating 10 disagreements: class kappa 0.978, scope kappa 0.988. Precision A 0.938 (150 of 160), **B 0.631
   (101 of 160)**, C 0.912, O 0.990. B is below 0.80, so under the plan H1 is **Inconclusive by guard (b)**, whatever
   the estimate. This was fixed before any outcome was computed, and the estimate will be reported beside it.
2. **Where the B errors are** (validation sample only): the regional signal alone ("Oceania", "Polynesia",
   "Melanesia" without a named people) was right on 0 of 25 DPLA records, and a Latin American place alone on 0 of
   11 (DPLA 7, MIA 4). Named-people signals were right on 45 of 66 in DPLA and 34 of 36 in MIA, Library of Congress
   headings 3 of 3, and the context-only names (Maya etc.) 19 of 19. 34 of the 59 B errors are in one stratum,
   National Archives Still Pictures.
3. **Exploratory E1, fixed now, before any outcome:** the same analysis with B limited to records whose signal is
   not "B:region" or "B:latam-place" (`analyse.py`, `WEAK_B`). Its precision in the same sample is 0.815 (101 of
   124). The sample was not drawn for E1 and the rule was chosen after seeing the validation errors, so E1 is
   reported as exploratory, never as a verdict.
4. **The mechanical pilot window (2022-01 to 2022-04) was not run.** Only part 0 of the 2022-01 export was fetched
   (D1). Pipeline mechanics were checked instead by the extraction row-count assertions and the join assertion in
   `analyse.py`, and are checked again by the G3 hand traces.

## D4 (2026-12-08 08:13 NZDT; AFTER the confirmatory results; exploratory, no verdict changes)

`code/explore.py` (written after `analyse.py` and `met.py` ran) -> `results/tables/explore_checks.json`:
- **E2, S6 by stratum.** One of the 20 eligible strata carries the later-window excess: the Children's Museum of
  Indianapolis, where 24 of 47 A object records and 0 of 32 B were withdrawn or lost their image between 2024-04 and
  2025-04 (none of either in the placebo year). The same stratum was excluded from window T by the whole-collection
  rule (92% of all its records changed id, a re-ingest). Leaving it out, S6's DDD is 0.42 points (−0.10 to +0.73).
- **E3, MIA month by month** (the data behind S7): withdrawals and image losses by class for each month 2022-01 to
  2025-12.
- **E4, cumulative losses 2023-10 to 2025-04** in the strata eligible in T. The first version, written without the
  whole-collection rule, gave 47% of A against 20% of B, all of it four strata that re-ingested (99.5 to 100% of all
  their records changed id). With the plan's rule applied over the longer interval: A 0.11%, B 0.06%. Only the
  version with the rule is reported.

## D5 (2026-12-08 08:21 NZDT; after the results; documentation of earlier differences from the plan, no number or verdict changes)

1. **Pilot reading samples.** Plan section 2.3 says the pilot draws 100 records per predicted class to read. The
   pilot drew 80 per class in its first passes and 40 per class in the last (`code/pilot.py`), from the pilot third
   of the 2022-01 export; no analysis uses them.
2. **S7 resolution.** Plan section 7 says MIA is walked over "every daily commit" for S7; S7 itself (section 3) is a
   monthly rate. The walk used the last commit on or before each month start (D1 item 6), which gives the monthly
   rates S7 describes; daily states were not read.
3. **G3 hand trace correction.** A first version of hand trace T1 looked up t1 states only inside the same stratum
   and disagreed with `strata.tsv` (22 and 12 events against 20 and 11). The difference is three records whose
   dataProvider was renamed between the exports and which kept their thumbnails; `analyse.py` joins by record id
   across all strata, as the plan specifies, so the stored counts stand. The trace now joins the same way and agrees.
4. **G3 trace T6 (added after the results; this item 08:29 NZDT).** `code/hand_traces.py` gained T6, which counts how many of the University
   of Illinois library's records kept their ids between 2023-10 and 2024-04 (18,471 of 20,013) and whether any of its
   31 withdrawn A or B object records reappears in the hub under a new id (1 on title alone, 0 on title and
   identifier). It backs statements in `results/plausibility.md` and the report that were first made from an
   unrecorded check; no statistic changes.
