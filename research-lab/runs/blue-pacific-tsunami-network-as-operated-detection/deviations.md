# Deviations

D-entries with NZ timestamps (from `date`), each saying whether it came before or after the results it touches.

## D1. Station inventory and source list frozen (2026-12-07 12:49 NZDT; before any availability series beyond the three probes, and before any travel time)

- `results/tables/inventory.csv` (SHA-256 `8d2db7a53bb2d6abe28c6b7f92ff0da43d7f30b8ecc6f99dc61ddddb8bb068f2`): 57 NDBC stations (37 NOAA, 20 partner) and 46 GeoNet sensor
  deployments. Built by `code/inventory.py` from the NDBC historical index, one station page per NDBC station, and
  the GeoNet Tilde DART summary.
- `results/tables/inventory_excluded.csv`: 32025, whose NDBC station page returned 404 (year 2025 only). It is
  logged as an exclusion, not an outage.
- **Implementation details (no rule changed):**
  - The owner class is "NOAA" when the station page names the National Data Buoy Center as owner. Every other
    owner is "partner", including PMEL's research DART 4G buoys and the "Cooperative Effort" buoys, so their archive
    gaps fall under the partner rule.
  - NDBC station pages give one current position, not one per deployment. Per-deployment positions exist only for
    GeoNet.
  - The basin rule is applied to the page position: 120°E to 70°W, 60°S to 60°N, and WMO blocks 41, 42, 44, 23, 53
    and 56 excluded.
- `results/tables/sources.csv` (SHA-256 `2e5f1c6411bd81db3be6c01c42cccffe6b52349d978bb7604cd390e3b8b6f9df`): 59 sources, from PB2002 (`data/pb2002_boundaries.json`,
  SHA-256 `42b3e0876a7e40f133e958ba7ab85f8851b5c693a046fbc3b138e7751863d92a`):
  - Tonga-Kermadec, 2,716 km, 27 segments;
  - New Hebrides, 1,351 km, 14;
  - Solomon-Bougainville, 1,728 km, 17;
  - Hunga Tonga-Hunga Ha'apai.
  The duplicated KE/PA feature in the GeoJSON is removed by coordinates.
