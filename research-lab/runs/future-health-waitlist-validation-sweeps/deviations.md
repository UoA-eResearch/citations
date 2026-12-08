# Deviations from plan.md

## D1 (2026-12-05 15:20 NZDT; before any FSA or elective count was tabulated; prompted by the synthetic check)

`code/synthetic_checks.py` (results/tables/synthetic_checks.json) simulated 40 worlds of 20 districts × 30
specialties. Long-waiter stocks grow until mid-2024 and then decline, with sweeps injected into 15% of cells in the
window. **The detector as written in plan.md fails.**

- **Rates.** In clean cells it flags 1.9% of window months against 0.3% of out-of-sample baseline months. Falling
  stocks make ordinary noise cross a 99th percentile set while stocks were growing. H1b's rate ratio would show
  about 6× with no sweeps at all.
- **Share.** It overstates the share A by about 16 points (true share 0.09, detected 0.25), and the district
  bootstrap never covers the truth.

Changes, all made before any real count was tabulated:

1. **Trend-adjusted detector, used for H1a, H1b, H2, H3 and all secondaries unless stated.**
   - Let r(t) = ln((L(t)+1)/(L(t−1)+1)), and let m(t) be the median of r over t−6..t+6, excluding t, with at least 6
     defined values.
   - A month is flagged when e(t) = r(t) − m(t) < ln(0.85), i.e. a fall of more than 15% beyond the cell's local
     trend, **and** e(t) is below the cell's 1st percentile of baseline e (the mirror of the 99th percentile of
     falls).
   - Eligibility and the minimum stock are unchanged.
   - In the same synthetic worlds, the clean-cell window flag rate (1.5%) matches the leave-one-year-out baseline
     rate (1.3%). Recall of injected sweeps is 96%.
