# Plausibility gate (G3)

Filled in on 2026-12-02 after the preregistered analysis (`code/analyse.py`, plan commit `bdd890b`, outcome pull
10:47 NZDT). Supporting tables: `results/tables/primary.json`, `g3_traces.json`, `g4_whystopped_audit.json`,
`cohort_counts.json`, `coverage.json`.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | if not: what was found |
|---|---|---|---|---|
| On-time results share, other NIH trials, results due Mar 2025 - Oct 2026 | 66.4% (2,102 trials) | well above the FDAAA-era ~40% compliance (DeVito et al. 2020) and the 13% reported within 12 months for 2008-2012 trials (Anderson et al. 2015) | yes, after checking | On-time submission rose almost every year (flat only between 2017 and 2018): 16% (2015), 21% (2017-18), 27% (2020), 35% (2022), 45% (2023), 51% (2024), 60% (2025), 67% (2026). The primary window is simply the most recent. Under-updated records cannot explain it: 4-8% of trials with a past completion date still show it as anticipated, in both windows. The matching includes the due half-year, so the trend does not enter the risk difference. |
| On-time share, other NIH trials, results due 2023-2024 | 47.8% (2,302) | on the same rising curve | yes | |
| Terminated-grant trials linked | 529 (Patel et al. 2025: 383 via ExPORTER) | same order; different link (registry secondary IDs) and a later Grant Witness release | yes | |
| Delayed-results certifications excluded in the primary window | 108 of 2,278 eligible | certification is common for trials awaiting approval | yes | sensitivity with them included: -0.4 pp |
| Matched exposed trials | 67 of 68 (primary), 44 of 48 (placebo) | coarse strata keep almost all | yes | |

## 2. Units traced end to end

Seeded picks (`numpy.random.default_rng(20261202)`), re-fetched live from the ClinicalTrials.gov API
(`results/tables/g3_traces.json`).

| unit | raw input | intermediate | output used | matches? |
|---|---|---|---|---|
| NCT03952234 (exposed) | NIH ID U54NS078059 -> serial NS078059; Grant Witness: Reinstated (confirmed), disrupted 2025-03-10, restored 2025-07-25 | primary completion 2024-04-30 (actual) -> due 2025-04-30; phase 1 | no results submission, no tracking record, no certification -> not on time | yes |
| NCT06471595 (exposed) | OT2HL158287 -> HL158287; Reinstated (unconfirmed), disrupted 2025-03-24 | completion 2025-09-01 (actual) -> due 2026-09-01; phase not applicable | no submission by 2026-10-01 -> not on time | yes |
| NCT05014776 (unexposed) | 5P01CA247886 -> CA247886, not in Grant Witness | completion 2024-04-03 -> due 2025-04-03; phase 2 | resultsFirstSubmitDate 2025-01-08 -> on time | yes |

## 3. Invariants

| invariant | where | holds? |
|---|---|---|
| one row per trial through every stage | `cohort.csv` and `analysis_set.csv`: 31,166 rows, 31,166 unique ids | yes |
| pre-plan counts equal analysis counts | eligible exposed in the primary window: 70 in `link.py` (before the plan), 70 in `analyse.py` | yes |
| no outcome record missing | `coverage.json`: 31,166 of 31,166 studies returned by the outcome pull | yes |
| a failed API page is an error, not absence | `fetch_cohort.get` retries 6 times, then raises | yes (no failure occurred) |
