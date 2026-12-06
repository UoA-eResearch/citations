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
