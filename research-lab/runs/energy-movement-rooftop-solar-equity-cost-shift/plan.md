# Plan (preregistration): who has rooftop solar in New Zealand, and who pays for it?

Lead `energy-movement-rooftop-solar-equity-cost-shift`. Written 2026-12-06 (NZDT) and committed before any solar
count is joined to deprivation, tenure or households, and before any network's charges or ICP counts are read.
SCOPING.md has the lead check, the data access and the reasons for the design.

## What had been seen before this plan

See SCOPING.md section 4. In short:
- headers and national totals of the solar files;
- column names of NZDep and the census layers;
- the Schedule 8 residential tariff-group labels (DY2025) and disclosure-year coverage;
- polygon counts per EDB and one PVGIS yield.

No joint distribution and no network rate. The EA solar snapshot used throughout is
`data/raw/snapshots/SolarInstallationsByStreet_20261205T1841Z.csv` (SHA-256 c0cea71f…d1748) and the matching region
file (b3b9d1d5…7e3), both last modified by the EA on 2026-12-04.

## 0. Design

**Units.** 2023 Statistical Area 2 (SA2) for H1; the 29 regulated electricity distribution businesses (EDBs) for
H2.

**Solar counts (H1).**
- Residential (`MarketSegment == "Res"`) rows of the street file, summed to SA2.
- A row whose `ICPs` reads "3 or less" holds 1, 2 or 3 installations. Four treatments:
  - lower = 1, midpoint = 2 (primary), upper = 3;
  - calibrated = m for every suppressed row, where m = (national residential total in the region file − sum of
    the unsuppressed street counts) / number of suppressed rows. It is used only if 1 ≤ m ≤ 3 (G2 records the
    value either way).
- Mean system size per SA2 = installation-weighted mean of `GenerationCapacityKilowattsAvg`, using the same count
  treatment.

**SA2 covariates.**
- Households: occupied private dwellings, 2023 Census (VAR_4_3). This is the exposure, as log offset.
- NZDep2023 SA2 weighted-average decile, grouped into quintiles: Q1 = deciles 1-2 (least deprived), ..., Q5 =
  deciles 9-10 (most deprived).
- Territorial authority (TA2023): the TA holding most of the SA2's usually resident population across its SA1s,
  from the NZDep SA1 file.
- Urban-rural class from IUR2023, by largest land overlap of SA2 with UR2023 polygons, ignoring water classes. Six
  levels: major urban, large urban, medium urban, small urban, rural settlement, rural other.
- Tenure: share of households owned or in a family trust, among households with tenure stated (VAR_1_17 /
  VAR_1_21).
- Separate-house share: separate houses / occupied private dwellings (VAR_3_82 / VAR_3_80).
- Usually resident population (sum of `URPopnSA1_2023`), for S2.

**H1 analysis set.** SA2s with an NZDep decile and at least one household. Solar SA2s outside the set are counted in
coverage, with their installations.

**H1 model.**
- NB2 negative-binomial regression (statsmodels `NegativeBinomial`): residential solar count ~ NZDep quintile
  (reference Q5) + TA fixed effects + urban-rural class, offset log(households).
- The primary statistic is the rate ratio RR = rate(Q1) / rate(Q5) = exp(β_Q1), under the midpoint treatment.
- 95% CI: Wald with TA-clustered standard errors. The synthetic check in section 3 can switch this to a TA cluster
  bootstrap.
- If NB2 fails to converge (Newton, then BFGS), Poisson QMLE with the same terms and clustering is used. G2 records
  it as a fallback.

**H2: avoided network revenue per non-solar residential connection, per EDB e.**
- K_e: residential solar kW (`GenerationCapacityKilowattsSum`, segment Res) summed over e's EA network reporting
  regions. These are exact region totals with no suppression. The region-to-EDB map is in section 5.
- S_e: residential solar ICPs from the same regions.
- Y_e: PVGIS-ERA5 annual yield (kWh per kWp) at each SA2's representative point, averaged over the SA2s assigned to
  e and weighted by households.
  - Fixed settings: 1 kWp, 14% loss, 25° tilt, north-facing, horizon on.
  - SA2s are assigned to the EDB whose ComCom zone-substation polygons cover most of their land, after
    `make_valid`. Nelson Electricity takes the SA2s of Nelson City TA, and Scanpower those of Tararua District
    (both are missing from the polygons; climate is shared).
