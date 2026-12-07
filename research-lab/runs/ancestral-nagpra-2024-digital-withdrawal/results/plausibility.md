# Plausibility gate (G3): NAGPRA digital withdrawal

Filled in after the confirmatory run and before report.md. Every number comes from `results/tables/*.json` or
`strata.tsv`. Identifiers are given only as sha256 prefixes (plan section 8).

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | if not: what was found |
|---|---|---|---|---|
| DPLA records per export | 44,601,080 (2022-04) to 52,955,265 (2025-04) | about 49 million a month (plan 2.1, from the bucket listing) | Yes | |
| Eligible strata in window T | 21 (20 DPLA + MIA) | the pilot third of 2022-01 gave 15 with at least 10 A and 10 B, Smithsonian units included (D1) | Yes | |
| Withdrawn or image lost (Y), window T | A 22 of 12,374 (0.18%); B 11 of 3,403 (0.32%) | no prior estimate; stable museum records should change rarely over six months | Yes, low | 31 of the 33 events are one stratum (row below) |
| One DPLA stratum with events in T | University of Illinois Urbana-Champaign Library: A 20 of 22, B 11 of 12 | a provider-wide re-ingest would also look like this | Checked | Not a re-ingest: the provider kept 18,471 of its 20,013 records under the same ids (its name lost "at"); none of the 31 records reappears in the hub with the same title and identifier (one A matches on title alone). The subset of Indigenous objects was removed in both classes alike |
| Y in placebo window P2 | A 27 of 12,359 (0.22%); B 0 of 3,427 | similar to P1 (A 1 of 7,536; B 0) | Partly | 15 of the 27 are History Colorado (S8 leave-out: 12 left); P2 lifts the placebo mean (RD_P2 0.34 points), which pulls DDD below zero |
| S6, window L | A 47 of 7,900; B 2 of 3,029 | | Checked | 24 of the A events are one stratum (the Children's Museum of Indianapolis, 24 of 47 A, 0 of 32 B), 18 are MIA in March 2025 (D4) |
| First version of E4 (cumulative 2023-10 to 2025-04) | A 47%, B 20% gone | far above every window's rate | **No** | Four strata re-ingested (99.5 to 100% of all their records changed id); with the plan's whole-collection rule: A 0.11%, B 0.06% (D4). Only the corrected version is reported |
| MIA, April 2025 | image lost: A 191 of 1,867, B 168 of 1,257 in one month | other months 0 to 18 | Checked | Collection-wide (both classes, about 10% and 13%); outside every confirmatory window |
| Met S3: public domain withdrawn | A 65 of 494 (13.2%); B 3 of 5,665 (0.05%); placebo A 1 of 423, B 3 of 5,570 | a change specific to A would show here if the Met reacted digitally | Yes | Re-read independently from the raw CSVs: 65 (T5) |
| Met S5 positive control: gallery number cleared | A 55 of 105 (52%); B 7 of 71 (10%) | a physical reaction would show here | Yes | The placebo files have no gallery numbers, so there is no placebo contrast |
| MIA S5 positive control: off view | T: A 9 of 83, B 4 of 52; P2: A 26 of 81, B 5 of 38 | | Weak | No A-specific change in T at MIA; the larger A share is in the placebo window P2 |
| G7 class B precision | 0.631 (101 of 160) | the plan's guard needs 0.80 | **No** | Regional Oceania terms alone 0 of 25, Latin American place alone 0 of 11; 34 of the 59 errors in one stratum (National Archives Still Pictures). Guard (b) holds, H1 Inconclusive (D3) |
| Synthetic check: 95% coverage of DDD | 0.887 to 0.930 across six scenarios (300 replicates, 500 bootstrap draws, the 23 t0 stratum sizes of window T) | 0.95 | Slightly low | The stratum-cluster interval runs a little narrow with about 20 strata; bias under 0.001 points |

## 2. Units traced end to end (`code/hand_traces.py` -> `results/tables/hand_traces.json`; T6 added after the results)

| unit | raw input | intermediate values | output used in the analysis | matches the pipeline? |
|---|---|---|---|---|
| T1: the UIUC stratum, window T | slim tables of 2023-10 and 2024-04, read with pyarrow (not DuckDB) | 22 A, 12 B object records at t0; ids joined across all t1 strata | nA 22, yA 20, nB 12, yB 11 | Yes (after D5 item 3: a first version joined within the stratum only and counted 3 renamed-provider records as lost images) |
| T2: three withdrawn A records of that stratum (seed 20261208) | raw sparse parquet `doc.id` of the 2023-10 and 2024-04 exports | sha256 prefixes 27ef1814bd5a, f57b91fac6bd, d0bf2b0748d9 | present in 2023-10, absent in 2024-04 | Yes, all three |
| T3: Mantel-Haenszel RD and DDD | `strata.tsv`, eligible rows | RD_T 0.000349, RD_P1 0.000145, RD_P2 0.003398 by plain loops | DDD −0.001423 | Yes, to 1e-12 |
| T4: MIA's one event in window T | object JSON at the 2023-10-01 and 2024-04-01 boundary commits (sha256 prefix 5f83911a31e8) | t0: 2,427 bytes, image "valid", rights "Public Domain"; t1: the file is still in the tree but empty (0 bytes) | counted as withdrawn (W) | Yes: `mia_walk.py` reads an empty file as not present |
| T5: Met public-domain flips, class A | the two raw `MetObjects.csv` versions, read with the csv module | 65 A flips; three sampled (seed 20261208) read True -> False | 65 | Yes |
| T6: UIUC provider continuity (added after the results) | the 2023-10 and 2024-04 slim tables, read with pyarrow | 20,013 records of all types at t0; 18,471 keep their id at t1; the 31 withdrawn A and B object records against new ids in the same hub | 1 matches a new record on normalised title alone, 0 on title and identifier | Backs the "not a re-ingest" reading above |

## 3. Invariants asserted in code

| invariant | where asserted (file:line) | holds? |
|---|---|---|
| every extracted row group adds up to the parquet metadata row count | `code/extract_dpla.py:168` | Yes: 290,937,036 records over six exports, none dropped (coverage.json) |
| the t0-t1 join neither duplicates nor drops records | `code/analyse.py:47` | Yes, every window and secondary |
| the frozen lexicon is the one used | `lexicon_sha256` in each `_summary.json` | Yes: 1ce154a1... in all six exports |
| labeller files cover the sample exactly; classes in A/B/C/O; every disagreement adjudicated | `code/validation.py:143-184` | Yes: 500 items, 10 adjudicated |
| no NaN reaches a primary statistic | `ci95.*_n_finite` in analysis.json | Yes: 2,000 of 2,000 bootstrap draws finite for DDD, RD_T, RR_T, RD_P |
| fetched byte ranges are complete | `code/fetch_dpla.py:89` and per-range length checks, re-fetch spot checks, `manifest.json` | Yes: 27 of 27 part files complete |
