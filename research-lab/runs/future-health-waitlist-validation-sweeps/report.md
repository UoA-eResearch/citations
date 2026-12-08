# Did waitlist clean-ups drive New Zealand's specialist-appointment target? This design cannot say: clean-ups large enough to matter would barely change how often sudden falls occur, and the South Island validation months left district FSA counts rising

*Health NZ reports the share of people waiting for a first specialist assessment (FSA) who have waited under four
months. Between June 2024 and June 2026 that share rose from 61.5% to 66.1%. Health NZ has also said it ran "waitlist
validation": contacting long-waiting patients and removing those who no longer need the appointment. This study
asks whether the improvement came in the abrupt, one-month drops that such clean-ups would leave in the monthly
counts. It uses Health NZ's open waitlist extract: 20 districts × 37 specialties, January 2015 to June 2026. The plan
was committed before any count was tabulated, and the analysis code and a synthetic check before the code ran on the
real data.*

**Verdict: Inconclusive** (the lead's question is unanswered). By the preregistered rule H1 is Refuted, through
H1b alone. After the independent review, H1a is relabelled uninformative (D6, after the results).

- **The hypothesis.**
  - **H1a.** At least 25% of the June 2024 to June 2026 fall in FSA long-waiters (people waiting four months or more)
    came in abrupt-drop months for a district × specialty.
  - **H1b.** Such months were at least four times as common per cell-month as before.
- **The result.**
  - **Rates.** The confirmatory detector flagged **1.0%** of eligible window cell-months (50 of 4,978), against
    **3.2%** of baseline cell-months judged out of sample (186 of 5,781).
  - **H1b.** The rate ratio is **0.31** (95% interval 0.19 to 0.49): abrupt drops did not become four times as
    common. **Refuted, in a narrow sense** (below).
  - **H1a.** After netting out the drops expected anyway (deviation D1), the share of the fall attributable to
    excess abrupt drops is **0.00** (interval 0.00 to 0.00). The un-netted share is 0.30 (0.146 to 2.94, conditional
    on a positive fall). The rule gives Refuted; we report it as **uninformative**.
- **Why H1a is uninformative (D6).** The netted share can rise above zero only if the window flag rate exceeds the
  baseline rate, which needs at least 161 window flags; 50 were found. When the reviewer added sweeps carrying 21% to
  56% of the fall to the real series, the netted share stayed at 0.00 and the rate ratio at 0.30-0.33 in all 15 runs.
  The test would have said "Refuted" whatever the truth.
- **Why H1b is narrow.** In those injections, clean-ups carrying 25% to 100% of the fall touched only about 11 to 92
  of the 4,978 flaggable cell-months. The four-fold bar would need 12.9% of cell-months flagged under the
  confirmatory detector, 33% under the plan's detector and 97% under the 15% rule. H1b rules out only a
  near-universal rise in sudden drops.
- **Caution.** After the results, a check (D3) found that the confirmatory detector **is nearly blind in these data.**
  - **Recall.** In simulations on the real series, it caught only 1.5% to 7.8% of one-month removals of 20-60% of a
    cell's long-waiters.
  - **Why.** Long-waiter counts swing so much from month to month that each cell's 1st-percentile threshold is
    extreme: the median cell needs a fall of 78% beyond its local trend.
  - **Other detectors.** The plan's original detector catches 48-85% of the same removals (reviewer's check) and
    gives a ratio of 1.33 (1.04 to 1.69; S9), well under 4. The simpler "more than 15% below the local trend" rule
    (exploratory, after the results) gives 0.84 (0.74 to 0.95) against 2022-2023, or 0.91 (0.83 to 1.01) once stock
    size is allowed for: under that rule sudden drops were no more common. The plan's detector shows a modest rise;
    both are far below 4.

**H2 Refuted** (positive control, FSA list).

- **The hypothesis.** Health NZ announced its South Island waitlist validation project on 27 November 2025. Its
  four named districts (Canterbury, Nelson Marlborough, South Canterbury, West Coast) show abrupt drops in their
  district FSA long-waiter totals in December 2025 or January 2026, and Southern, which was not named, does not.
