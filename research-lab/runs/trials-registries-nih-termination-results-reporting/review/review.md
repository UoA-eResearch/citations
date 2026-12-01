# Independent review: trials-registries-nih-termination-results-reporting

Reviewer: Claude (Fable 5.2), 2026-12-02. Scripts: `review/reviewer_checks/` (c1-c5, README).

**Verdict: publish with edits.** The preregistered verdict (H1 Inconclusive) is correct, reproduces exactly, and
survives every sensitivity I ran. The edits are not optional: the report's second message (that these trials "already
reported less often before the cuts") is fragile and is stated more firmly than the data allow, one sentence is false,
one headline trend number is wrong, and two secondary analyses do not measure what the report says they measure.

## What I verified and found sound

- **Plan before outcomes.** `bdd890b` committed 10:46:34 and pushed 10:46:47 (reflog of `origin/main`); outcome pull
  started 10:47:02 (`outcomes.meta.json`). `cohort_design.jsonl` holds only the design fields listed in the plan.
  `plan.md`, `link.py` and `fetch_cohort.py` are unchanged since `bdd890b`. Pre-plan counts (70/2,208; 48/2,401) equal
  the analysis counts.
- **Reproduction.** Primary RD -0.0217, CI -0.1554 to +0.1046 (same seed, bit-identical); placebo -0.1557; raw shares,
  matched counts (67/68, 44/48), certified 108 (2 exposed, 106 unexposed), reinstated split 46/22 all match. No NaN
  bootstrap draws. Unclustered analytic SE 6.1 pp, consistent with the interval.
- **Decision rule, windows, seed, outcome definition, certification exclusion** are coded as written in the plan.
- **Grant-serial parsing.** All 5,736 Grant Witness award IDs are bare serials with exactly one match; no registry NIH
  ID yields two serials; the 818 unparsed IDs are contracts (N01...) and cannot link. No exposed trial in the primary
  window links to more than one terminated grant. No false link found. Freeze-only links are excluded as planned.
- **Primary robustness.** Quarter instead of half-year: -0.2 pp; no institute: -0.3; half-year only: -1.2; grace 0 /
  90 / 180 days: +2.6 / -3.9 / +3.8; leave-one-grant-out: -3.9 to +0.5; excluding 6 trials whose outcome was fixed
  before the disruption: -3.9; still-terminated grants only (22): -1.9; completion on or after the disruption (31): -4.8.
  Nothing approaches -10.
- **Selection through the ACTUAL flag** is not differential: of trials with any completion date in the primary window,
  4.1% (exposed) and 7.5% (unexposed) are still "estimated"; counting them as non-reporters gives 63.4% vs 61.1%.
- **Live spot-check** of four records (NCT06603090, NCT07172074, NCT06124131, NCT05718479) matches the stored data.
- G2 coverage exists, no fallback. G5 and G6 tools pass (30 rows; 7 claims). Ledger claims A1, A3, A4, A5, A6 agree
  with the sources as I know them and with the data file.

## Findings

### 1. The "already reported less before the cuts" message is fragile and overstated (major)

- **Evidence.** The placebo estimate depends on the 30-day grace choice and on the matching: grace 0 d -13.6, 30 d
  -15.6, **90 d +0.9**, 180 d -3.6; half-year only -5.6; without institute -8.1; raw -6.1. It rests on 44 trials
  spread over 28 strata (7 exposed trials in strata with fewer than 5 comparators), and its own interval includes zero.
