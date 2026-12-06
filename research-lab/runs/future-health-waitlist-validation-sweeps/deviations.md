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

## D3 (2026-12-05 15:15-15:27 NZDT; AFTER the confirmatory results; exploratory, no verdict changes)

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
