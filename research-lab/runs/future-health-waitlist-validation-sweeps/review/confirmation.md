Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: future-health-waitlist-validation-sweeps

Started 2026-12-08 18:24 NZDT. This pass checks D6 (commit 1ade142e) against my review of 15:01. I checked every new
number against `d6_checks.json`, `analysis.json`, `explore_checks.json` and my own outputs in `review/reviewer_checks/`.
`overclaim_check.py --verify` passes (101 rows), and `attribution.py check` passes (6 claims). `report.html` was
rebuilt from the new `report.md`: it has the new title and its meta description is this study's own. The figure
captions contain no stale claims.

## Overall call: **publish with edits**

The substantive fixes are in. H1a is uninformative, the lead's tag is Inconclusive, H1b is described as narrow and H2
is scoped to the FSA list. Two leftover wording edits are needed (items 1 and 2 below); the other three are optional.
None changes a verdict.

## Findings, one by one

1. **H1a automatic: resolved.**
   - The verdict block, the Key results table and "It does not show" all call H1a uninformative, and the computed
     "Refuted" stays visible as the mechanical outcome.
   - The cited numbers match `power_checks.json`: at least 161 flags needed, 21-56% injected, A_net 0.00 and RR
     0.30-0.33 across 15 runs.
2. **Frequency mistaken for share: resolved.**
   - The new title, the verdict line ("Inconclusive … H1 Refuted, through H1b alone"), the "Why H1b is narrow" bullet
     and the plain terms are all correct.
   - The figures match: 11-92 cell-months; bars of 12.9%, 33% and 97% (4 × 3.217%, 4 × 8.32% and 4 × 24.1%); V3
     moving from 0.84 to 0.84-0.87.
   - "A few dozen" fits 11-32 sweeps.
3. **Synthetic noise: resolved.**
   - Stated in "Why D1 replaced…", in the limits and in G4: SD 0.07 against 0.37; 1.6% against 24.1%; the D1
     un-netted share's bias +0.12 and coverage 0%.
   - The README lesson has been added.
4. **Verdicts under each statistic: mostly resolved.**
   - The three-row table is correct: S9 4.39 (1.84 to 47.3) and 1.33 (1.04 to 1.69); un-netted 0.30 (0.146 to 2.94);
     netted 0.00.
   - H1b's robustness now rests on S9 (recall 48-85%, `raw_recall.json`).
   - Still missing: the S9 secondary bullet keeps only "flags noise whenever counts fall". It does not add that its
     raw-D thresholds were set when stocks were far smaller (see edit 2). The same omission causes new problem A
     below.
5. **V3 confounded by stock size: resolved.**
   - The lab's own recomputation, `d6_checks.json`, gives 0.9126 (0.8255 to 1.0109), 1,009 observed against 1,105.6
     expected. That matches my 0.913 (0.825 to 1.011) exactly, and its crude-ratio check equals `explore_checks.json`.
   - The report now says "no more common", and it notes that 2022-23 was chosen after the results.
6. **H2 scoped to the FSA list; electives unreported: resolved.**
   - "FSA" now appears in the title, the H2 header, the Key results table and the bullets.
   - The report states that H2 is uninformative about the detector's sensitivity. "Hardly fell, if at all" replaces
     "did not fall" in the H2 block.
   - The elective figures match `d6_checks.json`: Canterbury 3,703 to 3,160; West Coast 98 to 58; Southern 2,582 to
     2,667; −0.087 / 0.00 / +0.104 against +0.047 / +0.123 / +0.137.
   - I checked that the "others" median of exactly 0.00 is genuine: Lakes and Tairawhiti have identical November and
     March totals.
   - The lab's totals drop "<5" rows, while the study's own convention (D1 item 4) counts them as 2. My imputed
     figures (Canterbury 3,715 to 3,184) give the same direction, so this is optional edit 5 only.