- **The result.** None of the four was flagged.
- **Why the result holds despite the detector.** The district detector has the same insensitivity: its thresholds
  ask for falls of 83-98% beyond trend. But the counts themselves hardly fell, if at all. In those two months no named
  district's total fell more than 2.4 log points (2.3%) below its local trend. All four were higher in January
  than in November: Canterbury's rose from 9,721 to 10,599. Figure 4 shows all five districts.
- **What it does not test (D6).** With no FSA fall to detect, H2 says nothing about the detector's sensitivity. The
  project covered "an appointment or treatment". Exploratory and untested: elective long-waiters in the named
  districts fell from January to March 2026 (Canterbury 3,715 to 3,184; West Coast 100 to 58; "<5" counted as 2, D7),
  while Southern rose (2,608 to 2,715). One season, and not a preregistered test, so this is suggestive only.

**H3 Inconclusive** (conversion test).

- **The hypothesis.** No more than half of the abrupt FSA drop volume is followed, within three months, by a rise
  in the matching elective short-waiter count of at least 10% of the drop. Such a rise is what assessed patients
  joining the surgery list would leave.
- **The result.** Only 19 flagged drops could be tested. The weighted converted share is **0.43** (0.21 to 1.00).
- **Why Inconclusive.** The interval straddles both bars. For scale: the same rule applied to ordinary, unflagged
  falls gives 0.67.

**Exploratory: the improvement came in the first half of each year, spread across many cells** (descriptive; D3,
reworded in D6).

- **The pattern.** In each of 2022-2026 the national long-waiter count fell into June. In 2022-2024 it fell from a March or
  April peak, by 10.8%, 8.6% and 4.0%. In 2025 and 2026 the fall started earlier (February, then January) and was
  larger: 13.5% (11,591 from the February 2025 peak) and 17.1% (13,741 from the January 2026 peak).
- **Caveats.** The February 2025 peak exists only in the latest vintage: Auckland's February 2025 count was later
  revised from 8,220 to 11,348. The 2025 fall also includes the reversal of Hawke's Bay's one-month spike (3,047,
  6,412 and 3,393 from December 2024 to February 2025).
- **Little of it was flagged.** Flagged cell-level drops add up to 827 people in the 2025 fall (11,591 from the
  February peak) and 629 in the 2026 fall (13,741 from the January peak) (S6).
- **Scale.** Over the whole window the count fell from 74,846 in June 2024 to 66,639 in June 2026. F, the fall summed
  over cells present in both months, is 8,192.
- **What this cannot tell.** A fall spread over months and cells fits more appointments delivered, steady
  validation, or both; abrupt-drop detection cannot separate them.

## In plain terms

New Zealand's health target for specialist appointments counts the share of people on the waiting list for a first
specialist assessment who have waited less than four months. It rose from 61.5% in June 2024 to 66.1% in June 2026.
A waiting list can shrink because people are seen, or because people who no longer need the appointment are taken
off after a check, which Health NZ calls "validation". Health NZ has said it ran such checks, including a South Island
drive in June 2025 and a South Island project from late November 2025. Validation is normal list upkeep. The question
here is only how much of the improvement it explains.

We looked at monthly counts of people waiting four months or more, for each district and specialty, from 2015 to
2026, to see whether sudden one-month drops, the mark a clean-up leaves, became much more common after mid-2024.

They did not become four times as common, the bar we set, but that result is narrower than it sounds. Clean-ups
large enough to explain a quarter of the fall would touch only a few dozen of about 5,000 district-specialty months,
too few to change how often sudden drops occur. So this study cannot say how much of the improvement validation
explains. It can say that sudden drops did not become several times as common.

In the four South Island districts named in the November 2025 project, specialist-assessment counts barely moved in
December or January: all four were higher in January than in November. Their surgery-list counts fell in February and March, a hint that was not tested.

The national count fell into June in each of 2022-2026; in 2025 and 2026 the fall started earlier and was larger. That could
come from more appointments, steady validation, or both.

## Data and definitions

- **Source.** Health NZ's waitlist detailed data extract, Q4 2025/26 vintage (ledger A1).
  - The FSA Waitlist sheet gives, for each month-end, district and specialty, the number waiting under 120 days (U)
    and the total waiting (T), January 2015 to June 2026. Counts of 1-4 are shown as "<5".
  - The file analysed is byte-identical to the one on Health NZ's page today (sha256 checked).
  - Four earlier vintages are used only for the vintage audit (S5).
