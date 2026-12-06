# Preregistration: what causes national internet disruptions in Pacific island countries served by one cable?

Lead: `blue-pacific-connectivity-disruption-ledger`. Written 2026-12-07 (NZDT) after the feasibility probes in
`SCOPING.md` and before any cable panel is built, any detection is run, or any cause is looked up. Times in the
rules are UTC unless marked NZDT.

## 0. Question and definitions

**Question.** When a Pacific island country that depends on a single international submarine cable loses internet
connectivity at national scale, is the cause usually on land (power, landing station, domestic network, storm damage
to land plant) rather than a fault at sea?

**Units.** 22 Pacific island countries and territories (PICTs, the SPC membership):
American Samoa (AS), Cook Islands (CK), Federated States of Micronesia (FM), Fiji (FJ), French Polynesia (PF),
Guam (GU), Kiribati (KI), Marshall Islands (MH), Nauru (NR), New Caledonia (NC), Niue (NU), Northern Mariana
Islands (MP), Palau (PW), Papua New Guinea (PG), Pitcairn Islands (PN), Samoa (WS), Solomon Islands (SB),
Tokelau (TK), Tonga (TO), Tuvalu (TV), Vanuatu (VU), Wallis and Futuna (WF).

**Window.** 2022-02-01 00:00 to 2026-11-30 23:59 UTC. The lead proposed 2019-2026. The probes (`SCOPING.md`) show
that IODA's v2 API serves BGP and active-probing series only from mid-January 2022 (Fiji: none in the week of
2022-01-01, complete from February 2022; Tonga: BGP starting part-way through 2022-01-10 to 01-24) and Google
traffic with long gaps in 2020-2021. A two-signal rule therefore cannot run before February 2022. Consequence, stated
now: the two best-known Pacific cable faults, Tonga in January 2019 and January 2022 (both at sea), fall outside the
window. S5 bounds the effect of that.

**Cable status** (frozen before any IODA data are pulled; section 2.1). A country-month is:
- **single-cable** if exactly one international submarine cable is in service on the first day of the month;
- **multi-cable** if two or more are;
- **no-cable** if none (satellite only).

## 1. Hypotheses and decision rules

**H1 (primary).** Among national-scale disruptions in single-cable country-months, at least half of those with an
attributable infrastructure cause have an on-land primary cause.
- On-land: codebook categories 2-5 (landing station, power, domestic or terrestrial network, natural-hazard damage
  to land plant). At sea: category 1 (submarine segment fault). Denominator: events coded 1-5.
- **Supported:** point estimate at least 0.50 and Wilson 95% lower bound above 0.35.
- **Refuted:** Wilson 95% upper bound below 0.50.
- **Inconclusive:** otherwise, and in any case if (a) more than 40% of coded single-cable events are "unknown"
  (category 8), or (b) fewer than 10 events are coded 1-5.

**H2 (secondary, with a rule).** Single-cable country-years have a national-disruption rate at least twice that of
multi-cable country-years.
- Rate ratio from a Poisson model of event counts per country-month with cable status as the only covariate;
  95% interval from a country-cluster bootstrap (B = 5,000, seed 20261207).
- **Supported:** rate ratio at least 2 and lower bound above 1. **Refuted:** upper bound below 2.
  **Inconclusive:** otherwise.
- Events flagged as platform artefacts (section 2.3) are excluded from both hypotheses.

## 2. Data and rules (frozen)

### 2.1 Cable panel (TeleGeography Submarine Cable Map, API v3; CC BY-NC-SA)