- ETOPO 2022 is fetched as the 60 arc-second surface GeoTIFF (NCEI's direct link), by 16 parallel range requests
  because one connection runs at about 60 KB/s. Its integrity is checked before use: total length, spot windows
  re-fetched over one connection, and a full decode.

## D2. H2's denominator stated precisely (2026-12-07 12:51 NZDT; before any availability series or travel time)

The plan's H2 wording ("at least 5% of source-days are blind ... when the as-designed network had one") is read as
a conditional share.
- **Denominator:** source-days on which the as-designed network has a station within 30 minutes of pure travel
  time.
- **Numerator:** those on which the as-operated network has none within 30 minutes.

The thresholds are unchanged. Also: travel time with no offset is used for the 30-minute test, as "within 30
minutes of travel time" says. `code/analysis.py` implements both.

## D3. Arrival-pick rule made precise (2026-12-07 12:54 NZDT; before any event-mode record was opened or any travel time computed)

Plan 2.4 says "the first sample at least 2 cm from a tidal fit over the 3 hours before the origin time". Taken
literally, that rule cannot work, for three reasons:
- A polynomial fitted to 3 hours of tide drifts by more than 2 cm within an hour of extrapolation, while arrivals
  come 0.5 to 8 hours after origin.
- Seismic shaking of the bottom-pressure sensor gives large excursions minutes after origin.
- One noisy sample would count as an arrival.

`code/validate.py` therefore uses:
- **Tide:** a harmonic fit (mean, linear trend, M2, S2, N2, K1, O1, Q1) to the standard-mode rows over the 28 days
  before origin, with at least 14 days of rows required.
- **Level:** the median of (height − tide) over the 3 hours before origin (the plan's 3-hour window keeps this role).
- **Search:** from origin + distance/2.5 km s⁻¹ + 10 min to origin + 10 h.
- **Pick:** the first event-mode sample at least 2 cm off the tide whose next three event-mode samples are also at
  least 2 cm off, on the same side.

Further details:
- The threshold (2 cm) and the 10% target are unchanged.
- NDBC stations are placed at the position on their current station page, because the archive does not give
  2009 or 2021 deployment positions. A redeployment tens of kilometres away shifts the modelled time by a few
  minutes; the report states this.
- The M7.4 Kermadec foreshock (17:41 UTC, 4 March 2021) falls inside the 3-hour levelling window of the M8.1. The
  median is robust to it, and nothing else is changed for it.
- **Supplementary set (not part of the 10% test):** GeoNet `15s` records for March 2021, scored with the same
  rule, using GeoNet `15m` rows as standard mode.
- **G7:** the blind plots are numbered P001 onward and show no station, event, threshold or modelled time.

## D4. Arrival picks from a local quiet baseline (2026-12-07 13:05 NZDT; POST-RESULT: after seeing the D3 code picks, before any comparison with modelled travel times and before the blind visual picks)

**What was seen.** The D3 rule's picks (kept as `results/tables/validation_picks_v1.csv`, rule `RULE = "v1"`) sat
almost all on the first sample of an event-mode block, exactly on the hour. Examples:
- five 2009 stations at 01:00:00 UTC;
- 21414, 8,762 km from the 2021 epicentre, at 151 min;
- 52401, 5,226 km away, at 146 min.

The cause is in the records, not in the waves:
- Standard-mode rows are often missing (9999) for hours around the events.
- Event-mode blocks begin at round hours.
- The tide extrapolated from the 28-day fit and the 3-hour level is more than 2 cm off by the time a block starts.

So the D3 rule measured a tide offset, not an arrival.

**Change (`RULE = "v2"` in `code/validate.py`).** The departure is measured from a local baseline:
- **Baseline:** the median residual of the event-mode samples in the 20 minutes before the sample. The window must
  hold at least 15 samples spanning at least 18 minutes, all within 2 cm of that median (a quiet, continuous
  record).
- **Pick:** the first sample at least 2 cm from its baseline whose next three event-mode samples, within 5 minutes,
  are also at least 2 cm from it, on the same side.
- Unchanged: the tide removal, the 2 cm threshold, the seismic skip and the 10-hour horizon.

A station whose block starts mid-wave, or whose record is never quiet, gets no pick. That is the honest outcome.

**Order of events:**
- `data/validation_tt.csv` (modelled times from the two epicentres) was computed at 13:00 to time the solver. Only
  its first two rows (46010, which has no pick) were displayed.
- No modelled time has been compared with any pick.
- The blind visual picks (G7) have not been made. They are made from the same plots, which do not depend on the
  pick rule, and remain the independent check on both rule versions.
- The report gives the validation under both v1 and v2.

## D5. Provenance pilot decision (2026-12-07 13:17 NZDT; before the main run)

The plan's NOAA check needs a recovered high-rate record to compare against. NCEI's archive holds such records only for
deployments from 2002 to 2010, none after. So the pilot tests how the NDBC archive is assembled, on 2009.

**Deployments compared.**
- NOAA: the three deployments with the longest overlap with their NDBC 2009 file: 21413, 32412 and 52401.
- GeoNet: the two with the longest `15m` span, NZB sensor 42 and NZC sensor 41, over six months each.

**Results** (`results/tables/provenance.json`):

| Deployment | Slots in window | Recovered | Archived | Recovered, not archived | Median abs. difference |
|---|---|---|---|---|---|
| 21413 | 35,040 | 34,570 | 34,848 | 188 | 29 mm |
| 32412 | 27,264 | 27,050 | 27,148 | 89 | 1.1 mm |
| 52401 | 21,120 | 20,570 | 20,979 | 73 | 10 mm |
| NZB/42 (6 months) | 17,664 | 17,664 | 14,668 | 2,996 | |
| NZC/41 (6 months) | 17,664 | 17,664 | 17,142 | 522 | |

How the NOAA rows were computed:
- NCEI's values are on another scale. They are multiplied by the median NDBC/NCEI ratio before differencing, and only
  1.8 to 43% of slots agree to 1 mm.
- Gaps that NCEI filled by copying the previous value (runs of 40 or more identical samples) are not counted as
  recovered.

**Decision.**
- **NOAA:** every deployment has slots present in the recovered record but missing from the archive. Those are
  transmission gaps, and the archived values are not copies of the recovered record. So the plan's fallback (NOAA
  availability as an upper bound) is **not** triggered. The archive was as complete as 99.5% of 2009 slots for
  21413, so its gaps are short.
- **GeoNet:** `15m` has transmission gaps (17% and 3% of slots) where `raw` is complete. `15m` is real-time,
  as assumed.
- **Limit (stated in the report):** the NOAA check is on 2009. The archive process in 2016-2025 is assumed
  unchanged.

## D6. Validation scored on three pick sets (2026-12-07 13:31 NZDT; after the v2 picks were counted, before any pick was compared with a modelled time)

The v2 rule (D4) picks only 4 primary arrivals: 3 for Samoa 2009 and 1 for Kermadec 2021. The GeoNet set gets 0
of 6. Many event-mode records are shorter than the quiet 20-minute baseline needs, or too noisy for it. The rule is
not changed again.

The validation (median absolute error as a share of observed travel time; 10% target) will be reported for:
1. **v2 code picks** (primary, as D4 set out): n = 4, which is thin, and the report says so.
2. **v1 code picks** (D3 rule, kept for the record): known to fire on block starts.
3. **Blind visual picks** (G7, supplementary): every plot where the blind picker gives a time. The picker sees no
   rule output, threshold, station, event or modelled time.

The plan's fallback (try the 1 arc-minute grid if the target is missed) is applied on set 1. If set 1 and set 3
disagree on whether the target is met, both are reported and the 1 arc-minute grid is tried as well.

The pick-agreement list (G7: picks over 2 minutes apart) compares sets 1 and 3 where both exist.

## D7. Validation outcome (2026-12-07 13:46 NZDT; results, recorded before the main analysis is run)

All on the 2 arc-minute grid. Tables: `results/tables/validation_*_2m.csv` and `validation_summary_*_2m.json`.

| Pick set | Arrivals | Median absolute error / observed time | Median signed error (model − observed) | 10% target |
|---|---|---|---|---|
| 1. v2 code picks (D4; primary) | 4 | 14.5% | +49.0 min | missed |
| 2. v1 code picks (D3) | 18 | 38.3% | +143.6 min | missed |
| 3. Blind visual picks (G7) | 9 | 3.95% | −15.2 min | met |

**Plan fallback (set 1 missed).** The 1 arc-minute grid was tried: 14.4%, with modelled times changing by under
1 minute. Per the plan, the error is reported, R stays primary, and the main run uses the preregistered
2 arc-minute grid.

**Why set 1 failed (G7 agreement list).**
- The blind picker, without seeing any rule output, independently marked square, 2-minute, +0.1 m instrument
  glitches on P005, P008 and P009. These are exactly where three of the four v2 picks fell: 524.3, 545.3 and
  485.3 min for 46404, 46409 and 46413 in 2009. So the persistence test did not exclude a glitch lasting at least
  four samples.
- Picks more than 2 minutes apart: P009 (code 485.3, visual 541; the code picked the glitch) and P018 (51425 in
  2021: code 282.4, visual 278).
- On P005 and P008 the code picked a glitch and the visual picker gave no arrival.

**The remaining outlier.** 51425 for Kermadec 2021 is 2,250 km from the epicentre. Both pickers see the first clear
rise at 278 to 282 min; the model gives 162 min. Possible reasons, not tested:
- 51425 lies roughly along the trench's strike from the epicentre, where the leading wave would be small;
- the buoy's 2021 position may differ from the current station-page position.

Excluding it is not done, and would not change any conclusion here.

**Use in the report.**
- The travel-time model is supported by the independent visual picks (median error about 4%).
- The code-pick validation failed for reasons traced to the records (block starts, then glitches), not to the model.
- H1 is a ratio of two medians computed with the same travel times, so a common bias in travel times largely
  cancels.

## D8. S7 coastal point for Nuku'alofa (2026-12-07 14:04 NZDT; after the capitals run, before any S7 statistic)

Nuku'alofa's coastal point, snapped to the nearest cell at least 20 m deep, lies in the lagoon north of Tongatapu.
On the 2 arc-minute grid, reef cells shallower than 20 m cut that lagoon off from the open ocean, so no source
reached it.

For the capitals run only: when a target's cell is cut off, it takes the travel time of the nearest water cell
connected to the ocean, and the move is logged in `station_snap_cells` as "n+r". Station travel times (H1, H2) are
unchanged: every station already had a finite time.
