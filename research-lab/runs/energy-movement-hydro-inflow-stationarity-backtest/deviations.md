# Deviations from plan.md

## D1 — 2026-12-05 09:30 NZDT — quality-code rule for secondary 8, structural check, and the G3 benchmark (before any backtest)

All made from the HMD methodology reports and file metadata. No inflow value, trend or loss has been looked at.

- **Structural check (plan section 0): no change needed.** HMD Report 2's site table describes the nine series as
  non-overlapping:
  - Manapōuri 99550 is "local inflows with no Mararoa input" and excludes Te Anau;
  - Natural Pūkaki 98770(1) excludes Tekapo's outflow;
  - Wānaka's outflow does not include Hāwea, which joins the Clutha downstream;
  - Ōhau 98614(3) is the Ōhau inflow routed through Ōhau B and C.

  Natural Taupō 62790 excludes the Tongariro Power Development diversions, which the report describes as "less flow
  than the actual total inflow". That understates Taupō's energy and becomes a limit, not a change.
- **Secondary 8: quality codes.** Report 2 assigns quality codes to whole periods, and most lakes carry 320
  ("manufactured via calculations or models") for 1931-2025, so dropping every synthetic-coded year would drop
  everything. The rule fixed in `code/backtest.py` drops member years whose window contains any day coded:
  - 100 (missing);
  - 310 (correlation);
  - 330 (median flow);
  - 335 (small gap filling);
  - 340 (replicated);
  - 350 (unknown origin).

  Codes 200 (actual), 301 (arithmetic), 320 and 325 (manufactured, the base code of whole series) are kept. In the
  built series, only Waikaremoana carries any such day (code 335).
- **Specific energy.** The latest dated row for each lake is used. For six lakes it is dated 2030-12-31, but its
  ratio is identical to the latest row on or before 2025-12-31 (checked for all nine).
- **G3 benchmark (plan section 5).** No published figure for mean controlled-lake natural inflow energy was found
  in the time available. The check is therefore a range: mean annual NZ energy inflow should lie between 10 and 24
  TWh. The upper end is the order of total annual hydro generation (about 24-26 TWh, MBIE), which also includes
  run-of-river tributaries. This is weaker than the planned comparison, and the report says so.

## D2 — 2026-12-05 09:38 NZDT — bootstrap block length, chosen on synthetic histories (before the real backtest)

**What the synthetic check showed** (`results/tables/synthetic_check.csv`; 200 histories per setting):

| setting | mean R | sd of R across histories | mean CI half-width | CI covers 0 | CI covers population R | Supported / Refuted / Inconclusive |
|---|---|---|---|---|---|---|
| no trend | −0.040 | 0.054 | 0.076 | 77.5% | 88.5% | 0% / 71.5% / 28.5% |
| +3% per decade | +0.268 | 0.080 | 0.143 | 18.0% | 88.5% | 82% / 0% / 18% |

- **Plan section 3's "CI covers 0" is the wrong target.** With no trend, E2's population R is about −0.04 (the cost
  of estimating a slope, as the plan itself expected), not 0. The right calibration check is coverage of the
  population R, estimated as the mean R across histories. The two 88.5% figures are a coincidence: different
  histories miss, only 3 in common.
- **The rules behave as intended:**
  - with no trend, H1's rule never says Supported (0 of 200) and says Refuted in 71.5%, the right answer;
  - with the injected trend, it says Supported in 82%.
- **The 3-year-block intervals are too narrow.** They cover the population R in 88.5%, not 95%. Under no trend their
  implied standard deviation is 0.72 of the spread across histories. The likely cause: E2's slope is fitted to an
  expanding member set, so its errors persist for decades of origins, and 3-year blocks cannot carry that dependence.
  Whole-year resampling removes the real record's multidecadal persistence, so real-data intervals could be
  narrower still.

**Change (made before the real backtest; no real-data R, slope or share has been computed).**
`code/synthetic_blocks.py` regenerates the same 400 histories (same seed) and stores their per-year losses. It
re-estimates coverage of the population R for block lengths 3, 5, 8 and 12 years (999 replicates each).

**Selection rule (fixed here, before the run):**
- use the smallest block length whose coverage is at least 93% in both settings;
- if none reaches 93%, use the length with the highest minimum coverage across the two settings, and report its
  coverage as a limit beside every interval.

The chosen length replaces 3 everywhere the plan uses the block bootstrap (H1, H2, H3, the secondaries and the
lake trends). The synthetic table above, at block length 3, stays in the report.

**D2 outcome — 2026-12-05 09:46 NZDT (still before the real backtest).** `results/tables/synthetic_blocks.csv`. Coverage of the
population R:

| block length (years) | 3 | 5 | 8 | 12 |
|---|---|---|---|---|
| no trend | 88.5% | 86.0% | 85.5% | 81.5% |
| +3% per decade | 88.5% | 88.0% | 87.0% | 84.5% |

- **No length reaches 93%, and longer blocks cover worse.** With 49 origin years, a 12-year block leaves about four
  blocks, and their variance is biased down.
- **By the rule, the block length stays at 3** (highest minimum coverage), and every interval is reported with
  "about 88% actual coverage on synthetic histories".
- **Probable cause:** resampling origin years cannot resample the 1932-1975 member-only record that every forecast
  shares, so the interval is conditional on the early record.
- **Added sensitivity (S10, not confirmatory), fixed before the real run.** Each R interval is re-stated with both
  sides' distance from R multiplied by 1.38, and the H1 rule is re-applied (`verdict_widened` in
  `backtest_results.json`).
  - 1.38 is the no-trend ratio of the spread of R across histories (0.054) to the bootstrap-implied standard
    deviation (0.039). The trend ratio is 1.09, so 1.38 is the conservative one.
  - The preregistered verdicts use the unwidened intervals.
  - H2's interval (period means of annual shares) was not checked on synthetic data. Whole-year resampling removes
    the very persistence it would need, so this is stated as a limit.

## D3 — 2026-12-05 09:50 NZDT — one exploratory analysis added AFTER the results (labelled as such)

H2 (winter share up) and S9 (the May-September quantile shifts much more than the annual one) raise an obvious
question the plan did not ask: does E2 help for winter windows in particular?
- **Analysis:** `code/exploratory_winter.py` re-scores E2 against E0 at h = 91 for the ten origins a year whose
  window lies inside May-September (origins 30 April to 2 July), for NZ and SI, at τ = 0.10 and 0.04.
- **Inference:** same bootstrap, block length 3.
- **Status:** chosen after the primary results were seen, so it is exploratory. The report labels it and draws no
  verdict from it. No other subgroup was or will be run.