2. **H1a's statistic becomes the false-positive-netted share A_net = A × max(0, 1 − r_base / r_win).**
   - r_base and r_win are the leave-one-year-out baseline flag rate and the window flag rate (H1b's two rates).
   - About 1 in 85 baseline months exceeds a 99th percentile out of sample, so some flags are expected without any
     sweep.
   - In synthetic worlds, A_net − true share has median −0.014, and the district bootstrap covers the truth in 95%
     of worlds.
   - **Unchanged:** H1a's bar (0.25) and rules, and the bootstrap, which recomputes both rates in each resample.
   - **Also reported:** the raw (un-netted) share A.
3. **Two further secondaries.**
   - S9: the lead's raw detector exactly as in plan.md.
   - S2's excess attribution now uses the local trend rather than the window median: X = expected L(t) − L(t),
     where expected L(t) = (L(t−1)+1)·e^{m(t)} − 1.
4. **Electives (H3, S4).** Ethnicity rows marked "<5" count as 2 when summing to district × specialty. S4 applies
   the trend-adjusted detector to these imputed sums. Plan.md left S4's mask handling unstated.
5. **Environment.** uv venv (`code/requirements.txt`).

## D2 (2026-12-05 15:25 NZDT; after the results; labelling only)

1. **Vintage label.** The file labelled "Q4 2024/25" (`Waitlist-detail-extract.xlsx`) ends in March 2025, so it is a
   Q3 2024/25 vintage. It is relabelled in `lib.VINTAGES` and S5. A rerun of `analyse.py` gave output identical
   apart from the label (first output kept outside the repo). The archived Q4 2024/25 file that the lead found on
   the Wayback Machine was not fetched.
2. **Data start.** The extract's contents sheet says July 2015, but the FSA sheet starts in January 2015, and the
   plan used the data as found. This does not matter for the results: the early months fall in the near-zero
   long-waiter era (D3).

## D3 (2026-12-05 15:15-15:27 NZDT [start corrected in D6 to about 15:23, reconstructed from file times]; AFTER the confirmatory results; exploratory, no verdict changes)

**What the gates found after the run.**
- The national FSA long-waiter stock was near zero until about 2018: 563 in June 2017, then 2,270 (2018), 12,083
  (2019) and 74,846 (2024).
- In those years, log changes in small stocks are huge. The trend-adjusted detector's per-cell 1st-percentile
  thresholds are therefore extreme: the median cell needs a fall of 78% beyond trend.
- The leave-one-year-out baseline flag rate is driven by the early years: 27% of flaggable months in 2015, 25% in
  2016, 20% in 2017 and 11% in 2018, against 1.4% in 2022 and 0.9% in 2023.
- The synthetic worlds of D1 had no such near-zero era, so they could not reveal this.

`code/explore_checks.py` → `results/tables/explore_checks.json`:
- **V1, comparable-stock thresholds.** Baseline months only where L(t−1) ≥ 20, with at least 24 such months.
- **V2, modern baseline.** 2022-2023 only, leave-one-year-out between the two years.
- **Each variant reports** H1a, H1b, H2, H3 and S4.
- **District-total log changes beyond trend** for every district: Nov 2025-Feb 2026 for the five South Island
  districts, and May-Jul 2025 for all districts, for FSA and elective lists.

**D3, continued (2026-12-05 15:27-15:36 NZDT; after the results).** Added to `explore_checks.py` after the first
exploratory results:

- **V3, the 15% rule alone.** Flag when e < ln 0.85 (same stock and eligibility rules), with no percentile. Its
  baseline rate comes from 2022-2023, the years most like the window.
- **The confirmatory detector against the 2022-2023 rate alone.**
- **Injection recall in real cells.** Remove 20, 30, 40 or 60% of a cell's long-waiter stock from a window month
  onward, then test both rules.
- **District totals under the 15% rule,** including June flags by year.
- **The specialties behind South Canterbury's June 2026 fall.**

`code/figures.py` adds `results/tables/rates_by_period.csv`. `code/report_numbers.py` collects every reported number;
it was first named `numbers.py`, which shadows Python's standard `numbers` module when `code/` is first on the
path. The same script prints the national January-to-June change by year (descriptive).

- **Also checked:** none of the 50 confirmatory flags is a month in which the stock rose. Of the 1,009 window flags
  under the 15% rule, 18 are rises smaller than the local trend (26 of 1,019 in 2022-2023).
- **No verdict changes.** The preregistered verdicts stand as computed. The report labels every variant as
  post-result.

## D4 (2026-12-05 15:38 NZDT; after the results; implementation fix)

plan.md specifies S8 as flag rates by calendar month across **2016-2019**. The first version of `analyse.py`
pooled all baseline years (2015-2019, 2022, 2023). Both are now reported: `S8` (all years, first version kept) and
`S8_2016_2019` (as planned). `analyse.py` was rerun; nothing else in `analysis.json` changed (checked against the
previous output, which is kept outside the repo).

## D5 (2026-12-07 07:15 NZDT; after the results, before the independent review; wording only, no verdict changes)

G5 was extended to "Key results" and "What this does and does not show" (87 rows), because both earlier reviews in
this lab found disputed sentences outside the default sections. Every number in the scope section was checked
against `results/tables/report_numbers.json`, `monthly_national.csv` and plan.md. One sentence changed:
- "2022-2024 showed no such January-to-June fall" was too strong. The peak-to-June falls were 2.0% (2022), 4.3%
  (2023) and 1.6% (2024), against 13.5% (2025) and 17.1% (2026). It now reads "in 2022-2024 the same months fell
  only 1.6% to 4.3%".

Confirmed in the same pass:
- flagged volume February-June: 827 of an 11,591 fall in 2025, and 629 of 13,741 in 2026;
- V3 0.84 (0.74 to 0.95) and un-netted 5.18;
- S9 1.33 (1.04 to 1.69);
- H3 19 drops (placebo W 0.67);
- revision survival 63-99%;
- 14 unmapped specialties (plan.md section 3).
- "H2's verdict rests on the counts not falling at all" contradicted the verdict block, where West Coast was 2.4
  log points below trend in December 2025. It now reads "the counts barely moving: no named district fell more than
  2.4 log points below its local trend".

## D6 (2026-12-08 15:21 NZDT; AFTER the results; prompted by the independent review, Claude Opus 5.5, fix first)

The reviewer rebuilt every confirmatory count independently and found them exact; the inference is what changes.
Each number the review quotes was checked against its own output files (`review/reviewer_checks/*.json`) or recomputed
by the lab in `code/d6_checks.py` (`results/tables/d6_checks.json`). Every change here is post-result.

1. **H1a relabelled Inconclusive (uninformative).** The netted share is non-zero only if the window flag rate exceeds
   the baseline rate (3.2%), which needs at least 161 window flags against the 50 observed. The reviewer injected
   sweeps carrying 21-56% of the fall F into the real series (15 runs, `power_checks.json`): A_net stayed 0.00 and
   the rate ratio 0.30-0.33 every time. The test therefore returns "Refuted" whatever the truth is, and the detector
   also failed its positive controls (H2; injection recall 1.5-7.8%). Following the lab lesson "let a failed control
   make the null uninformative rather than contradicted", H1a is reported as uninformative; its computed "Refuted"
   stays visible as the mechanical outcome.
2. **H1 and the lead's verdict tag.** The preregistered combination rule (either part Refuted) still gives H1
   Refuted, through H1b alone. H1b's refutation is real but narrow: the 4-fold bar would need 12.9% of window
   cell-months flagged (641 of 4,978) under D1, 33% under the plan's detector and 97% under the 15% rule. Sweeps
   carrying 25-100% of F take only about 11-92 swept cell-months of 4,978 in the injections, and move the 15%-rule
   ratio from 0.84 to 0.84-0.87 (`v3_power.json`). The lead's question is the share (H1a), which this design cannot
   answer, so the lead's `verdict_tag` is **Inconclusive**, with H1b reported as Refuted (narrow) beside the rule-based
   H1. Title, verdict block, plain terms and "What this does and does not show" are rewritten accordingly.
3. **D1's synthetic check did not carry over.** The synthetic worlds' monthly log-change SD was 0.07 against 0.37 in
   real cells (2022-23, L(t-1) >= 20), and the 15% rule fired in 1.6% of synthetic flaggable months against 24.1% of
   real ones (reviewer's `r_synth_noise.py`, re-run by the lab). The D1 detector's own un-netted share also failed
   the synthetic check (bias +0.12, coverage 0%, `synthetic_checks.json`); only the netting passed. Stated in "Why
   D1 replaced the plan's detector" and in the limits; a README lesson is added.
4. **Verdicts under each statistic** are tabulated: plan's detector (S9) A 4.39 (1.84 to 47.3) would meet H1a's
   Supported rule mechanically (a share above 1 means gross falls exceed the net fall) and H1b 1.33 (1.04 to 1.69) is
   Refuted; D1 un-netted A 0.30 (0.146 to 2.94) is Inconclusive; D1 netted 0.00 is the mechanical Refuted. H1b's
   robustness now rests on S9 (preregistered; recall 48-85% for 20-60% removals in real cells, reviewer's
   `raw_recall.json`; upper bound 1.69) rather than on V3.
5. **V3 standardised by stock size.** The 15% rule's rate falls with stock size and the window has more large cells.
   At 2022-23 stratum rates the window would have 1,105.6 flags against 1,009 observed: ratio 0.91 (0.83 to 1.01),
   against the crude 0.84 (0.74 to 0.95). "Somewhat less common" becomes "no more common".
6. **H2 is about the FSA list.** "FSA" added to the title and bullets. Exploratory (not tested): elective
   long-waiters fell in the named districts from January to March 2026 (Canterbury 3,703 to 3,160; West Coast 98 to
   58; "<5" rows left out) while Southern rose (2,582 to 2,667); November-to-March log change, named-district mean
   -0.087, median of the other 15 districts 0.00, Southern +0.104 (2024/25: +0.047, +0.123, +0.137). Suggestive
   only. Because there was no FSA fall to detect, H2 did not test the detector's sensitivity. "The counts themselves
   did not fall" becomes "barely moved" (Nelson Marlborough fell by 7 in December).
7. **National pattern wording (and D5).** The count falls into June every year: from a March or April peak by 10.8%
   (2022), 8.6% (2023) and 4.0% (2024), against 13.5% (2025, from February) and 17.1% (2026, from January). D5's
   "2.0%, 4.3%, 1.6%" used the January-February maximum, not the peak, so its replacement sentence was still wrong.
   Every year from 2016 to 2026 rose from December to January (by 629 to 8,206). The 2025 February peak exists only
   in the Q4 vintage (Auckland's February 2025 count was revised from 8,220 to 11,348), and the 2025 fall includes the
   reversal of Hawke's Bay's January 2025 spike (3,047 to 6,412 to 3,393).
8. **S5 district names normalised.** The two earliest vintages spell "Hawkes Bay". Normalised, survival is 68% (file
   to March 2025) and 76% (Q1 2025/26), not 63% and 74%; Q2 and Q3 unchanged. "63-99%" becomes "68-99%".
9. **D3's start time.** "15:15" is impossible: D1 is 15:20, its commit 15:21:13, and the first confirmatory output
   was written at 15:22:41. The start is corrected to about 15:23 (reconstructed from file times).
10. **South Canterbury caveat.** June 2026 is the last month available, so whether its fall persists is unknown;
    other one-month district falls in the window reversed (Lakes, April 2026: 446, 185, 327, 570; Hawke's Bay,
    February 2025). V2's district flags are listed: Auckland October 2024, Hawke's Bay February 2025, South Canterbury
    and Tairawhiti June 2026.
11. **G3 relabelled.** The "window D sums to the June-to-June change" check is a telescoping identity, and its 426
    cells are cells complete after imputation (384 have no masked month, June 2024 included). The 56 cells with a
    threshold of 0 contribute one flaggable window cell-month in total.
12. **Housekeeping.** D5 and D6 added to the report's deviations table; plain terms cut to 300 words or fewer; the A
    interval is noted as conditional on F > 0 (153 of 2,000 resamples dropped).

## D7 (2026-12-08 18:28 NZDT; AFTER the results; prompted by the confirmation pass, Claude Opus 5.5, publish with edits)

The confirmation pass (`review/confirmation.md`) found all 12 review findings resolved except part of finding 4, and
asked for two wording fixes plus three optional ones. None changes a verdict.

1. **"No more common" tied to the 15% rule.** The plan's detector gives 1.33 (1.04 to 1.69), an interval that
   excludes 1, so "sudden drops were no more common" holds only under the 15% rule (0.91, 0.83 to 1.01). The verdict
   block's "Other detectors" bullet and the "It shows" bullet now say the plan's detector shows a modest rise and
   that both are far below 4.
2. **S9 explanation.** Added: the plan's detector compares falls with the 99th percentile of each cell's absolute
   baseline falls (2015-2023), when stocks were much smaller (national long-waiters 12,083 in June 2019 against
   74,846 in June 2024, `results/tables/monthly_national.csv`), so larger window stocks alone can raise its flag
   rate. Stated as a likely explanation, not tested.
3. **Plain terms.** "did not drop" -> "barely moved" (Nelson Marlborough fell by 7 in December, 3,579 to 3,572,
   `results/tables/explore_checks.json`); "did not become much more common" -> "did not become several times as
   common" (the plan's detector allows up to a 69% rise). Plain terms: 299 words.
4. **Elective totals.** `code/d7_checks.py` recomputes the South Island elective long-waiter totals with "<5"
   counted as 2, the study's convention for totals (`results/tables/d7_checks.json`): Canterbury 3,715 to 3,184 and
   West Coast 100 to 58 from January to March 2026, Southern 2,608 to 2,715. Every direction matches D6's sums,
   which left "<5" rows out; the report now quotes the convention's values.