- **Long-waiter count.** L = T − U, people waiting 120 days (about four months) or more. Rows with "<5" are left out
  of the detection (1,417 of 61,903 FSA rows, 2.3%). National and district totals count "<5" as 2 (sensitivities at 1
  and 4, S1).
- **Cells.** 475 district × specialty combinations appear in the data. 446 are eligible, with at least 36 baseline
  months of the detection statistic.
- **Baseline.** February 2015 to December 2023, leaving out March 2020 to December 2021 (COVID).
- **Window.** July 2024 to June 2026.
- **Confirmatory detector (D1).** For each cell and month, r(t) = ln((L(t)+1)/(L(t−1)+1)), and e(t) = r(t) minus the
  median of r over the six months either side (at least six defined). A month is flagged when all three hold:
  - the count was at least 20 the month before;
  - e(t) < ln 0.85, i.e. a fall of more than 15% beyond the local trend;
  - e(t) is below the cell's 1st percentile of baseline e.

  Of the 11,400 window cell-months (475 × 24), 4,978 were flaggable.
- **Why D1 replaced the plan's detector.** The plan's detector compared raw falls with a 99th percentile set while
  the count was growing. Before any real count was tabulated, a synthetic check (40 simulated worlds with known
  sweeps) showed that this flags ordinary noise whenever counts are falling.
  - **The plan's detector:** a 1.9% false-flag rate in clean window cells against 0.3% out of sample; the share
    overstated by 16 points; bootstrap coverage of the true share 0%.
  - **The trend-adjusted detector, with the netted share:** false-flag rates of 1.5% and 1.3%, bias −1.4 points,
    coverage 95%.
  - **The plan's detector is still reported,** as S9.
  - **But the synthetic worlds were too calm (D6).** Their month-to-month swings (SD of the log change 0.07) were a
    fifth of the real cells' (0.37), and the 15% rule fired in 1.6% of synthetic months against 24.1% of real ones.
    The D1 detector's own un-netted share also failed the synthetic check (bias +0.12, coverage 0%); only the
    netting passed, and in the real data the netting is what forces the share to zero.
- **Netted share (D1).** A_net = A × max(0, 1 − r_base / r_win), where A is the flagged drop volume divided by the
  national fall F, and r_base and r_win are the out-of-sample baseline flag rate and the window flag rate.
- **Uncertainty.** Every interval is a 95% percentile interval from 2,000 bootstrap resamples of the 20 districts,
  with seed 20261205. Districts are resampled because validation drives run district-wide.

## Key results

### Confirmatory

| | Statistic | 95% interval | Bar (Supported / Refuted) | Verdict |
|---|---|---|---|---|
| H1a, netted share of the fall | **0.00** | 0.00 to 0.00 | ≥ 0.25 with lower ≥ 0.15 / upper < 0.25 | Refuted by the rule; **uninformative** (D6) |
| H1a, un-netted share (reported) | 0.30 | 0.146 to 2.94 (1,847 valid resamples, conditional on F > 0) | — | — |
| H1b, rate ratio (window ÷ baseline) | **0.31** | 0.19 to 0.49 | ≥ 4 with lower > 1 / upper < 4 | Refuted (narrow) |
| H1 overall | | | both Supported / either Refuted | **Refuted** by the rule, through H1b; lead's tag **Inconclusive** (D6) |
| H2, named districts flagged (FSA totals), Dec 2025 or Jan 2026 | **0 of 4** (Southern not flagged) | — | ≥ 3 and Southern not / ≤ 1 | **Refuted** |
| H3, weighted converted share | **0.43** (19 drops) | 0.21 to 1.00 | ≤ 0.50 with upper < 0.75 / lower > 0.50 | **Inconclusive** |

**Verdicts under each statistic (D6).**

| Statistic | H1a share (95% interval) | H1a by the rule | H1b ratio (95% interval) | H1b |
|---|---|---|---|---|
| Plan's detector (S9, preregistered) | 4.39 (1.84 to 47.3) | Supported, mechanically: a share above 1 means flagged gross falls exceed the net fall | 1.33 (1.04 to 1.69) | Refuted |
| Confirmatory detector, un-netted | 0.30 (0.146 to 2.94) | Inconclusive | 0.31 (0.19 to 0.49) | Refuted |
| Confirmatory detector, netted (D1) | 0.00 (0.00 to 0.00) | Refuted, mechanically: above 0 needs at least 161 flags | 0.31 (0.19 to 0.49) | Refuted |

