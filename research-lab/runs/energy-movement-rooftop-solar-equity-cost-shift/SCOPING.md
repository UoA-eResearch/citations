# Scoping: who has rooftop solar in New Zealand, and who pays for it

Written 2026-12-06 (NZDT) before plan.md. These are the lead check, the data access and the decisions that shape the
plan. Nothing here looks at solar counts against deprivation or at a network's variable charges.

## 1. Lead check

**Novelty.** Searches (OpenAlex, web, 2026-12-06):
- **International work on income and solar adoption is extensive.** Examples: O'Shaughnessy et al. 2020, Nature
  Energy; Darghouth et al. 2022, ERL; the systematic review by Konzen, Best and de Castro 2024, ERSS. It sits in
  `lit_for` and `lit_against` as before.
- **RNZ (Kate Newton, 9 August 2026, republished by the ODT) analysed Electricity Authority solar data by suburb.**
  - Wānaka and Pāpāmoa Beach lead; about 4% of homes nationally have solar.
  - "RNZ's analysis showed homeownership, rather than household income, was a stronger driver of uptake."
  - That is journalism with no published method, no deprivation index, no count model and no cost-shift estimate.
  - It is the closest prior art for H1, and S4 below tests its claim directly. It is added to `lit_against`.
- **Newsroom (26 January 2026) ranked regions by uptake.** The Waikato Regional Council technical report
  TR2026/09 links price-to-income ratios to lower uptake at district scale. Neither works at SA2 level or with NZDep.
- **No NZ cost-shift estimate after the 2017 Concept Consulting figure was found.**
  - The Electricity Authority's distributed-generation pricing papers, and the 2A rebate in force since 1 April
    2026, discuss cross-subsidy in words.
  - An MBIE briefing (REQ-0031054, 25 June 2026) models high rooftop-solar and battery uptake and its bill effects.
    The MBIE site refused a scripted download, so it is **unread**, recorded as possible prior art for H2.
- **Verdict: the gap holds.** No published NZ small-area deprivation gradient was found, and no post-LFC cost-shift
  figure. H1's value is incremental, as the critic said; H2 and S4 are the new parts.

**The lead's factual claims, checked (G6 candidates):**
- **Solar files.** Both files are live:
  - street file 4,375,221 bytes, last modified 2026-12-04 19:09 UTC, 81,024 data rows;
  - columns `StatisticalArea2Code, StatisticalArea2Name, PhysicalAddressStreet, MarketSegment, ICPs,
    GenerationCapacityKilowattsAvg, GenerationCapacityKilowattsSum`;
  - "3 or less" in `ICPs` with the sum blank, as the lead said.
- **Region totals.** The region file has four region types: NZ, ISLAND, REG_COUNCIL and NWK_REPORTING_REGION
  (40 network reporting regions). The NZ residential line reads 89,366 ICPs, average 6.1 kW.
- **NZDep2023 via Wayback.** Both files were fetched, one request at a time:
  - the SA2 file has 2,321 SA2 rows: code, name, weighted-average decile and score, and SA3;
  - the SA1 file has 32,523 SA1 rows with `URPopnSA1_2023` and SA2, SA3, TA, regional council and TALB codes.
- **SA2 2023 boundaries.** 2,395 features (ArcGIS count), fetched in two pages in NZTM.
- **ComCom inputs.**
  - The EDB information-disclosure parquet (2,701,173 rows) has Schedule 8 for all 29 EDBs in every disclosure
    year 2019-2026. **DY2026 (April 2025 - March 2026) is now available**, which the lead (written for DY2025) did
    not know.
  - The zone-substation geopackage has a `substation_polygon` layer: 933 polygons for **27 EDBs**. Nelson
    Electricity and Scanpower are missing, and some geometries are invalid (a union raised a GEOS topology error).
- **PVGIS.** Auckland gives 1,420.11 kWh/kWp (25°, north, 14% loss, PVGIS-ERA5, horizon on), as the lead said.

**Feasibility.** All inputs are open and key-free. CPU only. The run needs a uv-built venv (python -m venv here has
no pip).

## 2. A find that changes the design: key-free census tables by SA2

The lead said tenure could not be separated from NZDep without the paid Aotearoa Data Explorer key. But Stats NZ's
open ArcGIS organisation (`services2.arcgis.com/vKb0s8tBIA3bdocZ`) serves 2023 Census totals by SA2:
- `2023_Census_home_ownership_by_SA2_MAPBUILD`: tenure of household for 2023 (owned or in a family trust, not owned,
  not elsewhere included, total, total stated), in fields VAR_1_17 to VAR_1_21;
- `2023_Census_totals_by_topic_for_households_by_SA2`: households in occupied private dwellings, 2023, VAR_4_3;
- `2023_Census_totals_by_topic_for_dwellings_by_SA2`: occupied dwellings by dwelling type, 2023 (private, separate
  house, joined, other private, non-private, total), VAR_3_80 to VAR_3_89;
- `UR2023`: urban rural 2023 polygons with the IUR2023 indicator.

So the plan can:
- use households, not people, as the exposure (solar is one system per home);
- test RNZ's claim that tenure matters more than income, here as tenure beside deprivation.

## 3. Design decisions taken here (and why)

1. **H1 uses territorial-authority fixed effects and clusters, not network ones.**
   - The ComCom polygons miss two EDBs and need geometry repair.
   - SA2s nest in TAs through the NZDep SA1 file, with no geometry needed.
   - TAs are finer than networks, so they absorb climate, tariff and local-market differences.
   - They give about 66 clusters instead of 29.
2. **H2 uses the EA's exact network-region totals.**
   - The region file gives unsuppressed residential solar ICPs and kW for 40 network reporting regions. These map
     to the 29 ComCom EDBs by name, with Frankton (Lakelands) under OtagoNet's Lakeland network.
   - So H2 does not depend on street suppression.
   - The polygons are used only to weight PVGIS yields by EDB. Nelson Electricity takes the Nelson City TA's SA2s,
     and Scanpower takes Tararua District's.
3. **Rates come from DY2026, the latest disclosure.** DY2025 is a secondary analysis. DY2022 (April 2021 - March
   2022, the last year before the low-fixed-charge phase-out began on 1 April 2022) gives the LFC contrast.
4. **Residential tariff groups are labelled per EDB in Schedule 8,** e.g. "Residential - ARHLC", "Domestic -
   DOMSTD", "Residential/Small Commercial - Small", "Residential and Commercial - RLC", Electra's "All - F",
   OtagoNet's "Low user - 7 & 8". The plan fixes a classifier for them and pilots it on DY2021 only.
5. **The critic suggested replacing PVGIS with the measured GWh per MW from
   `energy-nz-embedded-solar-edb-demand`.** That study's estimate was −2.33 GWh per MW (−7.06 to +5.54), too wide
   to use. PVGIS stays, with a ×0.85 orientation sensitivity.

## 4. What had been seen before plan.md

- **Solar files:** headers and the first two street rows (North Cape, "3 or less"); the region types and the NZ
  totals (89,366 residential ICPs, 6.1 kW average; business 8,884).
- **NZDep and census:** NZDep column names and row counts; census field names and aliases. No SA2 values were
  inspected.
- **Schedule 8:** the residential tariff-group labels of DY2025 for each EDB and the disclosure-year coverage. No
  revenue or quantity values were inspected.
- **Geography:** the polygon counts per EDB; one PVGIS value (Auckland).
- **Never looked at:** no join of solar counts with NZDep, tenure or households, and no network's rates or ICP
  counts.
