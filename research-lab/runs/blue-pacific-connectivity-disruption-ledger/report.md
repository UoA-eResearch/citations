# What causes national internet blackouts in Pacific island countries? Of 11 since 2022 in countries on a single cable, 5 have no publicly reported cause, so whether most start on land stays open; 5 of the 6 with a reported cause did

*This study built an open ledger of near-total national internet blackouts in 22 Pacific island countries and
territories, February 2022 to November 2026. It used three public measurement signals from Georgia Tech's IODA
platform and a fixed, preregistered detection rule, then looked up the cause of each blackout in public reports. Two
independent coders did the lookups and an adjudicator settled disagreements. The plan, the cable panel and the
detector were committed before any signal for the window was downloaded, and the event table was frozen before any
cause was searched.*

**Verdict: H1 Inconclusive, H2 Inconclusive.**

- **Primary (H1).** The detector found **11 blackouts** in country-months served by a single international
  submarine cable.
  - **5 of the 11 (45%)** had no public source naming a cause. The plan made H1 Inconclusive if more than 40% were
    unknown, or if fewer than 10 had an infrastructure cause (codes 1-5). Only 6 did, so H1 is **Inconclusive** on
    both counts.
  - **Of the 6 with a reported cause, 5 started on land:**
    - Vanuatu, March 2023: two blackouts during Cyclones Judy and Kevin (hazard damage to land plant);
    - Vanuatu, December 2024: two blackouts after the earthquake, when the cable landing station lost power;
    - Cook Islands, November 2023: a grid failure.
  - The sixth, Palau in July 2023, came while damaged cable plant at Piti, Guam, was repaired. It is coded a cable
    fault, though the sources do not say whether the damage was at sea or in the shore end.
  - The on-land share is **0.83** (5 of 6; Wilson 95% CI 0.44 to 0.97). These 6 events come from 3 countries, and a
    country-cluster bootstrap runs from 0 to 1 (S2).
  - Weighted by hours, the on-land share is 0.40, because Palau's 83-hour blackout is the longest event (S1).
- **Secondary (H2).**
  - Single-cable country-months had 0.022 blackouts each (11 in 507). Country-months with two or more cables had
    0.014 (8 in 585).
  - The rate ratio is **1.59, with a 95% CI of 0.16 to infinity** (country-cluster bootstrap; 1,796 of 5,000
    resamples drew no multi-cable blackout). The bar was a ratio of 2 with a lower bound above 1, so H2 is
    **Inconclusive**.
  - All 8 multi-cable blackouts were on Guam during three typhoons.
