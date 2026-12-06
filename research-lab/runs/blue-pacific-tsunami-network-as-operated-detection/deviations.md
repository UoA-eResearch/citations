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
