# Deviations from plan.md

## D1 (2026-12-05 14:36 NZDT; before any demand value was read; from field names and row counts only)

1. **Boundary-change flag.** The plan's "9e total ICP count" does not exist as one field. 9e "Connections total"
   counts new connections in the year, and Schedule 8 splits ICPs by price component. The flag instead uses a
   year-on-year change of more than 25% in 9e(ii) "Total energy delivered to ICPs". This is an energy value, used
   only as a structural flag.
2. **Which 9e row.** 9e repeats maximum coincident system demand for sub-networks of some EDBs (for example
   Aurora: All, Dunedin, Central Otago). The `network = 'All'` row is used. If an EDB-year has no 'All' row but
   exactly one row, that row is used. Otherwise the year is ambiguous and dropped (counted).
3. **The prospective freeze (S8) cannot include 2025-26 substations.** Those vintages use the 2024 targeted-review
   fields, which have no "utilisation +5 years", so no implied +5-year peak can be formed. S8 freezes 12c for
   2022-2026 and the 12b implied peaks for 2022-2024 only.
4. **Synthetic check** (`code/synthetic_checks.py`). The EDB-clustered bootstrap covers the true pooled median in
   92.7% of 300 worlds, and the true difference of medians in 93% of 200. That is slightly below nominal with 29
   clusters, so read the CIs as slightly narrow.
5. **Duplicated 12b rows.** Where a substation field repeats within an EDB-vintage, the first row is kept and the
   rest are counted.
6. **Names that collide after normalisation** within an EDB-vintage are treated as ambiguous and left unmatched
   (counted).
7. **Environment.** pyproj was added for converting the substation layer from NZTM to WGS84 (S5 centroids). The
   venv was built with `uv`.
