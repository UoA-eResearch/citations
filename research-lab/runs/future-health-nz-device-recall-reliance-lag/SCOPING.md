# Scoping: access and format probes (2026-12-05, before the plan)

Only access and format were checked here. No New Zealand record was compared with any overseas record, no candidate
pair was generated, and no lag was computed.

## Sources reached

| Source | How | What came back |
|---|---|---|
| Medsafe Online Recalls Database (MORD) | One POST to `RecallSearch.asp` (optType=Device, 1 Jul 2012 to 5 Dec 2026) | 905,882-byte list: "Number of product recall actions: 5642" (product rows), 4,515 unique `RecallDetail.asp?ID=` actions. The scout saw 5,639 on 2026-12-02 |
| MORD detail pages | `code/crawl_mord.py`: one stream, at least 1 s between requests, generic user agent, 3-hour cap | Each page carries type of product, Medsafe reference, then per product: brand, model, affected lots, software version, recalling organisation, contact, manufacturer; then issue, recall action type, recall action, level, date commenced. Field layout read on one page (a 2013 laboratory reagent action) |
| TGA DRAC | Playwright (impact venv), `code/extract_tga.py`: one browser session, product type Medical Device, one Excel export per calendar month, Jul 2012 to Nov 2026 | 13 columns: TGA Action ID, type of product, product name/description, ARTG number, UDI, action type, action level, hazard classification, reason, instructions, action commencement date, responsible entity, contact |
| openFDA device recall | Bulk zip (290,886,940 bytes) | 59,937 product records in 22,809 events (`res_event_number`); `event_date_initiated` on every record; `distribution_pattern`, `root_cause_description`, `openfda.medical_specialty_description` |
| openFDA device enforcement | Bulk zip (96,228,839 bytes) | 40,665 records with `classification` (Class I/II/III), joinable on `recall_number` = `product_res_number` |
| Health Canada recalls open data | `HCRSAMOpenData.csv` (10,773,496 bytes) | 6,766 medical-device rows. The only date is **Last updated** (posting or later edit), not a recall start date |
| Pharmac Hospital Medical Devices schedule | xlsx, effective 1 December 2026 (19,559,771 bytes) | SupplierName, BrandName, SupplierProductCode, GTIN, category columns |

Medsafe device actions by list year (the list's date column): 2012 171, 2013 349, 2014 328, 2015 369, 2016 328,
2017 317, 2018 268, 2019 304, 2020 299, 2021 291, 2022 268, 2023 272, 2024 333, 2025 314, 2026 304. So the planned
primary window 2016-2025 holds about 2,994 actions and the pilot window 2012-2015 about 1,217.

## TGA extraction: what went wrong first

1. **The date filter.** The first version set only the hidden `*-month-text` and `*-day-text` inputs. The server
   reads the visible year box with the month and day selects, so month and day stayed at their defaults. A file named
   for May 2013 held July to December 2013 (282 rows); it was moved to `data/raw/tga_bad/` and is not used. The month
   options are rebuilt only on the year box's `keyup`, so the extractor now sets the year, fires `keyup`, then picks
   month and day in the selects, and asserts all six values before searching.
2. **The disclaimer.** If the accept button is clicked before its handler is bound, the modal overlay never closes
   and blocks the Search button. The extractor waits, clicks, and if the overlay is still up closes it through the
   page's own code and records the acceptance the way the page does.
3. **Check.** One month (May 2013) was then exported: 73 rows, every parsed date between 1 and 31 May 2013, 10 rows
   with a blank or unparseable date. Only the date range and the column names were looked at.

## Consequences for the plan

- Health Canada's open file has no start date, so it cannot give a lag. It is left out of the lag statistics (a
  change from the scouted hypothesis, made before any linkage).
- FDA's `distribution_pattern` sometimes names New Zealand. That allows a sharper coverage check than brand-level
  Pharmac listing.
- The TGA export dates, IDs (which contain the year) and file names (named by month) all carry time and must be
  kept away from the matcher and from labellers (plan section 4).

## TGA extraction log (added 2026-12-05, after the full extraction)

The full extraction wrote all 173 monthly files (Jul 2012 to Nov 2026), one about every 10 seconds, but its log
reported 86 months as failed with 30-second timeouts. The two cannot both come from one session. A second extractor
session was running at the same time, probably the first launch (11:44), whose browser process outlived the `timeout`
wrapper I stopped; it no longer runs. The files were therefore checked by content: 8,729 rows, every one dated inside
its file's month, none undated, ten footer rows per file, and no action ID in two files. G2 counts TGA months from
this content check (`results/tables/tga_month_checks.json`), not from the extractor's log.
