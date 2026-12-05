# Scoping: do official Māori place names reach the open map stack?

Started 2026-12-06 (NZDT), before plan.md. Nothing here looks at any platform's name for a cohort feature.

## 1. Lead check

**Novelty (2026-12-06).**
- OpenAlex search for (macron OR diacritic OR "official place names" OR toponym) AND (OpenStreetMap OR Wikidata OR
  GeoNames OR gazetteer) AND (Māori OR Hawaiian OR Indigenous), 2018 onwards: 7 hits, none measuring adoption. The
  nearest is a 2026 VUW thesis on georeferencing historical maps for access to Māori data (Pope), a different
  question.
- Web search: only OSM community guidance and disputes (the NZ place-names wiki, a DWG thread on macrons in street
  names, talk-nz 2021), a LINZ blog post on macrons in GIS, and a 2020 opinion piece on Wikipedia and macrons.
- **Verdict: the gap holds**, as the scout and critic found.

**Gazetteer (downloaded 2026-12-06 08:28 NZDT, `data/raw/gazetteer/gaz_20261206.csv`, 21,123,776 bytes, SHA-256
210f258f…336e8).**
- 54,796 names; 25,262 official; 3,031 official names with a macron.
- 1,006 official macronised names carry a 2025 or 2026 `nzgb_ref`, as the lead said.
- `nzgb_ref` for these is a Gazette notice ID (`2025-ln5442`), not a page reference. 22 distinct notices.

**Gazette notice dates.** Each notice page was fetched once (`data/raw/gazette/<id>.html`, 2-second pauses) and its
"Publication Date" read:

| Notice | Date | Names in cohort | Subject |
|---|---|---|---|
| 2025-ln5442 | 2025-10-23 | 329 | Approved official geographic names, Hawke's Bay Region |
| 2026-ln6468 | 2026-11-17 | 604 | Approved official geographic names, Far North District |
| 2026-ln2464 | 2026-05-18 | 13 | New, altered and confirmed names |
| 2025-ln1347 | 2025-04-02 | 10 | Crown protected area names |
| others (18) | 2025-04 to 2026-11 | 50 | various, incl. undersea features |

**What this changes.**
- The lead's 180-day cohort (gazetted on or before 2026-06-04) is about 380 names, 87% of them from one notice
  (Hawke's Bay, 23 October 2025). One notice means one batch, so the cohort's names are not independent: whether
  OSM mappers picked up that notice drives most of the result.
- The Far North notice (604 names, 17 November 2026) is 19 days old today. It cannot enter a 180-day retrospective
  test, but it is an ideal **prospective cohort**: a baseline can be taken now, and the day-180 state (16 May 2027)
  scored later from monthly snapshots.
- Both large notices approve recorded names as official. Many of those names were already in the Gazetteer (as
  "Unofficial Recorded", possibly with macrons) and may already have been in OSM before gazettal. The plan must
  record each feature's pre-gazettal OSM name (left-censoring), and not count a name as "adopted after gazettal"
  if it was there before.
- The cohort is mostly streams (421 of 1,006), hills (149) and historic sites (115). Many will have no OSM object,
  and OSM waterway names in NZ largely came from LINZ Topo50 imports, so match rates and the name source matter.

## 2. OSM history access

- **Overpass attic queries** (OSM state at a past date) would give each cohort feature's name at fixed days after
  gazettal in a few region queries. A probe on 2026-12-06 (a count in a 6 × 5 km box) got "502: server at capacity"
  for the attic query. The public endpoint now asks automated users to run their own instance. Not used.
- **Plan instead (the lead's own route):** match on the current Geofabrik NZ extract (osmium), then read each matched
  element's version history from the OSM API (`/api/0.6/<type>/<id>/history`) at no more than 1 request a second.
  Each version carries its timestamp and tags, so the name on any day can be read off.
