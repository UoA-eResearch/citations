# Plan (preregistration): did the 2025 NIH grant terminations silence trial results?

Lead: `trials-registries-nih-termination-results-reporting` (domain metascience; value 7, cost 2). Written
2026-12-02, before any results, status or stopping-reason field of any trial was read.

**Seen before this plan:**
- **The lead's text** and the scouting critic's note.
- **A novelty search** (OpenAlex, 2026-12-02). Patel, Liu & Jena 2025 (JAMA Intern Med, 10.1001/jamainternmed.2025.6088)
  count 383 of 11,008 NIH-funded trials linked to terminated grants (status at termination only). Goldt 2026 (SSRN,
  10.2139/ssrn.7398360) studies trial continuity: SSRN refuses automated reading, but OpenAlex's index of its full text
  matches "termination" and "suspension" and nothing on results, 12-month deadlines, FDAAA or results posting. No study
  of results submission by these trials was found.
- **Grant Witness NIH disruptions** (Zenodo record 24689736, version 2026-11-30, CC0; sha256 in `data/gw.zip.sha256`):
  5,736 disruptions, 5,593 distinct grant serials, 3,311 terminated between 2025-02-28 and 2025-08-15.
- **ClinicalTrials.gov design fields** for the 31,166 studies with an NIH grant as a secondary ID (`code/fetch_cohort.py`,
  pulled 2026-12-02 10:45 NZDT): id, NIH secondary IDs, study type, phase, primary completion date and type, start
  date, enrolment, FDA-regulated flags, lead sponsor. **Not** pulled: overall status, why stopped, results, submission
  tracking, certification or update dates.
- **Counts from those fields** (`code/link.py`, `results/tables/cohort_counts.json`): 529 trials linked to a
  terminated grant (exposed), 710 linked only to other disruptions, 29,927 unexposed. Eligible (below) with results due
  in the primary window: 70 exposed, 2,208 unexposed; in the placebo window: 48 and 2,401.

## 0. Design

**Population.** Interventional studies on ClinicalTrials.gov with at least one NIH grant number as a secondary ID
(type NIH), an ACTUAL primary completion date, and not withdrawn (actual enrolment of 0 excluded).

**Exposure (intention to treat).** A trial is exposed if any of its NIH grant serials (two-letter institute code plus
six digits, parsed from the secondary ID) appears in Grant Witness with Detailed Status Terminated, Reinstated
(confirmed) or Reinstated (unconfirmed) and an Earliest Disruption between 2025-02-28 and 2025-08-15. Reinstated grants
stay exposed. Trials linked only to other disruptions (freezes, terminations outside the window) are excluded from
both groups. Unexposed trials have no linked disrupted grant.

**Results due date.** Actual primary completion date + 12 months; a month-only date is read as the month's last day.
**Windows** (by due date): primary 2025-03-01 to 2026-10-31; placebo 2023-01-01 to 2024-12-31, before any
termination.

**Outcome.** Results submitted by the due date + 30 days. The submission date is the earliest of
`resultsFirstSubmitDate` and the earliest results submission recorded in `submissionTracking` (results submitted but
still in quality-control review count as submitted); posting dates are not used. Outcome fields are pulled once, after
this plan is committed (`code/fetch_outcomes.py`), and the pull time is recorded. Every trial due by 2026-10-31 has had
its 30-day grace period before the pull.

**Delayed-results certifications.** A trial with a certification submitted (`dispFirstSubmitDate`) before its due date
has a legally extended deadline; it is excluded from the primary analysis and included, by its original due date, in a
sensitivity analysis.

**Matching.** Coarsened exact matching of each exposed trial to unexposed trials in the same window on: institute
(the exposed grant's institute code, the unexposed trial's first serial; institutes with fewer than 5 exposed trials
across both windows pooled as "other"), phase group (early: early phase 1, 1, 1/2; late: 2, 2/3, 3, 4; not
applicable), probable applicable clinical trial (FDA-regulated drug or device and not phase 1) and due half-year.
Exposed trials without a match are reported and dropped from the matched estimate.

