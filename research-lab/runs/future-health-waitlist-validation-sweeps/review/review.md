Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Independent review: future-health-waitlist-validation-sweeps

Reviewed 2026-12-08 (NZDT). This was a fresh-context review: I saw the run's files, not the lab agent's reasoning.
Scripts and outputs are in `review/reviewer_checks/` (my own reader and detector; nothing imported from `code/`).

## Verdict: **fix first**

The numbers are right. I rebuilt every confirmatory count from the raw xlsx with my own code and they match exactly.
The problem is the inference. **H1a's "Refuted" is mechanical.** The netted share could not have come out above zero
for any plausible amount of sweeping. When I injected sweeps carrying 21% to 56% of the fall into the real series,
A_net stayed at 0.00 every time. The headline and "In plain terms" then read "abrupt drops were not more frequent"
as "clean-ups did not drive the improvement". Sweeps big enough to carry 25-100% of the net fall would add only about
11-92 swept cell-months out of 4,978, so no rate test in this study can see them. H1a should be relabelled
Inconclusive (uninformative), and the lead's verdict tag should be Inconclusive. H1b can stay Refuted, but only as a
narrow claim. H2 stands for the FSA list. H3 stands. Most fixes are wording and relabelling plus a few added numbers.
No confirmatory rerun is needed.

## What I verified (no action needed)

- **Order of work.**
  - plan e4be95e3 (15:01), then code, synthetic check and D1 in d7dc48c7 (15:21:13).
  - `synthetic_checks.json` was written at 15:19:26, and the first `logs/analyse.log` at 15:22:41.
  - After d7dc48c7, `analyse.py` differs only by the S8_2016_2019 block (D4), and `lib.py` only by the vintage
    label (D2). The raw hashes match `results/raw_sha256.txt`.
- **Independent recomputation** (`r_read.py` with openpyxl, `r_core.py`, `r_main.py`). All of these match
  `analysis.json` and `explore_checks.json` exactly:
  - 475 cells, 446 eligible, median threshold e = −1.499 (a 77.7% fall);
  - window 50 of 4,978 flags, baseline 186 of 5,781, RR 0.312;
  - F = 8,192, flagged volume 2,478, A = 0.3025;
  - 15% rule: 1,009 of 4,978 against 1,019 of 4,222, RR 0.840;
  - no district flags in the window;
  - H2 e values (e.g. West Coast Dec 2025 −0.0237; Canterbury 9,721 → 9,943 → 10,599).
- **Masking.** "<5" appears only as a whole cell value (2,644 values in 1,417 rows), with no duplicate keys and no
  U > T. Seventy-one rows have T "<5" with U = 0, which is consistent. The clip at zero for imputed rows is harmless,
  and L ≥ 0 in every unmasked row. The window is Jul 2024-Jun 2026 (24 months).
- **H3** (`r_h3.py`). 19 tested, W 0.433; placebo n 1,189, W 0.670. Every mapped elective name exists in the sheet.
  A size-matched placebo (unflagged falls of D ≥ 20) gives 0.669, so the placebo comparison is fair. The mapping is
  sensible. H3 Inconclusive is correct.
- **Hand traces.** All three G3 hand traces reproduce (L, e and threshold).
- **Report numbers.** Every number I checked against `report_numbers.json`, `analysis.json` and
  `explore_checks.json` matches: the rate table, S1-S9, V1-V3, injection recall, the H2 table, coverage, S7 and S8,
  and the G3 national check.
- **G6.** `attribution.py check` passes. I spot-checked A1 and A2 (hashes), A3 (11 June 2025 notice: "national
  waitlist validation process … longer than 120 days for a First Specialist Assessment (FSA) or elective treatment …
  all Te Waipounamu districts … before the end of June 2025"), A4 (27 Nov 2025: the four district tags,
  "appointment or treatment", "approximately one month"), A5 (paragraph 13) and A6 (61.5%, 62.0%, 66.1%; 192,537 and
  196,677; milestone 65%). All are correct in role and conditions.
- **G1.** The leakage audit is adequate. I found no missed label-correlated field.
- **G2.** `coverage.json` exists and reconciles.
- **Framing.** The framing is neutral and does not blame any district.

## Findings

### 1. Major: H1a's refutation is automatic, so it carries no information

**Evidence.**
- A_net = A × max(0, 1 − r_base/r_win), with r_base 3.2% and r_win 1.0%. For A_net to be non-zero, r_win must exceed
  3.2%. That needs ≥ 161 window flags against the 50 observed.
- At the detector's measured recall (≤ 7.8% even for 60% removals), the 111 extra flags would take more than 1,400
  sweeps of 60%.
