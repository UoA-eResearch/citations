# How many minutes do DART outages cost tsunami detection for Southwest Pacific sources? Fewer than the lead expected at the median (R 1.080, 95% CI 1.058 to 1.141, against a 1.25 bar), but on 17.6% of the source-days that had a designed buoy within 30 minutes, none of those buoys was reporting

*Deep-ocean DART buoys confirm and measure tsunamis. This study compared two versions of the Pacific DART network
over 2016-2025: the network as designed, with every installed buoy reporting, and the network as it actually reported
in the real-time archives of NOAA's National Data Buoy Center and GeoNet. For 59 tsunami sources on the
Tonga-Kermadec, New Hebrides and Solomon-Bougainville trenches, plus the Hunga Tonga-Hunga Ha'apai volcano, it
computed on every day the time until the first reporting buoy would record the wave. The plan was committed before
any availability series beyond three probe files, and before any travel time.*

**Verdict: H1 Refuted, H2 Supported.**

- **Primary (H1).** Over 215,527 source-days, the median first-detection time was **75.1 minutes** for the network
  as operated and **69.5 minutes** as designed. The ratio R is **1.080** (95% CI 1.058 to 1.141, month-block
  bootstrap).
  - The hypothesis, using the lead's thresholds, was that outages lengthen median detection by at least 25%.
    Refuted needed the upper bound below 1.25. It is 1.141, so H1 is **Refuted**.
  - All five preregistered sensitivities give the same answer (S3 to S6: R 1.080 to 1.102, upper bounds 1.133 to
    1.184).
  - The interval is somewhat too narrow: a synthetic check put its real coverage at 89%, not 95%. Widened to match,
    it runs from 1.053 to 1.154, still below 1.25.
- **Blind days (H2).** The designed network had a buoy within 30 minutes of travel time on 77,826 source-days. On
  **13,689 of them (17.6%; Wilson 95% CI 17.3 to 17.9%)** no buoy within 30 minutes was reporting. The bar was 5%,
  so H2 is **Supported**. A month-block interval, which allows for outages lasting weeks, gives 14.2 to 21.3%.
- **Where the minutes went (secondary, no verdicts).**
  - The average loss was **14.8 minutes**, but it is concentrated in time. In 2016 the mean loss was 80.5 minutes.
    That year the buoys south-east of Tonga, north-east of New Zealand and in the Coral Sea (51426, 54401, 55012)
    reported on 126 or fewer of their 366 designed days. From
    2019 to 2025 the yearly mean loss stayed under 10 minutes.
  - Sources on the Tonga-Kermadec trench: R 1.290 (1.077 to 1.494).
  - Exploratory, period chosen after seeing the yearly results: from 2020, once the New Zealand DART network was
    reporting, R was 1.311 (1.108 to 1.471) but the mean loss only 5.7 minutes. The designed detection times are
    now short, so a few minutes is a large ratio.

## In plain terms

When a large earthquake or eruption could start a tsunami, warning centres first act on earthquake data. They then
look to deep-ocean pressure sensors, called DART buoys, to see whether a tsunami is really there and how big it is.
Those buoys sit far out at sea and sometimes stop sending data for days or months.

This study asked how much those gaps matter for tsunamis that could start near Tonga, the Kermadec Islands, Vanuatu
and New Caledonia, or the Solomon Islands. For every day from 2016 to 2025, it worked out how long a tsunami from
each of 59 places would take to reach the nearest buoy that was actually sending data, and compared that with the
nearest buoy that should have been.

Over the whole decade, the gaps added about 8% to the typical time before a buoy would first record the wave: about
75 minutes instead of 70. That is well short of the 25% the study set out to test, so that idea is not supported.
But in a different sense the gaps mattered often. On about one day in six when a buoy should have been within half
an hour of the source, none that close was working. The worst year was 2016, when the buoys near Tonga and in the
Coral Sea were silent for most of the year. Since New Zealand installed its own buoys in 2019-2020, the
average delay from outages has been about six minutes.

This is about buoy data only. It does not say tsunami warnings were late, because first warnings come from
earthquake data. It does not judge any operator: the data show when a buoy was silent, not why.

## What was asked

