# G3 plausibility: do official Māori place names reach the open map stack?

## 1. Expected ranges (written 2026-12-06 08:45 NZDT, before any cohort match or platform name is read)

| Quantity | Expected range | Reasoning |
|---|---|---|
| R names matched to an OSM element | 35-85% of 376 | Mostly streams and hills in Hawke's Bay; NZ OSM waterways and peaks largely came from LINZ Topo50 imports, which carry many recorded names |
| P names matched | 35-85% of 619 | Similar mix (streams, historic sites, hills) in the Far North |
| Elements per matched stream name | 1-20 | Streams are split into several ways |
| P180, H1 | 0.02-0.70 | Wide: if NZ mappers sync from LINZ, high; if names were imported once from Topo50 and left, low |
| R names exact before day 0 | 0-40% | Recorded names may already have carried macrons in the Gazetteer before they became official |
| Wikidata English label exact (R) | 20-90% | Scout pilot: 68% for official macronised names in general; new items may lag |
| GeoNames name exact (R) | 0-10% | Scout pilot: 98.9% of official macronised names unmacronised in GeoNames |
| Pilot match rate (non-macron names 2017-24) | 30-85% | Same matcher, broader feature mix |
| Pilot matcher precision (labellers) | ≥ 0.90 | The gate in plan.md section 5 |

A result outside its range gets a hand trace before the report uses it.

## 2. Results against the ranges (2026-12-06, after the deciding run)

| Quantity | Expected | Result | In range? |
|---|---|---|---|
| R names matched | 35-85% of 376 | 371 (98.7%) | **No, above**: traced below |
| P names matched | 35-85% of 619 | 559 (90.3%) | **No, above**: traced below |
| Elements per matched stream name | 1-20 | 1,795 elements for 930 names (mean 1.9); one stream has 26 | **One above**: a long stream split into many OSM ways, as expected for streams; it is one name in each statistic |
| P180, H1 | 0.02-0.70 | 0.603 (196 of 325) | Yes |
| R names exact before day 0 | 0-40% | 17 of 317 (5.4%) | Yes |
| Wikidata English label exact (R) | 20-90% | 336 of 340 with an item (98.8%) | **No, above**: traced below |
| GeoNames name exact (R) | 0-10% | 0 of 332 matched | Yes |
| Pilot match rate | 30-85% | 212 of 300 (70.7%) | Yes |
| Pilot matcher precision | ≥ 0.90 | 0.98 (147 of 150); cohort audit 150 of 150 | Yes |

**Why the match rates are high.** 695 of the 1,795 cohort matches came through `ref:linz:place_id`:
NZ OSM elements already link to the Gazetteer for most of these names, including streams and hills. The scope
notes expected remote features to lack OSM objects; for these two regions they mostly have them. Precision did not
suffer: both labellers judged all 150 sampled cohort matches the same feature.

**Why Wikidata is so high for R.** Most R names belong to one notice (2025-ln5442, Hawke's Bay and Gisborne). Their
Wikidata items carry the Gazetteer ID (P5104) and were updated by 2026-12-05; the P cohort, gazetted three weeks
before the query, is mostly unmacronised on Wikidata (465 of 487 with an item). The range was written from the
scout's all-names figure (68%), which mixes old and new names: the full set of 3,031 official macronised names gives
1,847 of 2,704 with an item (68.3%), as the scout found.

## 3. Hand traces (raw OSM history JSON, read by hand; user names not recorded)

1. **Kāhuitara (Hill, name_id 23991; notice 2025-ln5442, 2025-10-23; day 180 = 2026-04-21).** One matched node
   (`ref:linz:place_id`, 0.0 km). Versions 1-3 (2023-03-02 to 2024-05-25) read "Kahuitara" (unmacronised); version 4
   on 2025-11-16 reads "Kāhuitara". Code: day −1 not, day 30/90/180 exact, adoption at day 24. **Agrees.**
2. **Kaiārahi Creek (Stream, 24032; same notice).** Three matched elements. The relation (identifier route) and one
   way were created on 2026-07-28 with the exact name; the third way existed from 2023-02-18 with no name tag until
   2026-07-28. At day 180 the only existing element was unnamed, so the name counts as not exact ("absent" class),
   per plan section 0. Code: not at day −1/30/90/180, exact at the snapshot, adoption at day 278. **Agrees.** This is
   how most streams enter the data: a stream already mapped without a name gets its name months later.
3. **Iwitea Pā (Locality, 23655; same notice).** One way (identifier route). Version 1 (2021-10-31) "Iwitea Marae"
   (other); version 2 (2023-01-08) "Iwitea Pā" (exact). Exact before gazettal; it counts in P180's numerator and in
   the 17 names exact before day 0, and is excluded from the Kaplan-Meier set (which starts from "not exact at day
   −1"). Code agrees.

## 4. Invariants

- Every cohort name is in exactly one of R (376) and P (619); 11 undersea names excluded (G2 \`cohorts\`).
- Every matched element has a history (missing_histories = 0) and no history was saved empty (errors.tsv empty).
- S2 denominators can only grow or stay level over time when elements are not deleted: day −1 317, day 30 319,
  day 90 319, day 180 325, snapshot 371. Holds.
- P180 equals the share computed from \`name_states.csv\` by hand (196 / 325). Holds.
