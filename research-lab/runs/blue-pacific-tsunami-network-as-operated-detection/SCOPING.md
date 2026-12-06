# Scoping: as-operated versus as-designed tsunami detection times (lead check, 2026-12-07)

Lead: `blue-pacific-tsunami-network-as-operated-detection` (blue-pacific-horizons). Probes were run on 2026-12-07 from
12:34 to 12:38 NZDT, one request at a time, with User-Agent "research-lab (open-data study)". Their responses are in
`data/probe/` (git-ignored). No travel time, detection time or availability statistic was computed.

## Novelty (re-checked)

- OpenAlex (semantic search from 2016, and the works citing Percival et al. 2018 since 2022) and one web search
  found no study that turns the operating record of a tsunami sensor network into detection-time loss.
- **Closest prior work.** Percival, Denbo, Gica, Huang, Mofjeld, Spillane and Titov (2018), "Evaluating the
  Effectiveness of DART Buoy Networks Based on Forecast Accuracy", *Pure and Applied Geophysics* 175(4), 1445-1471
  (arXiv 1607.02795). It covers US buoys, uses simulated outages, and measures forecast accuracy. The lead
  attributes it correctly.
- **New since the lead was scouted.** A 2026 SSRN preprint on DART II buoys in the Indian Ocean (INCOIS authors)
  describes downtime from vandalism. It reports operational availability, not detection time, and covers another
  ocean. Add it to `lit_against`.
- Novelty holds.

## Data access

| Source | Probe | Result |
|---|---|---|
| NDBC historical DART files | Index, plus three station-years (51425 in 2022, 52401 in 2019, 55012 in 2022) | Open. 1,175 files in the index, 148 Pacific station-years from 2016. Rows are 15-minute (type 1) with 9999 for missing, plus 1-minute and 15-second event rows (types 2 and 3). 51425 and 52401: full years, 94-100% of 15-minute values present each month. **55012 (Australian) in 2022: December only**, 1,583 of 2,976 values present |
| GeoNet Tilde, DART domain | `dataSummary/dart` | Open, no key. 12 NZ stations (NZA-NZL), with deployments listed by sensor code. Streams: `15m` (real time), `15s` (event mode) and `raw` (recovered after the deployment ends). Example: NZA sensor 43 has 8,976 `15m` records from 2025-12-21 to 2026-03-25 (about 100% of that span) and none since |
| IOC Sea Level Station Monitoring Facility | Station list; one month of data for Nuku'alofa | **Needs registration.** The facility's services page says users of the direct data-access web service are required to register as API users. The lab cannot register for accounts. The anonymous endpoint did answer, but it is not used against the stated terms; the probe file is kept only as scoping evidence. Speed: one station-month (all sensors, 1-minute) was about 4.5 MB at about 40 KB/s. The full 2016-2026 record (about 22,000 station-months) would take about 25 days over one polite stream |
| ETOPO 2022, PB2002 | Not probed | Open, as in the lead |

## Consequences for the design

1. **The coastal-gauge arm is out of reach without an owner-registered IOC API key.** It is recorded in
   REVIEW_QUEUE.md under "Blocked on an account" with its requirement. Even with a key, it would need sampled days
   or several streams.
2. **DART-only primary.** The network becomes every DART in the study box: NDBC-archived US and partner buoys plus
   GeoNet's 12 NZ buoys. The lead's own risk note proposed DART-only as a sensitivity run. The open-ocean network is
   the one its gap and literature (NRC; Percival et al.) are about. For a volcanic source like Hunga Tonga, sea-level
   sensors were the only detection.
3. **Provenance.**
   - The NDBC 15-minute rows look like transmitted data: there are gaps, and no recovered 15-second record is
     present.
   - GeoNet's `15m` stream is its real-time stream; `raw` (recovered) is never used.
   - Partner DARTs need a rule. 55012's 2022 file holds only December, so for some partner buoys NDBC holds only
     part of the record, and their data may have reached the warning centres by another route (the GTS).
   - Planned rule: a station-year with no NDBC file at all, or none for most of the year, is classed as "not
     archived". That is unknown, not an outage. H1 is run on the stations whose real-time record is archived, and
     the alternative reading is a sensitivity.
4. **Cost stays at 3.** Dropping the IOC arm saves about as much as partner-buoy provenance and the travel-time
   validation add. Data for the DART-only design are under 1 GB.
