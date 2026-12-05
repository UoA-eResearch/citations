# Plausibility gate (G3)

Filled in after the preregistered analysis ran (2026-12-05 08:27-09:09 NZDT) and before report.md was written.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | notes |
|---|---|---|---|---|
| National surveillance share within 84 days, Nov 2020 / Dec 2020 / Jan 2021 (sum of numerators / sum of denominators, 20 districts) | 54.8% / 57.7% / 57.0% (4,573/8,345; 4,596/7,968; 4,475/7,856) | Ministry of Health *Colonoscopy Diagnostic Wait Time Indicator, 3 Month Trend to January 2021* (Wayback copy of 4 Dec 2024; the original URL now redirects after the Health NZ site move): 55.1% / 56.7% / 56.1% (4,612/8,368; 4,560/8,037; 4,448/7,922) | yes | within 1 point; denominators 23-69 lower in the dashboard (data revised or outsourced cases counted differently). File: `data/external/` (git-ignored) |
| Same comparison, urgent within 14 days | 93.2% / 92.5% / 85.1% | Ministry: 93.5% / 92.4% / 84.7% | yes | denominators within 7 |
| Same comparison, non-urgent within 42 days | 55.6% / 55.4% / 45.8% | Ministry: 55.6% / 55.4% / 45.8% | yes | denominators within 10 |
| National surveillance share by quarter, 2019-2021 | 47.2% to 66.6% | scout's critic: about 50-61% from Ministry PDFs | yes, mostly | 2019Q1 (47.2%) and 2021Q2-Q3 (63.3%, 66.6%) are just outside; the monthly check above is exact enough |
| ATT(0-11), surveillance (primary) | −2.09 points, SE 4.72 | prior direction negative (Parry et al. 2025 report that symptomatic waiting lists grew during rollout); no prior magnitude | yes | the sign is as expected; the spread dominates |
| Bootstrap SE of the primary (4.72) against the synthetic pilot (about 3 at noise sd 8) | larger | real district series are noisier than the pilot's: month-to-month change in a district's surveillance share has sd 8.4 points (median absolute change 4.0) | yes | |
| Randomisation distribution of the primary (go-live months shuffled, 2,000 permutations) | mean −0.23, sd 7.88; 95% of shuffled values within −13.8 to +16.0 | under random timing the mean should be near 0 | yes | **the shuffled values spread wider than the bootstrap SE suggests (7.9 against 4.7)**: the first explanation offered here (common regional shocks) was a guess. The review (D3) found the better-supported cause: the weights are concentrated (Kish effective number of treated districts 8.0 of 16; Canterbury 27% of the treated weight), and unweighted the two nearly agree (randomisation sd 4.5 against a bootstrap SE of 3.8). The report treats the bootstrap interval as optimistic |
| Pre-COVID ATT(0-11) (7 districts) | +10.0, pre-trend average +26.4 | the pre-trend should be near 0 | **no** | 7 treated districts, 6 df; the pre-period shows the same 10-20 point swings as the main event study. Reported as uninformative, not as evidence of a rise |
| MRI placebo pre-trend average | +7.9 (95% CI +0.4 to +15.3) | near 0 | borderline | a placebo indicator with a pre-trend shows that district series drift apart for reasons unrelated to go-live |
| H3 group means (change Oct-Feb year on year) | early 9 districts −1.1, late 11 districts +8.1 (weighted) | national surveillance share fell 2024-2025 and recovered in 2026 (annual: 53%, 46%, 52%) | yes | D = −9.17; individual districts range from −15 to +29 points |

## 2. Units traced end to end

Script: `code/g3_traces.py` (seed 20261205), written apart from `did_lib.R`; output in `results/g3_traces.txt`.

**District-months (decoded extract CSV → panel).** The extract CSV is decoded from the raw Power BI JSON by
`code/snapshot.py`. Its national totals match the Ministry PDF (section 1), which checks the decoding independently.

| unit | raw input (numerator / denominator) | share | panel value | matches? |
|---|---|---|---|---|
| Auckland 2018-04, surveillance | 320 / 517 | 61.8956 | 61.8956 | yes |
| Taranaki 2022-12, surveillance | 94 / 104 | 90.3846 | 90.3846 | yes |
| MidCentral 2016-10, surveillance | 73 / 75 | 97.3333 | 97.3333 | yes |

**ATT(g, t) cells, recomputed from four weighted cell means.** The formula is [treated(t) − treated(g−1)] − [controls(t) − controls(g−1)], where the controls are districts not yet treated at t.

