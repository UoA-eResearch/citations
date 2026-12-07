# Plausibility gate (G3)

Written 2026-12-07, after `analyse.py` ran. Ranges marked "after the run" were not written down in advance.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | notes |
|---|---|---|---|---|
| Eligible (indigenous_focus) research articles, analysis panel | 1,906 (PLOS 626, comparators 1,280) | lead pilot: about 650 PLOS candidates with Indigenous terms, of which a minority have Indigenous focus (after the run) | yes | PLOS ONE holds 559 of PLOS's 626; PLOS Biology 3 and PLOS Medicine 7 |
| Share reporting Indigenous approval, PLOS 2018-20 | 20.7% (56/271) | no figure recorded in advance; a minority was expected (after the run, unsourced) | yes | |
| Share reporting approval, comparators 2018-20 | 29.6% (137/463) | same | yes | comparators include IJERPH and BMC Public Health, with many Australian and Canadian studies |
| H1 β (DiD) | +0.032 (widened 90% CI −0.030 to +0.093) | synthetic check: at β 0 the design gives Inconclusive 96.9% of the time | yes | the low power was known before analyse.py ran (D4, eligible-panel run) |
| H2 questionnaire uptake, eligible PLOS 2022-25 | 12.1% (43/355) | lead pilot 33 of 652 (5%) among all candidates; eligible articles are the questionnaire's target, so higher is expected | yes | |
| Classifier approval recall, PLOS vs comparators | 0.53 vs 0.83 | plan's 0.70 floor and 0.15 gap | **flagged** | the plan's 2.5 rule triggers: said beside H1; S10 corrects (D6) |

## 2. Three units traced end to end

Seed 20261207, three eligible articles drawn from the analysis panel.

| unit | raw input | intermediate values | output used in the analysis | matches the pipeline? |
|---|---|---|---|---|
| PMC9180563 (IJERPH 2022, comparator, post) | methods: survey governed by FNIGC; text says FNIGC "approved this study" | focus indigenous_focus (First Nations and Métis); approval raw yes; quote verified | comparator/post, approval yes | yes; the label is right under the brief (an Indigenous governance body approved the study) |
| PMC10715666 (PLOS ONE 2023, PLOS, post) | approval from a university ethics committee and the Malaysian Department of Orang Asli Development | focus indigenous_focus (Orang Asli); approval raw no | plos/post, approval no | yes; right under the brief (a government department is not an Indigenous body) |
| PMC11065235 (PLOS NTD 2024, PLOS, post) | no approval-type passage beyond a university ethics committee | focus indigenous_focus (Aboriginal and Torres Strait Islander people among those most affected); approval raw no | plos/post, approval no | pipeline yes; focus is borderline (rheumatic heart disease with Indigenous people as one affected group), the kind of case behind the 0.75 focus precision |

## 3. Invariants

| invariant | where checked | holds? |
|---|---|---|
| cell counts recomputed independently from labels.tsv and articles.tsv equal analysis.json (56/271, 68/355, 137/463, 212/817) | ad hoc recomputation, 2026-12-07 | yes |
| H2 recomputed (43/355) | same | yes |
| counts reconcile between stages | coverage.json (7,095 research articles; prompt 2 on 3,883, 2 dropped) | yes |
| S10 point estimate reproduces by hand from the cell shares and Se/Sp (+0.016) | hand calculation | yes |
| no NaN reaches a primary statistic | analysis.json | yes |
