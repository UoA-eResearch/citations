# Did PLOS's 2021 inclusivity questionnaire change how papers on research with Indigenous peoples report community approval? The change relative to comparable journals is +3 percentage points with an interval from −3 to +9, so whether it lies within ±5 points stays open; 12% of eligible PLOS papers carry the questionnaire

*This study compared 1,906 open-access research articles on research with Indigenous peoples or on Indigenous lands,
published 2018-2020 and 2022-2025 in four PLOS journals and six comparable open-access journals. A local language
model read each article's text and recorded whether the main text reports approval from an Indigenous community or
governance body. Two blind labellers and an adjudicator checked a stratified sample of 160 articles. The plan, the
journals, the lexicon and the prompts were committed before any analysis-journal article was classified.*

**Verdict: H1 Inconclusive, H2 Supported.**

- **Primary (H1).** In PLOS journals the share of eligible articles reporting Indigenous community or governance
  approval went from **20.7%** (56 of 271, 2018-2020) to **19.2%** (68 of 355, 2022-2025). In the comparator journals
  it went from **29.6%** (137 of 463) to **26.0%** (212 of 817).
  - The difference-in-differences, with journal, year and region fixed effects, is **+3.2 percentage points**.
  - Its 90% CI, widened by the preregistered factor of 1.388 from the synthetic check, is **−3.0 to +9.3** points.
    The 95% CI is −4.2 to +10.5.
  - Supported needed the 90% CI inside ±5 points, and Refuted needed the 95% CI wholly outside it. Neither holds, so
    H1 is **Inconclusive**. Without the widening the 90% CI is −1.3 to +7.6, also Inconclusive.
  - **Low power was known in advance.** On synthetic data with the real panel's structure, the design returned
    Inconclusive 96.9% of the time when the true effect was 0 (D4, before any outcome label was read).
- **Classifier check beside H1 (plan 2.5).** Against the adjudicated sample, the classifier found **53%** of PLOS
  articles that report approval, against **83%** in the comparators. That is below the plan's 0.70 floor in PLOS and a
  gap above 0.15, which the plan requires the report to state here. Corrected for each group's sensitivity and
  specificity, the difference-in-differences is **+1.6 points (90% CI −10.0 to +14.2)** (S10, implemented after the
  H1 result, D6). The correction widens the interval and does not change the verdict.
- **Secondary (H2).** **43 of 355 eligible PLOS articles of 2022-2025 (12.1%; Wilson 95% CI 9.1 to 15.9%)** include
  the completed questionnaire as Supporting Information. The upper bound is below the 20% bar, so H2 is **Supported**.
- **Labelling (G7).** The two labellers agreed closely (Cohen's kappa 0.90 for focus, 0.97 for approval; 11 of 160
  articles adjudicated). Against the adjudicated labels, the classifier's precision for Indigenous focus was 0.75
  (recall 1.00), and for approval 0.88 (recall 0.72, specificity 0.96), weighted back to the strata.

## In plain terms

Health research has a long history of exploiting Indigenous peoples. Reporting guidelines now ask researchers to
say how Indigenous communities governed and approved their research. In 2021 the publisher PLOS began asking some authors, including those whose research involves
Indigenous peoples or their lands, to fill in a short questionnaire about local collaboration and ethics. The
questionnaire is published alongside the paper, not in it.

This study asked whether the papers themselves changed. It looked at about 1,900 open-access health and science
papers about research with Indigenous peoples, in PLOS journals and in six similar journals that have no such
questionnaire, before and after 2021. A computer model read each paper and noted whether it says that an Indigenous
community or governance body approved the research. People checked a sample of its answers.

Before the questionnaire, about 1 in 5 PLOS papers reported such approval, and about 3 in 10 in the other journals.
Afterwards, both shares had dipped slightly. Relative to the other journals, PLOS moved up by about 3 percentage
points, but the uncertainty runs from 3 points down to 9 points up. So the study cannot say whether the change was
small or not, and it was expected to be this uncertain. The model also missed more approvals in PLOS papers than in
the others, which makes the comparison less precise again.

One thing is clear: only about 1 in 8 eligible PLOS papers published since 2022 carries the questionnaire, so most
of the papers it was meant for do not include it.

## Key results

### Table 1. Eligible articles and the share reporting Indigenous community or governance approval

| Group | 2018-2020 | 2022-2025 |
|---|---|---|
| PLOS (ONE, Medicine, Neglected Tropical Diseases, Biology) | 56 of 271 (20.7%) | 68 of 355 (19.2%) |
| Comparators (six journals) | 137 of 463 (29.6%) | 212 of 817 (26.0%) |

PLOS ONE holds 559 of the 626 eligible PLOS articles; PLOS Medicine has 7 and PLOS Biology 3. By region, the
eligible articles are mostly from Australia (577), Latin America and the Caribbean (331), the United States (219),
Canada (217), Asia (186) and New Zealand (105).