| cell | treated | controls | recomputed | `did` | matches? |
|---|---|---|---|---|---|
| g = 2017-07, e = 3 | Hutt Valley, Wairarapa: 70.095 − 69.407 | 17 districts: 61.938 − 65.125 | 3.874594 | 3.874594 | yes |
| g = 2020-08, e = 11 | Tairāwhiti: 81.818 − 76.000 | 3 districts: 42.493 − 34.960 | −1.714459 | −1.714459 | yes |
| g = 2021-05, e = 6 | West Coast: 88.889 − 88.636 | 1 district (Bay of Plenty): 46.154 − 29.109 | −16.792410 | −16.792410 | yes |

The third trace shows the limit stated in advance. Late cohorts are compared with a single district, so one
comparison district's 17-point swing becomes a −16.8-point "effect".

## 3. Invariants

| invariant | where asserted | holds? |
|---|---|---|
| every district in the extract has a go-live date, and vice versa | `code/build_panel.py:65` | yes |
| no duplicate district × month × modality cell | `code/build_panel.py:70` | yes |
| 0 ≤ numerator ≤ denominator, so shares lie in 0-100 (observed range 0.0-100.0) | `code/build_panel.py:77` | yes |
| 20 districts × 138 months per indicator, each cell ok or dropped with a reason | `results/tables/coverage.json` (G2, `tools/coverage.py`) | yes: surveillance 2,747 ok, 11 masked, 2 zero |
| rows entering each estimate = ok cells for 19 districts, January 2015 to April 2022 | reconciled after the run: surveillance 1,661 = 1,672 − 11; urgent 1,524; non-urgent 1,669; CT 1,671; MRI 1,650; pre-COVID 1,174 | yes |
| setting and version as plan.md names | `results/env.txt`: R 4.5.2, did 2.5.1; specification in `code/did_lib.R` | yes |
| no NaN in a reported statistic; no failed permutation | `results/tables/did_results.json`; S6 `n_failed` = 0 | yes |
| the primary averages the 16 districts of cohorts 2017-07 to 2021-05 | `cohorts_in_overall` (14 cohort months, 16 districts), `t_df` 15 | **partly** (corrected after review, D3): at event months 5-7 MidCentral's cells are masked and `did` renormalises over 15 districts; 3 of 168 surveillance ATT(g, t) cells in the window are missing, 15 of 168 for urgent (`results/tables/postreview_checks.json`) |

**The primary aggregate, recomputed by hand** (after the draft commit, before review). ATT(0-11) is rebuilt from `attgt_surv.csv` with cohort weights equal to the sum of the districts' fixed weights. The 14 cohort months with all of e = 0..11 inside the window are averaged over e. Eleven ATT(g, t) cells are missing because the treated district's month is masked (for example MidCentral, cohort 2019-11, at e = 5-7 in April-June 2020), and weights are renormalised over the cohorts present at each e. Result: −2.0895, against `did`'s −2.0895.

Angiography rows (1,726) are carried in `data/panel.csv` but used by no analysis.

## 4. District step changes (added after review, D3; descriptive)

The review found one-month level changes that the three traced cells did not reveal. Six months after against six
months before, at least 30 points, months up to April 2022 (`review/reviewer_checks/misc_checks.py`):

| district | month | step | month before -> month of step (numerator/denominator) | weight |
|---|---|---|---|---|
| Bay of Plenty | 2018-04 | +34.2 | 34.4% (44/128) -> 68.4% (91/133) | 882 |
| Canterbury | 2020-01 | +48.6 | 37.1% (289/780) -> 82.2% (1,103/1,342) | 839 |
| MidCentral | 2019-08 | +33.5 | 44.4% (59/133) -> 77.8% (35/45) | 84 |
| Nelson Marlborough | 2018-05 | −45.5 | 56.4% (395/700) -> 30.6% (152/496) | 305 |
| Nelson Marlborough | 2019-07 | +44.0 | 12.2% (45/370) -> 42.8% (124/290) | 305 |
| South Canterbury | 2019-07 | +31.6 | 50.0% (33/66) -> 88.9% (48/54) | 109 |

Steps this abrupt may be changes in recording or list management rather than in service; the lab cannot tell which,
and they say nothing about the named districts' care. Their weight in the estimate:
- Canterbury's cohort ATT goes from −32.7 at e = −10 to +9.5 at e = −9, which is the event study's jump from −2.4 to
  +9.7. Removing Canterbury's step gives a primary of −1.6 and a pre-trend average of +8.8 (reported −2.1 and +5.3).
- Dropping one district at a time moves the primary between −5.5 (without Counties Manukau) and −0.3 (without
  Capital and Coast).

