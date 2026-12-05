# Scoping (2026-12-05, before plan.md)

- **Novelty.**
  - A web search, an extended web search and an OpenAlex search found no ex-post accuracy check of NZ EDB peak
    demand forecasts.
  - AMPs mention, qualitatively, peaks below forecast: Top Energy 2024, and Powerco's short-term decline in 2025.
  - The Commission's 2023 AMP review and NZIER's 2024 report for MEUG do not score realised accuracy (per the lead).
- **Data.** `EDB_ID_Full_2026-09-01.parquet` (14.9 MB, 2,701,173 rows) and the data dictionary download openly.
  - Schedule 12c(ii) holds maximum coincident system demand forecasts for horizons 0-5, vintages 2013-2026, 29 EDBs.
  - 9e(ii) holds realised maximum coincident system demand for disclosure years 2013-2026.
  - 12b(i) holds zone-substation current peak load, firm capacity and utilisation (current and +5 years) for
    2013-2024. The 2024 targeted review renamed and extended the fields for 2025-2026.
  - Only field names, counts and year ranges were read.
- **Definitions.** Two consolidated versions of the ID determination were downloaded: 9 December 2021 and
  13 August 2026. See plan.md "What had been seen".