- r_e: the residential variable line-charge rate in DY2026 ($/kWh, distribution plus transmission).
  - It is the sum of "Total line charge revenue (distribution and transmission)" over residential tariff groups
    and variable price components (Schedule 8(ii), $000 × 1000), divided by the matching billed quantities in kWh
    (Schedule 8(i), "Distribution billed quantity").
  - Variable components are those whose unit text contains "/kWh". Those whose text matches
    export|inject|generat|credit|rebate are excluded, because self-consumed solar avoids import charges only.
  - If an EDB lacks component-level quantities, use (residential total revenue − revenue of components not in
    $/kWh) / residential "Energy delivered to ICPs (MWh)" × 1000. G2 records this as a fallback.
- N_e: residential ICPs, the sum of "Average no. of ICPs in disclosure year" over residential groups (8(i)), DY2026.
- Residential groups: the consumer-type text before " - " in the group label matches `^(Residential|Domestic)`
  (case-insensitive) or `low user`. Mixed types that begin "Residential" (e.g. "Residential/Small Commercial",
  "Residential and Commercial") are included. Electra labels its mass-market groups "All - <code>"; for Electra
  only, "All" groups count as residential.
- Self-consumption share s: central 0.40; band 0.25 to 0.60.
- AR_e = s × r_e × K_e × Y_e ($ a year), and C_e = AR_e / (N_e − S_e) ($ per non-solar residential ICP a year).
- Under revenue-cap regulation AR_e is recovered from all consumers. C_e is the size of that transfer if it falls
  on non-solar residential connections. It is a revenue transfer, not a welfare or net-cost measure.

## 1. Hypotheses and decision rules

**Changes from the lead, all made before any deciding data were read** (reasons in SCOPING.md):
1. The exposure is households rather than people; per person is S2.
2. TA fixed effects and TA clusters replace network ones.
3. DY2026 rates replace DY2025, which is S6.
4. H2's rule now spans the self-consumption band, because the share is assumed, not observed.

- **H1.** Residential solar per household is at least twice as high in the least deprived SA2s as in the most
  deprived.
  - **Supported** if RR(Q1/Q5) ≥ 2.0 and the 95% CI lower bound is above 1.5.
  - **Refuted** if the CI upper bound is below 2.0.
  - **Inconclusive** otherwise.
  - The verdict is labelled **fragile** if any of the lower, upper or calibrated treatments (S1) would give a
    different verdict.
- **H2.** The avoided revenue per non-solar residential connection is under $10 a year in at least 25 of the 29
  EDBs.
  - **Supported** if #{e : C_e < $10} ≥ 25 at s = 0.40 and at s = 0.60.
  - **Refuted** if that count is below 25 at s = 0.40 and at s = 0.25.
  - **Inconclusive** otherwise, because the verdict then depends on the assumed share within its band.

## 2. Secondary analyses (reported, not confirmatory)

- **S1. Suppression bounds:** H1's RR under the lower, upper and calibrated treatments.
- **S2. Per person:** the lead's original exposure, log usually resident population.
- **S3. Decile curve:** a 10-level decile factor (reference decile 10), with RRs and CIs.
- **S4. Tenure and housing beside deprivation.**
  - H1's model plus the owned share (per 10 percentage points) and the separate-house share (per 10 points).
  - Report RR(Q1/Q5) after adjustment and both coefficients.
  - Also a model with tenure and separate-house share but no NZDep, compared by AIC with the NZDep-only model.
  - Descriptive, not causal. NZDep itself includes a not-owned item, so the two overlap by construction.
  - This tests RNZ's suburb-level claim at SA2 level.
- **S5. System size:** mean residential kW per installation by NZDep quintile.
- **S6. H2 sensitivities:**
  - DY2025 rates;
  - distribution-only rates;
  - yield × 0.85 (for roofs that face east, west or flatter than 25°);
  - a strict residential classifier (type exactly Residential, Domestic or Low user; Electra "All" kept).
  - Each reports #{C_e < 10} at s = 0.25, 0.40 and 0.60.
