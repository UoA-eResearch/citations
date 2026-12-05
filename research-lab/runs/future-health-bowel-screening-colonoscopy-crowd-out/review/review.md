# Independent review: bowel-screening go-live and surveillance colonoscopy (draft 507274d)

Reviewer: Fable 5.2, fresh context, 2026-12-05 (NZDT). Scripts: `review/reviewer_checks/` (`decode_check.py`,
`reimpl.py`, `h2_contrib.py`, `misc_checks.py`; each takes the run directory as its argument, `python3 -I`).

## Verdict: publish with edits

All four verdicts (H1, H2, H3 Inconclusive; H4 Pending) stand, and they survive every check below. No reported
number is wrong. The edits are about three things the report gets wrong or leaves out: (a) the "16 districts with all
twelve months" claim is false for both H1 and H2; (b) the power figure of 14 points contradicts the report's own
statement that the standard error is too small; (c) the district series contain step changes of 30-50 points in the
heaviest-weighted districts, which the report describes only as month-to-month noise. Findings 1-4 should be fixed
before publication; the rest are wording or disclosure.

## What was verified and holds

- **Order of work (git).** Plan 7fde05f at 07:16:21; code and deviations 3ac6ed9 at 08:26:53; `results/env.txt`
  records the analysis starting at 08:27:15; result tables are dated 08:27-09:09 and first appear in 507274d.
  Between 3ac6ed9 and 507274d the only code changes are two new files (`figures.R`, `build_report_html.py`). D1
  (07:50) and D2 (08:11) rest on `synthetic_*.csv` files dated 07:49-08:22, and the synthetic scripts read only
  `cohorts.csv` and the presence-only `missingness_surv.csv`. Every figure quoted in deviations.md matches those
  tables.
- **Decoding.** An independently written decoder reproduces `diagnostic_extract.csv` (15,526 rows) and
  `waitlist.csv` (15,223 rows) exactly; all four raw hashes match. The response is complete (`IC` true, no restart
  token). The value dictionaries are capped at 100 entries and later values arrive as literal strings; the decoder
  handles both. Only the masked measures are queried. Masked and zero-denominator cells are set missing as planned.
- **Go-live dates.** All 20 dates in `build_panel.py` match the info.health.nz page (fetched again today). Cohort
  months, the Waitematā exclusion, Bay of Plenty as g = 0 and the window t ≤ 88 are coded as planned.
- **Estimator.** An independent implementation from four weighted cell means and cohort weights reproduces the
  primary exactly (−2.089), and also the pre-trend average (+5.308), S3 (−11.114), S5 (−5.363), H2 (−6.173), S3b,
  S1 and both placebos. Control group, base period, weights, `balance_e`, t(15) intervals and `verdicts.py` follow
  the plan and D1-D2 (one small gap: finding 9).
- **Randomisation.** My own 2,000 shuffles give sd 7.7 and p = 0.81 (stored: 7.88 and 0.80). Permuting all 19
  cohort months, Bay of Plenty's included, is sensible: the cohort structure is kept and a different district
  becomes the late control each time.
- **H3.** Early and late lists equal the dashboard's Region field (Northern and Te Waipounamu against the rest) and
  ledger B3. D = −9.175 (early −1.09, late +8.09), exact p = 0.1698 over 167,960 sets; November start −8.42,
  p = 0.2522. All reproduced independently. The verdict rule is applied correctly.
- **Report numbers.** Every number in the title, bullets, tables and "In plain terms" matches the stored tables
  (national 64.2% in 2017 and 45.9% in 2025; median monthly change 4.01; 446 cells; shuffle range −13.8 to +16.0).
  The page's meta description is this study's own.

## Findings

### 1. The primary does not average "16 districts with all twelve months observed" (moderate)

**Evidence.** `attgt_surv.csv` has no estimate for MidCentral (cohort 2019-11) at e = 5, 6, 7: its April-June 2020
cells are masked. `aggte(na.rm = TRUE)` then renormalises over the other cohorts, so those three event months
average 15 districts. plan.md said "only cohorts with all twelve months identified are included". plausibility.md
admits this (a paragraph added after the draft commit), but report.md still says "the 16 districts with all twelve
months observed", and the table says "16 of 19". MidCentral's estimates at e = 8-11 are −81 to −92 points, so its
in-and-out pattern matters: without MidCentral the primary is −1.36.

For H2 it is worse (`h2_contrib.py`). Only 9 of the 16 treated districts have the base month and all twelve months:
- West Coast contributes nothing: its base month is masked, so all twelve ATT(g, t) are missing. H2 is a
  15-district estimate at most, yet the table says "16 of 19" and the interval uses 15 degrees of freedom.
- Hutt Valley and South Canterbury lack their base month inside two-district cohorts. `did` treats an unbalanced
  panel as repeated cross-sections, so the cohort's base mean comes from one district and its post means from two,
  and the level difference between the districts enters the estimate.
- Using only districts observed in both months of each comparison gives −7.77 for urgent, against the reported
  −6.17 (surveillance: −2.08 against −2.09).

No verdict changes.