- **Coding.** The two coders agreed on 19 of 22 events (86%, Cohen's kappa 0.79). The adjudicator decided the other
  3.
- **Across all 22 blackouts (exploratory).**
  - 14 have a reported cause. 13 of those started on land: 10 storm or cyclone damage, 2 landing-station failures and
    1 grid failure.
  - 1 was the Palau cable plant.
  - The other 8, in the Marshall Islands (4), Tuvalu (2), Nauru (1) and Vanuatu (1), had no public report of an
    outage at all.

## In plain terms

Many Pacific island countries reach the internet through one undersea cable, and governments are paying for second
cables. A second cable is a backup if the first one breaks at sea. It is less of a backup against problems on land,
such as a power cut, a fire at the building where the cable comes ashore, or cyclone damage, unless it comes ashore
somewhere else with its own power.

We used three public measures of each country's internet: whether its networks are visible on the internet, whether
its computers answer automated checks, and how much Google traffic comes from it. We counted a blackout when at
least two fell to half their usual level or lower for two hours or more. Across 22 countries and territories, from
February 2022 to November 2026, this happened 22 times, in 7 of them. We then searched news, government and company statements for the
cause of each.

In countries on a single cable there were 11 blackouts. Five of them had a reported cause on land: two during
cyclones in Vanuatu, two after the 2024 Vanuatu earthquake, when the cable station lost power, and one during a
power cut in the Cook Islands. One, in Palau, came while damaged cable equipment was repaired. For the other five we
found no report of a cause, so the test we set in advance cannot be decided.

The count leaves out slowdowns. When the Manatua cable failed in August 2026, Niue and the Cook Islands kept a slower
service under contingency arrangements, so it never counted as a blackout. Slowdowns matter too, and this study does
not measure them.

## Key results

**Table 1. Every blackout the detector found** (`results/tables/events.csv`, `results/tables/cause_codes.csv`).
Cause codes: 1 submarine cable fault, 2 landing station, 3 power beyond the station, 5 natural-hazard damage to land
plant, 8 unknown. "Confirmed" means at least one public source reports an internet outage at that time. Times are UTC.

| Event | Country | Cables that month | Start | Hours | Cause | Confirmed |
|---|---|---|---|---|---|---|
| E001 | Vanuatu | one | 2022-06-19 07:30 | 4.0 | 8 | no |
| E002 | Tuvalu | none | 2022-08-09 14:10 | 6.3 | 8 | no |
| E003 | Tuvalu | none | 2022-12-04 03:50 | 2.0 | 8 | no |
| E004 | Vanuatu | one | 2023-03-03 08:10 | 8.3 | 5 | yes |
| E005 | Vanuatu | one | 2023-03-03 19:00 | 9.2 | 5 | yes |
| E006 | Guam | several | 2023-05-24 11:00 | 22.0 | 5 | yes |
| E007 | Guam | several | 2023-05-25 12:10 | 5.3 | 5 | yes |
| E008 | Palau | one | 2023-07-17 22:30 | 83.0 | 1 | yes |
| E009 | Cook Islands | one | 2023-11-01 14:00 | 3.5 | 3 | yes |
| E010 | Marshall Islands | one | 2024-02-04 14:10 | 9.8 | 8 | no |
| E011 | Marshall Islands | one | 2024-04-13 17:30 | 3.3 | 8 | no |
| E012 | Nauru | none | 2024-04-28 12:20 | 5.5 | 8 | no |
| E013 | Vanuatu | one | 2024-12-17 02:10 | 30.2 | 2 | yes |
| E014 | Vanuatu | one | 2024-12-18 09:50 | 3.2 | 2 | yes |
| E015 | Marshall Islands | one | 2025-01-24 15:10 | 2.2 | 8 | no |
| E016 | Marshall Islands | one | 2025-06-21 21:10 | 11.8 | 8 | no |
| E017 | Guam | several | 2026-04-13 23:10 | 2.8 | 5 | yes |
| E018 | Guam | several | 2026-04-14 03:30 | 4.0 | 5 | yes |
| E019 | Guam | several | 2026-04-14 10:00 | 22.0 | 5 | yes |
| E020 | Guam | several | 2026-04-15 10:30 | 7.5 | 5 | yes |
| E021 | Guam | several | 2026-04-15 19:00 | 2.0 | 5 | yes |
| E022 | Guam | several | 2026-07-05 22:30 | 9.0 | 5 | yes |

**Table 2. The tests and their sensitivity analyses** (`results/tables/analysis.json`).

| | Estimate | 95% CI | Verdict or note |
|---|---|---|---|
| H1: on-land share, single-cable blackouts coded 1-5 | 0.83 (5 of 6) | 0.44 to 0.97 | Inconclusive: 5 of 11 unknown (45%) and only 6 coded 1-5 |
| S1: the same, weighted by hours | 0.40 (54.3 of 137.3 h) | | Palau's 83 h is the only cable fault |
| S2: country-cluster bootstrap of H1's share | | 0 to 1 | 6 events from 3 countries |
| S2: blackouts merged into incidents | 0.75 (3 of 4) | 0.30 to 0.95 | same country and cause within 14 days |
| S3: "several cables, one landing station" counted as single | same as H1 | | no coded event moves |
| S5: adding the two Tonga cable faults of 2019 and 2022 (before the window) | 0.63 (5 of 8) | 0.31 to 0.86 | Inconclusive: fewer than 10 coded 1-5 |
| H2: rate ratio, single against several cables | 1.59 | 0.16 to infinity | Inconclusive |
| S3: H2 with one-station countries counted as single | 1.23 | 0.12 to infinity | |
| S8: H2 on country-months with dense enough signals | 1.69 | 0.17 to infinity | 55 thin country-months left out |
| S7: blackouts confirmed by any public source | 14 of 22 (0.64) | 0.43 to 0.80 | single-cable: 6 of 11 |

**Table 3. How the detector compares with IODA's own alerts (S4)** (`results/tables/s4_alerts.json`).

| | Count |
|---|---|
| Detected blackouts that overlap an IODA country alert | 20 of 22 |
| IODA alert episodes (after merging overlapping alerts) | 4,470 |
| of which 2 hours to 7 days long and on two or more signals | 57 |
| of those 57, overlapping a detected blackout | 3 |

IODA flags many more episodes than the detector, most of them single-signal or partial drops. E009, the Cook
Islands grid failure that the operator itself confirmed, has no IODA alert.

**Detector checks.**
- **Synthetic recall.** Complete outages planted into the real 2022 series were found 95% of the time at 2, 4 and
  8 hours. The exception is Tokelau, at 13%, where the signals are too sparse.
- **Known event.** The Vanuatu December 2024 blackout, known before the plan, is detected (E013).
- **Hand traces.** Six events re-computed by independent code match the event table exactly
  (`results/tables/hand_traces.json`).

**Figure 1** (`results/figures/fig1_events.png`): every blackout by country and date.
**Figure 2** (`results/figures/fig2_trace_E013.png`): the three signals for Vanuatu in December 2024.

## What this does and does not show

- **It counts blackouts, not slowdowns.** The rule needs two signals at half their usual level or lower for two
  hours.
  - After the Manatua cable fault of August 2026, providers in Niue and the Cook Islands kept services running under
    contingency arrangements, with slower speeds (Niue government; PINA). Its deepest point in the Cook Islands was 0.59 of the usual level on the second-lowest signal
    (exploratory, D4). It never counted.
  - Vanuatu's cable connection was restored about 10 days after the December 2024 earthquake (Lowy Institute). The
    detected blackout lasted 30 hours, after which routes and probing recovered past half while Google traffic stayed
    mostly at 10 to 30% of normal for days (Figure 2).
  - So the ledger answers "what causes near-total blackouts?", not "what causes lost capacity?". Whether a second
    cable would have avoided those slowdowns is outside what this study measures.
- **H1 could not be decided.** Too many single-cable blackouts have no public cause.
  - The 5 unknowns are in the Marshall Islands (4) and Vanuatu (1). No source even confirms an outage at those times.
  - Some may be real blackouts that went unreported. Others may come from noisy signals in very small networks.
  - The 0.83 share rests on 6 events in 3 countries and should not be read as a measured proportion.
- **Storms dominate the causes that are known.**
  - Ten of the 14 attributable blackouts came with cyclones or typhoons: two in Vanuatu and eight on Guam, which has
    several cables.
  - On Guam, which has several cables, typhoon damage and power loss still took the network down (descriptive).
- **H2 is uninformative.** There are 19 cable-served blackouts in all, and the multi-cable ones all come from one
  island. The interval for the ratio is unbounded above.
- **No causal claim.** The study records what happened and what public sources said caused it. It does not estimate
  how many blackouts a second cable would have prevented.
- **Coverage limits.**
  - The window starts in February 2022, when IODA's probing series begin for these countries. It misses both Tonga
    cable faults (2019 and 2022), both at sea; S5 shows their effect.
  - Tokelau's, Pitcairn's and Wallis and Futuna's signals are thin, so blackouts there could be missed.
- **Cable status is TeleGeography's.**
  - It lists Tonga on two international cables (the Tonga Cable and Hawaiki) for the whole window, so Tonga counts as
    multi-cable. Under the plan that record stands.
  - It lists no retirement dates.
- **The coders are language-model agents searching the open web.** The codebook, the 7-day evidence rule, two
  independent coders, blind adjudication and the source checks in the ledger are the safeguards. Two sources the
  coders cited for Vanuatu were closed to the lab's checks (HTTP 401 and 403); the claim rests on the Lowy Institute
  article.

## Methods

- **Signals.** IODA API v2 raw country signals were fetched in 60-day windows for 22 countries and territories:
  - `bgp`: visible prefixes;
  - `ping-slash24`: responsive /24 address blocks;
  - `gtr`: Google Transparency Report traffic.

  All 660 requests succeeded, and each file's SHA-256 is in a manifest. Raw files are not committed (Georgia Tech
  copyright).