DART buoys and the networks they belong to are designed and evaluated as if every station works. Network-design
studies such as Mulia, Gusman and Satake (2017) optimise placements for a complete network (ledger A2). Percival
and colleagues (2018) simulated how forecast accuracy degrades when US buoys are out (A1). The lab found no measure
of how many minutes of detection the actual availability record has cost in the Southwest Pacific.

- **H1 (primary).** Over all source-days from 2016-01-01 to 2025-12-31, the median first-detection time for the
  network as operated is at least 25% longer than for the network as designed.
  - Statistic: R = median(T_operated) / median(T_designed).
  - Interval: moving-block bootstrap over the 120 calendar months (B = 5,000, seed 20261207).
  - Supported if R ≥ 1.25 and the lower bound is above 1.10; Refuted if the upper bound is below 1.25;
    Inconclusive otherwise.
- **H2.** At least 5% of the source-days on which the designed network had a buoy within 30 minutes are "blind"
  under the operated network (no reporting buoy within 30 minutes). Supported if the share is at least 5% with a
  Wilson lower bound above 2%; Refuted if the upper bound is below 5%. D2 stated the denominator before any data
  were seen.
- The lead also proposed IOC coastal gauges. Their data service needs a registered API account, which the lab
  cannot create (A10), so the study is DART-only.

## Data and method

**Stations (frozen in D1).** Every DART in the Pacific basin (120°E to 70°W, 60°S to 60°N) with a real-time record
in 2016-2025:
- 57 stations archived at NDBC: 37 operated by NOAA and 20 by partners (Australia, Ecuador, Japan, Chile, Russia,
  Colombia, and US research and cooperative DART 4G systems);
- 12 GeoNet stations (NZA-NZL) in 46 sensor deployments;
- 103 station positions in all. One NDBC id with no station page (32025) was excluded.

**Reporting.**
- A 15-minute slot is reporting if the NDBC file has a standard-mode value (not 9999) or any event-mode value in
  it, or GeoNet's real-time `15m` or event `15s` stream has a record (A7, A8).
- A station-day is reporting if at least 48 of its 96 slots are.
- **As designed:** a station is in the network from its first to its last archived value.
- **As operated:** the same stations, on the days they report.
- A partner station-year with no NDBC file, or under 3 months with values, is "not archived". Its days drop out of
  both networks, because the data might have reached warning centres another way. S3 counts them as outages instead.

**Sources.**
- 100 km segments of the PB2002 subduction boundaries (A5): 27 on Tonga-Kermadec, 14 on New Hebrides and 17 on
  Solomon-Bougainville.
- Plus the Hunga Tonga-Hunga Ha'apai vent, 59 sources in all (Figure 1).

![Figure 1](results/figures/fig1_network_map.png)

*Figure 1. DART stations (NOAA, partner, GeoNet deployments) and the 59 sources.*

**Travel times.**
- Linear long-wave speed √(gh) on ETOPO 2022 bathymetry, averaged to 2 arc-minutes on a Mercator grid, solved by
  second-order fast marching.
- Cells shallower than 20 m are barriers. Stations sit at the nearest cell at least 500 m deep; 59 of 6,077
  source-station pairs needed that move.

**Detection time.** T = the minimum travel time to a reporting station, plus 15 minutes (one standard-mode reporting
interval).

**Checks before the main run.**
- **Provenance (D5).** Is the NDBC archive real-time data, or back-filled from recovered buoys? NCEI holds recovered
  high-rate records only for 2002-2010 (A9), so the check used 2009.
  - All three NOAA deployments compared (21413, 32412, 52401) had slots present in the recovered record but missing
    from the archive: 188, 89 and 73. Those are transmission gaps, so the archive is not back-filled. The fallback
    of treating NOAA availability as an upper bound was not triggered.
  - GeoNet's `15m` stream missed 17% and 3% of slots that its recovered `raw` stream holds, so `15m` is
    real-time too.
- **Travel-time validation (D3, D4, D6, D7).** Observed first arrivals for the 2009 Samoa and 2021 Kermadec
  earthquakes:

| Pick set | Arrivals | Median absolute error / observed travel time | Median signed error (model − observed) | 10% target |
|---|---|---|---|---|
| Rule-based picks, v2 (primary; rule changed after the first picks, D4) | 4 | 14.5% | +49.0 min | missed |
| Rule-based picks, v1 (first rule, D3) | 18 | 38.3% | +143.6 min | missed |
| Blind visual picks by a subagent that saw no rule output or modelled time (G7) | 9 | 3.95% | −15.2 min | met |

  - The rule-based picks failed on the records, not the model. Version 1 fired on the start of event-mode blocks.
    Three of version 2's four picks fell on square, 2-minute instrument glitches, which the blind picker had marked
    independently.
  - The 1 arc-minute grid changed modelled times by under 1 minute (14.4% on the v2 picks). The preregistered
    2 arc-minute grid was kept.
  - One arrival is far off in both pick sets. At 51425 for Kermadec 2021, the model gives 162 minutes against an
    observed 278 to 282.
  - R is a ratio of two medians built from the same travel times, so a common bias largely cancels.

## Results

### Primary and preregistered sensitivities

| Analysis | Median T designed (min) | Median T operated (min) | R | 95% CI | Rule |
|---|---|---|---|---|---|
| **H1** | 69.5 | 75.1 | **1.080** | 1.058 to 1.141 | Refuted |
| S3: not-archived partner years as outages | 68.9 | 75.1 | 1.090 | 1.058 to 1.140 | Refuted |
| S4: station-day reporting at 90 of 96 slots | 69.5 | 75.1 | 1.080 | 1.061 to 1.145 | Refuted |
| S5: no 15-minute offset (pure travel time) | 54.5 | 60.1 | 1.102 | 1.074 to 1.184 | Refuted |
| S6: sources moved 50 km towards the arc | 70.8 | 76.7 | 1.083 | 1.056 to 1.133 | Refuted |

The designed network always had a buoy reporting somewhere, and so did the operated network: no source-day had an
infinite detection time. The mean loss (operated minus designed) was 14.8 minutes.

### Blind source-days (H2)

| | Eligible source-days (designed buoy within 30 min) | Blind | Share |
|---|---|---|---|
| **All sources** | 77,826 | 13,689 | **17.6%** (Wilson 17.3 to 17.9; month-block 14.2 to 21.3) |
| Tonga-Kermadec | 58,230 | 9,356 | 16.1% |
| New Hebrides | 19,596 | 4,333 | 22.1% |
| Solomon-Bougainville, Hunga Tonga | 0 | | no designed buoy within 30 min on any day |

Exploratory (E4, E7):
- 65% of the blind source-days had one of three New Zealand buoys as the nearest designed station: NZF 26.5%, NZL
  21.4% and NZI 16.6%. They are the only buoys within 30 minutes of most Tonga-Kermadec sources, so their outages
  decide H2. This reflects where those buoys sit; it is not a comparison of operators.
- Of GeoNet's 2,953 station-days without reporting, 506 fell between one sensor deployment's last record and the
  next one's first, while a buoy was being replaced. The other 2,447 fell inside deployments.

### By source region and year (S1, S2)

| Source region (S1) | Median T designed | Median T operated | R | 95% CI | Mean minutes lost |
|---|---|---|---|---|---|
| Tonga-Kermadec (27 sources) | 35.1 | 45.2 | 1.290 | 1.077 to 1.494 | 21.6 |
| New Hebrides (14) | 85.6 | 89.4 | 1.044 | 1.018 to 1.464 | 11.3 |
| Solomon-Bougainville (17) | 79.1 | 82.2 | 1.039 | 1.028 to 1.088 | 6.7 |
| Hunga Tonga-Hunga Ha'apai (1) | 55.4 | 83.5 | 1.506 | 1.000 to 1.506 | 16.6 |

With a single source, the Hunga Tonga median jumps between a few values, and so does its interval.

![Figure 2](results/figures/fig2_detection_by_year.png)

*Figure 2 (S2). R and mean minutes lost by year. The dashed line is H1's 1.25 bar.*

| Year | R | Mean minutes lost | Source-days with no operated buoy within 60 min (E3) |
|---|---|---|---|
| 2016 | 1.623 | 80.5 | 89% |
| 2017 | 1.113 | 9.3 | 67% |
| 2018 | 1.104 | 22.9 | 74% |
| 2019 | 1.014 | 0.9 | 79% |
| 2020 | 1.078 | 7.6 | 59% |
| 2021 | 1.479 | 5.8 | 34% |
| 2022 | 1.380 | 9.0 | 36% |
| 2023 | 1.065 | 7.2 | 31% |
| 2024 | 1.000 | 0.3 | 20% |
| 2025 | 1.147 | 4.5 | 24% |