**Fix.** Say that MidCentral is absent at e = 5-7 and give the 15-district figure (−1.4). For H2, say West Coast
contributes nothing and that 9 districts are complete; correct "16 of 19"; give the both-months figure (−7.8) as a
sensitivity; note that the unbalanced mode compares different sets of districts across months. Record the
departure from the plan's wording as a D-entry (post-result, descriptive). Add the count of missing ATT(g, t) cells
to `coverage.json` (finding 10).

### 2. The power statement contradicts the report's own caveat (moderate)

**Evidence.** "Only an effect of about 14 points would have been detected four times in five" is
(2.131 + 0.866) × 4.72, from the bootstrap standard error. The sentence before it says that error is too small,
because the shuffled estimates have sd 7.9. On the randomisation spread the same calculation gives about 22-24
points. The figure is repeated under "It does not show". Fourteen is therefore a floor, not the detectable effect.

**Fix.** "At best about 14 points on the bootstrap standard error, and nearer 22 on the randomisation spread", in
both places and in the overclaim table (row 28).

### 3. Step changes in the largest districts are reported as ordinary volatility (moderate)

**Evidence** (`misc_checks.py`: six months after against six before, at least 30 points, to April 2022):

| district | month | step | weight |
|---|---|---|---|
| Canterbury | 2020-01 | +49 (37% → 82%; numerator 289 → 1,103 in one month) | 839 (27% of treated weight) |
| Nelson Marlborough | 2018-05 and 2019-07 | −46, then +44 | 305 (10%) |
| Bay of Plenty | 2018-04 | +34 | 882 (the largest weight; the main late control) |
| MidCentral, South Canterbury | 2019-08, 2019-07 | +34, +32 | 84, 109 |

Counties Manukau also rises from 70% to 100% over the three months from its go-live, and leaving it out moves the
primary from −2.1 to −5.5 (leave-one-out range −5.5 to −0.3, `reimpl.py`).

Changes of this size inside one month look like changes in recording or list management, not in service. The lab
cannot tell which, and the report should not guess; but they bear on three things it does say:
- "District figures jump around a lot from month to month" understates it. The limit is that the indicator may not
  be measured consistently over time within a district.
- They explain the event study's 12-point jump between e = −10 and e = −9 (Canterbury's cohort goes from −33 to
  +10), and much of the pre-trend average. With Canterbury's step removed the pre-trend average is +8.8 (reported
  +5.3) and the primary −1.6.
- Nelson Marlborough's first step falls three months before its go-live, so its pre-period ATTs run from +77 to 0.

G3 did not catch this: plausibility.md checks national totals and three cells, not district series.