**Statistic.** Matched risk difference (exposed minus unexposed reporting share), weighting strata by their exposed
counts. 95% interval: cluster bootstrap over exposed grants (unexposed trials resampled within strata), 2,000 resamples,
seed 20261202.

## 1. Hypothesis and decision rule

- **H1:** in the primary window, the matched risk difference is at most -10 percentage points.
  - **Supported** if the estimate is <= -10 pp, its 95% interval excludes 0, and the placebo-window estimate is
    within +-5 pp.
  - **Refuted** if the primary 95% interval lies entirely above -5 pp.
  - **Inconclusive** otherwise, including when the primary meets its bar but the placebo does not.
- **Power, stated in advance:** with about 70 exposed trials and a reporting share near 50%, the interval is about
  +-12 pp before clustering, so Supported needs an observed difference of about -13 pp or more, and Refuted needs one
  above about +7 pp. An Inconclusive result is the likely outcome unless the effect is large; the report will give the
  estimate and interval either way.

## 2. Secondary analyses (reported, not confirmatory)

- Difference in differences: (exposed - unexposed) in the primary window minus the same in the placebo window, with a
  bootstrap interval.
- Logistic regression of the outcome on exposure and the matching variables; Kaplan-Meier time from due date to
  submission (censored at the pull), all exposed trials with primary completion after 2025-02-28.
- Strata: reinstated grants only against still-terminated grants.
- **Registry staleness:** among exposed and unexposed trials whose primary completion date was ANTICIPATED and fell
  before 2026-10-31, the share with no record update since 2025-03-01 that still list recruiting, active or not yet
  recruiting. Stopped trials that never updated their record never show a due date, so this measures what the primary
  analysis cannot see.
- `whyStopped` text of exposed trials: share mentioning funding, by a fixed keyword rule (funding, grant, NIH,
  terminat*, sponsor withdrew support), with an error audit of 100 records (G4) labelled blind by two labellers (G7).
- Cross-check against the 383 (Patel et al.) and 28 (NIH's April 2026 statement) counts.

## 3. Leakage audit (G1)

- No outcome-correlated field was read before this plan (list above). Due dates use the primary completion date, which
  can be updated after a trial stops; that is the registry's own clock and applies to both groups alike.
- The exposure comes from Grant Witness, independent of ClinicalTrials.gov results.
- The windows, matching variables, thresholds and seed are fixed here; the placebo window precedes every termination.

## 4. Other gates

- **G2:** `tools/coverage.py` stages: grant serials parsed, trials linked, eligible, matched, outcome fields retrieved.
  A failed API page is retried and then logged as an error, never as absence of results.
- **G3:** `results/plausibility.md` with the overall on-time share against published FDAAA-era benchmarks (DeVito et
  al. 2020: about 40% compliance), three trials traced by hand from registry record to outcome, and join invariants.
- **G4/G7:** the `whyStopped` audit above.
- **G5/G6:** overclaim check and attribution ledger before the review. Neutral wording: the question is politically
  salient, so the report leads with the placebo and the interval, not the point estimate.

## 5. Compute and data

CPU only, under 1 GB: ClinicalTrials.gov API v2 (open, no key; a browser-like user agent), Grant Witness (Zenodo,
CC0). A few hours of compute. The lab does not contact trial teams, sponsors or NIH.

## 6. Limits stated in advance

- Linking through registry secondary IDs misses NIH trials that do not list their grant; ExPORTER's link table
  (used by Patel et al.) could not be downloaded non-interactively.
- Grant Witness may miss terminations; reinstatements are partly unconfirmed.
- The exposed sample is small (about 70), so only large effects can be confirmed.
- NIH policy requires results for all NIH-funded trials, FDAAA only for applicable trials; the probable-ACT flag is an
  approximation from the FDA-regulated fields.
