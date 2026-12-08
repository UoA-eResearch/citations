# Deviations from plan.md

Each entry has an NZ timestamp taken from `date` and says whether it came before or after the results it touches.

## D1 (2026-12-06 08:06 NZDT, before any deciding data: no DY2025 or DY2022 values read, no solar-covariate join)

Building the Schedule 8 parser showed that the ComCom parquet has **no price-component detail for DY2026**. For
DY2026 it holds only group-level totals (energy delivered, average ICPs, and total, distribution and transmission
revenue). So a variable rate cannot be computed for DY2026. The templates also differ by year:
- DY2018-2023 use EDB-defined component names with a billing unit after "|" (e.g. "Variable Energy|MWh", "Fixed|Days");
- DY2025 uses the standard component labels for all 29 EDBs: "Distribution billed quantity|<component - $/unit>"
  and "Total line charge revenue (distribution and transmission)|<component>";
- DY2024 is mixed. Only The Lines Company used the DY2025-style labels.

Changes, all before any deciding value was read:
1. **H2's rates and N_e come from DY2025** (April 2024 - March 2025), the latest year with component detail and the
   lead's original choice. Every plan reference to DY2026 for r_e and N_e now means DY2025. Under S6, "DY2025 rates"
   is dropped (it is now primary). In its place, S6 reports C_e with each EDB's DY2025 rate scaled by the change in
   residential total line-charge revenue per kWh from DY2025 to DY2026. This is an upper-side check: revenue per kWh
   includes fixed charges, whose share rose with the phase-out.
2. **Parser rules, by template.**
   - DY2025-style: quantities are rows "Distribution billed quantity|<component>" exactly (no suffix such as
     "_TLC Discount", whose rows re-list kWh already billed). Revenue is every "Total line charge revenue
     (distribution and transmission)…|<component>" row, including suffixed discount rows, which lower the effective
     rate. Distribution-only revenue uses "Distribution line charge revenue…|<component>". A component is variable
     if its text contains "/kWh" and does not match export|inject|generat|credit|rebate.
   - Old template (DY2022 for S7; DY2021 pilot): quantity and revenue rows are matched on the component name before
     "|". A component is variable if its quantity unit is kWh or MWh (MWh × 1000), with the same exclusion words.
     Component revenue is taken as total line-charge revenue. Distribution-only revenue scales it by the group's
     distribution share of total revenue.
3. **The pilot covers DY2021 (old template, all 29 EDBs) and The Lines Company's DY2024 filing** (the only
   non-deciding year in the DY2025 template).
   - Added check: in each EDB, the sum of component revenue over residential groups lies within 5% of those
     groups' "Total line charge revenue in disclosure year", in at least 25 of 29 EDBs (DY2021) and in The Lines
     Company (DY2024).
   - The plan's other pilot checks are unchanged.

## D2 (2026-12-06 08:14 NZDT, before any deciding data: the same state as D1; pilot years only)

The first pilot run failed four of the pilot checks: residential groups were missing in two EDBs, several rates
were 0 or far out of range, national residential ICPs came to 2.9 million, and The Lines Company's DY2024
revenue did not reconcile. Each cause was found in the pilot years (DY2021, TLC DY2024) and fixed, as below. After
the fixes every pilot check passes: residential groups in all 29 EDBs, all rates in [0.01, 0.30] $/kWh, national
residential ICPs 1.997 million, revenue within 5% in 29 of 29 EDBs, and TLC DY2024 within 5%
(`results/tables/pilot_checks.json`, `pilot_s8_dy2021_dy2024.csv`).

1. **Network-total rows only.** Five EDBs (Aurora, OtagoNet, Powerco, Unison, Vector) also report each
   sub-network; the parquet's `network` column marks them. Only rows with `network == "All"` are used. The latest
   `version` per EDB and year is kept, and exact repeats (same group, description, unit and value) are dropped.
2. **The variable rate is variable revenue over energy delivered,** not over billed kWh quantities. Some old
   filings bill energy under several kWh components (day, night, controlled) and some re-list the same kWh under
   discount rows, so the quantity sum is unreliable. Energy delivered (Schedule 8(i), MWh × 1000) is the
   denominator for all years. This replaces D1 item 2's quantity rules.