**Fix.** Add the table above to plausibility.md and a limit to the report ("several districts show one-month step
changes of 30-50 points that may be recording changes; the estimate leans on them"). Add the leave-one-out range.
Post-result and descriptive.

### 4. "The pre-go-live check is not alarming" is overstated, and half of secondary S3 is missing (moderate)

**Evidence.**
- The guard was not triggered because the pre-trend interval is 31 points wide. D1 itself found the guard flags a
  real dip 8% of the time. Cohort-level pre-period ATTs run from −69 to +77.
- plan.md secondary 3 has two parts. The second, "the average pre-period effect over e = −6 to −1", is not in the
  report. From `event_study.csv` (S3 rows) it is −5.9: relative to month g−7 the share falls steadily, −1.0, −2.7,
  −4.6, −7.6, −9.3, −10.2. The main event study shows the same path (+10.7 at e = −6 down to 0 at e = −1). The
  −11.1 from S3 is mostly this slide before go-live, not a change after it.
- The table column "pre-period average (e −12 to −2)" for the two g−7 rows mixes months before and after the base
  month, which is not a pre-trend in the usual sense.

A fall that starts six months before go-live is the pattern D1 was written for, and a reader should see it. It is
not evidence of an effect of screening (the intervals are wide and finding 3 applies).

**Fix.** Replace "not alarming" with "the guard was not triggered, but the pre-period is too noisy for that to
reassure". Report the e = −6 to −1 average with an interval, and label the g−7 rows' pre-period column for what it
is.

### 5. The explanation of bootstrap against randomisation spread is a guess, and probably the wrong one (low-moderate)

**Evidence.** plausibility.md attributes the gap (4.7 against 7.9) to "common regional shocks, e.g. COVID-19
lockdowns", untested. Unweighted, the gap nearly closes: randomisation sd 4.5 against a bootstrap error of 3.8
(`reimpl.py`). The weights are concentrated (Kish effective number of treated districts 8.0 of 16; Canterbury 27%;
Bay of Plenty 29% of the control weight in 2020 and nearly all of it from mid-2021), and the steps of finding 3 sit in
those districts. Weight concentration plus district-specific steps is the better-supported reading. The report's
conclusion (intervals too narrow) is right. Two consequences: t(15) is generous when the effective number of
clusters is about 8, and the unweighted estimate (−5.4, randomisation p = 0.24) is the more stable of the two.

**Fix.** Drop the regional-shock explanation or mark it as a guess; state the effective number of districts and
the weight shares. Also say what the weight is: the mean of people waiting plus scoped, so districts with long
queues weigh more. Bay of Plenty (882) outweighs Auckland (329); "caseload" hides that.

### 6. Masked numerators are informative, and the report's description of masking is incomplete (low)

**Evidence.** Seven of MidCentral's eight masked surveillance cells have a published denominator (5 to 61) and a
numerator under 5: shares of at most 7-10% in the five cells with denominators of 40 or more. Dropping them removes
a district's worst months. That follows the plan, and the effect is small: with numerators of 0, 2 or 4 the primary
is −2.5, −2.4 or −2.2. But "cells with fewer than 5 people are masked" is not the whole rule, and the reassurance
about small districts does not cover this case. One such cell (October 2024) is in H3's baseline window.

**Fix.** One sentence: cells are also dropped when only the numerator is under 5, which removes some very low
shares; bounding them moves the primary by at most 0.4.

### 7. H3 wording and limits (low)

- "Follow-up waits there went 9 points worse relative to the other districts" reads as a deterioration. The early
  districts changed by −1.1; the others improved by 8.1. Say that. (Overclaim row 40: Partially supported.)
- The region-level test is easy to give: of the 6 ways to pick 2 of 4 regions, the observed split is the most
  negative, so the two-sided p is 2/6 = 0.33, and no region-level result could reach 0.05. This is stronger than
  "overstates the precision".
- Ledger B3's source says people are mailed their kit around their next birthday [paraphrased by the lab before commit; no source text is committed]. The
  extension therefore phases in over a year, and the five-month window holds under half of the new invitations,
  before any colonoscopy that follows. Add this as a condition in the ledger and a line under limits.
- The report says "waits" throughout for an indicator that counts people still waiting within target. The limits
  section covers it; "In plain terms" should say "on-time share" at least once more.

### 8. Blindness claims: two small inaccuracies (low)

- `snapshot.py` says it prints no outcome value. Its "non-numeric tokens" line prints the first ten distinct values
  of each measure, because every value is decoded as a string. These are bare counts with no district or month, so
  nothing was learned, but the claim should be corrected.
- plan.md quotes masked-cell counts by district that `snapshot.py` does not print. They came from a
  `build_panel.py` run before the plan commit, and that script was not committed until 3ac6ed9. Counts only, and
  disclosed in the plan; say where they came from.
- The smoke test on a "randomised fake panel" (D2 addendum) left no script or output. It cannot be verified.

### 9. D1 as coded differs slightly from D1 as written (low)

deviations.md says the pre-trend guard "still applies to both" specifications; `verdicts.py` applies it to the main
specification only. No verdict depends on it here. Either apply it to both or correct the text.

### 10. Gates

- **G1: real, with the gaps in findings 6 and 8.** Region is used only for the H3 groups. No other
  label-correlated field enters. Masking by numerator is the one outcome-correlated selection, named in the plan
  only as "possibly".
- **G2: present but thinner than planned.** `coverage.json` has the cell counts and no fallbacks. The plan also
  promised "the (g, e) cells identified"; that is not there, and the 11 missing ATT(g, t) cells (many more for
  urgent) are renormalised silently (finding 1). That renormalisation is an unplanned fallback inside the primary
  statistic.
- **G3: passes as far as it goes.** Three cells and three ATT(g, t) traces reproduce; the invariants hold; the
  Ministry comparison is real (I did not re-read the PDF figures beyond the national rows quoted). It missed the
  district step changes (finding 3). The invariant "the primary averages the 16 districts" is marked "yes" and is
  not true at e = 5-7.
- **G4, G7: not applicable.** No labelled data and no validation metric. Agreed.
- **G5: passes mechanically; I re-label four rows.** Row 7 ("16 districts") Partially supported; row 11 ("not
  alarming") Overstated; row 28 (14 points) Partially supported; row 40 ("9 points worse") Partially supported.
  The first-pass rewrites of rows 15, 38 and 40 were improvements.
- **G6: passes** (`attribution.py check`: 9 claims). Spot checks: B1 all 20 dates match the live page; B3 matches
  the release of 21 October 2025 (add the birthday phase-in condition); B4 matches the page text; B9's national
  figures are as quoted in plausibility.md; B6 resolves to the right paper. B1-B5 have an empty `role`. B2 rests
  partly on "search summaries" and is rightly marked conditional. Only the Parry paper's text is kept in
  `data/attribution_quotes/`; the web pages behind B1-B5 were not saved.

### 11. Framing and stigma

West Coast and Tairāwhiti are named only for masked cells, with an explicit note that this says nothing about their
services. That is fine. No district is ranked or blamed. Nothing in the title, bullets or "In plain terms" implies
no effect; "It does not show: that go-live had no effect" is explicit. If finding 3's table is added, describe the
steps as possible recording changes, not as failures of the named districts.

## Suggested order of edits

1. Findings 1 and 2: corrections to statements that are false or contradicted in the draft.
2. Findings 3 and 4: add the step-change table, the leave-one-out range and the missing S3 average; soften "not
   alarming".
3. Findings 5-9: wording, ledger condition, D-entry text.
4. Re-run G5 on the rewritten sentences. No re-estimation is needed; every added figure is descriptive and
   post-result, and should be labelled so.