7. **National-pattern claims: resolved.**
   - Every figure matches `d6_checks.json` `national_seasonal`: 10.8%, 8.6%, 4.0%, 13.5% and 17.1%; the Auckland
     revision from 8,220 to 11,348; Hawke's Bay 3,047, 6,412 and 3,393.
   - D6 item 7 corrects D5.
   - **I accept the lab's correction to my note.** The December-to-January rise ranged from 629 (2018) to 8,206 over
     2016-2026, with 2,765 in 2019 and 1,827 in 2020. My "2,863 to 8,206 since 2019" was wrong; that range holds only
     for 2022-2026.
8. **S5 names: resolved.** `d6_checks.py` asserts that the as-is values equal `analysis.json`. The normalised values
   (0.683, 0.760, 0.908, 0.988) match my `s5_survival.json`, and the report says "68-99%".
9. **D3 time: resolved.** Both the deviations table and D6 item 9 now say "about 15:23 (reconstructed)".
10. **South Canterbury caveat and V2 flags: resolved.**
    - The persistence caveat is in the report, with Lakes 446 to 185 to 570.
    - The V2 row lists the district flags: Auckland (Oct 2024), Hawke's Bay (Feb 2025), South Canterbury and
      Tairawhiti (Jun 2026). These match `explore_checks.json`.
11. **G3 labels: resolved.** The report and `results/plausibility.md` now describe the invariant as a telescoping
    identity over the 426 imputed-complete cells (384 with no masked month), and say the 56 zero-threshold cells
    contribute one flaggable window month.
12. **Housekeeping: resolved.**
    - D5 and D6 are in the deviations table.
    - The plain terms are 298 words.
    - The A interval is marked "conditional on F > 0", with 153 of 2,000 resamples dropped.

## G5 rows I had relabelled, now replaced

| Row | Sentence | My judgement |
|---|---|---|
| 1 | Title | Supported |
| 69-72 | Plain terms | Supported |
| 76 | Plain terms | Supported |
| 75 | Plain terms (electives) | Exploratory-labelled. All four named districts fell in both February and March |
| 82 | "No visible dent in the FSA list" bullet | Supported |
| 84 | "It shows" bullet on the national pattern | Supported |
| 97 | H1b's robustness rests on S9 | Supported |
| **80** | "…the plan's own detector gives 1.33 (1.04 to 1.69; S9), and the 15% rule … 0.91 (0.83 to 1.01), so sudden drops were no more common." | **Overstated** (new problem A) |
| **74** | "Specialist-assessment counts did not drop in December or January" | **Partially supported.** Nelson Marlborough fell by 7 in December (3,579 to 3,572), and the H2 block itself says "hardly fell, if at all" |
| 73 | "Sudden drops did not become much more common" | Acceptable, but S9's upper bound of 1.69 is a 69% rise (optional edit 4) |

## New problems introduced by the edits

**A (minor, must fix).** Row 80 and, more loosely, the end of the verdict block's "Other detectors" bullet both
conclude "sudden drops were no more common". S9's interval excludes 1, so that conclusion holds for the 15% rule
only. Read as written, the sentence contradicts the number just before it. The report never offers the likely reason
for S9's modest rise: its raw-D thresholds were set when stocks were far smaller. That reason is a hypothesis, not
something I tested.

No other new problems. Every new number I checked matches its stored output.

## Edits for publication

1. **Required.** In "It shows" (row 80) and the "Other detectors" bullet, attribute "no more common" to the 15% rule
   alone. Suggested wording: "Under the 15% rule, standardised for stock size, sudden drops were no more common
   (0.91, 0.83 to 1.01). The plan's own detector shows a modest rise (1.33, 1.04 to 1.69), which may partly reflect
   thresholds set when stocks were far smaller. Both are far below 4."
2. **Required.** In S9's "Why this is not evidence of sweeps", add the same scale caveat: its raw-D thresholds come
   from years with much smaller stocks, so larger window stocks alone can raise its flag rate.
3. **Recommended.** Plain terms row 74: change "did not drop" to "barely moved", keeping the section at 300 words or
   fewer.
4. **Optional.** Plain terms row 73: change "did not become much more common" to "did not become several times as
   common".
5. **Optional.** In the elective note, say that "<5" rows are left out, unlike the study's convention (D1 item 4),
   and that counting them as 2 changes no direction (for example Canterbury 3,715 to 3,184).

These are wording edits within D6's scope. They need no further review pass.
