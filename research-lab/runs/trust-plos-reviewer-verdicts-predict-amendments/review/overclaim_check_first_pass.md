# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do reviewers' standing objections at acceptance predict later amendments to PLOS papers? Not clearly: hazard ratio 1.22 (95% CI 0.97 to 1.52) across 37,199 articles | cox_results.json H1_primary 1.215 (0.968-1.524); n 37,199 | Supported |  |
| 2 | standfirst | PLOS publishes, for tens of thousands of papers, the reviewers' answers to standard questions such as "Is the manuscript technically sound, and do the data support the conclusions?". | cohort_summary.json: 37,199 with parsed answers; A3 | Supported |  |
| 3 | standfirst | This study asked whether papers accepted while at least one reviewer still answered No or Partly (or No to the statistics question) were later retracted, flagged with an expression of concern, or substantively corrected more often than papers with no such objection. | plan.md section 0, exposure and outcome definitions | Supported |  |
| 4 | standfirst | The plan was committed before any amendment notice was harvested, and the correction classes were frozen before any notice was joined to an article. | commits 6ce8c50 (classes frozen) before 00b6948 (linkage); D3 classes before v2 linkage (9cd6f8e) | Partially supported | The plan was committed before any amendment notice was harvested, and the correction classes were frozen before any notice was joined to an article (the 301 corrections added after the first results, D3, were classified the same way before the re-run). |
| 5 | verdict | **Verdict: H1 Inconclusive.** | verdicts.json H1 Inconclusive | Supported |  |
| 6 | verdict | The hypothesis was that papers accepted over a standing objection have at least 1.5 times the hazard of a later substantive amendment. | plan.md section 1 | Supported |  |
| 7 | verdict | The adjusted hazard ratio is **1.22 (95% CI 0.97 to 1.52)**, from 480 amendments among 37,199 articles (122 among the 8,884 with a standing objection). | cox_results.json H1_primary: 480 events, 122 exposed; exposed 8,884 | Supported |  |
| 8 | verdict | The rule needed HR ≥ 1.5 with a lower bound above 1 for Supported, and an upper bound below 1.5 for Refuted. | plan.md section 1 | Supported |  |
| 9 | verdict | The estimate is below 1.5 and its interval includes 1, but the upper bound (1.52) does not clear 1.5. | cox_results.json hi 1.524 | Partially supported | The estimate is below 1.5 and its interval includes 1, but the upper bound (1.52) is above 1.5. |
| 10 | verdict | So a 1.5-fold association is not ruled out, but neither is no association. | CI 0.968-1.524 spans 1 and 1.5 | Supported |  |
| 11 | verdict | The negative control behaves: minor corrections (author names, funding, typos) show no association (HR 1.05, 0.89 to 1.23). | cox_results.json S3 1.045 (0.888-1.229) | Supported |  |
| 12 | verdict | So the guard against general confounding did not fire. | verdicts.json negative_control_guard_fired false | Supported |  |
| 13 | verdict | **The outcome splits** (secondary analyses, not confirmatory): | plan.md section 2 | Supported |  |
| 14 | verdict | substantive corrections alone, HR 1.50 (1.08 to 2.10); | cox_results.json S2 1.505 (1.077-2.103) | Supported |  |
| 15 | verdict | retractions and expressions of concern alone, HR 1.01 (0.74 to 1.37). | cox_results.json S1 1.006 (0.737-1.373) | Supported |  |
| 16 | verdict | One of 14 secondaries reaching p < 0.05 could be chance. | only S2 has p < 0.05 (0.0167) among the HR secondaries | Supported |  |
| 17 | verdict | The estimate depends on adjustment. | S11 1.083 vs primary 1.215 | Supported |  |
| 18 | verdict | With strata only (journal × year) it is 1.08 (0.88 to 1.33). | cox_results.json S11 1.083 (0.882-1.331) | Supported |  |
| 19 | verdict | The rise to 1.22 comes from adjusting for the number of review rounds and the time in review, which differ by exposure (exploratory, post hoc). | exploratory_adjustment.json: +review time 1.136; full minus review time 1.040; full minus rounds 1.131 | Exploratory-labelled | The rise to   1.22 comes mainly from adjusting for the number of review rounds and the time in review, which differ by   exposure (exploratory, post hoc). |
| 20 | verdict | **Post-result revision (D3).** After the first run, a G3 check found that the corpus snapshot holds no notice after October 2025. | deviations.md D3 table; g3 check v1 RW additions 19 | Supported |  |
| 21 | verdict | The harvest was extended to close the gap. | harvest.json listing_since 2019-05-01; coverage 1,784/1,784 | Supported |  |
| 22 | verdict | The first run gave 1.23 (0.98 to 1.55), also Inconclusive. | results/tables/v1/cox_results.json 1.233 (0.980-1.552) | Supported |  |
| 23 | plain terms | When a journal accepts a paper, reviewers have usually read it more than once. | cohort rounds: 29% single round overall (56% exposed, 21% not) | Overstated | Before a journal accepts a paper, reviewers often read it more than once. |
| 24 | plain terms | PLOS asks each reviewer the same few questions, such as whether the work is technically sound and whether the statistics are right, and publishes the answers. | A3 | Supported |  |
| 25 | plain terms | Sometimes a paper is accepted even though a reviewer's last answer was still "No" or "Partly". | cohort_summary.json exposed 8,884 | Supported |  |
| 26 | plain terms | This study asked whether those papers run into trouble more often later: a retraction, a formal warning from the journal (an "expression of concern"), or a correction that changes data, figures or results. | plan.md outcome definition | Supported |  |
| 27 | plain terms | We looked at 37,199 PLOS papers published from 2019 to 2025 with published reviews. | cohort 37,199; snapshot ends October 2025 (D3 addendum) | Partially supported | We looked at 37,199 PLOS papers published from mid-2019 to late 2025 with published reviews. |
| 28 | plain terms | About a quarter (8,884) were accepted with at least one reviewer still objecting. | 8,884 of 37,199 = 23.9% | Supported |  |
| 29 | plain terms | We then collected every correction, retraction and warning PLOS had published, up to December 2026. | harvest from corpus + search API; notices not listed would be missed (Limits) | Overstated | We then collected the corrections, retractions and warnings PLOS had published about them, up to December 2026. |
| 30 | plain terms | Papers accepted over an objection had about 1.2 times the rate of later serious amendments, but the uncertainty runs from no difference to about 1.5 times. | H1 1.215 (0.968-1.524) | Supported |  |
| 31 | plain terms | That is not enough to say the objections are a reliable warning sign, and not enough to rule it out. | CI spans 1 and 1.5 | Supported |  |
| 32 | plain terms | When the outcomes are split, the pattern sits mostly in corrections that fix data or figures. | S2 1.505 vs S1 1.006 (secondary) | Partially supported | When the outcomes are split, which was a secondary check, any difference sits in corrections that fix data or figures. |
| 33 | plain terms | Retractions and warnings, often caused by fraud that reviewers cannot see, show no difference at all. | S1 1.006; fraud mechanism not measured here | Overstated | Retractions and warnings on their own show no difference. |
| 34 | plain terms | Checks that should show nothing, such as corrections to author names or funding, indeed show nothing. | S3 1.045 (0.888-1.229) | Supported | A check that should show nothing, corrections to author names or funding, shows no difference. |
| 35 | plain terms | The result is a hint, not a finding: a standing objection may flag papers that later need their numbers fixed. | S2 secondary; hedged with 'may' and 'hint' | Supported |  |
| 36 | plain terms | It does not flag the papers that end up retracted. | S1 1.006 (0.737-1.373): upper bound allows 1.37 | Overstated | There is no sign that it flags the papers that end up retracted. |