3. **Component classification by unit text** (after "|"; for the old template the last "|" field):
   - energy if it contains kWh or MWh;
   - excluded if the unit or the component name matches export|inject|generat|credit|rebate, or (old template, unit
     is a bare number) the name contains "reactive";
   - unclassified if the unit is blank, NA, "$", "$000" or mentions a discount (posted discounts and similar);
   - fixed otherwise (days, ICPs, kVA, connections and so on).
   - Some old filings (e.g. Counties Energy) put the price where the unit belongs ("Anytime|8.95E-2"). Then the
     component is fixed if its name mentions supply, daily, fixed, transformer, demand, capacity, streetlight,
     contract, connection, kVA or lamp, and energy otherwise.
   - Unclassified revenue (mostly negative discounts) is shared between energy and fixed in proportion to their
     revenue, so discounts lower the variable rate in proportion.
4. **Total and distribution-only revenue rows.** DY2025-style filings use "Total line charge revenue (distribution
   and transmission)…" rows where present; otherwise distribution plus transmission rows. Distribution-only uses the
   "Distribution line charge revenue…" rows. Old-template filings use the component rows of Schedule 8(i)/(ii)
   part 2, and distribution-only revenue scales total variable revenue by the groups' distribution share.
5. **Residential groups in older years.** DY2025 labels classify with plan.md's rule. For older years (DY2022
   secondary, DY2021 pilot) a group is residential if its price-category code (after the first " - ", without a
   trailing parenthesis) is one of that EDB's DY2025 residential codes, or its label contains resid, domes or low
   user. Electra's old labels are all "All - <name>"; every one is residential except industrial and lighting groups.

## D3 (2026-12-06 08:25 NZDT, before the deciding run: no solar-covariate join, no DY2025 or DY2022 value read)

**Synthetic check (plan.md section 3) results,** 200 replicates per RR, real SA2 structure
(`results/tables/synthetic_summary.json`, `synthetic_wald.csv`):

| True RR | Midpoint: mean RR (bias) | Lower: bias | Upper: bias | Wald coverage: true counts / midpoint |
|---|---|---|---|---|
| 1.5 | 1.435 (−4.3%) | +4.4% | −9.5% | 0.905 / 0.805 |
| 2.0 | 1.875 (−6.2%) | +8.7% | −14.6% | 0.875 / 0.655 |
| 2.5 | 2.273 (−9.1%) | +10.5% | −19.4% | 0.905 / 0.450 |

- Suppression ("3 or less") pulls the midpoint and upper treatments toward 1 and pushes the lower treatment away from
  1. The true RR lay between the upper and lower estimates in the synthetic replicates. The synthetic data had about
  18,600 suppressed streets per replicate.
- **Rule applied as written:** Wald coverage at RR = 2.0 under the midpoint is 0.655 < 0.93, so H1's primary CI is
  now the TA cluster bootstrap (999 replicates, percentile). Its coverage is being checked on 100 synthetic
  replicates (`synthetic_check.py bootstrap`). The midpoint's bias at RR = 2.0 is −6.2%, under the 10% flag, but
  the report states it beside H1. Bias is not corrected.
- **Change, decided now:** the S1 treatments (lower, upper, calibrated) also get the TA cluster bootstrap (same
  seed, so the resampled TAs match), because the fragile label compares their verdicts with the primary's and should
  compare like with like. S2-S4 and S10 keep TA-clustered Wald intervals; the report says that these undercover
  (0.875-0.905 with true counts).
- A dry run of `analyse.py` on synthetic counts and a fake EDB table (in a scratch copy, B = 20) ran end to end.
  In that example, with a true RR of 2.0, the midpoint estimate was 1.82 with an interval below 2.0 (a false
  Refuted), and the lower treatment gave Supported, so the fragile label applied. This is the failure mode the
  fragile label exists for.

**Operational, no effect on results:** a second PVGIS fetcher runs from the other end of the SA2 list
(`pvgis.py --reverse`), and a final plain run of `pvgis.py` writes the complete `yields.csv` from the saved files.
The synthetic check uses 8 workers (Wald) and 12 (bootstrap), because the VM is shared.