- Injection test (`r_power.py`, `power_checks.json`). I removed 30% of a cell's stock from a random flaggable window
  month onward, cell after cell, until the removed volume reached a target share of F, then reran the confirmatory
  detector and the netting:

  | True share of F | Runs | A_net | RR | Window flags |
  |---|---|---|---|---|
  | 0.21-0.23 | 5 | 0.00 in every run | 0.31-0.32 | 49-51 |
  | 0.36-0.40 | 5 | 0.00 in every run | 0.30-0.32 | 48-51 |
  | 0.53-0.56 | 5 | 0.00 in every run | 0.30-0.33 | 48-52 |

  The un-netted A actually fell as the true share rose: 0.23-0.26, then 0.21-0.23, then 0.16-0.17.
- So the test returns "Refuted" whatever the truth is. The detector also failed both of its positive controls: H2,
  and injection recall of 1.5-7.8%. The lab's own lesson (README: "let a failed control make the null uninformative
  rather than 'contradicted'") applies, as in `metascience-citation-context-replication`.

**Fix.**
- Relabel H1a **Inconclusive (uninformative)** in a post-result D-entry.
- Keep the computed "Refuted" visible as the mechanical outcome.
- Cite the injection result (my numbers, or rerun it in `explore_checks.py`).

### 2. Major: the headline and "In plain terms" mistake frequency for share; H1b is robust but narrow

**Evidence.**
- Sweeps carrying 25% of F took 11-32 swept cell-months in my injections, and 100% of F took 61-92, out of 4,978
  flaggable (0.2-1.8%). Gross month-to-month churn dwarfs the net change: the un-netted V3 share is 5.18.
- No rate can see sweeps of that size (`r_v3power.py`):
  - V3's ratio moves from 0.84 to 0.84-0.85 when sweeps worth 25% of F are added;
  - it moves to 0.86-0.87 when sweeps worth 100% of F are added.
- H1b's 4× bar would need 12.9% of cell-months flagged under D1 (641 flags), 33% under the plan's detector, and 97%
  under the 15% rule. Only sweeping most cells every month would reach it.
- So H1b Refuted is true and robust under every detector, but it rules out only a near-universal rise in abrupt drops.
- The lead's primary claim is the share (H1a), which this design cannot answer.

**Fix.**
- Publish the lead's `verdict_tag` as **Inconclusive**, with H1b reported as Refuted (narrow).
- The preregistered combination rule gives H1 = Refuted through H1b alone. State that beside the verdict and explain
  in the D-entry why the tag differs.
- If the lab keeps the rule-based tag, the verdict line must read: "Refuted on H1b only: abrupt drops did not become
  four times as common; whether sweeps carried 25% of the fall is unanswered."
- Rewrite these sentences:
  - title: "Sudden falls … no more common …";
  - plain terms: "If clean-ups had driven the improvement, sudden one-month drops … should have become much more
    common", "Neither happened" and "it agrees";
  - "H1b's verdict is backed by the post-result 15% rule".

  Suggested replacement: "Clean-ups large enough to explain a quarter of the fall would touch only a few dozen of
  about 5,000 district-specialty months, too few to change how often sudden drops occur. So this study cannot say how
  much of the improvement validation explains. It can say that sudden drops did not become much more common."

### 3. Medium-major: D1 was procedurally legitimate, but its synthetic evidence did not carry over to the real data

**Evidence** (`r_synth_noise.py`).
- The synthetic worlds' monthly log-change SD is 0.07. The real cells' SD is 0.37 (2022-23, L(t−1) ≥ 20).
- The 15% rule fires in 1.6% of synthetic flaggable months against 24.1% in the real data.
- The worlds also had no near-zero era and no count noise in small cells. So the per-cell 1st-percentile threshold
  looked harmless (96% recall) and turned out blind (median 78% fall required).
- plan.md section 4 promised "real-like … noise", and AGENTS.md section 12 requires the real data's variance. A pilot
  on separate data, such as the elective sheet or pre-2024 FSA months, would have caught this before the run.
- The D1 detector's own un-netted share also failed the synthetic check (bias +0.12, coverage 0%; `synthetic_checks.json`).
  The netting, not the detector, is what passed. In the real data the netting is exactly what forces zero.

**Fix.**
- Say this in "Why D1 replaced the plan's detector" and in "Limits".
- Add a README lesson: calibrate the synthetic noise to a separate real series before adopting a detector.

### 4. Medium: the verdicts under the alternative statistics are not stated plainly

**Evidence.**
- Under the plan's detector and statistic, which are the lead's literal definition (S9):
  - H1a A = 4.39 (1.84 to 47.3) meets the H1a "Supported" rule mechanically (A > 1 only because gross falls exceed
    the net fall);
  - H1b 1.33 (1.04 to 1.69) is Refuted;
  - H1 is Refuted.
