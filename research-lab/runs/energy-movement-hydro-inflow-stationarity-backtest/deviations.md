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

## D4 — 2026-12-05 22:05 NZDT — fixes after the independent review (AFTER the results; no verdict changed)

The Fable 5.2 review of draft 37b911e (2026-12-05 21:51; `review/review.md`) found no error in the data build,
estimators or numbers, and recommended publishing with edits. Each number below was re-derived by the lab with
`code/postreview_checks.py` (study helpers, study seed; `results/tables/postreview_checks.json`), or by rerunning the
reviewer's simulation, copied unchanged to `code/postreview_rc3_refuted_error_rate.py`
(`results/tables/postreview_simulations.txt`). All of it is post-result and labelled D4 in the report.

1. **"Fragile" restated for the right reasons (finding 1).** The draft said ×1.38 was the factor that would correct
   the intervals' 88.5% coverage. The under-coverage is one-sided: in D2's stored synthetic intervals the truth lay
   above the upper bound in 3.0% of histories (both settings) and below the lower bound in 8.5%. Only the upper
   bound decides Refuted. ×1.38 gives 97.5% coverage with no trend and 94.5% with the trend (×1.2: 96.0%, 92.5%).
   The reviewer's simulation agrees: when the population R is +0.065, the Refuted rule fires in 2.5% of 200
   histories, and in a no-trend world built from 10-year blocks of real years the truth is above the upper bound in
   1.0%.
   - Verdicts stay **Refuted** (the preregistered rule, D2's pre-result choice of unwidened intervals, and a
     deciding bound close to calibrated on synthetic histories; wording per D5).
   - "Fragile" now rests on: the thin margin (upper bound +0.046 against 0.05; 2.1% of bootstrap replicates at or
     above 0.05, H3 0.7%); three years carrying it (without 1991, 2005 and 2011, R = +0.021, H3 +0.025); and
     untested multidecadal dependence.
   - The ×1.38 column stays, described as a conservative, symmetric sensitivity check.
2. **H2 as two steps (finding 2).** South Island winter share by period: 29.1, 29.2, 32.0, 32.9, 32.2, 31.7, 31.4,
   35.3, 38.1% (1932-41 … 2012-25). 1981-2001 minus 1952-1976 = −1.0 point (−3.4 to +1.4); 1952-1976 minus 1932-1951
   = +3.3 (+0.9 to +5.7); 2002-2025 minus 1981-2001 = +5.5 (+2.9 to +8.3). May-September energy +15.2% (4,672 to
   5,384 GWh), October-April −1.4%. H2 stays Supported under its rule; "rose" and the trend wording are replaced, and
   the report says the early low end cannot be separated from reconstruction.
3. **Per-lake claim tied to its metric (finding 3).** All seven Theil-Sen winter-share trends have intervals above
   zero; on H2's period difference Manapōuri is +1.2 (−1.9 to +4.6). Column added to the lake table; Figure 4's
   caption (and `code/figures.py`'s caption string) updated.
4. **Win count explained (finding 4).** 89.7% of origins had a positive slope (every origin year from 1982), putting
   E2's 10% quantile above E0's; at 85.1% of those, the outcome landed above E2's quantile, where the higher quantile
   wins. The seven largest E2 losses (1991, 1992, 2000, 2001, 2005, 2007, 2011) are listed.
5. **What the backtest cannot distinguish (finding 5).** Added to "does not show": with a +1.0% per decade trend
   (population R +0.008), an R at or below −0.041 occurs in 19.5% of the reviewer's simulated histories.
6. **Security-of-supply wording (finding 6).** "That is the failure that matters for security of supply" replaced;
   "if it continues" tied to the step pattern.
7. **Gates (finding 7).** G1 omissions added to Limits (gap-filling donor correlations fitted over later decades; the
   2025 data vintage at every origin). Wānaka described as a natural outflow, not a controlled lake. Queen et al.
   marked as checked against the abstract. G5 re-run with the reviewer's re-labels.
8. **D3 label (finding 8).** The S9 paragraph's closing clause now carries "(exploratory, D3)".

The first-version report is kept in git (37b911e).

## D5 (2026-12-06 07:53 NZDT, after the results; confirmation pass)

The confirmation pass (review/confirmation.md) found all eight findings fixed and recommended publication. It
raised one optional point, N1: "the bound that decides Refuted is calibrated" was slightly strong. Across the five
synthetic worlds the truth lay above the upper bound in 1.0% to 4.5% of histories against a nominal 2.5%, each
with about 1 to 1.5 points of Monte Carlo error. Accepted. The verdict bullet, the Deviations summary and the D4
line now say "close to calibrated on synthetic histories". No number or verdict changed.