### Table 2. H1, H2 and the secondary analyses (difference-in-differences in percentage points unless stated)

| Analysis | Estimate | Interval |
|---|---|---|
| **H1** (journal, year and region fixed effects; journal-year clusters, 62) | **+3.2** | 90% CI −3.0 to +9.3 (widened ×1.388); 95% −4.2 to +10.5 |
| **H2** questionnaire uptake, eligible PLOS 2022-2025 | **12.1%** (43 of 355) | Wilson 95% 9.1 to 15.9% |
| S2 data-sovereignty statement as the outcome (exploratory) | −5.5 | 95% −10.2 to −0.8 |
| S3 an author affiliated with an Indigenous organisation | −1.6 | 95% −6.8 to +3.6 |
| S4 adding variable-only articles (3,342 articles) | +0.7 | 95% −2.4 to +3.7 |
| S5 PLOS against Scientific Reports | −2.3 | 95% −11.6 to +7.0 |
| S5 Scientific Reports against the comparators | +3.3 | 95% −4.6 to +11.2 |
| S6 leaving out one comparator journal at a time | +1.0 (IJERPH out) to +5.0 (BMC Public Health out) | |
| S7 wild cluster bootstrap by journal (10 clusters) | +3.2 | 95% −7.4 to +13.5 |
| S8 no region fixed effects | +3.0 | 95% −2.9 to +8.9 |
| S8 heteroskedasticity-robust (HC1) errors | +3.2 | 95% −4.6 to +10.9 |
| S9 PLOS ONE only | +1.5 | 95% −3.5 to +6.5 |
| S10 corrected for misclassification (post-result implementation, D6) | +1.6 | 90% −10.0 to +14.2; 95% −12.7 to +16.7 |
| S12 reported engagement or partnership as the outcome | −2.4 | 95% −9.2 to +4.3 |

All intervals except H1's are unwidened. S7's 95% interval is the wild-bootstrap percentile interval, whose coverage
in the synthetic check was 0.80, so it carries no verdict.

### Table 3. Event study (S1): PLOS relative to comparators, by year, against 2020

| Year | 2018 | 2019 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|
| Estimate (points) | −7.9 | −4.4 | −2.3 | +3.0 | −2.8 | +0.8 |
| 95% CI | −18.2 to +2.4 | −13.9 to +5.0 | −11.2 to +6.5 | −6.1 to +12.0 | −13.0 to +7.5 | −12.6 to +14.2 |

The year estimates are noisy. PLOS sat 7.9 points lower relative to the comparators in 2018 than in 2020, so the
gap may already have been narrowing before 2021. If so, part of H1's +3.2 would be that earlier trend.

### Other descriptive results

- **Within PLOS after 2021 (S11).** Articles that carry the questionnaire report Indigenous approval more often
  (14 of 43, 32.6%) than those that do not (54 of 312, 17.3%). Authors choose, or are asked, to complete the
  questionnaire, so this is a difference between groups of papers, not an effect of the questionnaire.
- **PLOS Global Public Health (S13),** which started in 2021 and has no before period: 59 eligible articles, 11 with
  the questionnaire and 7 reporting approval.
- **Truncation.** The classifier's outcome text is capped at 6,000 words. It was truncated for 33 of 626 PLOS
  articles and 246 of 1,280 comparator articles. Approval-type paragraphs come first in the text, so little is lost.

## What this does and does not show

- **It does not show that the questionnaire had no effect on the main text.** The interval runs from a fall of 3
  points to a rise of 9 points, relative to the comparators. A rise of 5 points or more is not ruled out.
- **It does show that most eligible PLOS papers do not carry the questionnaire.** 12% of eligible articles of
  2022-2025 include it. In the case the policy names, the questionnaire is the exception.
- **The classifier misses more approvals in PLOS papers** (sensitivity 0.53, against 0.83 in the comparators). The
  shares in Table 1 understate approval in both groups, PLOS more. The difference-in-differences cancels this only if
  each group's sensitivity is the same before and after 2021. The validation sample cannot check that, because it
  was not stratified by period. S10 corrects the shares under that assumption and widens the interval.
- **The comparators are not PLOS.** They are public-health and health-services journals. Australia and Canada
  account for 48% of their eligible articles but 27% of PLOS's. Latin America and the Caribbean account for 25% of
  PLOS's and 14% of theirs. The event study shows no
  clear break in 2021, but the 2018 estimate leaves room for an earlier trend.
- **The fall in data-sovereignty statements (S2, −5.5 points) is exploratory.** It is one of thirteen secondary
  analyses, with no verdict and no correction for multiple comparisons.
- **The outcome is the main text only.** The questionnaire itself may record community approval that the main text
  leaves out. This study did not read the questionnaires.