- **2016.** Almost all of the 80.5 minutes came from source-days with no operated buoy within 60 minutes (mean loss
  90.4 minutes on those days, 0.3 on the rest).
- **Why (E6).** The buoys most often nearest a source reported on few of their designed days that year: 55012 (Coral
  Sea) on 126 of 366, 51426 (south-east of Tonga) on 110 of 366. NDBC's file for 54401 has values
  on 6 of 366 days.
- **2018.** Another heavy year: 55023 reported on 73 of 365 designed days and 52406 on 33 of 365.

### Lead time at Pacific capitals (S7)

For each capital's coast and each source within 3 hours of travel time, S7 takes the change in lead time (wave
arrival at the capital minus the DART detection time). 16 of the 22 listed capitals have such sources. Majuro,
Koror, Papeete, Hagåtña, Saipan and Adamstown do not.

| Capital | Sources within 3 h | Mean minutes of lead time lost | Share of source-days detected only after the wave reaches the capital: designed → operated |
|---|---|---|---|
| Apia | 28 | 21.5 | 19.6% → 27.5% |
| Pago Pago | 28 | 21.5 | 24.2% → 31.5% |
| Avarua | 26 | 21.3 | 3.4% → 12.0% |
| Fakaofo | 24 | 21.1 | 10.6% → 19.4% |
| Alofi | 30 | 20.7 | 35.4% → 47.4% |
| Mata-Utu | 29 | 20.6 | 14.2% → 22.8% |
| Nuku'alofa (D8) | 36 | 19.1 | 30.3% → 39.3% |
| Suva | 44 | 16.9 | 9.5% → 16.7% |
| Funafuti | 41 | 13.7 | 0.0% → 6.1% |
| Nouméa | 26 | 9.4 | 17.0% → 22.7% |
| Honiara | 31 | 8.8 | 52.0% → 58.0% |
| Port Vila | 31 | 8.8 | 49.1% → 53.0% |
| Yaren | 24 | 8.3 | 0.0% → 3.8% |
| South Tarawa | 11 | 7.5 | 0.0% → 3.8% |
| Port Moresby | 13 | 6.5 | 0.0% → 3.8% |
| Palikir | 4 | 5.6 | 0.0% → 3.8% |