- **S7. The low-fixed-charge phase-out:** national AR = Σ_e AR_e under DY2022 rates (the last year before the
  phase-out began on 1 April 2022) against DY2026 rates, with the same solar stock and s = 0.40. Nominal dollars.
- **S8. Incidence by NZDep quintile.**
  - For SA2 i in EDB e: paid_i = households_i × AR_e / N_e (uniform re-spread over residential ICPs), and
    saved_i = solar_i (midpoint) × AR_e / S_e.
  - Net transfer per household by quintile = Σ(paid − saved) / Σ households, in $ a year, s = 0.40.
  - Descriptive. Households and ICPs differ, and the solar ICP counts by SA2 are suppressed.
- **S9. Against Concept Consulting 2017:** national avoided line-charge revenue per solar ICP, AR / S, in $ a year at
  s = 0.25, 0.40 and 0.60, set against Concept's "about $200 of network saving and about $250 shifted to others". The
  quantities differ, and the report says how.
- **S10. Estimator check:** H1 by Poisson QMLE with the same terms and clustering.
- **S11. Per-EDB table:** r_e, K_e, S_e, N_e, Y_e and C_e at the three shares.

## 3. Synthetic check (before the H1 model touches real counts)

This tests the NB2 + suppression + clustered-CI pipeline where the answer is known, on the real SA2 structure
(households, quintile, TA, urban-rural class) but with synthetic counts.
- **Truth.** log rate = a + log RR × (5 − q) / 4 over quintiles q = 1..5, so RR(Q1/Q5) is exact. Add a TA effect
  ~ N(0, 0.3²) and an urban-rural effect ~ N(0, 0.2²) drawn once per replicate, and NB2 noise with α = 0.5. a is set
  so the expected national total is 89,000 installations. RR ∈ {1.5, 2.0, 2.5}; 200 replicates each; seed 20261206.
- **Suppression.**
  - Each SA2's count is spread over m_i = max(1, round(households_i / 30)) streets, by a Dirichlet-multinomial
    with concentration 0.5 (installations cluster on streets).
  - Each street with 1-3 installations is turned into "3 or less", and the midpoint, lower and upper treatments are
    rebuilt.
- **Measured.** Bias of the estimated RR (midpoint, lower, upper) and coverage of the 95% TA-clustered Wald CI.
- **Rules.**
  - If Wald coverage at RR = 2.0 under the midpoint is below 0.93, the primary CI becomes a TA cluster bootstrap:
    resample TAs, 999 replicates, percentile interval. Its coverage is then checked on 100 synthetic replicates.
  - Bias is reported, never corrected. If the midpoint's relative bias at RR = 2.0 exceeds 10%, the report says so
    beside H1.

## 4. Leakage audit (G1)

H1 and H2 are descriptive measurements, not predictions, so leakage here means the analysis seeing the answer before
its rules are fixed, or a field that encodes the outcome.
- **Timing.** This plan, the classifier and the treatments are fixed before any join of solar counts with
  covariates and before any network rate is read. The code is committed before it runs on the deciding data.
  Synthetic counts use the real covariates only.
- **Fields correlated with the outcome.**
  - SA2 names and codes carry no outcome; the street names are not used.
  - The `GenerationCapacityKilowattsSum` blanks mark suppressed rows. They are used only through the stated
    treatments.
  - The ICP total in the region file is used once, for the calibrated treatment and the G2 reconciliation.
- **Overlap between deprivation and the covariates.** NZDep2023 includes a not-owned-tenure item and an income item.
  S4 states this overlap, so "tenure beside deprivation" is never read as two independent causes.
- **Same snapshot throughout.** H1 and H2 use the one EA snapshot named above. Later monthly snapshots (section 6)
  are not used in this study.
- **No LLM- or agent-judged step**, so there is no order-swap probe.

## 5. Build, pilot and frozen choices

1. `code/build.py` assembles the SA2 table and the EDB table. G2 coverage stages:
   - street rows to SA2s (rows with no SA2 code; SA2 codes not in 2023);
   - SA2s to the analysis set;
   - SA2s to TA, urban-rural class and EDB;
   - EDBs with a rate, N_e and Y_e.