## D4 (2026-12-06 09:13 NZDT, after the deciding build ran, before any H1 or H2 statistic was computed or looked at)

**What happened.** The first `build.py full` (started 2026-12-06 09:04 NZDT) dropped 12,131 of
35,973 residential street rows (26,146 of 41,485 known installations kept) as "SA2 code not in 2023 boundaries". The
EA street file uses **2018** SA2 codes: 2,077 of its 2,081 codes are 2018 codes, and 554 of them were split or renumbered
in 2023. plan.md assumed 2023 codes. The build's printed output was coverage counts and national reconciliations
only; `edb.csv` and `solar_sa2.csv` were written but not opened, and no model was fitted.

**Change.** H1's units become **harmonised SA2 units**: connected components of 2018 and 2023 SA2s whose polygons
overlap by at least 5% of either polygon's area (Stats NZ `Statistical_Area_2_2018`, fetched now from the same open
ArcGIS organisation, and the 2023 layer already held). A street row maps to the unit of its code, whether 2018 or
2023.
- 1,980 units; 1,739 are a single 2023 SA2 (unchanged areas), 241 join two to ten. The H1 analysis set is 1,880
  units with 1.78 million households and 67 TAs (it was 2,269 SA2s).
- Unit covariates come from the 2023 members: sums of households, population, tenure and dwelling counts; the TA
  holding most of the population; the urban-rural class and EDB of the member with most households; household-
  weighted PVGIS yield.
- NZDep for a multi-member unit: the population-weighted mean of the members' NZDep2023 SA2 scores, placed in the
  decile whose lowest 2023 SA2 score it reaches. A single-member unit keeps its own decile.
- H2 is unaffected (it uses the EA region file and 2023 SA2 yields). S8 uses the units.

**Consequences, decided now.**
- The synthetic check (plan section 3) is re-run on the harmonised units, because its rules decide H1's CI method
  and its bias statements must describe the units actually analysed. The first run, on 2023 SA2s, is kept as
  `synthetic_summary_sa2023.json` and `synthetic_wald_sa2023.csv`.
- The bootstrap coverage check that was running on 2023 SA2s (13 of 100 replicates done) was stopped and is re-run on
  the units if the rule again selects the bootstrap. Its partial log is kept (`logs/synthetic_boot_sa2023_stopped.log`).
- The build is re-run with the units; the first build's outputs are overwritten except `coverage.json` stages, which
  record the new counts.

## D5 (2026-12-06 09:26 NZDT, after the second deciding build, before any H2 statistic: no r_e, C_e or count was printed or opened)

The build's G2 reconciliation of DY2025 component revenue against each EDB's residential group totals passed in
only 13 of 29 EDBs, and two EDBs had no usable inputs. The plan barred DY2025 from the pilot, so DY2025's layout was
first seen here. Diagnostics printed group totals, component sums by description prefix, and ratios, never a rate.

**D5a. Energy share from the plain component rows, applied to the group totals.** DY2025's combined
"Total line charge revenue (distribution and transmission)|…" rows are in dollars for some EDBs (Marlborough Lines:
1000 × the group total) and in $000 for others, and are almost absent for The Lines Company (TLC), whose component
rows are all in dollars. "[Discounts]" rows are netted into the group total by some EDBs (positive amounts: Counties,
Network Waitaki, Scanpower, WEL; components less discounts equal the total in each) and are memo items for others
(Northpower, MainPower). D2's classifier shared them pro rata *as added revenue*, which inflated the totals.
- New rule, for every EDB-year in the new template: the energy share = energy ÷ (energy + fixed) component revenue
  over the rows whose label prefix is exactly "Distribution line charge revenue" or "Transmission line charge
  revenue" (D2's classifier; unclassified and excluded rows left out). Every discount or other variant prefix is left
  out, so discounts fall pro rata on energy and fixed charges, as D2 intended.
- Variable revenue = energy share × the residential groups' "Total line charge revenue in disclosure year";
  r_e = that ÷ energy delivered. r_dist uses distribution rows and "Total distribution line charge revenue".
