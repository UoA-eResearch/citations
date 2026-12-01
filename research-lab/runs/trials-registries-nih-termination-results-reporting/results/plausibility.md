# Plausibility gate (G3)

Filled in on 2026-12-02 after the preregistered analysis (`code/analyse.py`, plan commit `bdd890b`, outcome pull
10:47 NZDT). Supporting tables: `results/tables/primary.json`, `g3_traces.json`, `g4_whystopped_audit.json`,
`cohort_counts.json`, `coverage.json`.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | if not: what was found |
|---|---|---|---|---|
| On-time results share, other NIH trials, results due Mar 2025 - Oct 2026 | 66.4% (2,102 trials) | no external benchmark for 2025-26; for likely applicable trials due in DeVito et al.'s window (January 2018 to September 2019) this data gives 41.7% on time (120 trials), close to their 40.9% FDAAA compliance; the 2015 level (16%) is of the same order as the 13.4% Anderson et al. (2015) found for 2008-2012 | consistent with the benchmarks where they exist; the 2025-26 level rests on the trend | On-time submission rose almost every year (it dipped from 2015 to 2016 and was flat from 2017 to 2018): 16% (2015), 21% (2017-18), 27% (2020), 35% (2022), 45% (2023), 51% (2024), 60% (2025), 72% (2026, deadlines to 31 October; the first draft's 67% wrongly included November-December deadlines). The outcome also counts a first submission returned by quality control (3 terminated-grant and 138 other trials in the primary window), which is more lenient than the compliance measures in those papers. The primary window is simply the most recent. Under-updated records cannot explain it: 4-8% of trials with a past completion date still show it as anticipated, in both windows. The matching includes the due half-year, so the trend does not enter the risk difference. |
| On-time share, other NIH trials, results due 2023-2024 | 47.8% (2,302) | on the same rising curve | yes | |
| Terminated-grant trials linked | 529 (Patel et al. 2025: 383 via ExPORTER) | same order; different link (registry secondary IDs) and a later Grant Witness release | yes | |
| Delayed-results certifications excluded in the primary window | 108 of 2,278 eligible | certification is common for trials awaiting approval | yes | sensitivity with them included: -0.4 pp |
| Matched exposed trials | 67 of 68 (primary), 44 of 48 (placebo) | coarse strata keep almost all | yes | |

## 2. Units traced end to end

Seeded picks (`numpy.random.default_rng(20261202)`) plus one trial decided by submission tracking alone, re-fetched live
from the ClinicalTrials.gov API by `code/g3_traces.py` (`results/tables/g3_traces.json`).

| unit | raw input | intermediate | output used | matches? |
|---|---|---|---|---|
| NCT03952234 (exposed) | NIH ID U54NS078059 -> serial NS078059; Grant Witness: Reinstated (confirmed), disrupted 2025-03-10, restored 2025-07-25 | primary completion 2024-04-30 (actual) -> due 2025-04-30; phase 1 | no results submission, no tracking record, no certification -> not on time | yes |
| NCT06471595 (exposed) | OT2HL158287 -> HL158287; Reinstated (unconfirmed), disrupted 2025-03-24 | completion 2025-09-01 (actual) -> due 2026-09-01; phase not applicable | no submission by 2026-10-01 -> not on time | yes |
| NCT05014776 (unexposed) | 5P01CA247886 -> CA247886, not in Grant Witness | completion 2024-04-03 -> due 2025-04-03; phase 2 | resultsFirstSubmitDate 2025-01-08 -> on time | yes |
| NCT06603090 (exposed; tracking only) | 1R01AI182165 -> AI182165; Reinstated (confirmed), disrupted 2025-03-10, restored 2025-09-26 | completion 2024-12-31 -> due 2025-12-31 | no resultsFirstSubmitDate; results released to quality control 2025-12-31, returned 2026-01-20, not posted -> counted on time (the lenient case) | yes, as defined |

## 3. Invariants

| invariant | where | holds? |
|---|---|---|
| one row per trial through every stage | `cohort.csv` and `analysis_set.csv`: 31,166 rows, 31,166 unique ids | yes |
| pre-plan counts equal analysis counts | eligible exposed in the primary window: 70 in `link.py` (before the plan), 70 in `analyse.py` | yes |
| no outcome record missing | `coverage.json`: 31,166 of 31,166 studies returned by the outcome pull | yes |
| a failed API page is an error, not absence | `fetch_cohort.get` retries 6 times, then raises | yes (no failure occurred) |