**Coverage of H3.** Of the 50 flagged drops:
- 13 are in specialties with no elective counterpart;
- 10 fall too late for a three-month follow-up;
- 8 have no matching elective series;
- 19 could be tested.

**H2, district totals: change beyond the local trend.**

| District | Dec 2025 | Jan 2026 | Fall the detector required |
|---|---|---|---|
| Canterbury | +1.1% | +5.2% | 93% |
| Nelson Marlborough | +1.2% | +2.2% | 83% |
| South Canterbury | +26.4% | +20.7% | 96% |
| West Coast | −2.4% | +7.3% | 98% |
| Southern (control) | +3.0% | +11.3% | 94% |

The changes are e × 100 (log points). Positive means the count rose relative to its local trend.

### How often cells fell abruptly (Figure 2)

| Period | Confirmatory detector | 15% rule alone (exploratory) |
|---|---|---|
| 2015 | 26.8% | 73% |
| 2016 | 25.3% | 70% |
| 2017 | 20.3% | 63% |
| 2018 | 10.8% | 46% |
| 2019 | 3.9% | 36% |
| 2022 | 1.4% | 26% |
| 2023 | 0.9% | 22% |
| Jul 2024-Jun 2025 | 1.1% | 21% |
| Jul 2025-Jun 2026 | 0.9% | 20% |

**How to read this.**
- **Baseline years use out-of-sample thresholds** (each year judged against the other baseline years).
- **The early years' high rates come from small, volatile counts.** The national long-waiter count was 563 in June
  2017 (Figure 1).
- **Against 2022-2023 alone,** the confirmatory detector's ratio is 0.92: a baseline rate of 1.1% against 1.0% in the
  window.

### Secondary analyses (preregistered, as amended by D1)

- **S1, detector grid.** The netted share is 0.00 in all ten variants:
  - relative bars of 10%, 15% or 20%, crossed with the 95th or 99th percentile;
  - "<5" counted as 1 or 4;
  - a minimum count of 10 or 50.

  The rate ratio stays between 0.31 and 0.48.
- **S2, excess beyond trend.** Counting only each flagged drop's excess over the local trend, the share is 0.35
  un-netted and 0.00 netted.
- **S3, the June 2025 drive.** No district total was flagged in May-July 2025, South or North.
- **S4, elective long-waiters.** 7 flags. Window rate 0.2% against 0.9% at baseline: a ratio of 0.22 (0.03 to 0.53),
  with a netted share of 0.00.
- **S5, vintages.**
  - Of the volume flagged in the Q4 2025/26 file, the share also flagged in the earlier vintages covering those months
    is 68% (the file ending March 2025), 76% (Q1 2025/26), 91% (Q2) and 99% (Q3), with district names normalised
    (D6; 63% and 74% before "Hawkes Bay" was matched to "Hawke's Bay").
  - The two earliest vintages differ from the latest by up to 3,128 long-waiters nationally, in February 2025.
- **S6, timing.** The largest monthly flagged volumes were June 2025 (360), January 2025 (285) and June 2026 (249).
- **S7, adjusted four-month share.** Adding the cumulative flagged volume back to the list moves June 2026 from 66.1%
  to 65.3%, and June 2025 from 61.4% to 60.9%.
  - This is an upper bound on the distortion from flagged drops, because some of the people removed would have been
    seen.
  - It covers only abrupt drops the detector catches.
- **S8, seasonal pattern at baseline.** Out-of-sample flag rates by calendar month, 2016-2019 as planned (D4): June
  had the fewest (2.8%, 3 of 108), and March (12.9%), January (12.5%) and May (12.2%) the most. Pooling all baseline
  years gives the same ordering at lower levels (June 1.1%, March 5.9%). So June, the month the target is reported,
  carried no seasonal excess of abrupt drops before the window.