- The share is free of the $ / $000 scale. After D5, plain components equal the group totals within 0.3% in 24
  EDBs, are 1000 × (dollars) in TLC (0.9% off), and in the four discount-netting EDBs differ by exactly their discounts.
- D2's rule stays for the old template (DY2022, S7). The first edb.csv is kept as `data/edb_v1_before_D5.csv`
  (git-ignored, deciding data).

**D5b. Nelson Electricity and Network Tasman.** The EA's "Nelson (Nelson Electricity)" network region has no
residential row (business and all rows "3 or less"), and its "Tasman (Network Tasman)" region holds all of Nelson and
Tasman: 4,150 residential installations against 2,319 + 1,828 = 4,147 for the two councils (kW 26,198 against 26,153).
S and K of the Tasman region are split between the two EDBs in proportion to their residential ICPs N_e (Nelson
Electricity 9,210 of 45,638, a share of 0.20). G2 records both as fallbacks.
- **H2 robustness for this choice, fixed now:** the H2 verdict is also computed with Network Tasman unsplit (all of
  the region) and Nelson Electricity counted first as under $10 and then as not. If the verdict changes, H2 is
  labelled **fragile** in the report.

## D6 (2026-12-06 11:35 NZDT, after the results). A post-result check of one input, no change to any rule

G3 flagged Westpower's C_e ($60.03 at s = 0.40), which is above the range expected before the run. The EA region file
gives Westpower's residential segment 40.5 kW per installation, against 6.1 kW nationally. Large systems are
probably labelled residential. The confirmatory analysis keeps K_e as published, as the plan specifies. The report adds one
labelled post-result line: at 6.1 kW per installation, Westpower's C_e would be $5.66 / $9.05 / $13.57 (s = 0.25 /
0.40 / 0.60). The H2 counts would become 20 and 13 instead of 19 and 12, and the verdict (Refuted) is unchanged.

## D7 (2026-12-07 07:17 NZDT, after the results, before the independent review). Wording only; no verdict changes.

G5 had covered only the title and "In plain terms" (21 rows). This report puts its verdict under a "## Verdict"
heading, which the tool does not treat as a default section. G5 now also covers "Verdict", "Abstract" and "What this
shows, and what it does not" (82 rows).

Every number in those sections was recomputed from `results/tables/`, and all matched:
- s11_edb_table.csv: 12 of 29 EDBs under $10 at s = 0.40 and 19 at 0.25; median $11.84; $1.81 to $60.03; five
  EDBs at $20 or more; $19.8 million, $10.10 per non-solar connection;
- h1_rr.csv: 2.41 (2.08 to 3.02); 2.88, 2.53, 2.19; AIC 15,908 against 15,186;
- s8_incidence.csv: quintile 5 +$1.60, quintile 1 −$9.62;
- coverage.json: 2,395 / 2,269 / 126; 36 of 35,973; 32; 39; 2;
- synthetic_summary_sa2023.json: midpoint −6.2% at RR 2.0.

One sentence was wrong. "Westpower's C_e fell outside" omitted Electricity Invercargill ($1.81, below the $2
floor). `results/plausibility.md` lists both. Reworded.

## D8 (2026-12-08 23:51 NZDT; AFTER the results; from the independent review, Claude Opus 5.5: publish with edits)