- The report nevertheless leads with it as a bolded finding ("Before the cuts, these trials tended to report less
  often"), repeats it in the limits ("were already reporting less often, by about 16 points") and builds the plain
  summary on it ("so there is no sign so far that the cuts made things worse").
- **Fix.** State it as: the placebo estimate was -15.6 (-33.6 to +0.7), outside the preregistered +-5 band, so the
  placebo condition is not met; the estimate is not robust (give the 90-day and half-year-only figures). Drop the bold
  claim and the causal-sounding "so". The placebo failing matters only for a Supported verdict, which is not in play.
  G5 rows 7, 22 and 29 should be re-labelled Overstated; row 29 was passed as Supported with the same defect as row 7.

### 2. Two sentences are wrong about what was compared (major, quick to fix)

- "**The same trials** were somewhat worse reporters before the cuts" (plain terms) and "these trials" (first bullet):
  the placebo trials are different trials (due 2023-2024), linked to the same set of grants. No trial is in both windows.
- "A simple post-cut comparison would have blamed the cuts for a gap that existed before them": the simple post-cut
  comparison is 66.2% vs 66.4%, i.e. no gap. The sentence is false; delete it.

### 3. "Lost their funding" overstates the exposure; the dilution is not disclosed (major)

- **Evidence** (c2): of the 68 primary exposed trials, 46 are linked only to reinstated grants; for 37 the restoration
  date precedes the reporting deadline; median disruption 133 days, minimum 25 (a block disrupted 2025-03-24 and
  restored 2025-04-18). 37 had completed before the disruption; for 6 the outcome was already fixed (deadline passed or
  results submitted) before the grant was disrupted. 22 are linked to a still-terminated grant. Several links are to
  centre or infrastructure awards (P50, U54, UL1/KL2/UM1, OT2, U24), not the trial's own grant.
- Intention to treat was preregistered and is fine, but the report's wording ("trials that lost their funding", "the
  cuts", "broke that promise") describes a much stronger exposure than the data hold, and biases toward the null.
- **Fix.** Add these counts to the report and the limits; say "trials linked to a grant that was terminated (two
  thirds later reinstated)" in the plain summary; report the sensitivities above as exploratory.

### 4. The 2026 trend figure is wrong (moderate)

- `figures.py` takes all due dates in 2026, including November and December, whose deadlines (plus grace) had not
  passed at the pull (10:47 on 2 December): 62% and 30% on time in those months. Through 31 October the 2026 share is
  **72%**, not 67% (c5). The error is in the report (results, plain terms "two in three now"), `plausibility.md`,
  `trend.png` and the commit message. 2015 (16%) and 2022 (35%) reproduce.
- **Fix.** Cap the trend at due dates <= 2026-10-31, regenerate the figure, correct the numbers.

### 5. Stopping reasons: the comparison is not restricted to trials stopped after the terminations (moderate)

- The code comment says "stopped since 2025-03" but no date filter exists. Of the 56 exposed stopped trials, 30 have no
  record update since 1 March 2025 and completion years back to 2006; they cannot reflect the 2025 terminations.
  Restricting to records updated since March 2025: 16 of 26 (62%) exposed vs 150 of 507 (30%) unexposed by the rule
  (c3). The reported 36% vs 25% therefore understates the descriptive gap; the report's "somewhat more often" is
  cautious in the wrong direction for the wrong reason.
- The rule includes `terminat`, which matches "terminated due to poor accrual" (the registry status itself is
  TERMINATED); this is why precision is 0.65. Without it: 29% vs 17% overall, 50% vs 23% among recent.
- Both labellers scored "terminated by the new administration" and "Stopped because of executive orders of new
  administration" (both exposed) as not funding. Defensible under a literal "mentions funding" label, but then
  "recall 1.0" is recall of a narrow concept: the second is missed by the rule and is plainly termination-related.
  With them, the audited exposed share is 14 of 40, not 12 of 40.
