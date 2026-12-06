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
