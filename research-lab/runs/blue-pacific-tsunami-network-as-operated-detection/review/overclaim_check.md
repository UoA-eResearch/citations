# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | How many minutes do DART outages cost tsunami detection for Southwest Pacific sources? Fewer than the lead expected at the median (R 1.080, 95% CI 1.058 to 1.141, against a 1.25 bar), but on 17.6% of the source-days that had a designed buoy within 30 minutes, none of those buoys was reporting | analysis.json H1 R 1.0802 [1.058,1.1406]; H2 share 0.1759 | Supported |  |
| 2 | standfirst | Deep-ocean DART buoys confirm and measure tsunamis. | background; plan section 6 limits; lead lit_against | Supported |  |
| 3 | standfirst | This study compared two versions of the Pacific DART network over 2016-2025: the network as designed, with every installed buoy reporting, and the network as it actually reported in the real-time archives of NOAA's National Data Buoy Center and GeoNet. | plan 2.1-2.5; code/avail.py, analysis.py | Supported |  |
| 4 | standfirst | For 59 tsunami sources on the Tonga-Kermadec, New Hebrides and Solomon-Bougainville trenches, plus the Hunga Tonga-Hunga Ha'apai volcano, it computed on every day the time until the first reporting buoy would record the wave. | sources.csv 59 rows; analysis.json source_days 215527 | Supported |  |
| 5 | standfirst | The plan was committed before any availability series beyond three probe files, and before any travel time. | git: plan fd32d4b0 precedes D1 dc136458 and all availability/travel commits | Supported |  |
| 6 | verdict | **Verdict: H1 Refuted, H2 Supported.** | analysis.json H1 verdict_rule Refuted; H2 Supported | Supported |  |
| 7 | verdict | **Primary (H1).** Over 215,527 source-days, the median first-detection time was **75.1 minutes** for the network as operated and **69.5 minutes** as designed. | analysis.json H1 median_operated 75.1, designed 69.53, source_days 215527 | Supported |  |
| 8 | verdict | The ratio R is **1.080** (95% CI 1.058 to 1.141, month-block bootstrap). | analysis.json H1 R 1.0802, ci95 [1.058,1.1406] | Supported |  |
| 9 | verdict | The hypothesis, using the lead's thresholds, was that outages lengthen median detection by at least 25%. | plan section 1 H1 | Supported |  |
| 10 | verdict | Refuted needed the upper bound below 1.25. | plan section 1 H1 rule | Supported |  |
| 11 | verdict | It is 1.141, so H1 is **Refuted**. | analysis.json H1 ci95 upper 1.1406 | Supported |  |
| 12 | verdict | All five preregistered sensitivities give the same answer (S3 to S6: R 1.080 to 1.102, upper bounds 1.133 to 1.184). | analysis.json S3 1.0898 [..1.1396], S4 1.0802 [..1.1451], S5 1.1022 [..1.1836]; s6.json 1.0834 [..1.1334] | Supported |  |
| 13 | verdict | The interval is somewhat too narrow: a synthetic check put its real coverage at 89%, not 95%. | synthetic_check.json coverage 0.89 | Supported |  |
| 14 | verdict | Widened to match, it runs from 1.053 to 1.154, still below 1.25. | plausibility.md section 4: factor 1.226 -> 1.053 to 1.154 | Supported |  |
| 15 | verdict | **Blind days (H2).** The designed network had a buoy within 30 minutes of travel time on 77,826 source-days. | analysis.json H2 eligible_source_days 77826 | Supported |  |
| 16 | verdict | **13,689 of them (17.6%; Wilson 95% CI 17.3 to 17.9%)** no buoy within 30 minutes was reporting. | analysis.json H2 blind 13689, share 0.1759, Wilson [0.1732,0.1786] | Supported |  |
| 17 | verdict | The bar was 5%, so H2 is **Supported**. | plan H2 rule; analysis.json H2 verdict Supported | Supported |  |
| 18 | verdict | A month-block interval, which allows for outages lasting weeks, gives 14.2 to 21.3%. | explore.json E1 [0.1416,0.2129] | Exploratory-labelled |  |
| 19 | verdict | **Where the minutes went (secondary, no verdicts).** | heading | Supported |  |
| 20 | verdict | The average loss was **14.8 minutes**, but it is concentrated in time. | analysis.json H1 mean_minutes_lost 14.81; S2 by year | Supported |  |
| 21 | verdict | In 2016 the mean loss was 80.5 minutes. | analysis.json S2 2016 mean lost 80.47 | Supported |  |
| 22 | verdict | That year the buoys south-east of Tonga, north-east of New Zealand and in the Coral Sea (51426, 54401, 55012) reported on 126 or fewer of their 366 designed days. | explore.json E6 55012 126/366, 51426 110/366; coverage_detail/station_days 54401 6/366 | Supported |  |
| 23 | verdict | From 2019 to 2025 the yearly mean loss stayed under 10 minutes. | analysis.json S2 2019-2025 mean lost 0.86 to 8.97 | Supported |  |
| 24 | verdict | Sources on the Tonga-Kermadec trench: R 1.290 (1.077 to 1.494). | analysis.json S1 Tonga-Kermadec R 1.2899 [1.0772,1.4936] | Supported |  |
| 25 | verdict | Exploratory, period chosen after seeing the yearly results: from 2020, once the New Zealand DART network was reporting, R was 1.311 (1.108 to 1.471) but the mean loss only 5.7 minutes. | explore.json E5 from_2020 R 1.3108 [1.1082,1.4707], mean_lost 5.72 | Exploratory-labelled |  |
| 26 | verdict | The designed detection times are now short, so a few minutes is a large ratio. | explore.json E5 median_designed 37.48 from 2020 vs 80.97 before | Exploratory-labelled |  |
| 27 | plain terms | When a large earthquake or eruption could start a tsunami, warning centres first act on earthquake data. | plan section 6; lead lit_against (seismic initial warnings) | Supported |  |
| 28 | plain terms | They then look to deep-ocean pressure sensors, called DART buoys, to see whether a tsunami is really there and how big it is. | plan section 6 (confirmation, forecast updates) | Supported |  |
| 29 | plain terms | Those buoys sit far out at sea and sometimes stop sending data for days or months. | avail_summary.json reporting shares 0.69-0.82 NOAA; E6 multi-month gaps | Supported |  |
| 30 | plain terms | This study asked how much those gaps matter for tsunamis that could start near Tonga, the Kermadec Islands, Vanuatu and New Caledonia, or the Solomon Islands. | sources.csv regions | Supported |  |
| 31 | plain terms | For every day from 2016 to 2025, it worked out how long a tsunami from each of 59 places would take to reach the nearest buoy that was actually sending data, and compared that with the nearest buoy that should have been. | plan 2.5; analysis.py | Supported |  |
| 32 | plain terms | Over the whole decade, the gaps added about 8% to the typical time before a buoy would first record the wave: about 75 minutes instead of 70. | analysis.json H1 R 1.0802, medians 75.1 and 69.53 | Supported |  |
| 33 | plain terms | That is well short of the 25% the study set out to test, so that idea is not supported. | analysis.json H1 Refuted | Supported |  |
| 34 | plain terms | But in a different sense the gaps mattered often. | analysis.json H2 0.1759 | Supported |  |
| 35 | plain terms | On about one day in six when a buoy should have been within half an hour of the source, none that close was working. | analysis.json H2 share 0.1759 of eligible source-days | Supported |  |
| 36 | plain terms | The worst year was 2016, when the buoys near Tonga and in the Coral Sea were silent for most of the year. | analysis.json S2 2016; explore.json E6 | Supported |  |
| 37 | plain terms | Since New Zealand installed its own buoys in 2019-2020, the average delay from outages has been about six minutes. | explore.json E5 from_2020 mean_lost 5.72 (exploratory, labelled in the verdict block) | Exploratory-labelled |  |
| 38 | plain terms | This is about buoy data only. | plan section 1 DART-only | Supported |  |
| 39 | plain terms | It does not say tsunami warnings were late, because first warnings come from earthquake data. | plan section 6 limits | Supported |  |
| 40 | plain terms | It does not judge any operator: the data show when a buoy was silent, not why. | plan section 8; report What it does not show | Supported |  |
