# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do reviewer objections in the last reviewed round predict later amendments to PLOS papers? Not clearly: hazard ratio 1.22 (95% CI 0.97 to 1.52) across 37,199 articles | cox_results.json primary 1.2147 (0.968-1.524); exposure as defined in plan, wording per D4 | Supported |  |
| 2 | standfirst | PLOS publishes, for tens of thousands of papers, the reviewers' answers to standard questions such as "Is the manuscript technically sound, and do the data support the conclusions?". | cohort_summary.json: 37,199 with parsed answers; A3 | Supported |  |
| 3 | standfirst | This study asked whether papers whose last reviewed round had at least one reviewer answering No or Partly (or No to the statistics question) were later retracted, flagged with an expression of concern, or substantively corrected more often than papers with no such objection. | plan.md H1 exposure definition (final reviewer round) | Supported |  |
| 4 | standfirst | For 87% of these papers the authors then revised, and the revision drew no further reviewer answers; for 13% the objection sits in the letter that accepted the paper. | D4: 7,685/8,884 = 86.5% final round not last decision letter; 1,199 in last letter (struct.csv recomputed) | Supported |  |
| 5 | standfirst | The plan was committed before any amendment notice was harvested, and the correction classes were frozen before any notice was joined to an article (the 301 corrections added after the first results, D3, were classified the same way before the re-run). | commits 6ce8c50 before 00b6948; D3 classes (extend_classes.py) before v2 linkage 9cd6f8e | Supported |  |
| 6 | verdict | **Verdict: H1 Inconclusive.** | verdicts.json H1 Inconclusive | Supported |  |
| 7 | verdict | The hypothesis was that papers with an objection in the last reviewed round have at least 1.5 times the hazard of a later substantive amendment. | plan.md H1 (1.5 threshold) | Supported |  |
| 8 | verdict | The adjusted hazard ratio is **1.22 (95% CI 0.97 to 1.52)**, from 480 amendments among 37,199 articles (122 among the 8,884 with an objection). | Primary table: 480 events, 122 exposed, 8,884 exposed, HR 1.22 (0.97-1.52) | Supported |  |
| 9 | verdict | **What the exposure measures.** In 7,685 of the 8,884 (86.5%) the objecting round was followed by a revision with no further reviewer answers; in a random 400 of these, the accepting letter held no reviewer text in 370. | D4 / review finding 1: 7,685 (86.5%); rc6_more.py 370 of 400 no reviewer text (re-run here) | Supported |  |
| 10 | verdict | Only 1,199 (13.5%) have the objection in the accepting letter itself. | D4: 1,199 (13.5%) | Supported |  |
| 11 | verdict | The rule needed HR ≥ 1.5 with a lower bound above 1 for Supported, and an upper bound below 1.5 for Refuted. | plan.md section 1 | Supported |  |
| 12 | verdict | The estimate is below 1.5 and its interval includes 1, but the upper bound (1.52) is above 1.5. | cox_results.json hi 1.524 | Supported |  |
| 13 | verdict | So a 1.5-fold association is not ruled out, but neither is no association. | CI 0.968-1.524 spans 1 and 1.5 | Supported |  |
| 14 | verdict | The negative control behaves: minor corrections (author names, funding, typos) show no association (HR 1.05, 0.89 to 1.23). | cox_results.json S3 1.045 (0.888-1.229) | Supported |  |
| 15 | verdict | So the guard against general confounding did not fire. | verdicts.json negative_control_guard_fired false | Supported |  |
| 16 | verdict | **Split by outcome** (secondary analyses, not confirmatory; the two intervals overlap): | Secondary table S1/S2 intervals overlap (0.74-1.37 vs 1.08-2.10) | Supported |  |
| 17 | verdict | substantive corrections alone, HR 1.50 (1.08 to 2.10); | cox_results.json S2 1.505 (1.077-2.103) | Supported |  |
| 18 | verdict | retractions and expressions of concern alone, HR 1.01 (0.74 to 1.37): no association detected, with a wide interval. | Secondary table S1 1.01 (0.74-1.37) | Supported |  |
| 19 | verdict | One of 14 secondaries reaching p < 0.05 could be chance. | only S2 has p < 0.05 (0.0167) among the HR secondaries | Supported |  |
| 20 | verdict | **Split by where the objection sits** (post hoc, prompted by the independent review; D4). | Labelled post hoc, reviewer-prompted; D4 | Exploratory-labelled |  |
| 21 | verdict | Objection in the accepting letter: HR 1.83 (1.26 to 2.65), 31 events. | rc2_results.json split_full_objection_in_last_letter 1.8256 (1.2556-2.6544); 31 events recomputed | Exploratory-labelled |  |
| 22 | verdict | Objection in an earlier letter: 1.05 (0.81 to 1.36), 91 events. | rc2_results.json split_full_objection_in_earlier_letter 1.0455 (0.805-1.358); 91 events recomputed | Exploratory-labelled |  |
| 23 | verdict | This is a hypothesis for a new preregistered test, not a finding. | Hedge on the post hoc split | Supported |  |
| 24 | verdict | The estimate depends on adjustment. | S11 1.083 vs primary 1.215 | Supported |  |
| 25 | verdict | With strata only (journal × year) it is 1.08 (0.88 to 1.33). | cox_results.json S11 1.083 (0.882-1.331) | Supported |  |
| 26 | verdict | The rise to 1.22 comes mainly from adjusting for the number of review rounds and the time in review, which differ by exposure (exploratory, post hoc). | exploratory_adjustment.json: +review time 1.136; full minus review time 1.040; full minus rounds 1.131 | Exploratory-labelled |  |
| 27 | verdict | **Post-result revision (D3).** After the first run, a G3 check found that the corpus snapshot holds no notice after October 2025. | deviations.md D3 table; g3 check v1 RW additions 19 | Supported |  |
| 28 | verdict | The harvest was extended to close the gap. | harvest.json listing_since 2019-05-01; coverage 1,784/1,784 | Supported |  |
| 29 | verdict | The first run gave 1.23 (0.98 to 1.55), also Inconclusive. | results/tables/v1/cox_results.json 1.233 (0.980-1.552) | Supported |  |
| 30 | plain terms | Before a journal accepts a paper, reviewers often read it more than once. | 71% of the cohort had two or more questionnaire rounds | Supported |  |
| 31 | plain terms | PLOS asks each reviewer the same few questions, such as whether the work is technically sound and whether the statistics are right, and publishes the answers. | A3 | Supported |  |
| 32 | plain terms | Sometimes a reviewer's last recorded answer is "No" or "Partly". | D4: exposure = No/Partly in last parsed round | Supported |  |
| 33 | plain terms | Usually the authors then revise and the editor accepts the revision without asking the reviewers again; occasionally the paper is accepted with the objection still on the page. | D4: 86.5% followed by revision without answers (usually); 13.5% in accepting letter (occasionally) | Supported |  |
| 34 | plain terms | This study asked whether papers with such an objection run into trouble more often later: a retraction, a formal warning from the journal (an "expression of concern"), or a correction that changes data, figures or results. | plan.md outcomes (retraction, EoC, substantive correction) | Supported |  |
| 35 | plain terms | We looked at 37,199 PLOS papers published from mid-2019 to late 2025 with published reviews. | cohort pub dates 2019-05 to 2025-10 (D3 addendum) | Supported |  |
| 36 | plain terms | About a quarter (8,884) had at least one reviewer objecting in the last reviewed round. | Cohort: 8,884 of 37,199 (23.9%) | Supported |  |
| 37 | plain terms | We then collected the corrections, retractions and warnings PLOS had published about them, up to December 2026. | harvest.json: 18,302 notices, corpus + search API since 2019-05-01, cutoff 2026-12-05 | Supported |  |
| 38 | plain terms | Papers with an objection had about 1.2 times the rate of later serious amendments, but the uncertainty runs from no difference to about 1.5 times. | Primary 1.22 (0.97-1.52) | Supported |  |
| 39 | plain terms | That is not enough to say the objections are a reliable warning sign, and not enough to rule it out. | CI spans 1 and 1.5 | Supported |  |
| 40 | plain terms | A check that should show nothing, corrections to author names or funding, shows no difference. | S3 1.045 (0.888-1.229) | Supported |  |
| 41 | plain terms | An extra analysis suggested by the independent reviewer hints that objections still standing in the accepting letter may matter more than ones the authors had a chance to answer. | Labelled as an extra reviewer-suggested analysis; 'hints', 'may'; post hoc table 1.83 vs 1.05 | Exploratory-labelled |  |
| 42 | plain terms | That needs its own test. | Hedge | Supported |  |
| 43 | What this does and does not show | **It shows:** | Heading | Supported |  |
| 44 | What this does and does not show | The structured answers are usable at scale: 37,199 articles with parsed per-reviewer verdicts, linked to 18,302 amendment notices. | Data and method: 37,199 cohort; 18,302 notices | Supported |  |
| 45 | What this does and does not show | Across all substantive amendments, papers with an objection in the last reviewed round have at most a modestly raised hazard: the data are compatible with anything from no difference to about 1.5 times. | Primary 1.22 (0.97-1.52) | Supported |  |
| 46 | What this does and does not show | Minor corrections show no association in the pooled analysis (1.05, 0.89 to 1.23), so a general tendency of some papers to attract notices of every kind does not explain the pooled estimate. | S3 1.05 (0.89-1.23); 'pooled' qualifier given the post hoc 1.27 in the split | Supported |  |
| 47 | What this does and does not show | **It does not show:** | Heading | Supported |  |
| 48 | What this does and does not show | That objections cause problems, or that editors were wrong to accept. | Observational design; no causal claim | Supported |  |
| 49 | What this does and does not show | An objection may mark weaker work, or work that draws closer scrutiny after publication. | Alternative explanations stated as possibilities | Supported |  |
| 50 | What this does and does not show | That the substantive-correction association (S2) is real. | S2 is one of 14 secondaries | Supported |  |
| 51 | What this does and does not show | It is one of 14 secondary analyses. | Secondary table has S1-S14 | Supported |  |
| 52 | What this does and does not show | That retractions and EoCs are unrelated to objections. | Negative statement (what is not shown) | Supported |  |
| 53 | What this does and does not show | No association was detected (1.01, 0.74 to 1.37), but the interval is wide, and the post hoc split points in opposite directions for the two kinds of exposure. | S1 1.01 (0.74-1.37); post hoc split 2.11 vs 0.67 (rc2_results.json) | Supported |  |
| 54 | What this does and does not show | That editors accepted papers over objections that were still standing. | Negative statement (what is not shown) | Supported |  |
| 55 | What this does and does not show | For most exposed papers the objection predates a revision that drew no further reviewer answers. | D4: 86.5% | Supported |  |
| 56 | What this does and does not show | Anything about articles without a published review history (about 63% of window articles), or about PLOS journals that do not use the questionnaire (Biology, Computational Biology, Genetics, Medicine, Pathogens, NTDs). | Data and method: 46,895 of 127,668 with review history (36.7%), so 63.3% without; questionnaire journals listed | Supported |  |
| 57 | Further observations | **Splitting the outcome.** The point estimate is near 1.5 for substantive corrections and near 1 for retractions and EoCs, but the two intervals overlap. | Secondary table S1 1.01 vs S2 1.50; intervals overlap | Supported |  |
| 58 | Further observations | **Paper mills and compromised review.** S9 censors the 16 retractions and EoCs whose notices match its preregistered keywords; the primary barely moves. | S9 1.22 (0.97-1.54), 16 notices | Supported |  |
| 59 | Further observations | Notices that mention peer review in other words are far more common: 136 of the 281 first retractions or EoCs (S1's events), 107 (79%) of them in the unexposed arm, which holds 76% of the cohort. | reviewer rc4 output: 136 of 281 first S1 events mention peer review, 107 unexposed; data/analysis.csv unexposed 28,315/37,199 = 76.1% | Supported |  |
| 60 | Further observations | Where review itself was in doubt, the reviewers' answers are not a valid exposure. | Validity argument, stated in Limits | Supported |  |
| 61 | Further observations | Censoring these notices (post hoc, reviewer-prompted; 135 primary events removed, since one article had an earlier substantive correction) gives 1.28 (0.98 to 1.66), 345 events, still Inconclusive; S1 under the same censoring is 1.02 (0.67 to 1.56). | reviewer rc6 output and agent re-run (D4): 1.28 (0.98-1.66), 345 events = 480 - 135; S1 1.02 (0.67-1.56); labelled post hoc | Exploratory-labelled |  |
| 62 | Further observations | **Earlier rounds.** An objection in any round (S5) shows no association (0.97, 0.80 to 1.18). | S5 0.97 (0.80-1.18) | Supported |  |
| 63 | Further observations | **Two or more objecting reviewers** do not show a larger effect (S4), though few articles have them. | S4 1.14 (0.70-1.88) for two or more | Supported |  |