- The audit sample is stratified 40/60 by group, so the pooled precision is not a population figure; say so.
- **Fix.** Report the date-restricted figures (labelled exploratory, since the restriction was not preregistered, or
  note it as a deviation from the code comment's intent), keep the preregistered rule's figure beside them, and
  describe the label definition and the two contested items.

### 6. Staleness: the denominators are mostly withdrawn and unknown-status trials (moderate)

- The base is every interventional trial with a non-actual completion date before 2026-10-31, with no lower bound.
  For unexposed that is 988 trials of which 392 are UNKNOWN and 235 WITHDRAWN (exposed: 32, of which 3 and 11); these
  can never be "stale" under the definition. Among trials actually listed as active: 2 of 17 (12%) vs 44 of 352
  (12.5%). The conclusion (no difference) stands, but "6% and 4%" and "rare" are artefacts of the denominator.
- A more direct check supports the report: among all trials with an active status, 1.7% (exposed, n=240) and 2.0%
  (unexposed, n=7,293) have no update since March 2025.
- The code also counts ENROLLING_BY_INVITATION as active; the plan lists three statuses. Record as a deviation.
- **Fix.** Report the active-status denominators; list the deviation.

### 7. Gate G3 is partly hollow; G4/G7 and G3 artefacts are not reproducible (moderate)

- No script in `code/` produces `g3_traces.json`, `g4_whystopped_audit.json`, the audit sample, the labels or
  `data/whystopped_key.csv`. The sampling frame and seed for the 100 items cannot be checked. Add the scripts.
- G3's benchmark does not validate the headline level: 66% is "well above" the only external benchmarks (40.9%,
  13.4%), and the explanation is the study's own trend. "The early figures match the 13.4% that Anderson et al.
  reported" compares all NIH-linked interventional trials due in 2015 with highly likely applicable trials of any
  funder completed 2008-2012; "are of the same order as" is the most that can be said. Note also that the outcome
  counts a first submission later returned by quality control, which is more lenient than the compliance measures in
  those papers. Applicable trials reached about 50% by 2019 in this data, which is consistent with DeVito et al.;
  saying that would be a real benchmark.
- All three traced units have empty submission tracking and two of three are non-reporters. None exercises the
  tracking-only path, which decides 3 exposed and 138 unexposed "on time" outcomes in the primary window. Trace one
  (e.g. NCT06603090: released 2025-12-31, reset 2026-01-20, never posted, counted on time).
- Ledger `checked_at` is 12:00 on every row, later than the commit that added it (11:11). Use real times.

### 8. G1: the leakage audit understates two post-exposure fields (minor)

- Eligibility requires an ACTUAL completion date and the window is set by its value; both are edited by the trial team
  after the termination and typically at results submission. The plan says this "applies to both groups alike"; that
  is an assumption, tested only indirectly (finding list above: 4.1% vs 7.5%). Completion dates moved after
  termination cannot be seen without registry history; say so in the limits.
- Five primary exposed trials (NCT07...) were first registered after their completion and after the disruption.

### 9. Smaller points

- **Neutrality.** "broke that promise", "because the people who took part were promised their contribution would be
  shared" and the plan title's "silence" are advocacy wording with no source in the ledger; "the cuts" is used throughout
  for what the method section calls terminations. Use "terminations" and drop the promise framing.
- **DiD interval** subtracts independent bootstrap draws for the two windows although the same grants appear in both;
  it is secondary, but say it ignores that dependence.
- **Clustering** is by first exposed grant; terminations were partly institution-wide (Columbia 6, Harvard-affiliated
  several), so the interval is if anything slightly narrow.
- **Institute for unexposed trials** is the alphabetically first serial, not the first listed; harmless, but the plan
  says "first serial".
- **Results table** gives unmatched shares beside matched differences; for the placebo (41.7% vs 47.8%, -15.6) the
  mismatch is confusing. Add the matched comparator share or the raw difference (-6.1).
- "No deviations from the plan so far" should list: ENROLLING_BY_INVITATION in staleness; whyStopped compared across
  groups and including WITHDRAWN; the Kaplan-Meier analysis and the cross-check against NIH's 28 are in the plan and
  absent from the report.

## Gates

| Gate | Status |
|---|---|
| G1 | Real; incomplete on post-exposure completion-date fields (finding 8) |
| G2 | Passes; no fallback entered a statistic |
| G3 | Three traces and invariants hold; benchmark and trace choice weak; 2026 trend number wrong (4, 7) |
| G4 | Present with a judgeable denominator; concept narrow, sample stratified, no script (5, 7) |
| G5 | Tool passes; rows 7, 22, 29 should be Overstated; the false sentence in finding 2 was not caught |
| G6 | Tool passes; five claims spot-checked; `checked_at` times not real (7) |
| G7 | Two blind labellers, 99/100, kappa 0.97 reproduced from the label files; labelling not reproducible from code |