- **S9, the plan's original detector.**
  - **Rates.** Window flag rate 11.1% against 8.3%: a ratio of 1.33 (1.04 to 1.69).
  - **Shares.** Un-netted share 4.39; netted share 1.09 (0.22 to 7.96).
  - **Why this is not evidence of sweeps.** In synthetic worlds this detector flags noise whenever counts fall (D1),
    and the national count did fall through much of the window. Its thresholds are also absolute falls set over
    the 2015-2023 baseline, when stocks were much smaller (national long-waiters 12,083 in June 2019 against 74,846
    in June 2024), so larger window stocks alone can raise its flag rate (a likely explanation, not tested; D7). A share above 1 means the flagged gross falls
    exceed the net fall, so it cannot be read as a share of the improvement.

### Exploratory checks after the results (D3)

| Check | Rate ratio (95% interval) | Netted share | Note |
|---|---|---|---|
| V1: thresholds from months with a count of at least 20 | 0.27 (0.10 to 0.45) | 0.00 | Only 126 cells eligible; median cell needs an 88% fall |
| V2: baseline 2022-2023 only | 0.44 (0.28 to 0.64) | 0.00 | Leave-one-year-out thresholds come from a single year (12 months) against 24 for the window, so the two rates are less comparable. District flags in the window: Auckland Oct 2024, Hawke's Bay Feb 2025, South Canterbury and Tairawhiti Jun 2026 |
| V3: 15% rule alone, baseline 2022-2023 | 0.84 (0.74 to 0.95); standardised by stock size 0.91 (0.83 to 1.01) (D6) | 0.00 | 1,009 window flags against 1,105.6 expected at 2022-2023 stock-stratum rates; un-netted share 5.18, because flagged gross falls far exceed the net fall; 2022-2023 chosen after the results |
| District totals, 15% rule | 5.8% of window district-months against 12.0% in 2022-2023 | — | 28 of 480 against 57 of 475 |

**Injection recall in real cells** (Figure 3; 400 random window cell-months):

| Removal | Confirmatory detector | 15% rule alone |
|---|---|---|
| 20% | 1.5% | 72% |
| 30% | 1.8% | 87% |
| 40% | 2.2% | 93% |
| 60% | 7.8% | 99% |

**One district-month stands out descriptively.**
- **What happened.** South Canterbury's FSA long-waiter total fell from 309 in May 2026 to 66 in June 2026. Every
  large specialty fell, for example Ear, Nose & Throat from 106 to 17, Gynaecology from 43 to 4, and Respiratory from
  30 to 0.
- **Where it sits.** This is outside H2's test months, and the confirmatory district detector did not flag it.
- **What counts cannot tell.** Whether it reflects validation, extra clinics, a data change, or something else. It
  is reported as an observation, not an attribution.
- **Whether it lasts.** June 2026 is the last month available, so it cannot yet be told whether this fall persists.
  Other one-month district falls in the window reversed: Lakes fell from 446 to 185 in April 2026 and stood at 570
  by June.

## Figures

![Figure 1](results/figures/fig1_national.png)

*Figure 1.* National count of people waiting four months or more for a first specialist assessment, 2015-2026.
Caption: `results/figures/fig1_national.txt`.

![Figure 2](results/figures/fig2_rates.png)

*Figure 2.* Share of cell-months flagged, by period, under the confirmatory detector (a) and the 15% rule alone (b).
Caption: `results/figures/fig2_rates.txt`.

![Figure 3](results/figures/fig3_injection.png)

*Figure 3.* Simulated removals caught by each detector in the real series. Caption:
`results/figures/fig3_injection.txt`.

![Figure 4](results/figures/fig4_south_island.png)

*Figure 4.* The five South Island districts' long-waiter totals, July 2025 to June 2026, with H2's test months
shaded. Caption: `results/figures/fig4_south_island.txt`.

## What this does and does not show

**It shows:**
- **No large rise in sudden drops (narrow).** Sudden one-month falls in long-waiter counts did not become four times
  as common in 2024-26 under any detector tried. The plan's own detector gives 1.33 (1.04 to 1.69; S9), a modest
  rise, and the 15% rule, standardised for stock size, 0.91 (0.83 to 1.01), under which sudden drops were no more
  common. Both are far below 4. This rules out only
  a near-universal rise: clean-ups big enough to matter would not move these rates.