The review (`review/review.md`) reproduced H1 from the raw files (RR 2.406) and every r_e, and found four required
fixes. First-version outputs are kept in `data/v1_pre_d8/` (tables, summary.json, figures, report.md).
1. **Network Waitaki's rate (parser).** Its daily fixed charge reads "Daily fixed charge - $/day | Distribution line
   charge revenue after discount". `kind()` treated any unit text containing "discount" as unclassified, so $10.86
   million of fixed revenue fell out of the energy share (1.00). Fix in `code/build.py`: classify a new-template row
   by its component label (before " | "), and read the EDB-defined text only for "Other charge" rows. `build.py full`
   re-run (`logs/build_full_d8.log`): every output file is byte-identical except `edb.csv`, where only Network
   Waitaki changes (r 0.1411 -> 0.0447, r_dist 0.1192 -> 0.0384, r_2026_scaled 0.1723 -> 0.0546). `code/d8_review.py`
   re-runs analyse.py's H2 half unchanged on the corrected table (H1 does not use `edb.csv`, so its two-hour
   bootstrap is not re-run): H2 20 / 13 / 8 EDBs under $10 (was 19 / 12 / 7), still Refuted; median $11.59 (was
   $11.84); national AR $19.7 million, C $10.03; D5b 19 / 12 / 8 and 20 / 13 / 9, not fragile; S6 DY2026 19 / 10 / 7,
   distribution-only 21 / 16 / 8, yield x 0.85 24 / 15 / 9, strict 16 / 11 / 6; S7 ratio 0.895; S9 $138 / $220 / $330;
   energy shares 0.32 to 0.87, median 0.54, above half in 19 of 29. `summary.json`, `s11_edb_table.csv`,
   `s8_incidence.csv` and figure f2 are rewritten.
2. **S8 does not balance.** The preregistered formula collects $16.6 million and credits $22.0 million on a $19.7
   million transfer. Added (post-result) a balanced version, paid and saved each rescaled to AR_e within every EDB:
   Q1 -$6.56, Q2 -$1.66, Q3 +$0.87, Q4 +$2.78, Q5 +$4.16 (calibrated counts -$6.93 to +$4.35). The report gives
   both and leads with the balanced one; the preregistered figures after the Waitaki fix are -$9.62 to +$1.60.
3. **H2's s = 0.25 leg** (post-result, descriptive): 20 of 29; yield x 0.85 24; with D6's Westpower figure (6.13 kW,
   the national mean) added, 25, which the rule would call Inconclusive; a uniform 11.5% cut in every rate with
   Westpower at the mean (30% without) reaches 25; at s = 0.30 and 0.35, 18 and 14. "Not fragile" is now qualified as
   "under the preregistered Tasman check". D6's Westpower figures recomputed at 6.13 kW: $5.68 / $9.09 / $13.64
   (D6 used 6.1 kW: $5.66 / $9.05 / $13.57).
4. **Limits added:** r_e is an all-hours average (time-of-use and controlled-load examples, reviewer's figures), and
   C_e assumes the whole transfer falls on non-solar residential ICPs, so it is an upper figure.
5. **Synthetic check:** the report and D3/D7 quoted the superseded 2023-SA2 run (-6.2%, 65.5%); the harmonised units
   give -6.9% and 0.67 (`synthetic_summary.json`). Neither changes any decision.
6. **Wording:** S4 "agrees with RNZ that ownership matters more than income" -> "consistent with ownership and housing
   type being strongly associated with uptake; S4 has no income variable"; "tenure-only model" -> "model with tenure
   and housing type but no NZDep"; deviation count; the plain-terms suppression sentence; S7 parser caveat
   (reviewer's check); S9 system-size note; coverage gains the harmonised-unit stage; meta description 16 of 29.
   G3 gains two invariants (`results/plausibility.md`). D7's "82 rows" was 83.

## D9 (2026-12-08 23:57 NZDT; AFTER the results; the confirmation pass, Claude Opus 5.5: publish)

The confirmation (`review/confirmation.md`) found every required and recommended item resolved except the
deviation count. It applied the old and new classifiers to all 73,933 Schedule 8(ii) component rows of DY2021, 2022,
2024, 2025 and 2026: among rows that feed a residential energy share only Network Waitaki's daily fixed charge
changes (`review/reviewer_checks/d8_classifier_diff.txt`), and it reproduced every D8 number with its own code.
Report version before D9 kept as `data/report_v2_pre_d9.md`. Edits, consistency only:
1. This entry exists, so the report's "nine deviations" and its D9 references are correct (required).
2. The Review section's confirmation line is filled in.
3. S7's parser caveat now uses the reviewer's re-check after the fix: one rule gives a fall of about 7% (DY2022 /
   DY2025 = 1.073, `s7_parser_postfix.txt`), not 6%.
4. `results/plausibility.md` section 2 labels the first-version national AR ($19.8 million), S9 ($222) and Westpower counts (20 and 13) and gives
   the D8 values.
