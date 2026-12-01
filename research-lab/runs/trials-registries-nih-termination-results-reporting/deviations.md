# Deviations from plan.md

## D1 — 2026-12-02 — after the results and the independent review (`review/review.md`, "publish with edits")

The preregistered analysis (windows, exposure, outcome, certification exclusion, matching, decision rule, seed) is
unchanged and its numbers are unchanged. The following departures and additions are recorded here; every addition is
exploratory and labelled as such in the report.

1. **Staleness statuses.** The code counted ENROLLING_BY_INVITATION as an active status; the plan lists three
   (recruiting, active not recruiting, not yet recruiting). Both are now reported (`registry_staleness`,
   `registry_staleness_plan_statuses` in `primary.json`). The plan's base also includes withdrawn and unknown-status
   trials, which cannot be stale; the active-only denominators are added (exploratory).
2. **Stopping reasons.** The plan describes "whyStopped text of exposed trials"; the code compared exposed with
   unexposed stopped trials (including WITHDRAWN) without a date restriction, and a code comment wrongly said "stopped
   since 2025-03". The preregistered-rule figures are kept; a version restricted to records updated since 1 March 2025,
   and one without the keyword "terminat", are added (exploratory).
3. **Kaplan-Meier** time to submission, planned but missing from the first draft, is now computed (`analyse.py`); the
   180-day estimate is not reported because no terminated-grant trial is still at risk at 180 days.
4. **Cross-check against NIH's count of 28** (plan section 2) is not done: the source of that statement was not
   verified, so it is not used.
5. **Trend figures** use only deadlines whose 30-day grace had passed at the pull (due by 2026-10-31); the draft's 2026
   figure (67%) included November-December deadlines. Corrected 2026 figure: 72%.
6. **Added after the review (exploratory, `code/exploratory.py`):** exposure-dilution counts (reinstatement and
   restoration dates, outcomes fixed before the disruption, centre or infrastructure award links); sensitivities of
   the primary and placebo estimates (grace 0/90/180 days, half-year-only matching, exposure timing subsets); matched
   comparator shares; a cross-check of the registry link against NIH ExPORTER's clinical-studies table (supplied by the
   owner on 2026-12-02; 528 of the 529 registry-linked exposed trials are also ExPORTER-linked).
7. **Gate reproducibility:** `code/g3_traces.py` (adds a trace of a trial decided by submission tracking alone) and
   `code/g4_audit.py` (re-draws the labelling sample, verified identical to the committed items file, and scores it)
   replace inline scripts.
