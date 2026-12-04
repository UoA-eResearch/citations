# Plan (preregistration): does the past still predict New Zealand's hydro inflows?

Lead: `energy-movement-hydro-inflow-stationarity-backtest`. Written 2026-12-05 (NZDT) before any inflow value was
downloaded or looked at. It is committed before the data are fetched.

## What had been seen before this plan

- **By the scout (2026-12-02):** the Electricity Authority (EA) blob listing for the Hydrological Modelling Dataset
  (HMD), and the day count of one series: Pukaki natural inflow, 34,518 days from 1931-07-01 to 2025-12-31. No values
  or trends.
- **By me (2026-12-05):** file names and sizes in the HMD `2_Flows_20251231` and
  `1_InfrastructureAndHydroConstraintAttributes` folders. No file contents.
- **Earlier lab studies** used HMD data from the 20241231 release:
  - `energy-nz-hydro-marginal-emissions-horizon` used an energy-weighted natural inflow for the same nine lakes as a
    model covariate;
  - `auckland-nz-jade-water-value-calibration` used national storage.

  Neither plotted, tested or reported inflow trends or forecast skill.
- **Known from outside the data**, shaping expectations:
  - The EA's 2025-26 security-of-supply snapshots describe 2025 inflows as among the lowest on record (scout's
    critic). So the outcome windows of the last origins (late 2024) are known to be low.
  - NIWA links multidecadal storage variability to the Interdecadal Pacific Oscillation (1977-98 wet).
  - Queen et al. (2023) observed winter flow increases in snow-fed South Island rivers that are not hydro-affected,
    so H2's direction is partly expected.
  - Purdie (2022) projects winter +10% and summer −6% by 2050.
- **Policy status.** No change to the inflow treatment of the risk curves was found. Security of Supply Forecasting
  and Information Policy 2026 clause 6.1(c) still uses historical records. MBIE's June 2026 regulatory impact
  statement proposes regular reviews of the risk-monitoring frameworks.

## 0. Design

**Data.** EA HMD, release 20251231, from the public Azure blob `emidatasets/publicdata` (no key). Hashes are
recorded at download.
- **Flows:** daily natural inflows for the nine controlled storage lakes:
  - North Island (NI): Taupō (`NI_TPO_Natural_LakeTaupo_Inflow`), Waikaremoana (`NI_WKA_…`);
  - South Island (SI): Tekapo (`SI_TEK`), Pukaki (`SI_PKI`), Ōhau (`SI_OHU`), Hāwea (`SI_HWE`), Wānaka (`SI_WAN`,
    outflow series), Te Anau (`SI_TAU`) and Manapōuri (`SI_MAN`, no Mararoa spill).
- **Specific energy:** `20251231_EnergyStorageCapacity(DerivedForScheme).csv`, GWh per million m³ for each lake under
  today's scheme configuration. The same ratio the lab used before.
- **Methodology reports:** HMD Report 2 (flow series) and Report 1 (infrastructure), for the quality codes and the
  definition of each series.

**Energy inflow.** For lake k on day d, E_kd = flow (m³/s) × 0.0864 (Mm³/day) × specific energy_k (GWh/Mm³), with
today's ratio held fixed for all years. Three daily totals are built: NZ (all nine), SI (seven) and NI (two).

**Structural check before any backtest.** From Report 2, check that the nine series are local inflows that do not
overlap. For example, Manapōuri's series must exclude Te Anau's outflow, and Pukaki's must exclude Tekapo's. Any
overlap is fixed by subtracting the upstream series or dropping one, recorded as a D-entry before the backtest code
runs. Such a fix rests on series definitions, not values.

**Missing days.** A window (member or outcome) is dropped if any of its days is missing in any lake of the region,
and drops are counted under G2. HMD series are expected to be infilled and complete.

**Forecast origins.** 52 per year, at the month-days of day-of-year 1, 8, …, 358 in a 365-day calendar (1 January,
8 January, …, 24 December), in years 1976-2024: 2,548 origins. Feb 29 is never an origin.

