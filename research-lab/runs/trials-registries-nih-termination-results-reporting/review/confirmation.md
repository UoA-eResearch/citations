# Confirmation pass: trials-registries-nih-termination-results-reporting

Reviewer: Claude (Fable 5.2), 2026-12-02. Revision checked: commit `7801500` (working tree identical). Scripts:
`review/reviewer_checks/c6.py`, `c7.py`.

**Verdict: publish with edits.** The H1 verdict (Inconclusive) is unchanged and correct, and all nine earlier findings
are addressed or honestly re-scoped. One new sentence overstates: the ExPORTER cross-check is presented as a
robustness result, but it covers only the 19 ExPORTER-only trials that happen to be in the registry cohort; 118 others
were never examined, and a spot-check of them points the other way (new finding 1). That edit is required. The rest
are small text fixes. No further review pass is needed if the edits are made as written.

## What I checked

- `plan.md`, `link.py`, `fetch_cohort.py`, `fetch_outcomes.py` unchanged since the draft; `analyse.py` changed only by
  additions (plan-status staleness, Kaplan-Meier, a comment); preregistered numbers in `primary.json` are identical.
- Every number in `report.md` against `primary.json`, `exploratory.json`, `g4_whystopped_audit.json`,
  `g3_traces.json`, `cohort_counts.json`: all match. `report.html` carries the same text.
- Independent recomputation (c6, written without using `exploratory.py`): dilution counts 46 / 30 / 22 / 37 / 6 / 28,
  median 133.5 days; staleness 2/17 and 44/352; Kaplan-Meier cohort 34 and 925 with the stated shares and numbers at
  risk; trend series; ExPORTER overlap 528 of 529; 4.1% and 7.5%. All reproduce. The centre-award count (28) also
  reproduces from Grant Witness's own Activity Code column, a different route from the agent's regex on registry IDs.
- `g4_audit.py check`: the committed sample is reproduced exactly. `tools/attribution.py check`: passed (8 claims).
  `tools/overclaim_check.py --verify`: passed (32 rows).
- Goldt (2026) from the supplied full text: 422 studies, 7.8% against 3.1% halted at one year, disruptions include
  freezes. Agrees with the ledger and the report.

## The nine earlier findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | Placebo message overstated | Addressed | No bold claim; stated as a failed condition with 90-day (+0.9), half-year-only (-5.6) and unmatched (-6.1) figures; limits say it "says little". The causal "so" is gone from the plain summary. |
| 2 | "Same trials"; false "simple comparison" sentence | Addressed | "trials linked to the same grants (different trials ...)"; the sentence is deleted from report.md and report.html. |
| 3 | Exposure overstated, dilution undisclosed | Addressed | Counts in the verdict block and limits; all reproduce. 30 "before the deadline" uses the due date; against the due date + 30 days that the outcome uses it is 33. My earlier 37 did not require every linked grant to be reinstated. Either of the agent's figures is fine if the definition is stated. |
| 4 | 2026 trend figure wrong | Addressed | 72% (deadlines to 31 October) in report, plausibility, figure and caption; `figures.py` capped. |
| 5 | Stopping reasons not date-restricted | Addressed | Preregistered figure kept; 16/26 against 150/507 labelled exploratory; label definition, contested items and stratification stated in the report and the audit table. |
| 6 | Staleness denominators | Partly | Active-only figures reported and reproduce. D1 says the plan's three statuses are "also reported", but report.md gives no such figure. It is 1 of 15 against 41 of 325 (c6). Add it. |
| 7 | G3 partly hollow; gate scripts missing | Addressed | `g3_traces.py`, `g4_audit.py` added; tracking-only trace added; benchmark wording corrected; ledger times differ by row. See new finding 3 for a better benchmark. |
| 8 | Completion dates are post-exposure fields | Addressed | Stated in the limits. The five trials first registered after completion and after the disruption are not mentioned (minor; one clause would do). |
| 9 | Neutrality, DiD, clustering, deviations | Addressed | "cuts", "promise" wording gone; DiD and clustering caveats present; deviations listed. Not recorded: the unexposed trial's institute is the alphabetically first serial, not the first listed (harmless; add to D1). |

## New findings

### 1. The ExPORTER cross-check is one-sided and its robustness claim is overstated (moderate; required edit)

- **Evidence (c6).** ExPORTER links 665 trials to a grant terminated in the window. 528 are in the registry-linked
  exposed set; 137 are not. Of those 137, 19 are in the registry cohort (all classed unexposed; 4 fall in the primary
  window, all 4 on time) and **118 are outside it**, because they list no NIH grant on ClinicalTrials.gov. The
  "-0.3 (72 trials)" figure moves only the 4. The report gives the 528-of-529 direction (precision of the registry
  link) and not the other (the registry link finds 528 of 665, 79%).
