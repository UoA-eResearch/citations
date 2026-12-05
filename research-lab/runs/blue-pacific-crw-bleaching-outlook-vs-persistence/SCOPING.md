# Scoping: NOAA Coral Reef Watch Four-Month Outlook against a persistence-plus-ENSO baseline

Done 2026-12-06 02:55-03:20 NZDT, before `plan.md`. Only directory listings, file metadata, one secondary-sample
outlook file's structure, one station file's header and the station polygon file were opened. No outlook value at any
Pacific station and no station value inside any primary-sample window was looked at.

## Lead check

**Novelty (OpenAlex, 2026-12-06).** Searches for 2019-2026 verifications of the CRW Four-Month Outlook (keyword and
semantic), plus the 61 works since 2023 that cite Liu et al. (2018), found no proper-score or reference-forecast
verification of the operational outlook. The nearest works:
- Doi et al. (2025, Sci. Rep. 10.1038/s41598-025-27161-z) hindcast DHW skill of a JAMSTEC 108-member system
  (Pacific / East China Sea), a different forecast system scored as a hindcast;
- Galochkina et al. (2026, Commun. Earth Environ. 10.1038/s43247-026-03438-7) build a climate-mode early predictor
  for Curaçao;
- Arcodia et al. (2025, Environ. Res. Commun. 10.1088/2515-7620/ae2570) build an XGBoost onset forecast for three
  Florida sites, scored against their own baselines;
- Spillman & Smith (2021, Front. Mar. Sci.) describe the Bureau of Meteorology's ACCESS-S1 thermal-stress outlooks
  for Australia.

None scores the CRW outlook as issued against a persistence-plus-ENSO baseline at Pacific island reefs. Novelty
holds. These go into `lit_against` / prior art.

**Feasibility.** All sources answered single requests (outlook archive, virtual-station text files, station polygon
GeoJSON, CPC RONI). No account is needed. Everything is CPU-only, and every input can be downloaded again after the
lab VM ends on 2026-12-09.

## Facts checked (G6 lead check) and corrections to the lead

1. **Archive layout.** `.../crw/data/outlook/v5/nc/v1/outlook/<year>/`, ten files per weekly issue
   (`cfsv2_outlook-<010..100>perc_4mon-and-wkly_v5_icwk<YYYYMMDD>_for_<...>.nc`), 0.39-0.42 MB each, 0.5 degree
   global grid. 2011 has 26 issues; 2012-2025 have 52-53 a year; 2026 has 47 to date (last listing 2026-12-01).
2. **The archive is not "as issued" before late April 2019 (correction).** Server Last-Modified times show every
   file for 2011 to mid-2019 was written in July-August 2019. The upload lag (Last-Modified minus initial-condition
   Sunday) is 225 to 2,921 days for 2011-2018 files. From the issue with initial condition 2019-04-28 onward, the lag
   is 2 days (at most 8). The 2011 file opened carries `date_issued = 2019-07-02`. The lead's primary sample ("as
   issued", January 2018 onward) is therefore moved to issues from 2019-04-28. Earlier files are a reprocessed
   secondary sample.
3. **What a file holds.** Variables `CRW_BAA_FourMonth` (composite) and `CRW_BAA_Week_01..20`, int8 alert levels
   0-4 (0 no stress, 1 watch, 2 warning, 3 Alert Level 1, 4 Alert Level 2 or higher), "at p% probability" (the level
   reached with at least that probability), plus `surface_flag`. The four-month window is given by the global
   attributes `start_time` / `stop_time` (in the 2011 file: 2011-07-11 to 2011-10-31, i.e. 112 days starting 8 days
   after the initial-condition Sunday 2011-07-03). Week 1 is the week after the initial-condition week and is not
   in the composite. 112 ensemble members per week (2011 file).
4. **Probability maps.** The archive has no separate probability product; `image_plain/` holds GIF maps of the same
   ten percentile layers. The lead's check of reconstructed probabilities against CRW probability maps is not
   possible from the archive. It is replaced by the internal monotonicity check in the plan.
5. **Virtual stations (correction).** CRW's Regional Virtual Stations v3 number 214 worldwide
   (`/product/vs/data.php`), with polygons in `/product/vs_v3/vs_polygons.json` (428 features, 5.8 MB). CRW's own
   Pacific island regions hold 37 stations: Melanesia 8, Micronesia 9, Polynesia 17 (two of them Hawaiian, plus
   Easter Island) and US Pacific Remote Islands 3. The lead's "50 or more Pacific island stations" cannot be met. The
   study uses the 35 non-Hawaiian stations, with Hawai'i as a separate stratum (as the lead planned). (A first count
   from a longitude-latitude box gave 39/37; the region field is the rule.)
6. **Station files.** `/product/vs/data/<station>.txt`: a header (name, polygon middle lon/lat, averaged MMM,
   monthly means, first valid DHW/BAA dates) and daily rows from 1985-01-01: `YYYY MM DD SST_MIN SST_MAX SST@90th_HS
   SSTA@90th_HS 90th_HS>0 DHW_from_90th_HS>1 BAA_7day_max`. Station DHW and alert level come from the 90th
   percentile HotSpot over the polygon's 5 km pixels. `BAA_7day_max` codes: 0 no stress, 1 watch, 2 warning, 3-7
   Alert Levels 1-5 (from `/product/vs/description.php`).
7. **RONI.** `RONI.ascii.txt` has rows `SEAS YR ANOM` from DJF 1950 to SON 2026.

## What was seen

- Directory listings and Last-Modified times for 2011, 2017-2026.
- The structure and attributes of one 2011 50% file (secondary sample). No values were printed.
- The Fiji station header and its first 13 daily rows (January 1985).
- `vs_polygons.json`: station names, polygons and each station's current status on 2026-12-03. I printed only the
  first feature (Aruba, Curaçao and Bonaire, DHW 5.2, Alert Level 1), not any Pacific station's status.
- The last three RONI values: JAS 2026 1.69, ASO 2026 2.01, SON 2026 2.15 (a strong El Niño under way).
