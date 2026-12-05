# Independent review: hydro inflow stationarity backtest (draft 37b911e)

Reviewer: Fable 5.2, 2026-12-05 (NZDT). Scripts and outputs: `review/reviewer_checks/` (`rc1_recompute.py`,
`rc2_h2_decades_and_calib.py`, `rc3_refuted_error_rate.py`, with `rc1_output.txt`, `rc2_output.txt` and
`cache/rc3_*.log`).

## Verdict: publish with edits

The three preregistered verdicts stand: **H1 Refuted, H3 Refuted, H2 Supported.** No error was found in the data
build, the estimators or the numbers. The edits are to the explanation of why the Refuted verdicts are "fragile"
(the draft's reason is wrong, finding 1) and to how the seasonal shift is described (finding 2). I do **not**
recommend downgrading H1 and H3 to Inconclusive.

## What was verified

- **Provenance.** Commit order is as claimed: plan cd017ab (09:23:43) → code f3b348c (09:30:27) → D2 rule 57ed2c0
  (09:38:49) → D2 outcome and ×1.38 409b342 (09:46:58) → draft 37b911e (09:59:30).
  - `plan.md` is unchanged since cd017ab. `backtest.py`, `bt_lib.py` and `build_series.py` are unchanged since
    409b342.
  - Raw files were written 09:24-09:25, after the plan commit. The backtest outputs were written 09:47:34-09:48:16,
    after 409b342. `synthetic_blocks.csv` (09:46:14) postdates the commit of its selection rule.
  - File times cannot rule out an earlier, overwritten run, but nothing suggests one.
  - Raw hashes match `results/raw_sha256.txt`.
- **Series and energy.** Rebuilt from the nine raw CSVs with my own parser: daily national energy matches
  `energy_daily.csv` on all 34,518 days (largest difference 5e-7 GWh). Report 2's site table supports
  non-overlap:
  - Natural Pūkaki (127.02 m³/s) is separate from the with-Tekapo series (196.17);
  - Manapōuri 99550 is local inflow without the Mararoa, built by subtracting Te Anau outflow;
  - Wānaka outflow and Hāwea inflow are separate, and the Roxburgh tributary series (which would contain Wānaka) is
    not used;
  - Ōhau 98614(3) is the lake's total inflow.
- **Specific energy.** The latest row equals the last row on or before 2025-12-31 for all nine lakes. The ratios
  are physically plausible (implied effective heads of about 94-420 m, in the order of the downstream stations).
- **Leakage.** No member window ends after its origin (0 of 2,548 × members). The last outcome window ends
  2025-12-22. Origins are 1 January … 24 December, never 29 February. Slopes and quantiles use only that origin's
  members.
- **Estimator.** My own implementation (nested-loop Theil-Sen over all pairs, hand-written type-7 quantile and
  pinball loss, own window sums from raw files) gives R = −0.040931 at τ = 0.10 and −0.062118 at τ = 0.04, equal to
  the study's values. The E2 shift has the right sign (v + b × (Y − y)). The bootstrap is circular, over whole
  origin years, with 17 blocks of 3 truncated to 49. The H2 bootstrap resamples each period separately. The
  Diebold-Mariano lag is 104. CRPS was checked by reading the code only.
- **Bootstrap stability.** Over 40 other seeds (9,999 replicates each), the H1 upper bound ranges 0.044-0.048 and
  never reaches 0.05; H3's ranges 0.031-0.035. With block lengths 1, 2, 3, 4, 5, 7 and 10 the H1 upper bound stays
  0.039-0.047, so the verdict does not depend on seed or block length.
- **H2.** Recomputed Δ = +3.40 (31.0% → 34.4%). It is robust to the year definition (April-March +3.36,
  October-September +3.56), to dropping the energy weights (volume share +3.28) and to block length (lower bound
  +0.8 to +1.0 at blocks of 3, 5 and 10).
- **Report numbers.** Every number in the verdict bullets and tables was checked against `backtest_results.json`,
  `lake_trends.csv`, `year_loss_differences.csv`, `exploratory_winter.json` and `synthetic_*.csv`. No mismatch. The
  page's meta description is this study's own.

## Findings

### 1. The stated reason for "fragile" is wrong: the under-coverage is on the other side of the interval (medium; text, not verdict)

**Evidence.**
- In the study's own stored synthetic losses (`data/synthetic_year_losses.npz`), the 3-year-block interval misses
  the population R in 11.5% of histories. Split by side, in both settings:
  - the truth is **above the upper bound in 2.5%** of histories, exactly the nominal rate;
  - the truth is below the lower bound in 9.0%.
- Only the upper bound decides Refuted. The under-coverage affects the lower bound, which matters for Supported.
- ×1.38 is not "the factor that would correct" the coverage. Applied to the same histories it gives 98.0%
  coverage with no trend and 94.5% with the trend. ×1.2 already gives 96.5% and 93.0%. The widening is symmetric,
  so it moves the one bound that was already calibrated.
- My own simulations (200 histories each, own generator and backtest, `rc3`):

  | world | population R | interval coverage | truth above upper bound | Refuted fires |
  |---|---|---|---|---|
  | whole-year resampling, +1.5% per decade | +0.065 | 89.5% | 4.0% | **2.5%** |
  | whole-year resampling, +1.0% per decade | +0.008 | 88.5% | 4.5% | 19.5% |
  | 10-year blocks of consecutive real years, no trend | −0.031 | 94.0% | 1.0% | 66.5% |

  When the true improvement is just above the 5% bar, the rule says Refuted at about its nominal rate. Keeping
  multi-year persistence (10-year blocks) does not make the upper bound worse. Monte Carlo error on these rates is
  about 1 to 1.5 points.

**Recommendation on the headline.** Keep **Refuted** for H1 and H3. The preregistered rule gives it; D2 fixed,
before the result, that verdicts use the unwidened interval; and the bound that decides the verdict is calibrated
in every synthetic world tested. Inconclusive would rest on a correction aimed at the wrong tail.

"Fragile" may stay, but for the reasons that are true:
- **A thin margin.** The H1 upper bound is +0.046 against a bar of 0.05; the bootstrap puts 1.9% of replicates at
  or above 0.05 (H3: 0.7%).
- **Three years carry it.** Without origin years 1991, 2005 and 2011, R is +0.021 (H3: +0.025).
- **Untested dependence.** Real multidecadal regimes could behave differently from the synthetic worlds.

**Fix.** Rewrite the "Both Refuted verdicts are fragile" bullet, the plain-terms sentence about uncertainty, the
Limits entry "Intervals are too narrow" and D2's summary along these lines. Report the one-sided miss rates. Keep
the ×1.38 column as the pre-result sensitivity check it was, described as conservative and symmetric, not as a
correction. Add a D-entry (post-result, reviewer-prompted) for the one-sided analysis.

### 2. H2: the shift sits at the two ends of the record, not in a steady rise (medium; description)

**Evidence** (`rc2_output.txt`), South Island May-September share by period:

| 1932-41 | 1942-51 | 1952-61 | 1962-71 | 1972-81 | 1982-91 | 1992-01 | 2002-11 | 2012-25 |
|---|---|---|---|---|---|---|---|---|
| 29.1 | 29.2 | 32.0 | 32.9 | 32.2 | 31.7 | 31.4 | 35.3 | 38.1 |

- 1952-1976 against 1981-2001 is **−1.0 point**. The +3.4 comes from a low first 20 years (1932-51 against
  1952-76: +3.3) and a high last 24 (1981-2001 against 2002-25: +5.5).
- The pattern is the same in every South Island lake, including Wānaka, whose series is coded 200 (measured
  outflow) throughout. So it is not obviously one lake's reconstruction. It does not exclude a shared cause in the
  early record: Report 2 says modelled and correlated data were common in the first years, and most lakes were
  uncontrolled before the 1950s.
- In energy terms, May-September inflow is 15% higher in 1981-2025 than in 1932-1976 (4,672 → 5,384 GWh), while
  October-April is 1.4% lower.

**Consequence.** H2 stays Supported under its rule. But "rose", the linear "points per decade" slopes and the
+17.1 GWh a year May-September slope in S9 describe a two-step record as a trend. The study cannot tell a step
after 2002 from a continuing trend, or the low early period from reconstruction.

**Fix.** Add the period table and the two sub-period contrasts. State that 1952-2001 was flat. Add the
magnitudes (+15% and −1.4%). Say plainly that the early low end cannot be separated from record reconstruction.
Label the additions post-result.

### 3. "Every South Island lake" holds for the trend metric only (low to medium)

- `lake_trends.csv` supports the sentence as written: all seven Theil-Sen slopes have intervals above zero
  (Manapōuri's lower bound is +0.10 points per decade).
- On H2's own metric (period difference), Manapōuri is +1.2 points (−1.9 to +4.6) and Pūkaki +2.5 (+0.3 to +4.8).
- The trend intervals use a residual block bootstrap that was not checked on synthetic data.

**Fix.** Name the metric in the bullet, in "In plain terms" and in the Figure 4 caption, and add that Manapōuri's
period difference is not distinguishable from zero.

### 4. "E2 won in 35 of 49 years" reads as skill; it is mostly mechanical (low to medium)

- With an upward slope (every origin year from 1982), E2's 10% quantile is higher than E0's. Pinball loss at
  τ = 0.10 rewards a higher quantile whenever the outcome lands above it, which is most years. E2 therefore "wins"
  in ordinary years by construction and pays in dry ones.
- The three named years are the largest losses, but four more are of similar size: 1992 (−11,699), 2007
  (−10,459), 2000 (−10,265) and 2001 (−8,083). The seven worst years all had outcomes below the mean. 1991-92 and
  2000-01 are overlapping windows.

**Fix.** Say that the win count follows from the loss function and the sign of the slope, and list the other
losing years or point to the table.

### 5. What the backtest can and cannot distinguish (low to medium; add to "does not show")

In my simulations, a level trend of +1.0% of mean annual energy per decade gives a population R of about +0.01,
and an R as low as the observed −0.041 in 19.5% of histories; at +1.5% per decade (population R +0.065) it is
5.5%. The draft says the real R "sits at the centre of what a world with no trend produces". True (62% of
no-trend histories are at or above it), but a reader may take it as evidence of no trend. Add that the result is
also compatible with a small trend, worth less than the 5% bar.

### 6. Security-of-supply sentences go beyond what was tested (low)

- "That is the failure that matters for security of supply" is a judgement; no storage or demand was modelled.
- "More inflow in winter … would ease winter risk if it continues" is hedged, but with finding 2 the
  "if it continues" carries more weight than the text suggests.

**Fix.** Soften the first to say the losses fall in dry years, the cases the risk curves exist for. Keep the
second and tie it to the step pattern.

### 7. Gate notes

- **G1: real, with two omissions (low).**
  - Report 2 states that gap-filled periods use donor correlations fitted over the longest concurrent record, so
    early member values carry information from later decades. This affects E0 and E2 alike and is not
    label-correlated, but it belongs in the audit.
  - The backtest uses the 2025 vintage of every series, not what was available at each origin.
- **G2: passes.** `coverage.json` shows 310,662 of 310,662 lake-days; no fallback; no window dropped. The raw
  files are not in date order (199 out-of-order rows in each); the build keys on date and asserts no duplicates,
  so nothing is lost.
- **G3: passes, thinly.** Three traces match. All three take the raw-flow step from Pūkaki only, and two fall in
  1977. The national benchmark is a wide range (10-24 TWh), as D1 admits. My full rebuild from raw covers the gap.
- **G4, G7: not applicable** (no labelled data, no validation metric). Agreed.
- **G5: passes mechanically; three rows need re-labelling.**
  - Row 16 ("the factor that would correct that"): **Overstated** (finding 1).
  - Row 22 ("every one of the seven…"): **Partially supported** (finding 3).
  - The Limits row "Intervals are too narrow": **Partially supported** (the lower side only).
- **G6: passes** (9 claims). Spot-checked A2, A3, A5, A6, A8 against the stored Report 2 text, the raw files and
  the SOSFIP text, and A9 against the OpenAlex record: all hold, with the stated conditions. A9 rests on the
  abstract only, which the ledger says; the report's "agrees with" should carry "(abstract)", and note that the
  paper's region is the west of the South Island.
- **Label (low).** Wānaka is an uncontrolled lake; "nine controlled storage lakes" should read "nine lakes (eight
  controlled, plus Wānaka's natural outflow)".

### 8. D3 labelling (no finding)

The winter-window result is labelled exploratory at each of its four appearances (verdict bullet, secondary table,
"does not show", Deviations). The S9 paragraph's closing clause "in winter windows or overall" relies on it without
the label; add "(exploratory)".