- **Spot-check (c7; one API call for the 118 records, the study's own eligibility, window and outcome rules).** 115
  are interventional; 12 have results due in the primary window, none certified; **3 of 12 submitted on time** (25%).
  In the placebo window: 3 of 14. Pooled with the study's trials, the exposed share is 52 of 84 (62%), not 49 of 72.
- **What this does and does not mean.** Twelve trials, no comparator: NIH trials that do not list their grant are
  probably poorer reporters whether or not the grant was terminated, and the matching comparators for them (unexposed
  ExPORTER-linked trials outside the cohort) were not pulled. So this does not show an effect and does not change the
  verdict. It does show that the studied population is selected toward trials that register carefully, and that
  "other choices give the same picture" cannot rest on the ExPORTER line.
- **Fix.** (a) Reword the bullet and table row to "adding the 4 ExPORTER-linked trials already in the cohort: -0.3
  (72 trials)". (b) In "Who was linked" and "The link misses trials", state: ExPORTER links 665 trials to these
  grants; 137 are not registry-linked, 118 of them because they list no NIH grant, and those were not analysed.
  (c) Either report the 12 trials (3 on time) as an exploratory, uncontrolled observation with the caveat above, or
  say plainly that their outcomes were not examined. (d) Scope the headline population as "trials that list their
  NIH grant on ClinicalTrials.gov" in the standfirst or limits. A proper version (pull all ExPORTER-linked trials,
  exposed and unexposed, and rerun the matched analysis) would be a new deviation and is the natural follow-up; it
  is not needed to publish an Inconclusive result with the limit stated.
- G5 row 12 re-labelled **Partially supported** (below).

### 2. The plan-status staleness figure is promised and absent (minor)

- report.md "Process and deviations" and deviations.md item 1 say both status definitions are reported. Only
  `primary.json` holds the second, and on the all-status denominators (1/32, 41/988). Add "with the plan's three
  statuses, 1 of 15 and 41 of 325" to the stale-records bullet.

### 3. The DeVito benchmark can be made exact instead of "in line with" (minor)

- 51% (applicable trials due in 2019) against 40.9% is ten points apart; "in line with" is generous. Restricting to
  DeVito's window (likely applicable trials due January 2018 to September 2019) this data gives **41.7%** (120
  trials; c6). Use that figure; it is a real benchmark match. G5 row 28 re-labelled Partially supported until then.

### 4. Small errors and loose ends (minor)

- `plausibility.md`: "rose almost every year (flat only between 2017 and 2018)" - it also fell from 2015 to 2016
  (15.8% to 14.2%). Say so.
- Ledger A8: the ExPORTER file has 40,346 data rows, not 40,347 (the header was counted).
- Kaplan-Meier bullet: say the shares are unmatched, and that the cohort includes deadlines after 31 October
  (1 and 98 trials, censored).
- Stale-records bullet: the sentence reads as if "no update since March 2025" defines the denominator. Reword:
  "among trials still listed as recruiting or active whose anticipated completion date has passed, 2 of 17 ... had
  no update since March 2025".
- Restored-before-deadline: say "before the due date" (30), or use the due date + 30 days (33).
- `trend.png`: the terminated-grant line is drawn straight from 2021 to 2023 across 2022, a year with fewer than 10
  trials and no marker; and the "primary" shading starts mid-2024 although the window starts in March 2025. Break
  the line and align or drop the shading.
- G5 table: the limits section is covered by two rows only; "only a difference of about 13 points or more would have
  met the bar" and "The link misses trials" are not rows. The tool passes, so this is a note, not a gate failure.
- report.md lines 28-29 exceed the wrap width (cosmetic).

## G5 rows re-labelled

| Row | Agent's label | Mine | Why |
|---|---|---|---|
| 12 | Supported | Partially supported | The ExPORTER figure adds 4 of 137 ExPORTER-only trials; 118 were not examined (finding 1). |
| 28 | Supported | Partially supported | 51% against 40.9% is not "in line"; the like-for-like figure is 41.7% (finding 3). |

All other rows: agree. Rows 7, 9, 10, 14, 15, 31 (the ones rewritten after the first review) are now accurate.

## Gates

| Gate | Status |
|---|---|
| G1 | Passes. Post-exposure completion-date fields now disclosed. New selection point: the cohort is restricted to trials listing an NIH grant, and ExPORTER shows what that leaves out (finding 1). |
| G2 | Passes; 31,166 of 31,166, no fallback. The ExPORTER block is skipped silently if the file is absent; acceptable since it is exploratory and the dependency is stated. |
| G3 | Passes. Four traces (one hand-picked, disclosed), invariants hold, scripted. Benchmark can be tightened (finding 3). |
| G4 | Passes. Judgeable denominator, narrow concept and stratification disclosed, sample reproducible. |
| G5 | Tool passes; two rows re-labelled; limits thinly covered. |
| G6 | Tool passes (8 claims). Spot-checked A2 (full text), A3 (40.9%, 4,209), A5 (Federal Register text), A6 (file), A8 (recomputed; row count off by one). Roles and conditions are right. |
| G7 | Passes. Two blind labellers, 99/100, kappa 0.97; scoring scripted. The labelling itself (model calls) is not scripted, which is acceptable if stated. |

## Limits of this pass

- I did not rerun the 2,000-draw bootstrap (reproduced bit-identically in the first review; `analyse.py`'s
  preregistered section is unchanged) and did not re-fetch the four traces.
- c7 parses month-only completion dates as the month's last day and adds 12 months, as the plan does, but is my own
  short implementation, not `link.py`; treat 3 of 12 as a spot-check, not a result.
- Patel et al. (A1) was not re-read in this pass.
