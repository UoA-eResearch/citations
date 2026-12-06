# Preregistration: how many minutes do DART outages cost? As-operated versus as-designed tsunami detection times for Southwest Pacific sources, 2016-2025

Lead: `blue-pacific-tsunami-network-as-operated-detection` (blue-pacific-horizons). Written 2026-12-07, NZDT. The lead
check and access probes are in `SCOPING.md`. This plan is committed before the station inventory is frozen, before
any availability series is built beyond the three probed station-years, and before any travel time is computed.

## 0. What had been seen before this plan

- **Availability, from the probes:**
  - three NDBC station-years: 51425 in 2022 and 52401 in 2019, each with 94-100% of 15-minute values present in
    every month; 55012 in 2022, with only December archived (1,583 of 2,976 values present);
  - the GeoNet Tilde summary (record counts and first and last times per sensor deployment for NZA-NZL). For
    example, NZA has no `15m` record after 2026-03-25.
- **No travel time, detection time or statistic** has been computed.
- **Known from the literature** (the lead and the NRC report): DART networks have had periods with large shares of
  buoys inoperable. The lab has no figure for the Southwest Pacific.

## 1. Question and hypotheses

**Question.** Over 2016-2025, how much later would a tsunami from the Southwest Pacific subduction zones (or Hunga
Tonga-Hunga Ha'apai) have been first recorded by the deep-ocean (DART) network as it actually reported, than by the
same network with every installed buoy reporting?

The lead's network also included IOC coastal gauges. That arm needs an IOC API registration the lab cannot make
(`SCOPING.md`), so this study is **DART-only**. A coastal-gauge extension is recorded with its requirement.

**H1 (primary).** The median first-detection time over all source-days for the as-operated network is at least 25%
longer than for the as-designed network.
- Statistic: R = median(T_operated) / median(T_designed), over all source-days (sources × days, 2016-01-01 to
  2025-12-31).
- 95% interval: moving-block bootstrap over calendar months (block = 1 month, B = 5,000, seed 20261207).
  Resample the 120 months with replacement and take each month's source-days whole.
- **Supported:** R ≥ 1.25 and lower bound > 1.10. **Refuted:** upper bound < 1.25. **Inconclusive:** otherwise.
- These are the lead's thresholds, unchanged.

**H2 (secondary, with a rule).** At least 5% of source-days are "blind" under the as-operated network: no reporting
DART within 30 minutes of travel time when the as-designed network had one. Supported if the share ≥ 5% (Wilson 95%
lower bound > 2%); Refuted if the upper bound < 5%.

## 2. Data and rules (frozen)

### 2.1 Station inventory (frozen as D1 before any availability series is built)

- **Universe:** every DART in the Pacific basin with a real-time record in either source over 2016-2025. The basin
  is 120°E to 70°W, 60°S to 60°N, so Indian Ocean (56xxx) and Atlantic (41xxx, 42xxx, 44xxx) buoys fall outside it.
  - (a) **NDBC:** stations whose historical files (`data/historical/dart/<id>t<year>.txt.gz`) exist for any year in
    2016-2025. NDBC's 7-digit IDs for the NZ buoys, and the regional files that duplicate GeoNet (54010, 55010), are
    excluded: GeoNet is the source for those buoys.
  - (b) **GeoNet:** stations NZA-NZL from Tilde.
  - Far buoys enter the minimum only when the nearer ones are down, so including the whole basin is the honest
    as-designed network. They cannot shorten T_designed relative to T_operated more than the near buoys do.
- **Positions:** from NDBC station-history pages (one request per station) and GeoNet metadata (per sensor
  deployment). A station whose position changed by more than 10 km between deployments gets one position per
  deployment.
- **Owner class:** "NOAA" for stations NOAA operates (NDBC 5xxxx and 4xxxx owned by NDBC); "partner" for other
  operators archived at NDBC (e.g. Australia 55xxx, Chile 32xxx); "GeoNet".
- **Installed** (the as-designed network on day d):
  - NOAA and partner stations, from their first archived 15-minute value in 2016-2025 (or 2016-01-01 if they have
    any archived value in 2015) to their last archived value, or to 2025-12-31 if they have values in 2026.
  - GeoNet stations, from the first `15m` record of their first deployment to the last record of their last.
  - Gaps inside the installed span are outages.
- **Partner archive rule:** a partner station-year with no NDBC file, or with fewer than 3 months containing any
  value, is "not archived". On those days the station is dropped from **both** networks, so it never counts as an
  outage. S3 counts those days as outages instead. Data could have reached the warning centres by the GTS, so the
  NDBC archive is not proof of a partner outage.

### 2.2 Real-time reporting flags

- **NDBC:** type 1 rows (15-minute standard mode) with HEIGHT ≠ 9999, plus any type 2 or 3 row (event mode). A
  15-minute slot is reporting if it has at least one such row.
- **GeoNet:** `water-height`, method `15m`, all sensor codes. A slot is reporting if it has a record. The `raw`
  (recovered) stream is never used, and `15s` event data count as reporting.
- **Station-day reporting:** at least 48 of the day's 96 slots (UTC days) are reporting. S4 uses 90 of 96.
- **Provenance check (pilot, before the main run):** for three NOAA deployments, compare the NDBC historical
  15-minute series with any recovered high-rate record available (NCEI); for two GeoNet deployments, compare the
  `15m` series with `raw`.
  - If the NDBC 15-minute series contains values with no gap pattern at all through known transmission outages, or
    duplicates recovered data, NDBC NOAA availability is treated as an upper bound (fallback, logged as a D-entry)
    and the report says so.
  - The decision is logged before the main run.

### 2.3 Sources

From PB2002 (Bird 2003), plate-boundary GeoJSON, with duplicate features removed:
- **Tonga-Kermadec:** TO/PA plus the KE/PA section north of 37.2°S;
- **New Hebrides:** NH/AU;
- **Solomon-Bougainville:** PA/AU (156.3-166.2°E), PA/WL, PA/SS and NB/SS.

Each region's line is cut into 100 km segments from its northern end, with a remainder segment if longer than 50 km;
the segment midpoint is the source. Plus the Hunga Tonga-Hunga Ha'apai vent (20.545°S, 175.393°W). Sources sit on
the trench line; the S6 sensitivity moves each 50 km towards the arc side.

### 2.4 Travel times

- **Grid:** ETOPO 2022 (60 arc-second, ice surface) on 120°E to 70°W, 60°S to 60°N, averaged to 2 arc-minutes and
  projected to a Mercator grid with the same cell count. Land and cells shallower than 20 m are barriers. Speed is
  c = √(g h) with g = 9.81 m s⁻², divided by cos(latitude) in Mercator coordinates.
- **Method:** fast marching (`scikit-fmm`, second order) from each source cell. A source on land or in water
  shallower than 20 m snaps to the nearest cell at least 20 m deep, logged.
- **Station travel time:** the field value at the station's cell (nearest cell at least 500 m deep if the station
  cell is shallower).