- `GET /api/v3/country/<slug>.json` for each PICT (slug from the country name; a failed slug is logged and retried
  with the site's country list). Then `GET /api/v3/cable/<id>.json` for every cable listed.
- A cable is **international for a country** if it has at least one landing point in that country and at least
  one in another TeleGeography country. Cables with all landings in one country are domestic and do not count.
- `is_planned = true` cables are excluded.
- **In service from:** the first day of the RFS month if `rfs` names a month (e.g. "2013 August"); otherwise
  1 January of the year after `rfs_year`. TeleGeography lists no retirement dates, so a listed cable stays in
  service to the end of the window.
- **Shared station flag:** a multi-cable country-month whose international cables all land at the same landing
  point in the country is "multi-cable, one station" (used in S3).
- The panel (`results/tables/cable_panel.csv`, derived data, CC BY-NC-SA with attribution) and its SHA-256 are
  committed before any IODA request.
- TeleGeography is the only source for cable status. If its record disagrees with something the lab believes, the
  record stands and the disagreement is noted in the report.

### 2.2 IODA signals (Georgia Tech Internet Outage Detection and Analysis, API v2)

- `GET /v2/signals/raw/country/<ISO>?from=&until=` (all datasources) in windows of at most 60 days covering the
  whole window, plus a 7-day lead-in before 2022-02-01 for the baseline. One stream, at least 2 s between requests,
  User-Agent "research-lab (open-data study)". A failed request is retried 3 times and then logged as an error,
  never as an empty result.
- Raw responses are kept gzipped in `data/ioda/` with a SHA-256 manifest. They are not committed (Georgia Tech
  copyright); the report gives the exact requests so they can be re-fetched.
- `GET /v2/outages/events` per country for the window (IODA's own alerts), used only in S4.
- **Signals used:** `bgp` (visible prefixes, 5 min), `ping-slash24` (responsive /24 blocks, 10 min), `gtr` (Google
  Transparency Report traffic, 30 min). `merit-nt` is not used: it is 0-1 for micro-states (probe). Coverage of every
  signal by country-month is tabulated before detection (G2).

### 2.3 Detector (thresholds from the lead; nothing is tuned)

1. **Grid.** Each signal is put on a 10-minute grid: `bgp` as the mean of the available 5-minute values in the slot;
   `ping-slash24` as is; each `gtr` value fills its three 10-minute slots. Null stays null.
2. **Baseline.** For each signal and slot, the median of the values in the same slot on each of the previous 7 days;
   at least 4 of the 7 must be non-null, otherwise the baseline is missing.
3. **Down.** A signal is down in a slot if its value is non-null, its baseline is present and at least 3 (for `bgp`
   and `ping-slash24`; any positive value for `gtr`), and the value is at most 0.5 × baseline.
4. **Disruption slot.** At least 2 signals are down. (Where only 2 signals have data, both must be down.)
5. **Event.** A maximal run of disruption slots, after merging runs separated by gaps of less than 1 hour; kept if
   it lasts at least 2 hours (first slot start to last slot end).
6. **Platform artefact.** An event is flagged as an IODA platform artefact, and excluded, if events start within
   1 hour of its start in at least 6 of the 22 countries. (A shared cable fault such as Manatua touches at most 4.)
7. Each event records country, start, end, duration, cable status of its start month, the signals that were down,
   and the minimum fraction of baseline reached by each.

**Implementation checks (no threshold changes may follow):**
- Unit tests on constructed series (a clean 3-hour drop, a 90-minute drop, two 1.5-hour drops 30 minutes apart, a
  drop in one signal only, a null gap).
- Synthetic recall: complete outages of 2, 4 and 8 hours (30 of each) planted at random times into the real series
  of 2022-02 to 2022-04, by country; recall by duration and country is reported.
- Known event: the Vanuatu December 2024 event seen in the probe. Whether it is detected is reported either way.

### 2.4 Cause coding

- **Which events.** Every non-artefact event in single-cable country-months, and every event in multi-cable and
  no-cable country-months up to a total of 200. If there are more than 200 events in all, single-cable events are
  coded first (a random sample of 150 if there are more than 150; seed 20261207), and the rest of the 200 are a
  random sample of the others.
- **Coders.** Two independent fresh agents with the same codebook (`code/codebook.md`, committed with this plan).
  Each searches the open web itself for reports about that country within 3 days either side of the event. Each sees
  the country, start and end (UTC and local time), duration and the signals that dropped. Neither sees the cable
  status, the hypotheses, or the other coder's work.
- **Codebook categories.** 1 submarine segment fault (cable cut or fault at sea, including repeaters and branch
  units); 2 landing station or cable-station failure (equipment or power at the station); 3 power failure beyond the
  station (grid, generators); 4 domestic or terrestrial network failure (national carrier core, domestic links,
  routing or DNS, upstream or transit configuration, satellite gateway); 5 natural-hazard damage to land plant
  (cyclone, earthquake, flood, fire); 6 government-ordered shutdown or restriction; 7 other known cause (planned
  work, cyberattack); 8 unknown.
- **Evidence rule.** Any category other than 8 needs at least one source dated within 7 days of the event that
  names a cause for that country and time. Each code records category, confidence (high, medium, low), source URLs,
  and a one-line paraphrase (no quotation beyond a few words). Coders also record whether any source confirms an
  outage at that time (yes/no).
- **Adjudication.** Agreement and Cohen's kappa are reported. Disagreements go to a third fresh agent that sees both
  coders' sources and paraphrases, unlabelled as to coder, and chooses a category (8 allowed).

## 3. Secondary analyses (no verdicts)

| | Analysis |
|---|---|
| S1 | Hours-weighted on-land share among single-cable events coded 1-5 |
| S2 | H1 share with a country-cluster bootstrap interval (B = 5,000), and with events merged into incidents (same country, same category, starts within 14 days) |
| S3 | H1 and H2 with "multi-cable, one station" country-months counted as single-cable |
| S4 | Share of detected events that overlap one of IODA's own country outage alerts, and the reverse |
| S5 | Window bias bound: H1 share with the two pre-window Tonga sea faults (January 2019, January 2022) added as category 1 |
| S6 | Events and disruption hours by country, cable status and year (descriptive; no ranking of operators) |
| S7 | Share of coded events with an outage confirmed by any public source |

## 4. Inference

Wilson 95% intervals for shares; country-cluster bootstrap for S2 and H2. Every number in the report is read from
`results/tables/*.json`.

## 5. What has been seen (G1 leakage audit)

- **Probed** (`SCOPING.md`, `data/probe/`): IODA raw signals for Vanuatu 2024-12-16 to 12-30 (the December 2024
  event is visible in `bgp` and `ping-slash24`), Tonga 2022-01-10 to 01-24, Fiji 2018 and 2019-2023 (coverage only),
  and one week of June 2025 for Niue, Tuvalu, Tokelau, Nauru and Wallis and Futuna (coverage only). TeleGeography
  for Tonga.
- **Known from the news before the plan** (the lab knew these events and their reported causes): Tonga January 2019
  (sea) and January 2022 (sea, eruption), both outside the window; Vanuatu December 2024 (landing station, reported
  as a fire); the Manatua cable fault of August 2026 (sea; Cook Islands, Niue, Samoa, French Polynesia); a power
  fault at a PNG landing station in September 2026 (land). Within the window this is one known land event in a
  single-cable country (Vanuatu, if TeleGeography lists one cable) and one known sea fault touching single-cable
  countries (Manatua), so the known events do not favour either verdict.
- **Not seen:** no detection has been run on any country for the window, no cable panel built, no cause searched.
- **Outcome-correlated fields.** The cause is coded from public reports only after detection, by coders who do not
  see cable status or the hypotheses. The detector reads only IODA signals; the cable panel reads only
  TeleGeography. Nothing in detection reads news or causes.
- **Selection risk.** Reporting is thinner for small states and favours dramatic sea faults; that biases toward
  "unknown" and toward category 1. The "unknown" rule in H1 and S7 make it visible.

## 6. Limits stated in advance

- IODA's country geolocation and the small address space of micro-states make signals noisy; satellite (LEO) traffic
  may be geolocated elsewhere and hide or deepen outages. LEO availability is not modelled (the lead's Wayback-based
  panel is out of reach: the lab keeps to single Wayback requests).
- RIPE Atlas and RIPEstat corroboration, proposed in the lead, is dropped for time; S4 (IODA's own alerts) and S7
  (public confirmation) are the corroboration.
- TeleGeography records may lag reality (planned, delayed or retired cables), and they decide cable status.
- Coders are language-model agents searching the web; the codebook, evidence rule, two-coder agreement and blind
  adjudication are the safeguards.
- The window excludes 2019-2021, and both Tonga sea faults (S5).
- Events are clustered by country; S2 shows how much that matters.

## 7. Stopping rule and compute

- TeleGeography: about 100 requests. IODA: about 22 × 30 windows; hard cap 6 hours for the fetch.
- Detection and synthetic checks: minutes on one core.
- Coding: at most 200 events × 2 coders plus adjudication.
- The VM ends on 2026-12-09. Whatever is done by then is committed (code, panel, event table with no raw IODA data,
  codes with source URLs). If coding is unfinished, the draft says so and a later machine re-fetches IODA and
  finishes from the committed event table.

## 8. Engagement and care

The unit is infrastructure, not people. Results are framed without blame on national operators or regulators, and
no league table of operators is published. National operators and regulators (via PITA and PIRRC) are the parties
who would value the ledger; the lab does not contact anyone.

## 9. Frozen inputs (filled in as they are fixed)

- Cable panel: SHA-256 to be recorded in `deviations.md` before any IODA request.
- IODA manifest: SHA-256 per raw file in `data/ioda/MANIFEST.tsv`; the event table's SHA-256 recorded before coding.