- **Detector** (plan section 2.3; nothing tuned).
  - 10-minute grid. Each signal's baseline is the median of the same slot on the previous 7 days, needing 4 non-null
    values.
  - A signal is down at or below half its baseline. A blackout needs 2 or more signals down.
  - Runs separated by gaps of under an hour are merged, and kept if they last 2 hours or more.
  - Events starting within an hour in 6 or more countries are treated as platform artefacts; there were none.
- **Cable panel.** From TeleGeography's Submarine Cable Map API v3. A country-month is single-cable, multi-cable or
  no-cable on its first day, counting international cables in service (frozen in D1 before any IODA request).
- **Causes.** Two coder roles, each with two batches, searched the open web for each event, ±3 days:
  - they saw only the country, times, duration and signals;
  - a code other than 8 needed a source dated within 7 days naming a cause for that country and time;
  - a fresh adjudicator settled disagreements without knowing which coder was which.

  Coders: Claude Sonnet 5.5. Adjudicator: Claude Opus 5.5 (D3).
- **Tests.**
  - H1: Wilson interval and the preregistered rules.
  - H2: crude-rate ratio, the maximum-likelihood estimate of a Poisson model with cable status as its only
    covariate (D2); country-cluster bootstrap with B = 5,000.

## Deviations

- **D1, before any IODA request.** The cable panel was frozen.
- **D2, before detection.** Two implementation details (coders in batches; how H2 is computed) and one added
  sensitivity analysis (S8).