- **No visible dent in the FSA list from the South Island project.** It left no visible fall in the named
  districts' FSA long-waiter totals in December 2025 or January 2026. Their elective totals fell in February and
  March 2026 (exploratory, untested).
- **A fall spread over months and cells.** The national falls into June started earlier and ran larger in 2025 and
  2026 (13.5% and 17.1%) than in 2022-2024 (4.0% to 10.8% from a March or April peak), and mostly did not come as
  flagged cell-level drops.

**It does not show:**
- **How much of the improvement validation explains.** H1a is uninformative (D6): the netted share could not have
  risen above zero for any plausible amount of sweeping.
- **That validation removed few people.** Validation spread over many months, or removals made as part of routine
  booking, would not produce sudden drops. This study bounds only the abrupt component.
- **Why patients left the list.** The extract has no removal reasons and no counts of appointments delivered, so the
  lead's planned throughput check was dropped (plan.md section 2).
- **Anything about individual districts' conduct.** Validation is legitimate list upkeep. Health NZ names it among its
  2024/25 levers, alongside booking long-waiters and extra weekend clinics (ledger A5).
- **Whether conversion to surgery happened.** H3 tested only 19 drops, and ordinary falls are often followed by
  elective rises too.

**Limits stated in advance, and found later.**
- **The confirmatory detector has almost no power in these data.** This was found after the results. The synthetic
  worlds used to design it were far calmer than the real series (SD of the monthly log change 0.07 against 0.37) and
  had no near-zero early years (D6).
  - **What still stands.** H2's verdict for the FSA list rests on the counts hardly falling: no named district fell
    more than 2.4 log points below its local trend. H1b's narrow verdict rests on the plan's own detector as well
    (S9: recall about 50-85%, upper bound 1.69).
  - **What does not.** H1a: the netting turns any non-excess of abrupt drops into zero, and ordinary month-to-month
    churn dwarfs the net change (the un-netted share under the 15% rule is 5.18).
- **Revisions.** The data are revised between vintages (S5). Flags in the latest vintage survived 68-99% of the time
  in earlier ones (district names normalised, D6).
- **The mapping.** The FSA-to-elective specialty mapping (plan.md section 3) is a judgement. 14 FSA specialties have
  no elective counterpart.

## Deviations (full list in [deviations.md](deviations.md))

| # | When | What | Before or after results |
|---|---|---|---|
| D1 | 2026-12-05, before any count | Trend-adjusted detector replaces the raw one; H1a uses the netted share; S2 uses the local trend; S9 added (the plan's detector); "<5" elective rows count as 2 in S4 | Before |
| D2 | 15:25 | The file labelled "Q4 2024/25" ends in March 2025 and is relabelled; output otherwise identical | After (label only) |
| D3 | about 15:23-15:36 (start reconstructed from file times, D6) | Exploratory checks: V1-V3, injection recall, district 15% rule, South Canterbury's specialties, seasonal pattern | After; no verdict changes |
| D4 | 15:38 | S8 restricted to 2016-2019 as planned; first version kept | After; implementation fix |
| D5 | 2026-12-07 07:15 | G5 extended to two more sections; two sentences reworded | After; wording only |
| D6 | 2026-12-08 15:21 | Review fixes: H1a uninformative and the lead's tag Inconclusive; verdicts under each statistic; V3 standardised by stock size; elective note; national-pattern wording; S5 names normalised; D3 time; G3 labels | After; verdict relabelled |
| D7 | 2026-12-08 18:28 | Confirmation-pass edits: "no more common" tied to the 15% rule, the plan's detector a modest rise; S9 stock-size explanation (untested); plain-terms wording; elective totals with "<5" as 2 | After; no verdict changes |

## Gates

- **G1 (leakage).** The plan's audit lists what had been seen: only structure, plus elective aggregates from an earlier
  study. D1 was decided on synthetic data before any count was tabulated (commit `d7dc48c7`).
- **G2 (coverage).** `results/tables/coverage.json`: every stage reconciles. 1,417 masked rows; 29 ineligible cells;
  6,422 unflaggable window cell-months; 31 of the 50 flagged drops untestable for H3, with reasons.
- **G3 (plausibility).** `results/plausibility.md`.
  - **Expected ranges.** Written before the run; four observed values fell outside them, each explained.
  - **Hand traces.** Three, recomputed from the raw workbook with a different reader; all match exactly.
  - **Thresholds.** The cells' 1st-percentile thresholds have a median of e = −1.50 (a 78% fall beyond trend;
    `results/tables/threshold_summary.json`). For at least a tenth of cells the threshold is 0, because their
    baseline counts were mostly zero; in those cells only the 15% rule binds. Those 56 cells contribute one flaggable
    window cell-month in total (D6).
  - **National check.** The four-month share agrees with Health NZ's published results: 61.47% against 61.5% (June
    2024) and 66.12% against 66.1% (June 2026). June 2025 is 61.4% against 62.0%, a gap that reflects revisions in
    the later vintage.