- Under the D1 detector without netting, A = 0.30 (0.146 to 2.94) is **Inconclusive** (lower bound 0.146 < 0.15).
- The report hints at this ("depends on the netting") but never gives the verdicts.
- The S9 caveat "flags noise whenever counts fall" is incomplete. Its raw-D thresholds were set when stocks were far
  smaller, and raw falls scale with stock size, so larger window stocks alone raise its flag rate.
- The plan's detector is not blind: its recall in real cells is 48% / 65% / 72% / 85% for removals of 20/30/40/60%,
  with an 11% background (`r_rawrecall.py`). It gives H1b's narrow refutation better support than V3 does.

**Fix.**
- Add a three-row table (plan detector / D1 un-netted / D1 netted) with the verdict each would give.
- Rest H1b's robustness on S9 (preregistered, recall about 50-85%, biased upwards, upper bound 1.69).

### 5. Medium: V3's comparison is confounded by stock size and was chosen after the results

**Evidence** (`power_checks.json`, `v3_power.json`).
- The 15% rule's rate falls with stock size: 34-36% at L(t−1) 20-49, down to 5-8% at 500 or more.
- The window has more large cells than 2022-23.
- Within stock strata, the window rates match 2022-23: 1,009 flags observed against 1,106 expected at 2022-23 rates.
  The stock-standardised ratio is **0.91 (0.83 to 1.01)**, against the crude 0.84 (0.74 to 0.95).

**Fix.**
- Report the standardised ratio.
- Change "under both they were somewhat less common" to "no more common".
- Note that 2022-23 was chosen after the results (already labelled as post-result).

### 6. Medium: H2 is stated for "district counts" but tests only the FSA list; an elective-list signal is unreported

**Evidence.**
- The project covered "an appointment or treatment" (A4). `explore_checks.json` already holds elective e for
  February 2026: West Coast −0.31, Canterbury −0.11, Nelson Marlborough −0.04, South Canterbury −0.03, Southern −0.01.
  The report does not mention it.
- Elective long-waiter totals, January to March 2026 (`r_h2_season.py`):

  | District | Jan 2026 | Mar 2026 |
  |---|---|---|
  | Canterbury | 3,715 | 3,184 |
  | Nelson Marlborough | 1,302 | 1,193 |
  | South Canterbury | 380 | 366 |
  | West Coast | 100 | 58 |
  | Southern (control) | 2,608 | 2,715 |

- November-to-March log change, mean over the named districts: −0.10, against +0.02 for the median of the other 15
  districts and +0.11 for Southern. In 2024/25 the same figures were +0.065, +0.123 and +0.136.
- This is suggestive, not decisive: Canterbury's gap to Southern was similar in 2023/24 (−0.19 against −0.15).
- **The FSA verdict stands.** The FSA counts rose. The plan's raw detector and the 15% rule flag nothing in December
  or January either. Year on year, the named districts' November-to-January FSA rise, relative to the other 15
  districts, was +3.3 log points in 2025/26 against +7.3 (2024/25) and +5.1 (2023/24): no dent beyond a few points.
- But because there was no FSA event to detect, H2 did not test the detector at all. And February was outside H2's
  window, although a month-long project starting 27 November could still have been removing people then.

**Fix.**
- Say "FSA" in the title and in the "No visible dent" bullet.
- Add one exploratory line on the elective February-March pattern, with the caveat above.
- State that H2, as a positive control, was uninformative about the detector's sensitivity.

### 7. Medium-minor: the national-pattern claims (D5 and plain terms) are overstated

**Evidence** (`monthly_national.csv`).
- In 2022 and 2023 the count fell **every month from an April peak to June**, by 10.8% and 8.6%. In 2024 it fell
  4.0% from March. So "which the three years before did not show" is wrong as plain readers will read it.
- D5's "peak-to-June falls 2.0%, 4.3%, 1.6%" use the January-February maximum (`report_numbers.py` line 68), not the
  peak.
- "Jumped in January": every year since 2019 rose from December to January, by 2,863 to 8,206.
- The 2025 "February peak" (86,128) exists only in the Q4 vintage. Earlier vintages put February 2025 at 83,000,
  below January, because Auckland's February 2025 count was later revised from 8,220 to 11,348 (S5's 3,128).
- The January-to-June 2025 fall of 11,409 includes the reversal of Hawke's Bay's one-month spike in January 2025
  (3,047 → 6,412 → 3,393), which is present in every vintage.

**Fix.** Say: "the count falls into June every year; in 2025 and 2026 the fall started earlier (January or February)
and was larger (13-17%, against 4-11% from a March or April peak in 2022-2024)". Correct D5's wording.

