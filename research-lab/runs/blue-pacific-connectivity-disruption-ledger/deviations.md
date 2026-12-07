# Deviations and frozen inputs

## D1. Cable panel frozen (2026-12-07 12:14 NZDT; before any IODA request for the window)

- `code/fetch_tg.py` fetched 21 country records and 52 cable records from TeleGeography (API v3) at about 13:55
  NZDT. Pitcairn has no country record (the site returns its HTML page for the slug), so it is a no-cable unit.
  The first run stopped on that HTML reply; the fix treats a non-JSON body as "no record" (implementation only).
  TeleGeography manifest SHA-256 `d226ca215ea559488ae16af1c4b239413a9b96afadd1950e16112ba18bb2d9c2`.
- `code/panel.py` built `results/tables/cable_panel.csv`, SHA-256 `a6285259cdb86120a09d5e63f20033b0057d52ea1c220a95c279ee36e69cf81a`. Cable status at the start and end of
  the window:
  - single throughout: Cook Islands, Marshall Islands, Niue, Solomon Islands, Vanuatu, Wallis and Futuna;
  - none, then single from 2022-07 (Southern Cross NEXT): Kiribati, Tokelau;
  - single, then multi: New Caledonia (from 2022-08), Palau (from 2026-01);
  - none throughout: Nauru, Pitcairn, Tuvalu;
  - multi throughout: American Samoa, Federated States of Micronesia, Fiji, French Polynesia, Guam, Northern Mariana
    Islands, Papua New Guinea, Samoa, Tonga.
- **Noted, not changed (plan 2.1: the record stands).** TeleGeography lists Hawaiki with a landing at Neiafu, Tonga
  (RFS July 2018), which makes Tonga multi-cable. It lists SEA-US with a landing in the Federated States of
  Micronesia. The report will flag both as places where the classification rests on TeleGeography's record.

## D2. Two implementation details and one added sensitivity analysis (2026-12-07 12:31 NZDT; before the coverage table, any detection or any cause search)

1. **Coders run in batches.** Each coder role (L1, L2) is run as several fresh agents, each given one batch of events
   (`code/coding.py packets N`). Every batch agent gets the same codebook and sees only its own batch: never the
   cable status, the hypotheses, the event ids or the other role's work. One agent cannot search the web for up to
   200 events within its context, so this is how "two independent coders" is carried out.
   Tokens are random and differ between the two roles, and each role sees the events in its own random order. The
   adjudicator works the same way (batches of 15).
2. **H2 as coded.** A Poisson model whose only covariate is cable status has a rate ratio MLE equal to the ratio of
   crude rates (events per country-month), so `code/analyse.py` computes that directly. The country-cluster
   bootstrap resamples countries with replacement.
   A resample with no multi-cable events gives an infinite ratio and is kept. A resample with no events in either
   group is undefined and dropped; the count of dropped resamples is reported.
3. **Added S8 (sensitivity, no verdict).** H2 is recomputed on country-months where at least two signals are usable
   for at least half the month (`detectable_2plus` ≥ 0.5 in `coverage_signals.csv`).
   - Reason: countries whose signals are too thin for the detector still contribute country-months to H2's
     denominators, which pulls their group's rate towards zero.
   - Written before the coverage table or any event exists.

## D3. Detection output frozen, and coder logistics (2026-12-07 17:24 NZDT; after detection, before any cause search)

- **Detection.** `code/detect.py run` on the full window found **22 events**: 11 in single-cable, 8 in multi-cable
  and 3 in no-cable country-months, with no platform artefacts. Median duration is 5.9 h and the longest is 83 h.
  `results/tables/events.csv` has SHA-256
  `61c2b6a8071683da39946b8fefebc17bb24bd6dfaefe5bc86148e1f85b686325`. No detector setting was changed after the run.
- **Coverage (G2), before detection.** `results/tables/coverage_signals.csv` (1,276 country-months). Mean share of
  slots with at least two usable signals is 0.97 to 1.00 in 19 countries. It is 0.80 in Wallis and Futuna, 0.70 in
  Pitcairn and 0.55 in Tokelau.
- **Synthetic recall.** Recall is 0.95 at 2 h (628 of 660), 0.95 at 4 h (630) and 0.95 at 8 h (627). It is 0.94 to
  1.00 in every country except Tokelau (0.13), whose signals are too thin for the detector
  (`results/tables/synthetic_recall.json`).
- **Known event.** The Vanuatu December 2024 event is detected: E013, from 2024-12-17 02:10 UTC, 30.2 h, single-cable
  (`results/tables/known_event_vanuatu.json`).
- **Selection.** All 22 events are coded (11 single-cable, 11 others; below the 200 cap). `code/coding.py select`,
  then `packets 11`, gives two batches per role.
- **Consequence, stated before coding.** H1's rule (b) makes it Inconclusive if fewer than 10 single-cable events are
  coded 1-5. With 11 single-cable events, H1 can be decided only if at most one of them is coded 6, 7 or 8.
- **Coder and adjudicator models** (the plan names none). The coders are **Claude Sonnet 5.5**, one fresh agent per
  batch: 2 batches for each of roles L1 and L2. This saves the owner's shared quota (Pro plan from 2026-12-07). The
  adjudicator is **Claude Opus 5.5**. Each coder is told to read only the codebook and its own packet, and to write
  only its own codes file.

## D4. Coding outcome and two exploratory checks (2026-12-07 17:32 NZDT; after the results)

- **Coding.** Roles L1 and L2 agreed on 19 of 22 events (86%, Cohen's kappa 0.79). The fresh Opus 5.5 adjudicator
  decided the other 3: Palau, July 2023 (1 against 2) became 1; Cook Islands, November 2023 (3 against 8) became 3;
  Marshall Islands, February 2024 (8 against 3) became 8. Final codes are in `results/tables/cause_codes.csv`
  (source URLs and one-line paraphrases only), produced by `code/coding.py final`. `code/analyse.py` then ran
  unchanged.
- **Exploratory 1: the known in-window events.** Plan section 5 names two in-window events the lab knew from the
  news: a Manatua cable fault in August 2026 and a PNG landing-station power fault in September 2026. Neither is in
  events.csv. `code/known_events_check.py` reports how far each country's signals fell
  (`results/tables/known_events_check.json`). In August 2026 the second-lowest signal in any slot reached 0.59 of
  its usual level in the Cook Islands (5 August), 0.88 in Niue, 0.81 in Samoa and 0.92 in French Polynesia. In
  September 2026 it reached 0.86 in PNG. None reached the 0.5 two-signal rule. The detector counts near-total
  national blackouts, so faults that only degrade service, for example where traffic fails over to satellite, are
  outside the ledger. The report states this as a limit on what H1 and H2 measure. No rule was changed.
- **Exploratory 2: three more hand traces at random.** Seed 20261207, from the events not already traced: E004,
  E005 and E022. All match events.csv exactly. The first three traces (E013, E008, E010) were chosen, not drawn at
  random.