**Outcome.** For an origin and horizon h (days), the observed outcome x is the regional energy inflow summed over the
h days starting on the origin date. h = 364 is primary; 91 and 182 are secondary. The last origin (24 December 2024)
has its 364-day window end on 22 December 2025.

**Ensemble members.** For origin (year Y, month-day m), each prior year y = 1932, …, Y−1 contributes one member: the
regional energy inflow summed over the h days starting on (y, m). Every member window ends before the origin. N runs
from 44 members (origins in 1976) to 92 (origins in 2024).

**Ensembles (forecasts of the τ-quantile of x):**
- **E0, equal weight (the risk-curve convention):** every member counts once.
- **E1, recent 40 years:** members y = Y−40, …, Y−1 (secondary).
- **E2, trend-aware:**
  - take the Theil-Sen slope b of member value on member year: the median of (v_j − v_i)/(y_j − y_i) over all
    member pairs i < j;
  - shift each member to the origin year: v_y + b × (Y − y);
  - the slope is fitted separately for each origin, horizon and region, from that origin's own members only. This
    is the lead's "season-specific, linear-in-year" adjustment, applied as a shift of the whole member distribution.
- **Quantile rule.** The forecast quantile is the type-7 sample quantile of the (adjusted) members: linear
  interpolation at position (N−1)τ of the sorted values.

**Scores.** Pinball loss L_τ(q, x) = max(τ(x − q), (τ − 1)(x − q)). For the secondaries, CRPS of the empirical
ensemble: mean|X − x| − ½ mean|X − X′|.

**Primary statistic.** R = 1 − ΣL₀.₁₀(E2) / ΣL₀.₁₀(E0) over the 2,548 origins, for NZ at h = 364. R > 0 means the
trend-aware ensemble is better.

**Inference.** A circular moving-block bootstrap over origin years:
- blocks of 3 consecutive origin years, each with all its 52 origins, because the 364-day outcome windows of
  neighbouring years overlap;
- 9,999 replicates, seed 20261205;
- percentile 95% intervals for R.

This bootstrap is first checked on synthetic histories (section 3) before the real backtest runs.

## 1. Hypotheses and decision rules

**H1 (primary).** E2 lowers the τ = 0.10 pinball loss of 52-week national energy-inflow forecasts by at least 5%
relative to E0, over origins 1976-2024.
- **Supported:** R ≥ 0.05 and the 95% CI lower bound of R > 0.
- **Refuted:** the 95% CI upper bound of R < 0.05. The improvement is credibly smaller than 5%, including when E2
  is worse.
- **Inconclusive:** otherwise.

**H2 (seasonal shift).** The winter (May-September) share of annual South Island controlled energy inflow is at
least 2 percentage points higher in 1981-2025 than in 1932-1976.
- **Statistic:** the share for each calendar year 1932-2025; Δ = mean share 1981-2025 − mean share 1932-1976.
- **CI:** a circular block bootstrap of years within each period (blocks of 3; 9,999 replicates; seed 20261205).
- **Supported:** Δ ≥ 2.0 points and the 95% CI lower bound > 0.
- **Refuted:** the 95% CI upper bound < 2.0.
- **Inconclusive:** otherwise.

**H3 (alert level).** As H1 at τ = 0.04, the risk level of the alert curve. Same rules.

## 2. Secondary analyses (reported, not confirmatory)

1. **E1 against E0:** the same statistic.
2. **Other horizons and levels:** horizons 91 and 182 days; τ = 0.01; CRPS. All three ensembles, NZ.
3. **By island:** SI and NI separately (h = 364, τ = 0.10 and 0.04).
4. **Later origins:** origins 1990-2024 only.
5. **Diebold-Mariano test:** loss differences E0 − E2 for the primary, with a Newey-West variance (lag 104 weekly
   origins, covering the window overlap).
6. **Lake by lake:**
   - the Theil-Sen slope of annual energy inflow, and of the winter share, with 1932-2025 block-bootstrap CIs;
   - lakes: Taupō, Waikaremoana, Tekapo, Pukaki, Ōhau, Hāwea, Wānaka, Te Anau and Manapōuri.