### 8. Minor: S5's revision survival is understated by a district-name mismatch

**Evidence.** The two earliest vintages spell the district "Hawkes Bay", while Q4 has "Hawke's Bay". The index
alignment in `analyse.py` S5 therefore never matches Hawke's Bay flags. After normalising the name (`r_s5.py`),
survival is 68% rather than 63% (file to March 2025) and 76% rather than 74% (Q1 2025/26). Q2 and Q3 are unchanged.

**Fix.** Normalise district names before the comparison and update "63-99%" to "68-99%".

### 9. Minor: D3's timestamp is impossible

**Evidence.** D3 reads "15:15-15:27 NZDT; AFTER the confirmatory results". But D1 is 15:20, the commit is 15:21:13,
and the first confirmatory output (`logs/analyse.log`) was written at 15:22:41. The file times support the order of
work the report claims. Only the "15:15" is wrong.

**Fix.** Correct the start time (for example "15:23", reconstructed from file times) and say it was reconstructed.

### 10. Minor: the South Canterbury paragraph needs one more neutral caveat, and comparable swings go unmentioned

**Evidence.**
- June 2026 is the last month in the data, so whether the fall from 309 to 66 persists is unknown.
- Similar one-month collapses elsewhere reverted:
  - Lakes, April 2026: 446 → 185 → 327 → 570;
  - Hawke's Bay, January-February 2025: a spike and reversal of about 3,000.
- V2 also flags Auckland in October 2024 (8,868 → 6,471, the largest district fall in the window) and Hawke's Bay in
  February 2025. Neither is mentioned.

**Fix.**
- Add: "June 2026 is the last month available, so it cannot yet be told whether this fall persists. Several other
  one-month district falls in the window reversed within months."
- List the V2 district flags in the V2 row.

### 11. Minor: G3 has two hollow or mislabelled items

**Evidence.**
- The "window D sums to the June-to-June change" invariant is a telescoping identity and cannot fail.
- Its 426 cells are cells that are complete after imputation, not "cells with no masked month". Only 384 cells have
  no masked month, June 2024 included.
- The note "for at least a tenth of cells the threshold is 0 … only the 15% rule binds" is true but irrelevant. Those
  56 cells contribute one flaggable window cell-month in total.

**Fix.** Relabel the invariant and the 426. Add "these cells contribute one flaggable window month" to the threshold
note.

### 12. Minor: housekeeping

- The report's deviations table omits D5.
- "In plain terms" is 308 words, over the 300-word limit.
- "The counts themselves did not fall" (H2): Nelson Marlborough fell by 7 in December (3,579 → 3,572), and West Coast
  was flat. Say "barely moved".
- The A interval drops 153 of 2,000 resamples where F ≤ 0. This is disclosed ("1,847 valid"), but say it is
  conditional on F > 0.

## Gate summary

- G1: passes.
- G2: passes. The only unplanned exclusion is the bootstrap's F ≤ 0 resamples (finding 12).
- G3: passes, with two hollow or mislabelled items (finding 11).
- **G4: hollow for the D1 decision** (finding 3). The real audit, the injection test, failed, and that failure should
  set the verdict (findings 1 and 2).
- G5: passes mechanically. I relabel these rows:
  - row 1 (title): Partially supported (finding 6);
  - row 56: Overstated (finding 2);
  - row 58: Overstated (finding 2);
  - row 63 ("it agrees"): Overstated (finding 2);
  - row 65: Overstated (finding 7);
  - row 82: Overstated (findings 2 and 5);
  - the "It shows" bullet "No visible dent from the South Island project": Partially supported (finding 6).
- G6: passes (5 claims spot-checked).
- G7: not applicable.

## Reviewer scripts (`review/reviewer_checks/`)

| Script | What it does | Output |
|---|---|---|
| `r_read.py` | openpyxl reader of the raw sheets | `cache/*.csv` |
| `r_core.py` | Independent L, e, thresholds, LOO baseline and flags | |
| `r_main.py` | Confirmatory counts, F and H2 | stdout |
| `r_h2_season.py` | Seasonal and elective H2 checks | `h2_seasonal.json` |
| `r_bigdrops.py` | Large district-month falls | stdout |
| `r_power.py` | Stock-stratified V3; H1 injection power; plan detector on H2 | `power_checks.json` |
| `r_v3power.py` | Standardised V3 bootstrap; V3 injection | `v3_power.json` |
| `r_rawrecall.py` | Plan detector recall in real cells | `raw_recall.json` |
| `r_synth_noise.py` | Synthetic against real noise | stdout |
| `r_h3.py` | H3 and the placebo | stdout |
| `r_s5.py` | S5 survival with name normalisation | `s5_survival.json` |
