# Plan (preregistration): how much gas did Methanex release to power stations in dry periods, 2018-2026?

Lead: `energy-movement-methanex-gas-circuit-breaker`. Written 2026-12-05 (NZDT), before any daily gas value in the
Gas Industry Co (GIC) workbook was read. Committed before the analysis code runs on any data.

## What had been seen before this plan

- **The scout** (2026-12) recorded: the GIC workbook's sheet and column names; GIC quarterly reports (June 2024;
  March and June 2026); the MBIE Cabinet paper's "circuit breaker" wording; Methanex's revenue disclosure
  (US$71.4m from 2024 winter gas sales); and the Concept and PwC dry-year figures.
- **Me** (2026-12-05), before this plan:
  - **The Electricity Authority's *Review of winter 2024*.** It reports that:
    - Methanex consumed about 150 TJ/day in early 2024 and about 50 TJ/day just before 13 August 2024, after
      moving to one production train;
    - on 13 August Methanex stopped production and sold its contracted gas to Genesis and Contact until the end of
      October;
    - Huntly's gas use rose from 40-50 TJ/day to about 60 TJ/day;
    - Kupe outages on 27 August and 17-20 September cut Huntly's gas use.
  - **What that implies for H1.** With a 90-day pre-July baseline near 50 TJ/day, the 2024 release from 1 July to
    31 October is roughly 50 TJ/day × 80 days ≈ 4 PJ, below the 7 PJ bar. **The volume arm of H1 is therefore
    expected to fail.** I keep the scouted hypothesis as written; the informative results are the measured
    volumes, the pass-through and the other episodes.
  - **MBIE's explanatory note and Concept's draft slide pack (MBIE document 32086).** The most demanding scenario
    (2028, significant market stress: high demand, committed renewables only, two Rankine units, no Tariki
    storage) "requires 7 PJ in the driest year and 0.7 PJ/yr on average". Concept's model can call on Methanex
    diversion while Methanex is assumed to operate.
  - **The PwC 2026 figure (at least 12 PJ)** could not be checked: the PDF refuses scripted access, and GIC's news
    release does not state it. It is not used as a test bar.
  - **The GIC March 2026 quarterly report.** It describes, qualitatively, the inverse relationship between
    Methanex's and generators' gas use.
  - **The workbook (`ProductionConsumption.xlsx`, sha256 in `results/raw_sha256.txt`).** Sheet names, column
    headers and row counts only, with numbers masked when printed.
  - **The HMD files.** The storage file layout (one Taupō file's first rows, from 1981) and the derived
    scheme-capacity file's GWh-to-Mm³ ratios. No storage percentile or episode has been computed.

## 0. Data and definitions

- **GIC daily workbook**, sheet `Prod_Cons`, 2018-01-01 to the last date (early December 2026), in TJ per day.
  The metered points come from the OATIS SQMQ report, with BGIX used when SQMQ is unavailable (sheet
  `Welded Points`).
  - **M(t), Methanex offtake:** `Methanex Motunui` + `Methanex Waitara Valley`.
  - **G(t), power-station offtake:** `Huntly Power Station` + `TCC` + `Stratford peaker` + `Junction Road` +
    `Te Rapa`.
  - **F(t), field production:** `Pohokura` + `Maui` + `McKee/Mangahewa` + `Turangi and Kowhai` + `Kupe` +
    `Kapuni` + `Kaimiro` + `Mokoia` + `Cheal` + `Sidewinder`.
  - A blank cell is missing, not zero. Days with M, G or F missing are counted in coverage and dropped from any
    sum, and each sum reports how many days it covers.
- **National controlled hydro storage S(t), in GWh**, from the Electricity Authority's Hydrological Modelling
  Dataset (HMD, to 2025-12-31).
  - S(t) is the sum over seven lakes (Taupō, Waikaremoana, Tekapo, Pukaki, Hawea, Te Anau, Manapōuri) of daily
    active storage in Mm³, times each lake's specific energy in GWh per Mm³.
  - Each lake's specific energy is the median ratio of `ActiveStorageCapacityScheme_GigaWattHours` to
    `ActiveStorageCapacityScheme_MillionCubicMeters` over 2000-2025 in the HMD derived scheme-capacity file.
  - A lake's missing day is forward-filled for up to 3 days. A day with any lake still missing has no S(t).
- **Storage percentile:** the 10th percentile of S on calendar day d, pooled over 2000-2025 within ±7 days of d.
- **Dry episode:** at least 21 consecutive days with S(t) below that day's 10th percentile, 2018-2025. Episodes
  separated by fewer than 7 days merge. 2026 has no HMD storage, so no 2026 episode can be defined this way (S4
  covers 2026 descriptively).
- **Release over a window W with baseline B:** R = Σ_{t∈W} (B − M(t)), summed net (days above the baseline offset
  days below), reported in PJ (1 PJ = 1,000 TJ).
- **Primary baseline:** B = median M(t) over the 90 days before W starts.

## 1. Hypotheses and decision rules

**H1 (primary; scouted).** In the 2024 dry winter, W = 1 July to 31 October 2024:
- **(a) volume:** R ≥ 7 PJ under the primary baseline; and
- **(b) pass-through:** β ≥ 0.75, with the lower bound of its 95% week-block bootstrap CI ≥ 0.5.

**The pass-through regression.**
- OLS on days t ∈ W: ΔG(t) = a + b·ΔM(t) + c·ΔF(t) + day-of-week dummies + e, where Δ is the first difference
  (today minus yesterday). β = −b.
- **CI:** the series of daily residual rows (ΔG, ΔM, ΔF, day of week) is cut into consecutive non-overlapping
  7-day blocks, which are resampled with replacement to the original length (2,000 resamples, seed 20261205,
  percentile interval).

**Decision.**
- **Supported** if (a) and (b) both hold.
- **Refuted** if R < 7 PJ, or if the upper bound of β's CI is below 0.75.
- **Inconclusive** otherwise.
- The volume arm is an accounting total with no sampling CI. Baseline sensitivities (S1) are reported beside it
  but do not change the verdict.

**H2 (secondary; scouted).** No dry episode in 2018-2025 other than the one overlapping W releases more than 7 PJ
(primary baseline, each episode's own 90-day pre-start median).
- Supported if every such episode's R ≤ 7 PJ.
- Refuted if any exceeds 7 PJ.
- Inconclusive if no episode other than 2024's exists, or if the episodes cannot be computed because storage
  coverage is below 90% of days.

**H3 (secondary).** Over all dry episodes in 2018-2025, pooled, β ≥ 0.5.
- The regression is as in H1, pooled over episode days, with episode fixed effects and the bootstrap blocking
  within episodes.
- Supported if the CI's lower bound is ≥ 0.5; Refuted if the upper bound is < 0.5; else Inconclusive.

## 2. Secondary analyses (reported, not confirmatory)

- **S1, baseline sensitivity for W:**
  - (i) M's daily mean in the same calendar months of 2023;
  - (ii) a floor of 50 TJ/day (the contractual minimum named in the GIC reports), with R = Σ max(0, 50 − M);
  - (iii) M's median from 1 January to 31 March 2024, before the move to one train.

  Each is given in PJ.
- **S2, around the deal:** mean daily M, G and F over the 28 days before and after 13 August 2024, and the
  change ratio ΔG / −ΔM, with a week-block bootstrap CI.
- **S3, lagged pass-through:** H1's regression with ΔM at lags 0, 1 and 2. The sum of the coefficients is negated
  and reported.
- **S4, 2026:** release and pass-through for 1 May to 30 June 2026 (GIC reports Methanex idle for most of May-June
  2026), as for H1, labelled descriptive because the window was named from a report.
- **S5, implied generation:** each release converted to electricity at a range of 7 to 11 GJ per MWh (efficient
  combined cycle to open cycle or Rankine). This is an assumption range, not an estimate.
- **S6, mass balance:** for W and each episode, mean daily changes in F, M, G and the residual (F − M − G),
  so that field outages and other users are visible.
- **S7, release timing:** each episode's start date against the dates storage first fell below its 10th
  percentile, and the dates Methanex's offtake first fell below 80% of its baseline.

## 3. Checks before the analysis (G2, G3)

- **Workbook:**
  - dates are contiguous;
  - duplicates are counted;
  - missing cells are counted per column and per year;
  - no negative values (counted if any).
- **HMD:** per-lake daily coverage for 2000-2025, and the share of days with S(t) defined.
- **Expected ranges** are written in `results/plausibility.md` before `analyse.py` runs, for:
  - the H1 release (from the EA review: about 3 to 5 PJ);
  - M's baseline;
  - G's change around 13 August;
  - the number of episodes (expected 2 to 5 in 2018-2025: 2019, 2021, 2024 and 2025 were reported dry).
- **Three hand traces:** three days' M, G and F re-read from the raw workbook against the panel, and one episode's
  release recomputed by hand.
- **Synthetic check (before real data):** `code/synthetic_checks.py` simulates daily series with a known
  pass-through (0.8) and the real data's rough variance and autocorrelation, structured like W. It checks that the
  estimator recovers β and that the week-block CI covers it about 95% of the time.

## 4. Leakage and analyst-freedom audit (G1)

- No model is trained, so the risk is choosing windows, baselines or episode rules after seeing the data.
- **Fixed here:**
  - W and the baseline rule;
  - the episode rule and the seven lakes;
  - the regression, blocks and seed;
  - every S-window.
- **Prior knowledge.** The EA review's TJ/day figures are known and stated above.
- **The 2026 window** (S4) comes from a GIC report and is labelled descriptive.
- Any change is a D-entry with a timestamp, marked before or after the results it touches.

## 5. Gates

- **G2:** `results/tables/coverage.json` covers workbook days per column, HMD lake-days and regression days.
- **G3:** `results/plausibility.md` (ranges, hand traces, invariants: R recomputed two ways; episode days inside
  2018-2025; no NaN in any sum).
- **G4:** there is no classifier or validation metric, so it does not apply. The regression's synthetic check
  stands in.
- **G5:** overclaim check.
- **G6:** attribution ledger for the EA review, the MBIE and Concept 7 PJ figure, the GIC reports and the HMD
  method.
- **G7:** no labels, so it does not apply.

## 6. Compute and stopping rule

- Everything is CPU and small: 3,260 workbook rows and about 300 MB of HMD files.
- **Target:** a reviewed report before the VM ends on 2026-12-09.
- **Stopping rule:** if HMD storage cannot be assembled (coverage below 90% of 2018-2025 days), H2 and H3 are
  Inconclusive and the report says so. H1 does not depend on storage.
- **Not used:** emsTradepoint daily gas prices, which would need Wayback snapshots that the lab avoids (single
  requests only), and EMI electricity prices (descriptive only, outside the time budget).