- **Validation (before the main run):** observed first arrivals at DARTs for the 2009 Samoa (M8.1) and 2021 Kermadec
  (M8.1, 4 March) earthquakes. Arrivals are picked from NDBC event-mode rows: the first sample at least 2 cm from a
  tidal fit over the 3 hours before the origin time. Each event's epicentre is its source.
  - Target: median absolute error at most 10% of observed travel time.
  - If missed, the 1 arc-minute grid is tried. If still missed, the report states the error, and R (a ratio) is
    kept as primary.
  - Hunga Tonga 2022 is not used for validation: its first sea-level signals were driven by the atmospheric
    pressure wave.

### 2.5 Detection time

T(s, d, N) = min over stations k in network N that are reporting on day d of [travel time(s, k)], plus 15 minutes
(one standard-mode interval, as the lead proposes).
- **N = designed:** stations installed on day d, under the partner rule in 2.1.
- **N = operated:** the installed stations that are reporting on day d.
- If no station in N is reporting, T is infinite. Infinite values sort last in the median, and the share of
  infinite source-days is reported.

## 3. Secondary analyses (no verdicts unless stated)

| | Analysis |
|---|---|
| S1 | R by source region (Tonga-Kermadec, New Hebrides, Solomon-Bougainville, Hunga Tonga alone) |
| S2 | R by year; mean minutes lost (T_operated − T_designed) by year |
| S3 | Partner station-years that are not archived counted as outages |
| S4 | Station-day reporting at 90 of 96 slots |
| S5 | Offset 0 instead of 15 minutes (pure travel time) |
| S6 | Sources moved 50 km towards the arc |
| S7 | Lead time lost at each Pacific island capital's coast: the change in (travel time to the capital minus T), as-operated against as-designed, for sources within 3 hours of the capital. Capitals' coastal points are listed in `code/capitals.csv` before the run |
| S8 | Share of station-days reporting by owner class and year (descriptive; no operator ranking) |

## 4. Gates

- **G1:** section 5.
- **G2:** coverage of every station-year (files found, slots present) and of every source (snapped or not) in
  `results/tables/coverage.json`.
- **G3:** three source-days traced by hand (one with all stations reporting, one with the nearest buoy down, one
  partner not-archived day).
- **G4:** the travel-time validation errors listed per arrival.
- **G6:** ledger for the lead's literature claims and the data sources.
- **G7:** not applicable (no labelling), except the arrival picks: two independent picks (the rule in code and a
  blind visual pick by a subagent from plotted series without the modelled times); disagreements over 2 minutes are
  listed.

## 5. Leakage audit (G1)

- No outcome is labelled from the same data. R compares two networks over the same days and sources; the only inputs
  are archive presence flags and modelled travel times.
- **Risk 1: the definition of "installed".** First and last archived values define the span, so outages at the
  start or end of a station's life are invisible. Any such bias shortens T_operated relative to T_designed, which
  is conservative for H1.
- **Risk 2: real-time versus recovered data** (section 2.2). This is the main threat; the provenance check decides
  the fallback before the main run.
- **Risk 3: partner archive gaps** read as outages. Handled by the partner rule, with S3 as the alternative.
- The thresholds (1.25, 1.10, 25%) are the lead's; nothing is tuned on the data.

## 6. Limits stated in advance

- DART-only: coastal gauges, seismic detection and the warning centres' own data feeds are not modelled. Initial
  warnings for earthquakes are issued from seismic data, so "detection time" here bears on confirmation, forecast
  updates and non-seismic sources (volcanic or landslide), not on the first earthquake bulletin.
- Linear long-wave travel times on a 2 arc-minute grid ignore source extent and dispersion. The ratio cancels part
  of this.
- The archive at NDBC and GeoNet is a proxy for what reached the warning centres.

## 7. Stopping rule and resources

- Data are under 1 GB; fast marching takes minutes per source on CPU. Expected runtime is a few hours.
- The VM ends on 2026-12-09. If unfinished, a later machine re-fetches the open inputs from the committed manifest
  and continues from the committed inventory.

## 8. Engagement and care

Results describe network availability, not operator performance, and no operator ranking is published. PTWC,
ICG/PTWS, GeoNet and Earth Sciences New Zealand, the Bureau of Meteorology and Pacific national disaster offices are
the parties who would value the result. The lab contacts no one.

## 9. Frozen inputs (filled in as they are fixed)

- Station inventory: SHA-256 recorded in `deviations.md` D1.
- Source list: SHA-256 recorded in D1.
