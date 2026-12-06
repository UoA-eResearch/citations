# Scoping: Island Climate Update outlook verification (before the plan)

Lead: `blue-pacific-icu-outlook-proper-score-verification`. Started 2026-12-07 07:30 NZDT.

**Nothing in this file used precipitation (truth) data.** Only the ICU forecast archive, Natural Earth polygons and
the literature were read. No GPCP, CMAP, CHIRP or NMME file was downloaded before the plan was committed.

## Why this lead, now

- **Ranking.** It ties top of the Signature Research Area queue at +1 (value 5, cost 4) with three others.
- **Rebuttal-fidelity lead re-scored.** At its lead check, `trust-rebuttal-claim-fidelity` dropped to value 4: Chen
  & Gurevych (2026, arXiv 2603.00003) already measured unfulfilled rebuttal commitments at two computer-science
  conferences.
- **Slopsquatting can't fit.** `frontier-slopsquatting-registration-audit` needs 2-3 A100-days that cannot finish
  before the VM ends on 2026-12-09.
- **This lead can.** Its only GPU need (transcribing image tables) fits before the A100 goes, and everything else is
  open data on CPU.

## Novelty re-check (2026-12-07)

- Searched OpenAlex and the web for proper-score (RPS/RPSS) verification of ICU outlooks as issued. Nothing newer
  than the sources in the lead's `gap` turned up:
  - NIWA's in-house hit-rate reviews (ICU 33, June 2003; ICU 68, May 2006);
  - PICASO (Sci Rep 2022), which uses HSS and LEPS on hindcasts;
  - a PICOF-17 hindcast skill summary (SPREP, 2025).
- The gap holds.

## The archive

- **Index.** `https://niwa.co.nz/climate-and-weather/island-climate-update?page=0..12` gives 1,155 URLs: 299 issue
  pages, numbers 14 to 314, with 228 and 229 absent. That covers 2001-11 (issue 14) to 2026-12 (issue 314).
- **Crawl.** Polite (one request at a time, 1.5 s apart, UA "research-lab (open-data study)"). Every file is
  SHA-256 hashed into `data/archive/MANIFEST.tsv`, by `code/crawl.py`, started 07:31.
- **Formats seen in probes.** The full census is in `results/tables/format_census.json`, from `code/parse_outlooks.py`.

  | Era (probe) | Format |
  |---|---|
  | Issue 100, Jan 2009 | HTML sub-page `three-month-outlook`: a text table of 20 groups, "group \| 20:30:50 (Above) \| confidence", in below:normal:above order. The SST outlook is a separate table and is ignored |
  | Issue 190, Jul 2016 | One PDF. The table is text ("Rainfall outlook table for July - September 2016"): 22 groups, three integer columns, label, confidence |
  | Issue 218, Nov 2018 | The PDF table heading is text, but the rows are an embedded image (2052 x 1021 px). Rendered at 200 dpi (`pdftoppm`) it is clearly legible: 29 groups, with names such as "Central Kiribati (Phoenix)" and "N. Marianas". The agent viewed this one page while scoping |
  | Issue 250, Jul 2021 | PDF text table with 29 groups. pdftotext inserts stray spaces ("Pa pua New Guinea") and drops the "ti" ligature ("KiribaK") in some issues, so group names are matched on letters only |
  | Issue 314, Dec 2026 | An 8-page bulletin from a 10-model ensemble (Copernicus) verified against MSWEP. It has maps of the decile band and of P(rainfall < 25th percentile), but **no island-group tercile table**. The tercile record therefore ends where the table stops (census) |

- **Census (all 299 issues, `results/tables/format_census.json`).** Tables exist from issue 14 (November 2001) to
  issue 264 (September 2022); from issue 265 (October 2022) the bulletin has maps only.

  | Issues | Years | Table format | Issues with a table |
  |---|---|---|---|
  | 14-58, 107-189 | 2001-2005, 2009-2016 | PDF text, rows like "Tonga 20:30:50 (Above) Moderate" | 103 parsed; 15, 16 transcribed (prose beside the table broke the parse); 177, 178 transcribed (table drawn as vector shapes) |
  | 23-24, 36, 43, 59-106 | 2002-2009 | HTML table on the issue's outlook page | 52 |
  | 190-264 | 2016-2022 | PDF, three integer columns: text in 44 issues, an embedded image in 28 | 72 |
  | 265-314 | 2022-2026 | maps only | 0 |

  - **No table in 18 issues before 265:** 48, 112 and 154 (no PDF, and no table on the HTML page); 119-132 (PDFs no
    longer on the server, and the migrated HTML pages lost their tables); 211 (no PDF).
  - **Model wording.** The table note changes at issue 107 (August 2009), from "derived from the interpretation of
    several global climate models" to "derived from the averages of several global climate models".
  - **Conflicting seasons.** In four issues (24, 72, 226, 258) the table heading names an earlier season than the
    outlook text and file name. The plan scores M to M+2 throughout and drops them in S11.
- **"Climatology" rows.** In January 2009 the groups given near-equal odds and labelled "(Climatology)" are those
  for which the text says "No precipitation guidance is offered". The plan must say how such rows are scored.
- **Target season.** Issue month M gives the outlook for months M to M+2: issue 100 (January 2009) is for
  January-March 2009, and issue 190 (July 2016) for July-September 2016. Bulletins are "prepared before the end of
  each month" (issue 314, page 8), so an issue dated M was written during month M-1.

## Geometry

- `code/geometry.py` lists 108 inhabited-island or town points for 29 canonical groups, plus three composites used
  by early tables:
  - Vanuatu = North + South;
  - Kiribati (Western) = Gilbert Islands;
  - Kiribati (Eastern) = Line Islands only. The Nov 2018 table lists "Kiribati (Eastern)" beside a separate
    "Central Kiribati (Phoenix)".
- `code/check_geometry.py` checks each point against Natural Earth 10m admin-0 map subunits (SHA-256 76896018...).
  Atolls missing from that layer are checked against the minor-islands layer instead.
- All 108 points pass. Rimatara (Austral Islands) appears in neither layer and was dropped.

## Transcription capacity

- The lab's vLLM container serves `nemotron_3_nano_omni`, a multimodal model, which can take one transcription pass
  over image tables without a model swap.
- A second, blind pass and adjudication are needed (plan section 2).
- `tesseract` is not installed.