- **G4 (error audit).** The synthetic check (`results/tables/synthetic_checks.json`) audits the detector and the
  bootstrap against known answers, but its noise was far calmer than the real series' (D6), so it did not protect
  the D1 decision. The injection tests in the real series audit recall (D3) and H1a's power (the review, D6); the
  latter is why H1a is reported as uninformative.
- **G5 (overclaiming).** `review/overclaim_check.md`.
- **G6 (attribution).** `results/attribution_ledger.csv`, 6 claims. The Q4 extract was re-downloaded and its hash
  matched.
- **G7.** Not applicable: no labelled sample.

## Review

- **Independent review:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh agent, 2026-12-08 15:01 NZDT: fix first
  (`review/review.md`). It rebuilt every confirmatory count exactly and found the inference overstated. Fixes are in
  D6; the lab checked each quoted number against the reviewer's output files and recomputed V3's standardised ratio,
  S5 and the elective totals in `code/d6_checks.py`.
- **Confirmation pass** by the same reviewer (Claude Opus 5.5), 2026-12-08 18:24 NZDT: publish with edits
  (`review/confirmation.md`). All 12 findings resolved apart from part of finding 4; two wording fixes and three
  optional ones, all applied as D7. No verdict changed.

## How to reproduce

```
cd research-lab/runs/future-health-waitlist-validation-sweeps
uv venv venv && uv pip install --python venv/bin/python -r code/requirements.txt
# data/raw/: the five extracts (results/raw_sha256.txt); Q1-Q4 2025/26 from Health NZ's
# "Health targets performance resources 2025/26" page, the March 2025 file from the
# auckland-nz-equity-adjustor-waitlist-did archive (git lfs)
venv/bin/python -I code/synthetic_checks.py   # D1's synthetic check
venv/bin/python -I code/analyse.py            # H1-H3, S1-S9
venv/bin/python -I code/gates.py              # G2 coverage, G3 hand traces and invariants
venv/bin/python -I code/explore_checks.py     # D3 exploratory checks
venv/bin/python -I code/d6_checks.py          # D6: V3 standardised, S5 names, elective totals, national pattern
venv/bin/python -I code/figures.py
venv/bin/python -I code/report_numbers.py
venv/bin/python -I code/build_report_html.py
```

## References

- Health NZ. Waitlist detailed data extract, Q4 2025/26 and earlier vintages.
  https://www.healthnz.govt.nz/publications/health-targets-performance-resources-2025-26 (A1, A2)
- Health NZ (11 June 2025). Outpatient waitlist validation: Health Specialties text messages.
  https://www.healthnz.govt.nz/news-and-updates/outpatient-waitlist-validation-health-specialties-text-messages (A3)
- Health NZ (27 November 2025). Health NZ South Island waitlist validation project. Archived 16 December 2025:
  https://web.archive.org/web/20251216022926/https://www.tewhatuora.govt.nz/news-and-updates/health-nz-south-island-waitlist-validation-project
  (A4)
- Health NZ (31 July 2025). Aide-Memoire HNZ00091204: Reducing the FSA waitlist by modernising specialist advice and
  care. https://static.info.content.health.nz/docs/publications/HNZ00091204-31-07-2025-Aide-Memoire-Reducing-the-FSA-Waitlist.pdf
  (A5)
- Health NZ. Health targets: results to Q4 2025/26.
  https://static.info.content.health.nz/docs/publications/health-targets-5-and-10-years-of-results-q4-25-26.pdf (A6)
