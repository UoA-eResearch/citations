# Confirmation pass: hydro inflow stationarity backtest (D4, commit 14063d91)

Reviewer: Fable 5.2, 2026-12-06 (NZDT). Same reviewer as `review/review.md`; no new scripts were needed.

## Verdict: publish

All eight findings are fixed. H1 Refuted (fragile), H3 Refuted (fragile) and H2 Supported stand. One optional
wording edit is noted below (N1, low); it does not block publication.

## Per-finding status

| # | finding | status | reason |
|---|---|---|---|
| 1 | Wrong reason for "fragile"; ×1.38 mis-described | **Fixed** | Fragility now rests on the thin margin, three years and untested dependence. One-sided miss rates are reported, and ×1.38 is described as a conservative, symmetric sensitivity check. Verdicts unchanged. See N1 for one word. |
| 2 | H2 is two steps, not a steady rise | **Fixed** | Period table, three sub-period contrasts with intervals, the +15% / −1.4% magnitudes and the reconstruction caveat are all in. The title and bullets no longer say "rose". |
| 3 | "Every South Island lake" tied to one metric | **Fixed** | Bullet, lake table (new column), "what it shows" and the Figure 4 caption (text file and `figures.py`) name the metric and give Manapōuri's +1.2 (−1.9 to +4.6). The unchecked residual bootstrap is stated. |
| 4 | Win count reads as skill | **Fixed** | "Largely by construction" is backed by the numbers; the four further losing years are named. |
| 5 | Cannot tell no trend from a small one | **Fixed** | Added to the verdict block and to "does not show". |
| 6 | Security-of-supply wording | **Fixed** | First sentence now says no storage or demand was modelled; the second is tied to the step pattern. |
| 7 | Gate notes (G1 omissions, Wānaka label, A9 abstract, G5 re-labels) | **Fixed** | Both G1 points are in Limits. Wānaka is described as a natural outflow. Queen et al. is marked as checked against the abstract. G5 rows rewritten. |
| 8 | D3 label in the S9 paragraph | **Fixed** | The clause carries "(exploratory, D3)". |

## Numbers checked

Every D4 number was checked against my rc1/rc2/rc3 outputs, or recomputed from the stored tables.

- **One-sided misses.** Recomputed from `synthetic_check.csv`: 3.0% above and 8.5% below in both settings; ×1.38
  gives 97.5% / 94.5%, ×1.2 gives 96.0% / 92.5%. These match the lab. My 2.5% / 9.0% and 98.0% / 94.5% came from
  re-bootstrapping the stored losses with another seed; the gap is one history in 200. **The report's wording holds
  under both**: most misses are below the lower bound, and the upper-side rate is close to the nominal 2.5%.
- **Simulations.** `postreview_simulations.txt` is identical to my rc3 logs, and
  `postreview_rc3_refuted_error_rate.py` differs from my script only in its header and RUN path.
- **Margin.** 2.1% of bootstrap replicates at or above 0.05 (H3 0.7%) with the study seed; mine was 1.9% (0.7%)
  with another seed. Consistent.
- **Three years.** R without 1991, 2005 and 2011: +0.021 (H3 +0.025). Matches.
- **Win mechanics.** Recomputed from `backtest_origins.csv`: 89.7% of origins have a positive slope, E2's quantile
  is above E0's at all of them, and the outcome is above E2's quantile at 85.1% of them. Matches. The seven named
  years have mean slopes of +7.0 to +20.7 GWh a year and outcomes 5.7% to 16.9% below the mean.
- **H2.** Period shares and the three contrasts match rc2 (−1.02, +3.32, +5.52). Energy 4,672 → 5,384 GWh (+15.2%)
  and −1.4% match rc1. Per-lake period differences match rc1 to the first decimal; interval ends differ by at most
  0.1 point (different seed).

## Other checks

- **Overstatement in the new text.**
  - "Largely by construction": supported by the win-mechanics numbers.
  - The two-step description: supported, and the report says it cannot tell a step from a continuing trend or the
    low early years from reconstruction.
  - "The bound that decides Refuted is calibrated": see N1.
- **In plain terms.** 299 words; no unexplained jargon. It carries the three-year caveat, the win mechanics in
  plain words and the two-ends description of the seasonal shift.
- **D4 labels.** Present on every new analysis: the fragility bullets, the period table, the lake-table column,
  the win mechanics, the "small trend" statements, the S9 clause, the Limits entry and the Figure 4 caption. Two
  additions carry no inline tag (the two G1 sentences in Limits and the Wānaka wording under Data); both are
  wording, not results, and are listed under D4 in the Deviations section and `deviations.md`. Acceptable.
- **G5.** `overclaim_check.py --verify` passes (65 rows). I would re-label row 18 as Partially supported until N1
  is applied; no other row disputed.
- **G6.** `attribution.py check` passes (9 claims).
- **report.html** is regenerated with the D4 text, and its meta description is this study's own.

## New finding

### N1. "Calibrated" is slightly stronger than 200 histories per world can show (low; optional)

**Evidence.** Across the five synthetic worlds, the truth lay above the upper bound in 3.0%, 3.0%, 4.5%, 4.0% and
1.0% of histories, against a nominal 2.5%. Each rate has a Monte Carlo error of about 1 to 1.5 points, so none is
distinguishable from nominal, but two sit above it.

**Fix.** Change the bold lead to "The bound that decides Refuted is close to calibrated on synthetic histories",
and the D4 summary's "the deciding upper bound is calibrated" likewise. The supporting sentences already give the
numbers and need no change.