- **"Approval" is narrow by design.** Consultation, partnership, advisory groups and Indigenous co-authors do not
  count unless an Indigenous body approved, permitted, endorsed or formally supported the research (S12 counts
  engagement separately). A paper may describe good practice and still be coded "no".
- **No judgement of individual papers or journals is made.** The results are aggregates.

## Methods

- **Articles.** Europe PMC searches of titles, abstracts and methods for a frozen Indigenous lexicon, in four PLOS
  journals and six comparators, for 2018-2020 and 2022-2025, open access with full text. JATS research articles
  only: 8,097 candidates, of which 7,095 were research articles and 7,093 were classified.
- **Classifier.** Qwen3-32B-AWQ under vLLM on the lab's A100, temperature 0, with journal and publisher names, DOIs,
  URLs and dates masked.
  - Prompt 1 classified focus (indigenous_focus, variable_only or not_indigenous) from the title, abstract,
    keywords and the start of the methods.
  - Prompt 2 coded community approval, data sovereignty and engagement from an outcome text of up to 6,000 words,
    with ethics sections and back matter first.
  - A "yes" counted only if its supporting quote was found in the text.
  - The prompts were revised twice on a separate pilot set and frozen (D2).
- **H1 model.** A linear probability model of approval on PLOS × post, with journal, year and region fixed effects
  and journal-year clustered errors. The interval was widened by the factor from a synthetic check on the eligible
  panel (D4).
- **Validation (G7).** 160 articles, stratified by the classifier's labels and by group. They were labelled blind
  by two sets of fresh Claude Sonnet 5.5 agents (8 per role, 20 articles each), and disagreements were adjudicated
  by a fresh Claude Opus 5.5 agent (D5). Neither labellers nor adjudicator saw the classifier's output.

## Deviations

- **D1, pilot stage.** The outcome text order (ethics sections and back matter first) and quote normalisation.
- **D2, pilot stage.** Two prompt revisions, then the prompts were frozen.
- **D3, before classification.** It records what was seen: the questionnaire counts, before any label existed.
- **D4, before any label was read.** The synthetic check on a stand-in panel under-covered, and the factor was set
  to come from a re-run on the eligible panel. That re-run gave 1.388.
- **D5, before the sample was drawn.** G7 logistics: a reading protocol for long texts, Sonnet labellers and an
  Opus adjudicator.
- **D6, post-result.** S10 had been specified in the plan but not implemented when H1 was computed. It was
  implemented afterwards, exactly as worded. The recall flag is recorded there too.

## Gates

- **G1 (leakage).**
  - Before the plan, the lab knew the lead's pilot (33 PLOS ONE papers with the questionnaire and Indigenous terms
    in Methods) and the PLOS policy wording.
  - The classifier saw masked text without journal names or dates.
  - The questionnaire counts were seen before classification (D3). They are the H2 numerator, not an input to H1.
- **G2 (coverage).** `results/tables/coverage.json`.
  - 7,095 of 8,097 candidates were research articles.
  - Prompt 1 ran on all 7,095. Prompt 2 ran on 3,881 of 3,883; 2 timed out and were dropped.
  - 219 approval "yes" answers failed verification (quote not found, or no approval word in the quote) and became "no".
- **G3 (plausibility).** `results/plausibility.md`. Cell counts were recomputed independently, and three articles
  were traced by hand.
- **G4.** The validation sample (G7) serves as the classifier's error audit; S10 uses it.
- **G5.** `review/overclaim_check.md`.
- **G6.** `results/attribution_ledger.csv` (6 claims). The PLOS policy page, the CONSIDER statement and Wessel et
  al. 2025 were read. The 2021 PLOS blog announcement returned 403 and was not used.
- **G7.** Described above; the scores are in `results/tables/validation.json`.
- **Independent review.** Pending.

## How to reproduce

```
cd research-lab/runs/ancestral-plos-inclusivity-indigenous-reporting
python3 -I code/harvest.py ...        # Europe PMC search and JATS full text (see the script's docstring)
python3 -I code/extract.py            # masked eligibility and outcome texts
code/gpu_window.sh "python3 -I code/classify.py" 600     # Qwen3-32B-AWQ in vLLM (weights: code/download_model.py)
data/venv-stats/bin/python -I code/synthetic_check.py 1000 499 --eligible
python3 -I code/coverage_build.py
python3 -I code/validation.py sample  # then two labeller roles and an adjudicator (code/labeller_brief.md)
python3 -I code/validation.py score
data/venv-stats/bin/python -I code/analyse.py && python3 -I code/s10.py
python3 -m venv venv && venv/bin/pip install markdown==3.11.4 && venv/bin/python -I code/build_report_html.py
```

Article texts, classifier outputs with quotes and labeller files stay on the lab machine (`data/`). The committed
`results/tables/labels.tsv` holds identifiers and labels only.