7. **Start year:** E0 and E2 with members from 1950 only.
8. **Data quality:** the primary re-run without member years whose days carry an estimated or infilled quality code
   in any lake. The code list comes from HMD Report 2 and is fixed in code before the backtest runs. If every early
   year is flagged, this is reported as not informative.
9. **Size of the difference (an estimand, not a test).** For the origins in 2024, the τ = 0.10 and 0.04 quantiles of
   52-week NZ energy inflow under E0 and E2, in GWh. The same for the May-September window starting 1 May 2024.

**Not run, with reasons (from the lead's method):**
- E3, the IPO-phase-weighted ensemble. A real-time IPO phase needs a trailing filter choice the lead leaves open,
  and a centred filter would leak future data.
- The two-reservoir storage simulation of risk curves. It needs demand, thermal-fuel and release assumptions that
  the lab cannot validate. Secondary 9 reports the inflow-quantile shift instead.

## 3. Synthetic check (before the real backtest)

The bootstrap and the E2 machinery are tested on synthetic histories that keep the real seasonal cycle and
within-year dependence but have no trend. Each history resamples whole real calendar years (1932-2025) at random,
with seed 20261205. Then, with 200 histories each:
- **No trend:** the 95% CI of R should cover 0 in about 95% of histories, and E2 should be slightly worse than E0
  (the cost of estimating a slope);
- **Injected trend:** +3% of the mean annual energy per decade, entering as a level shift. The check reports how
  often H1's Supported rule fires.

No real-data R, slope or share is computed or printed before the backtest code is committed.

## 4. Leakage audit (G1)

- **Time leakage.** Every member window ends before its origin. E2's slope uses only that origin's members. No
  smoothing, normalisation or quantile rule uses data from after the origin. The window definitions, quantile type
  and slope estimator are fixed here.
- **Overlapping outcomes.** Neighbouring origins share most of their 364-day outcome window. Inference resamples
  blocks of whole origin years, and the Diebold-Mariano lag covers two years.
- **Conversion constants.** Specific energy is today's configuration and does not depend on any outcome.
- **Reconstructed data.** Early HMD flows are partly modelled or infilled from other sites. That can change their
  variance or trend, and with it the apparent advantage of either ensemble. Secondary 8 checks this, and the report
  states it.
- **Known outcomes.** The low 2025 inflows (the last origins' outcomes) are public knowledge and cannot be unseen.
  The test uses all 49 origin years, chosen here before any value is seen.
- **No LLM- or agent-judged steps.** The reviewer re-implements checks independently.

## 5. Other gates

- **G2:** `results/tables/coverage.json` records days per lake (ok / missing) and windows per region (ok / dropped).
- **G3:** `results/plausibility.md` covers:
  - mean annual NZ energy inflow against a published national figure (the EA's or MBIE's mean inflow energy, chosen
    in the build step before the backtest runs);
  - three traced origins: raw flows → energy → member values → E0 and E2 quantiles → losses;
  - invariants: member windows end before the origin; member counts equal Y − 1932; no NaN.
- **G4 and G7:** not applicable (no labelled data).
- **G5 and G6:** before review.

## 6. Compute and stopping rule

About 0.2 GB of downloads; standard-library Python (NumPy optional), with CPU only. The backtest is run once on the
20251231 release. Any later change is a D-entry, labelled as before or after the results.

## 7. Limits stated in advance

- **Short effective record.** Weekly origins over 49 years give about 49 independent outcome years at the 52-week
  horizon. A multidecadal IPO swing can look like a trend, or hide one.
- **Inflow forecasts, not the risk curves.** The curves also depend on storage, demand, thermal fuel and
  contingency rules. The study tests the inflow assumption only.
- **Controlled lakes only.** Run-of-river tributaries and smaller schemes (Cobb, Monowai, the Waikato below Taupō's
  inflow) are excluded. The North Island has only two lakes.
- **Today's configuration.** Fixed specific energy ignores past scheme changes. This affects the level, not the
  comparison of ensembles.
- **Partly reconstructed early record** (see G1).
