# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Did PLOS's 2021 inclusivity questionnaire change how papers on research with Indigenous peoples report community approval? The change relative to comparable journals is +3 percentage points with an interval from −3 to +9, so whether it lies within ±5 points stays open; 12% of eligible PLOS papers carry the questionnaire | analysis.json H1 beta 0.0316, ci90 widened -0.030/0.093; H2 43/355 | Supported |  |
| 2 | standfirst | This study compared 1,906 open-access research articles on research with Indigenous peoples or on Indigenous lands, published 2018-2020 and 2022-2025 in four PLOS journals and six comparable open-access journals. | analysis.json counts: 1,906 eligible; plan 2.1 journals | Supported |  |
| 3 | standfirst | A local language model read each article's text and recorded whether the main text reports approval from an Indigenous community or governance body. | code/classify.py, plan 2.4 | Supported |  |
| 4 | standfirst | Two blind labellers and an adjudicator checked a stratified sample of 160 articles. | validation.json n_sample 160; D5 | Supported |  |
| 5 | standfirst | The plan, the journals, the lexicon and the prompts were committed before any analysis-journal article was classified. | git order: plan, prompts (D2) before classification | Supported |  |
| 6 | verdict | **Verdict: H1 Inconclusive, H2 Supported.** | analysis.json verdict_rule H1 Inconclusive, H2 Supported | Supported |  |
| 7 | verdict | **Primary (H1).** In PLOS journals the share of eligible articles reporting Indigenous community or governance approval went from **20.7%** (56 of 271, 2018-2020) to **19.2%** (68 of 355, 2022-2025). | Table 1; analysis.json share_treated_pre/post | Supported |  |
| 8 | verdict | In the comparator journals it went from **29.6%** (137 of 463) to **26.0%** (212 of 817). | analysis.json share_comparator_pre/post | Supported |  |
| 9 | verdict | The difference-in-differences, with journal, year and region fixed effects, is **+3.2 percentage points**. | analysis.json H1 beta 0.0316 | Supported |  |
| 10 | verdict | Its 90% CI, widened by the preregistered factor of 1.388 from the synthetic check, is **−3.0 to +9.3** points. | analysis.json H1 ci90; widen_factor 1.388 | Supported |  |
| 11 | verdict | The 95% CI is −4.2 to +10.5. | analysis.json H1 ci95 -0.0418/0.1050 | Supported |  |
| 12 | verdict | Supported needed the 90% CI inside ±5 points, and Refuted needed the 95% CI wholly outside it. | plan section 1 H1 rules | Supported |  |
| 13 | verdict | Neither holds, so H1 is **Inconclusive**. | analysis.json verdict_rule | Supported |  |
| 14 | verdict | Without the widening the 90% CI is −1.3 to +7.6, also Inconclusive. | analysis.json ci90_unwidened -0.0126/0.0758 | Supported |  |
| 15 | verdict | **Low power was known in advance.** On synthetic data with the real panel's structure, the design returned Inconclusive 96.9% of the time when the true effect was 0 (D4, before any outcome label was read). | synthetic_check_eligible.json by_beta 0.0 Inconclusive 0.969; D4 | Supported |  |
| 16 | verdict | **Classifier check beside H1 (plan 2.5).** Against the adjudicated sample, the classifier found **53%** of PLOS articles that report approval, against **83%** in the comparators. | validation.json classifier_plos approval_recall 0.526; comparator 0.830 | Supported |  |
| 17 | verdict | That is below the plan's 0.70 floor in PLOS and a gap above 0.15, which the plan requires the report to state here. | plan 2.5 rule; validation.json | Supported |  |
| 18 | verdict | Corrected for each group's sensitivity and specificity, the difference-in-differences is **+1.6 points (90% CI −10.0 to +14.2)** (S10, implemented after the H1 result, D6). | s10.json did_corrected 0.0163, ci90 -0.0998/0.1420; D6 | Supported |  |
| 19 | verdict | The correction widens the interval and does not change the verdict. | s10.json interval wider than H1's | Supported |  |
| 20 | verdict | **Secondary (H2).** **43 of 355 eligible PLOS articles of 2022-2025 (12.1%; Wilson 95% CI 9.1 to 15.9%)** include the completed questionnaire as Supporting Information. | analysis.json H2 43/355, wilson 0.0912/0.1592 | Supported |  |
| 21 | verdict | The upper bound is below the 20% bar, so H2 is **Supported**. | plan H2 rule | Supported |  |
| 22 | verdict | **Labelling (G7).** The two labellers agreed closely (Cohen's kappa 0.90 for focus, 0.97 for approval; 11 of 160 articles adjudicated). | validation.json kappas 0.895/0.974; 11 adjudicated (disagreements 9+2 in 11 articles) | Supported |  |
| 23 | verdict | Against the adjudicated labels, the classifier's precision for Indigenous focus was 0.75 (recall 1.00), and for approval 0.88 (recall 0.72, specificity 0.96), weighted back to the strata. | validation.json classifier_all | Supported |  |
| 24 | plain terms | Health research has a long history of exploiting Indigenous peoples. | ledger A6 (Huria 2019) | Supported |  |
| 25 | plain terms | Reporting guidelines now ask researchers to say how Indigenous communities governed and approved their research. | ledger A3 (CONSIDER governance domain) | Supported |  |
| 26 | plain terms | In 2021 the publisher PLOS began asking some authors, including those whose research involves Indigenous peoples or their lands, to fill in a short questionnaire about local collaboration and ethics. | ledger A1, A2 | Supported |  |
| 27 | plain terms | The questionnaire is published alongside the paper, not in it. | ledger A1 (Supporting Information) | Supported |  |
| 28 | plain terms | This study asked whether the papers themselves changed. | design | Supported |  |
| 29 | plain terms | It looked at about 1,900 open-access health and science papers about research with Indigenous peoples, in PLOS journals and in six similar journals that have no such questionnaire, before and after 2021. | analysis.json 1,906; plan 2.1 | Supported |  |
| 30 | plain terms | A computer model read each paper and noted whether it says that an Indigenous community or governance body approved the research. | plan 2.4 | Supported |  |
| 31 | plain terms | People checked a sample of its answers. | G7, validation.json | Supported |  |
| 32 | plain terms | Before the questionnaire, about 1 in 5 PLOS papers reported such approval, and about 3 in 10 in the other journals. | Table 1: 20.7%, 29.6% | Supported |  |
| 33 | plain terms | Afterwards, both shares had dipped slightly. | Table 1: 19.2%, 26.0% | Supported |  |
| 34 | plain terms | Relative to the other journals, PLOS moved up by about 3 percentage points, but the uncertainty runs from 3 points down to 9 points up. | H1 +3.2, widened 90% CI -3.0 to +9.3 | Supported |  |
| 35 | plain terms | So the study cannot say whether the change was small or not, and it was expected to be this uncertain. | H1 Inconclusive; synthetic 96.9% Inconclusive at 0 | Supported |  |
| 36 | plain terms | The model also missed more approvals in PLOS papers than in the others, which makes the comparison less precise again. | validation.json recall 0.53 vs 0.83; s10 interval | Supported |  |
| 37 | plain terms | One thing is clear: only about 1 in 8 eligible PLOS papers published since 2022 carries the questionnaire, so most of the papers it was meant for do not include it. | H2 12.1% (43/355) | Supported |  |
| 38 | What this does and does not show | **It does not show that the questionnaire had no effect on the main text.** The interval runs from a fall of 3 points to a rise of 9 points, relative to the comparators. | H1 widened 90% CI | Supported |  |
| 39 | What this does and does not show | A rise of 5 points or more is not ruled out. | H1 upper 90% bound +9.3 > 5 | Supported |  |
| 40 | What this does and does not show | **It does show that most eligible PLOS papers do not carry the questionnaire.** 12% of eligible articles of 2022-2025 include it. | H2 | Supported |  |
| 41 | What this does and does not show | In the case the policy names, the questionnaire is the exception. | H2 12.1% | Supported |  |
| 42 | What this does and does not show | **The classifier misses more approvals in PLOS papers** (sensitivity 0.53, against 0.83 in the comparators). | validation.json | Supported |  |
| 43 | What this does and does not show | The shares in Table 1 understate approval in both groups, PLOS more. | sensitivity < 1 in both groups, specificity 0.95-0.97; corrected shares in s10.json exceed observed (PLOS 0.36 vs 0.21 pre) | Supported |  |
| 44 | What this does and does not show | The difference-in-differences cancels this only if each group's sensitivity is the same before and after 2021. | algebra of DiD with constant Se/Sp per group | Supported |  |
| 45 | What this does and does not show | The validation sample cannot check that, because it was not stratified by period. | validation.py strata: classifier stratum x group, no period | Supported |  |
| 46 | What this does and does not show | S10 corrects the shares under that assumption and widens the interval. | s10.py docstring; s10.json | Supported |  |
| 47 | What this does and does not show | **The comparators are not PLOS.** They are public-health and health-services journals. | plan 2.1 journal list | Supported |  |
| 48 | What this does and does not show | Australia and Canada account for 48% of their eligible articles but 27% of PLOS's. | region tabulation 2026-12-07: comparators Australia 35% + Canada 13%; PLOS 20% + 7% | Supported |  |
| 49 | What this does and does not show | Latin America and the Caribbean account for 25% of PLOS's and 14% of theirs. | same tabulation: PLOS 25%, comparators 14% | Supported |  |
| 50 | What this does and does not show | The event study shows no clear break in 2021, but the 2018 estimate leaves room for an earlier trend. | Table 3: post-2021 estimates -2.8 to +3.0; 2018 -7.9 (-18.2 to +2.4) | Supported |  |
| 51 | What this does and does not show | **The fall in data-sovereignty statements (S2, −5.5 points) is exploratory.** It is one of thirteen secondary analyses, with no verdict and no correction for multiple comparisons. | S2 analysis.json; 13 secondaries S1-S13 | Exploratory-labelled |  |
| 52 | What this does and does not show | **The outcome is the main text only.** The questionnaire itself may record community approval that the main text leaves out. | design (questionnaire in SI, not read) | Supported |  |
| 53 | What this does and does not show | This study did not read the questionnaires. | design | Supported |  |
| 54 | What this does and does not show | **"Approval" is narrow by design.** Consultation, partnership, advisory groups and Indigenous co-authors do not count unless an Indigenous body approved, permitted, endorsed or formally supported the research (S12 counts engagement separately). | labeller_brief.md approval definition; S12 | Supported |  |
| 55 | What this does and does not show | A paper may describe good practice and still be coded "no". | labeller_brief.md 'No when' list | Supported |  |
| 56 | What this does and does not show | **No judgement of individual papers or journals is made.** The results are aggregates. | results are aggregate tables only | Supported |  |