At capitals close to the trenches (Honiara, Port Vila, Nuku'alofa, Alofi) a DART would record a nearby tsunami only
after it had arrived on many days, even with every buoy working. For those places, buoy data serve forecasts for
other coasts and later waves, not the first warning.

### Reporting by owner class (S8)

![Figure 3](results/figures/fig3_reporting_share.png)

*Figure 3 (S8). Share of designed station-days reporting, by owner class and year.*

- NOAA buoys reported on 69 to 82% of their designed station-days in each year.
- Partner buoys: 70 to 96%.
- GeoNet buoys: 77 to 100% from 2019.
- Across all classes: 131,946 of 169,413 designed station-days (77.9%).
- The classes differ in where their buoys are deployed and how far ships must travel to service them, so this is
  not a ranking.

### Exploratory, after the main results (no verdicts)

- **E1. Month-block interval for H2:** 14.2 to 21.3%. H2's rule holds either way.
- **E5. Before and after the New Zealand network.** The split was chosen after seeing the yearly results.

| Period | Median T designed | Median T operated | R | Month-block 95% CI | Mean minutes lost |
|---|---|---|---|---|---|
| Days before 2019-12-13 | 81.0 | 91.2 | 1.127 | 1.083 to 1.200 | 28.8 |
| From 2020-01-01 | 37.5 | 49.1 | 1.311 | 1.108 to 1.471 | 5.7 |

  - From 2020 the ratio would pass H1's rule, but the average loss is less than a fifth of the earlier period's.
  - The median moves by more than the mean loss (11.6 against 5.7 minutes) because detection times fall in two
    groups. From 2020, most designed detection times fall between 20 and 40 minutes (sources near the New Zealand
    buoys) or between 70 and 100 minutes, with few in between. Losing a nearby buoy moves a source from the first group to the second.
- **Synthetic check of the bootstrap** (`code/synthetic_check.py`, committed before it ran).
  - Setup: the real designed network and travel times, with outages simulated per station as a Markov chain
    matched to each station's real down share and outage spell length.
  - Over 200 simulated decades, the nominal 95% month-block interval covered the true R (1.060) in 89% of runs.
  - Under normality, widening H1's interval by 1.23 restores 95%: 1.053 to 1.154.
  - The simulation treats stations as independent. Shared causes of outages would widen the real interval
    further.

## What this does and does not show

**What it shows.**
- In the real-time archives, outages lengthened the median time to first DART detection for Southwest Pacific sources
  by about 8% over 2016-2025, far short of the 25% the lead proposed. The answer holds across every preregistered
  sensitivity and survives the wider interval the synthetic check suggests.
- The cost is uneven. Most of it falls in years when one or two buoys near Tonga or the Solomon Islands were down
  for months, and on the Tonga-Kermadec sources, where a single nearby buoy often decides detection.
- On about one in six source-days when the design put a buoy within 30 minutes of the source, none that close was
  reporting.

**What it does not show.**
- **Nothing about warning times.** First tsunami warnings for earthquakes come from seismic data. DART detection
  bears on confirming a tsunami, forecasting its size, cancelling warnings, and on sources without a clear seismic
  signal, such as eruptions and landslides.
- **Nothing about operators.** The data say when a buoy was silent, not why, and buoys in remote seas depend on
  ship time for servicing. The by-class shares (S8) and the station counts
  in E4 are descriptive only.
- **Not how the warning centres' own feeds looked.** The archives stand in for what reached them. A partner buoy's
  data may have reached them by other routes, which the S3 contrast brackets.
- **Not detection of small tsunamis.** The model assumes a buoy records any arrival at its next 15-minute report. A
  small wave might not stand out from tides and noise.

## Limits

- **DART-only.** Coastal tide gauges also detect tsunamis, in some places sooner. Adding them needs IOC Sea Level
  Station Monitoring Facility access with a registered API account (A10). Coastal gauges would shorten both detection
  times, and the effect on R is unknown.
- **The archive as a proxy.** The provenance check (D5) shows the NDBC archive carries transmission gaps, but it is
  on 2009 data. The archive process in 2016-2025 is assumed unchanged.
- **Installed spans** run from the first to the last archived value. Outages at the start or end of a station's life
  are invisible, which shortens T_operated and errs against H1.
- **Validation is thin.** The preregistered rule-based picks missed the 10% target on 4 arrivals. The independent
  blind visual picks met it on 9 arrivals. One arrival (51425, 2021) is off by more than 100 minutes, possibly
  because the buoy sits along the rupture's strike or because its 2021 position differs from its current station
  page.
- **Positions.** NDBC positions come from current station pages, one per station unless a deployment moved more than
  10 km.
- **Hunga Tonga.** It is treated as an ordinary point source of a sea wave. In 2022 its first sea-level signals
  were driven by the atmospheric pressure wave and travelled faster (A4).
- **Interval.** The month-block interval under-covers in synthetic data (89% for a nominal 95%), and the simulation
  ignores outages shared across stations. The H1 verdict has a wide margin: the widened upper bound is 1.154 against
  1.25.

## Deviations

All are in `deviations.md`, with NZ timestamps and whether they came before or after the results they touch.
- **D1.** Station inventory and source list frozen, with SHA-256s. Before any availability series.
- **D2.** H2's denominator stated as a conditional share. Before any data.
- **D3.** Arrival-pick rule made precise. Before any event-mode record was opened.
- **D4 (post-result).** After the D3 picks fired on event-mode block starts, a local quiet-baseline rule (v2)
  replaced it, before any comparison with modelled times. The first picks are kept as v1.
- **D5.** Provenance decision: no fallback. Before the main run.
- **D6.** Validation scored on three pick sets.
- **D7.** Validation outcome, recorded before the main analysis.
- **D8.** Nuku'alofa's coastal point is cut off by the reef barrier, so it takes the nearest connected water cell.
  After the capitals run, before any S7 statistic. Station travel times are unchanged.

**Added after the main results:**
- the exploratory checks E1 to E7 (`code/explore.py`), including E5's intervals, added after its first numbers were
  seen;
- the synthetic coverage check, committed before it ran.

## Gates

- **G2 coverage** (`python3 -I research-lab/tools/coverage.py`). Coverage — inventory_ndbc: 57/58 ok; 1 dropped (no
  NDBC station page 1) · ndbc_station_years: 406/570 ok; 164 dropped (no file in the NDBC archive 133, file holds
  only missing values 31) · geonet_months: 899/910 ok; 11 dropped (request error: December 2026, end date in the
  future, outside 2016-2025, 11) · installed_span: 65/69 ok; 4 dropped (no valid value in 2015-2025 4) ·
  partner_years: 87/93 ok; 6 dropped (not archived: out of both networks, outage in S3, 6) · sources: 59/59 ok ·
  travel_times: 6,077/6,077 finite; 59 fallback (station cell shallower than 500 m: nearest cell at least 500 m deep) ·
  capitals_s7: 21/22 ok; 1 fallback (D8) · validation_picks: 4/66 ok; 62 dropped (no persistent 2 cm departure from
  a quiet baseline 21, no tide fit 5, no event-mode rows in the search window 34, no rows before origin 2).
  - 127 of the 133 station-years with no file lie outside the station's installed span. The other 6 are NOAA years
    inside the span, counted as outages (21413 in 2016 and 2022, 46408 in 2019, 52404 in 2025), and two partner
    years (55042 in 2022 and 2023) under the partner rule.
- **G3** (`results/plausibility.md`). Headline numbers against expected ranges; three source-days traced by hand
  from the raw files (0 slot mismatches); invariants asserted in `code/invariants.py`; the synthetic check.
- **G4.** The travel-time validation errors are listed per arrival in `results/tables/validation_*_2m.csv`.
- **G6** (`results/attribution_ledger.csv`, 10 claims). The lead's claim that the US National Research Council
  found 30% or more of DARTs inoperable at times (A3) could not be checked: the report's reading pages refused
  scripted access. It is not used here, and the lead's text marks it unverified.
- **G7.** The arrival picks have two independent sets, rule-based and blind visual. Disagreements over 2 minutes are
  listed in D7.

## How to reproduce

From `research-lab/runs/blue-pacific-tsunami-network-as-operated-detection/`, with a Python 3.12 venv from
`code/requirements.txt`. Raw downloads go to `data/` (git-ignored) and are re-fetched from open sources: NDBC, the
GeoNet Tilde API, NCEI (ETOPO 2022 and the 2009 recovered DART files) and PB2002.

The raw NDBC and GeoNet files, the station-day arrays, the blind visual picks and the validation inputs are also
bundled in Git LFS (`archive/inputs_20261207.tar.zst`, member SHA-256s in `archive/inputs_20261207.SHA256SUMS`).
Extract with `zstd -d --long=31 -c archive/inputs_20261207.tar.zst | tar -x -C data`. The ETOPO grid is not
bundled; the committed `results/tables/travel_times*.csv` hold every travel time used.

```
python3 -I code/inventory.py fetch && python3 -I code/inventory.py build
python3 -I code/sources.py                       # needs data/pb2002_boundaries.json
python3 -I code/fetch_avail.py && python3 -I code/avail.py
python3 -I code/provenance.py fetch && python3 -I code/provenance.py compare
venv/bin/python -I code/travel.py grid --res 2   # needs the ETOPO 2022 60 s surface GeoTIFF in data/etopo/
python3 -I code/s6_shift.py build && sh code/run_travel.sh
venv/bin/python -I code/validate.py picks        # then travel.py points / validate.py score (see validate.py)
venv/bin/python -I code/analysis.py
venv/bin/python -I code/s6_shift.py score
venv/bin/python -I code/hand_trace.py && venv/bin/python -I code/invariants.py
venv/bin/python -I code/explore.py && venv/bin/python -I code/synthetic_check.py 200 500
venv/bin/python -I code/coverage_build.py && venv/bin/python -I code/figures.py
```

`report.html` is rendered by `code/build_report_html.py`, which needs the `markdown` package (not in the run venv).

`results/tables/` holds every number quoted here. `analysis.json` holds H1, H2, S1 to S5 and S7,
`avail_summary.json` holds S8, and `s6.json`, `explore.json` and `synthetic_check.json` hold the rest.