2. **Reconciliations, printed and kept.**
   - Street residential counts (bounds) against the national residential total. The NZ total must lie between the
     lower- and upper-bound sums, or G2 flags it.
   - The 40 network-region residential totals summed against the NZ line.
3. **Pilot on DY2021 only** (never DY2026, DY2025 or DY2022).
   - The classifier must find at least one residential group in each of the 29 EDBs.
   - r_e must lie between $0.01 and $0.30/kWh.
   - National N = Σ N_e must lie between 1.6 and 2.1 million.
   - Any EDB that fails is fixed by a D-entry before DY2026 is read.
4. **EA network reporting region to EDB map (fixed now):**
   - Vector Lines: Auckland, Waitemata.
   - Aurora Energy: Dunedin, Central Otago, Queenstown.
   - OtagoNet: Otago, Frankton (Lakelands).
   - Unison Networks: Hawke's Bay, Rotorua, Taupō.
   - Powerco: Manawatū, Taranaki, Tauranga, Thames Valley, Wairarapa, Whanganui.
   - Firstlight Network: Tairāwhiti and Wairoa.
   - EA Networks: Ashburton.
   - Counties Energy: Counties.
   - Horizon Networks: Eastern Bay of Plenty.
   - Every other region maps to the single EDB named in brackets in its label: Bay of Islands → Top Energy;
     Buller → Buller Electricity; Central Canterbury → Orion NZ; Central Hawke's Bay → Centralines; Invercargill →
     Electricity Invercargill; King Country → The Lines Company; Kāpiti and Horowhenua → Electra; Marlborough →
     Marlborough Lines; Nelson → Nelson Electricity; North Canterbury → MainPower NZ; South Canterbury → Alpine
     Energy; Southern Hawke's Bay → Scanpower; Southland → The Power Company; Tasman → Network Tasman; Waikato →
     WEL Networks; Waipa → Waipa Networks; Waitaki → Network Waitaki; Wellington → Wellington Electricity; West
     Coast → Westpower; Whangārei and Kaipara → Northpower.
5. Then the synthetic check (section 3), then the deciding run: `code/analyse.py`, one run.

## 6. Compute and stopping rule

- CPU only, minutes per model. One deciding run on the named snapshot. A failed run (a crash, not a result) may be
  re-run after a logged fix.
- **Monthly snapshots.** The EA keeps no history, so `.github/workflows/ea-solar-snapshot.yml` saves each month's
  files as release assets (`ea-solar-snapshots-YYYY`), from 8 December 2026. They start a panel for a later study and
  are not used here.

## 7. Gates

- **G2:** `results/tables/coverage.json`, with stages as in section 5.
- **G3:** `results/plausibility.md`. Expected ranges are written before the deciding run. Three hand traces:
  - an SA2's count, households and quintile from the raw files;
  - one EDB's r_e from raw Schedule 8 rows;
  - one EDB's C_e.
- **G4, G7:** not applicable (no labelled sample or validation metric).
- **G5, G6:** before review.

## 8. Limits stated in advance

- **One snapshot, cross-sectional.** No install dates; the stock reflects installs to late 2026.
- **Suppression.** Rows of 3 or fewer installations are bounded, not known. Suppression is heaviest where uptake is
  thin, which may be in deprived and rural SA2s. S1 and the synthetic check bound it.
- **Self-consumption is assumed.** The band 0.25-0.60 brackets plausible values; batteries push it up.
- **The yield assumes a north-facing 25° roof.** S6 applies × 0.85.
- **Timing.**
  - The rates are DY2026 (April 2025 - March 2026), while the stock is December 2026.
  - Line charges rose again from 1 April 2026, and the phase-out ends in April 2027, so C_e is a snapshot of a
    moving target.
- **A transfer, not a welfare measure.** H2 measures a revenue transfer. Exports, the 2A peak-export rebate, any
  network costs solar avoids or defers, and energy and retail margins are outside it.
- **Areas, not people.** NZDep and tenure describe areas. Findings are about areas and system design (tariffs,
  access to capital, home ownership, housing type), never about the people or communities in them.
- **Care note.** NZDep correlates with the share of Māori and Pacific residents in an area. The study uses no
  ethnicity data and frames results without deficit language. Those who would value the results include iwi and
  Pacific energy-equity groups, housing providers and the EA's distribution-pricing work.
