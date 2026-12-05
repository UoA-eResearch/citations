# Plan (preregistration): do official Māori place names reach the open map stack?

Lead `ancestral-maori-placename-orthography-propagation`. Written 2026-12-06 (NZDT) and committed before any
platform's name for a cohort feature is read: no OpenStreetMap (OSM), Wikidata, GeoNames or Overture name of a cohort
feature has been looked at. SCOPING.md has the lead check, the Gazette dates and the reasons for the design.

## What had been seen before this plan

- The NZ Gazetteer (snapshot `data/raw/gazetteer/gaz_20261206.csv`, SHA-256 210f258f…336e8): cohort sizes, feature
  types and Gazette notice IDs.
- The 22 Gazette notice pages and their publication dates (SCOPING.md table).
- The scout's pilot of 2026-12-02 (in the lead): GeoNames 98.9% unmacronised and Wikidata English labels 68.3%
  exact for official macronised names in general. No OSM fidelity figure and no figure for the 2025-26 cohorts.
- An OSM count of named elements in one 6 × 5 km box (a feasibility probe; no names read).

## 0. Design

**Reference form.** The Gazetteer `name` of an official name, Unicode NFC. Dual names ("Castle Island /
Ngātūturu") are compared whole, as the OSM NZ convention writes them.

**Cohorts.** Official names (status starting "Official") with at least one macron (ā ē ī ō ū, either case) whose
`nzgb_ref` is a 2025 or 2026 Gazette notice. Undersea features (notices 2025-ln2276 and 2026-ln2837, and any
`feat_type` beginning "Undersea" or with a GEBCO or SCUFN code) are excluded, because no open land map carries them.
- **R (retrospective):** notice published on or before 2026-06-07, so that day 180 falls on or before 2026-12-04, the
  date of the OSM extract. About 380 names; 329 come from one notice (Hawke's Bay, 2025-10-23).
- **P (prospective):** notice published from 2026-06-08 to 2026-12-06. About 620 names; 604 come from one notice (Far
  North District, 2026-11-17). Day 180 for the Far North notice is 2027-05-16.
- Day 0 is the notice's publication date.

**Platforms and snapshots.**
- OSM: Geofabrik NZ extract `new-zealand-261204.osm.pbf` (MD5 checked against Geofabrik's), plus each matched
  element's full version history from the OSM API (`/api/0.6/<type>/<id>/history`, at most 1 request a second).
- Wikidata: SPARQL on P5104 (NZ Gazetteer place ID), English and Māori labels, on the run date; label history from
  the MediaWiki revision API for the cohort items.
- GeoNames: `NZ.zip` dump of 2026-12-06 (names and alternate names; no history).
- Overture Maps: places and divisions in the NZ bounding box from the latest release via DuckDB on S3, if reachable
  without an account (no history). Otherwise documented as not done.

**Matching a Gazetteer name to OSM elements** (rules fixed now; piloted on a separate set, section 5).
1. **Identifier.** An element whose `ref:linz:place_id` equals the name's `name_id` or `feat_id`, or whose `wikidata`
   tag is the item that carries that `name_id` in P5104.
2. **Name and place.** Otherwise, an element whose `name`, `name:mi`, `official_name`, `alt_name` or `old_name`
   matches the Gazetteer name after folding (NFC to NFD, drop combining marks, case-fold, collapse doubled vowels
   aa/ee/ii/oo/uu to single ones, drop punctuation and spaces), and whose geometry lies within 5 km of the Gazetteer
   coordinate, and whose class is compatible with the feature type (Appendix A).
3. **One feature, many elements.** A stream, coastline or range is often several OSM ways. All elements that match a
   name under rule 1 or 2 belong to that name. If an element matches several names, it goes to the nearest.
4. A name with no matching element is "unmatched". Match rates are reported by cohort and feature type.

**Fidelity class of an element at time t** (from its version history):
- **exact**: `name` equals the reference form (NFC);
- **double-vowel**: equals the reference with each macronised vowel written double (e.g. "Taupoo");
- **unmacronised**: equals the reference with macrons removed;
- **other**: some other name (e.g. an English name, a different spelling), including the reference form only in
  `name:mi` or `alt_name`;
- **absent**: the element did not exist at t, or had no `name`.

A name is **exact at t** if at least half of its matched elements that exist at t are exact at t.

## 1. Hypotheses and decision rules

- **H1 (retrospective, primary).** Fewer than half of the R-cohort names carry the exact official form in OSM 180
  days after gazettal.
  - Statistic: P180 = share of R names exact at day 180, among R names with at least one matched element existing
    at day 180.
  - 95% CI: cluster bootstrap over 25 km grid cells (NZTM, cell of the Gazetteer coordinate), 2,000 replicates,
    percentile. OSM editing is spatially clustered, so names are not independent.
  - **Supported** if the CI upper bound is below 0.50. **Refuted** if the CI lower bound is at or above 0.50.
    **Inconclusive** otherwise.
  - Names already exact before day 0 count as exact (the hypothesis is about the state at day 180); the share
    already exact at day 0 is reported beside P180 (S2).
- **H2 (prospective, scored after 2027-05-16).** Fewer than half of the P-cohort names carry the exact official form
  in OSM at day 180.
  - The baseline (state on the snapshot date) is computed and committed straight after this plan, before anyone can
    know the day-180 outcome.
  - Scoring: a fresh OSM extract and history pull after the last P name's day 180; the same matching rules, applied
    to the extract of that date, plus every element matched at baseline; the same statistic and rule as H1.
  - Section 6 lists it as a dated obligation. It stays **Pending** until then.

## 2. Secondary analyses (reported, not confirmatory)

- **S1. Other platforms at the snapshot date** (R and P cohorts, and all 3,031 official macronised names): share
  exact, double-vowel, unmacronised, other or absent for the Wikidata English label, the Wikidata Māori label,
  GeoNames (`name`, and any `alternatenames` entry) and Overture (`names.primary`), each among names present on that
  platform.
- **S2. Time course in OSM (R cohort).** Share exact at day −1, 30, 90, 180 and at the snapshot date; Kaplan-Meier
  time from day 0 to first exact state among names not exact at day −1, with right-censoring at the snapshot date.
- **S3. By feature type.** P180 for populated places (Locality, Suburb, Town and similar), water features (Stream,
  River, Lake, Bay and similar), relief (Hill, Peak, Range, Point and similar) and historic sites.
- **S4. Wikidata label lag.** For R names with a P5104 item, the first revision whose English label is exact, in days
  from day 0 (negative if before).
- **S5. Older cohorts.** OSM exactness on the snapshot date for official macronised names by the year in their
  `nzgb_ref` (2017-2024; page references, no dates needed).
- **S6. Who made the change.** For R names exact at day 180 but not at day −1, the number of distinct OSM changesets
  and users that made them exact, and whether their changeset comments cite LINZ or the Gazetteer. If one changeset
  accounts for most adoptions, the report says so beside H1.
- **S7. Hawaiian replication (if time allows before the VM ends).** Share of GNIS Hawaii names with ʻokina or kahakō
  whose OSM Hawaii name is exact, by the same matching rules. Otherwise documented as not done.

## 3. Synthetic check

There is no model to check against a known answer. Instead, the matcher and fidelity classifier are tested on
constructed cases before the pilot: about 40 hand-written pairs covering macron, double-vowel, dual-name, case,
punctuation and near-duplicate names (e.g. two different Waimate streams 8 km apart). Every case must classify as
written, or the rule is fixed by a D-entry before the pilot.

## 4. Leakage audit (G1)

- **Timing.** The plan is committed before any cohort feature's name on any platform is read. The matcher is built
  and piloted on names outside both cohorts (section 5). The P baseline is committed before its outcome exists.
- **Fields that encode the outcome.** Matching uses folded names, so a match does not depend on whether the name is
  macronised. Identifier matches (`ref:linz:place_id`, `wikidata`) may be more common on carefully mapped features,
  which are more likely exact; the report gives P180 by match route.
- **Survivorship.** Matching uses the current extract, so an element deleted before 2026-12-04 is missed. The
  history pull keeps every version, so renamed elements are kept.
- **No LLM-judged step** in the primary statistic. The match audit (section 5) uses two blind labellers (G7).

## 5. Build, pilot and frozen choices

1. `code/cohort.py`: cohorts R and P from the Gazetteer, with notice dates from the saved Gazette pages.
2. `code/osm_extract.py`: osmium filter of the NZ extract to named elements (with geometry centroid and bounds) and
   elements carrying `ref:linz:place_id` or `wikidata`.
3. `code/match.py`: rules of section 0; writes every candidate and the chosen matches.
4. **Pilot set:** 300 official names without macrons, drawn at random (seed 20261206) from names gazetted in 2017-2024,
   outside every analysis set.
   - Report match rate and route.
   - Two blind labellers (subagents, G7) judge 150 pilot matches and 50 pilot non-matches against the written rule
     (is this the same real-world feature?). Precision of the matcher must be at least 0.90 on the pilot; if not, a
     D-entry tightens the rule before the cohorts are matched.
   - The same labellers, blind, then judge 150 cohort matches (drawn after matching, before fidelity is computed) and
     the precision is reported.
5. `code/history.py`: OSM API version history for every matched element; failures recorded as errors and retried,
   never as empty histories.
6. `code/analyse.py`: H1, the H2 baseline, S1-S7. `code/build_report_html.py` renders the report.

## 6. Compute, stopping rule and dated obligation

- CPU only. History pull at most 1 request a second (about 1-3 thousand elements). One deciding run of `analyse.py`
  on the named snapshots. A crash may be re-run after a logged fix.
- **H2 obligation:** after 2027-05-16 (P cohort day 180), take a fresh Geofabrik NZ extract, re-run `match.py` and
  `history.py`, and score H2 with `analyse.py prospective`. Added to AGENTS.md section 6 when the report is
  published.

## 7. Gates

- G2 `results/tables/coverage.json`: names to cohorts; names to matches; elements to histories.
- G3 `results/plausibility.md`: expected ranges written before the deciding run; three hand traces (a name's match,
  an element's history and day-180 state, a Wikidata label revision).
- G4: not applicable. G5, G6 before review. G7 as in section 5.

## 8. Limits stated in advance

- **One country, one orthographic feature, two batches.** Most names in each cohort come from one notice, so the
  result mostly says whether OSM mappers picked up those notices.
- **Matching is imperfect.** Remote streams and hills often have no OSM element, so the matched set is not a random
  sample of the cohort. Match rates are reported.
- **"Not exact" is not always wrong.** Some iwi prefer double vowels (Waikato-Tainui), and OSM keeps other names in
  `name:mi` or `alt_name`. The fidelity classes keep these apart.
- **Care note (not a gate).** The study uses only public official records and treats the official form as the
  reference, not the only correct form. It makes no edits on any platform and contacts no one. Those who would value
  the results include iwi, Te Taura Whiri i te Reo Māori, the New Zealand Geographic Board and the OSM NZ community.

## Appendix A. Compatible OSM classes by Gazetteer feature type

| Gazetteer feature types | OSM tags |
|---|---|
| Stream, River, Creek, Canal, Drain, Waterfall, Rapid | `waterway=*`, `natural=water` with `water=river`/`stream` |
| Lake, Lagoon, Pond, Tarn, Reservoir, Swamp, Wetland | `natural=water`, `natural=wetland`, `water=*`, `landuse=reservoir` |
| Bay, Cove, Harbour, Inlet, Estuary, Channel, Passage, Sound, Bight, Gulf | `natural=bay`, `natural=strait`, `place=sea`, `harbour=*`, `natural=water`, `water=*` |
| Point, Cape, Headland, Beach, Spit, Reef, Rock, Island, Islet | `natural=cape`, `natural=peninsula`, `natural=beach`, `natural=reef`, `natural=rock`, `natural=bare_rock`, `place=island`, `place=islet` |
| Hill, Peak, Mountain, Range, Ridge, Saddle, Spur, Valley, Gully, Plateau, Flat, Basin, Cliff | `natural=peak`, `natural=hill`, `natural=ridge`, `natural=saddle`, `natural=valley`, `natural=cliff`, `mountain_pass=yes` |
| Locality, Suburb, Town, City, Village, Settlement, Place | `place=*` |
| Historic Site, Pā | `historic=*`, `heritage=*`, `place=locality` |
| Scenic Reserve, Conservation Area, Forest, Park, other Crown protected areas | `leisure=nature_reserve`, `boundary=protected_area`, `landuse=forest`, `leisure=park` |
| Any other type | any element with a `name` (class unchecked); counted separately |