- **D3, after detection and before any cause search.**
  - The event table was frozen (SHA-256 61c2b6a8...).
  - Coverage, synthetic recall and the known event were recorded.
  - The coder and adjudicator models were chosen.
  - It noted that H1 could be decided only if at most one single-cable event was coded 6-8.
- **D4, after the results; exploratory.**
  - Coding outcome.
  - The check that the Manatua and PNG faults never reached the rule.
  - Three more hand traces at random.

## Gates

- **G1 (leakage).**
  - Before the plan, the lab knew of the Vanuatu December 2024 blackout (land), the Manatua fault (sea) and a PNG
    landing-station fault (land); the plan records all three.
  - The detector reads only IODA signals, and the cable panel only TeleGeography. Coders saw neither cable status nor
    the hypotheses.
- **G2 (coverage)** (`results/tables/coverage.json`).
  - Signal requests 660/660; alert requests 110/110.
  - Events coded 22/22.
  - Country-months 1,221 dense, plus 55 with thin signals, which stay in H2 and are left out in S8.
  - H1's denominator is 6 of 11, the other 5 being code 8.
- **G3 (plausibility).** `results/plausibility.md`, with six hand traces matching exactly.
- **G4.** Synthetic recall stands in for an error audit of the detector, and coder agreement (kappa 0.79) for the
  coding.
- **G5.** `review/overclaim_check.md`.
- **G6.** `results/attribution_ledger.csv` (8 claims); the cause sources for E008, E009 and E013 were downloaded and
  read.
- **G7.** No labelled sample beyond the two-coder design.
- **Independent review.** Pending.

## How to reproduce

```
cd research-lab/runs/blue-pacific-connectivity-disruption-ledger
python3 -m venv venv && venv/bin/pip install -r code/requirements.txt
python3 -I code/fetch_tg.py && python3 -I code/panel.py           # cable panel (compare the SHA-256 in D1)
python3 -I code/fetch_ioda.py signals && python3 -I code/fetch_ioda.py alerts
venv/bin/python -I code/detect.py coverage && venv/bin/python -I code/detect.py run   # events.csv: SHA-256 in D3
venv/bin/python -I code/synthetic_recall.py recall && venv/bin/python -I code/synthetic_recall.py known
python3 -I code/s4_alerts.py
venv/bin/python -I code/analyse.py          # from the committed results/tables/cause_codes.csv
python3 -I code/hand_trace.py E013 E008 E010 E004 E005 E022 && python3 -I code/known_events_check.py
python3 -I code/coverage_build.py && venv/bin/python -I code/figures.py && venv/bin/python -I code/build_report_html.py
```

IODA serves current data, so a re-fetch may differ slightly from the files used here. Their hashes are in
`data/ioda/MANIFEST.tsv` on the lab machine, and the event table's hash is in D3. Cause coding by new agents would
not reproduce the codes exactly; the committed codes, sources and notes are the record.
