# Do reviewer objections in the last reviewed round predict later amendments to PLOS papers? Not clearly: hazard ratio 1.22 (95% CI 0.97 to 1.52) across 37,199 articles

*PLOS publishes, for tens of thousands of papers, the reviewers' answers to standard questions such as "Is the
manuscript technically sound, and do the data support the conclusions?". This study asked whether papers whose last
reviewed round had at least one reviewer answering No or Partly (or No to the statistics question) were later
retracted, flagged with an expression of concern, or substantively corrected more often than papers with no such
objection. For 87% of these papers the authors then revised, and the revision drew no further reviewer answers; for 13% the objection sits in the letter that accepted the paper.
The plan was committed before any amendment notice was harvested, and the correction classes were frozen before any notice was joined to an article (the 301 corrections added after the first results, D3, were classified the same way before the re-run).*

**Verdict: H1 Inconclusive.**
- The hypothesis was that papers with an objection in the last reviewed round have at least 1.5 times the hazard
  of a later substantive amendment. The adjusted hazard ratio is **1.22 (95% CI 0.97 to 1.52)**, from 480
  amendments among 37,199 articles (122 among the 8,884 with an objection).
- **What the exposure measures.** In 7,685 of the 8,884 (86.5%) the objecting round was followed by a revision with
  no further reviewer answers; in a random 400 of these, the accepting letter held no reviewer text in 370. Only 1,199
  (13.5%) have the objection in the accepting letter itself.
- The rule needed HR ≥ 1.5 with a lower bound above 1 for Supported, and an upper bound below 1.5 for Refuted.
  The estimate is below 1.5 and its interval includes 1, but the upper bound (1.52) is above 1.5. So a
  1.5-fold association is not ruled out, but neither is no association.
- The negative control behaves: minor corrections (author names, funding, typos) show no association (HR 1.05,
  0.89 to 1.23). So the guard against general confounding did not fire.
- **Split by outcome** (secondary analyses, not confirmatory; the two intervals overlap):
  - substantive corrections alone, HR 1.50 (1.08 to 2.10);
  - retractions and expressions of concern alone, HR 1.01 (0.74 to 1.37): no association detected, with a wide
    interval.

  One of 14 secondaries reaching p < 0.05 could be chance.
- **Split by where the objection sits** (post hoc, prompted by the independent review; D4). Objection in the
  accepting letter: HR 1.83 (1.26 to 2.65), 31 events. Objection in an earlier letter: 1.05 (0.81 to 1.36), 91
  events. This is a hypothesis for a new preregistered test, not a finding.
- The estimate depends on adjustment. With strata only (journal × year) it is 1.08 (0.88 to 1.33). The rise to
  1.22 comes mainly from adjusting for the number of review rounds and the time in review, which differ by
  exposure (exploratory, post hoc).
- **Post-result revision (D3).** After the first run, a G3 check found that the corpus snapshot holds no notice
  after October 2025. The harvest was extended to close the gap. The first run gave 1.23 (0.98 to 1.55), also
  Inconclusive.

## In plain terms

Before a journal accepts a paper, reviewers often read it more than once. PLOS asks each reviewer the same few
questions, such as whether the work is technically sound and whether the statistics are right, and publishes the
answers. Sometimes a reviewer's last recorded answer is "No" or "Partly". Usually the authors then revise and the
editor accepts the revision without asking the reviewers again; occasionally the paper is accepted with the
objection still on the page. This study asked whether papers with such an objection run into trouble more often
later: a retraction, a formal warning from the journal (an "expression of concern"), or a correction that changes
data, figures or results.

We looked at 37,199 PLOS papers published from mid-2019 to late 2025 with published reviews. About a quarter
(8,884) had at least one reviewer objecting in the last reviewed round. We then collected the corrections,
retractions and warnings PLOS had published about them, up to December 2026.

Papers with an objection had about 1.2 times the rate of later serious amendments, but the uncertainty runs from no
difference to about 1.5 times. That is not enough to say the objections are a reliable warning sign, and not
enough to rule it out. A check that should show nothing, corrections to author names or funding, shows no
difference.

An extra analysis suggested by the independent reviewer hints that objections still standing in the accepting
letter may matter more than ones the authors had a chance to answer. That needs its own test.

## What was asked

**Background and prior work.** Barnett and Spick (MetaArXiv, version 2, August 2026; ledger A6–A8) studied 116,359
PLOS articles. Articles whose authors chose to publish their review history had a lower crude hazard of retraction
(0.62, 0.52 to 0.73). After adjustment for country, subject and other factors, the difference disappeared (0.95,
0.82 to 1.10). They note that they had no data on whether the reviews were favourable (A7). The lead quoted their
version 1 figure, an adjusted 0.75 (0.60 to 0.93), which version 2 revised (A8). Zheng and colleagues (2023) read
reviews of papers that were later retracted (A9). About half had recommended acceptance or minor revision. Review
caught problems in data, methods and results more often than plagiarism. We found no study that uses the structured
per-reviewer answers PLOS publishes as a predictor of what happens after publication.

**H1 (preregistered, `plan.md`).** Articles accepted over an unresolved objection have an adjusted hazard of a
substantive amendment at least 1.5 times higher.
- An unresolved objection: in the final reviewer round, at least one reviewer answered No or Partly to Q1
  ("technically sound, data support the conclusions") or No to Q2 ("statistics appropriate and rigorous").
- A substantive amendment: a retraction, an expression of concern (EoC), or a correction classed as substantive.

**Decision rule.**
- Supported: HR ≥ 1.5 with the 95% lower bound above 1.
- Refuted: upper bound below 1.5.
- Otherwise Inconclusive.
- A Supported result becomes Inconclusive if the minor-correction negative control has HR ≥ 1.25 with a lower bound
  above 1.

## Data and method

**Cohort** (`code/parse_exposure.py`).
- Source: the allofplos corpus, the snapshot dated 2026-01-21 (A1). Its SHA256 is in `results/raw_sha256.txt`.
- Selection: of 127,668 research articles with an electronic publication date from May 2019 to December 2025,
  46,895 have a published review history and 37,199 have parsed answers to Q1.
- Journals: 93.8% of the cohort is PLOS ONE (34,887); the rest are Global Public Health, Digital Health, Climate,
  Mental Health, Water, Sustainability and Transformation, and Complex Systems. Journals that do not use the
  questionnaire contribute no articles.
- Questions are matched by their text, because later rounds renumber them. The final round is the last decision or
  acceptance letter with a parsed Q1 answer. For 86.5% of exposed articles that letter is followed by a revision
  with no further reviewer answers (D4). For about 1,000 articles (518 exposed, 505 unexposed) a
  later letter repeats the question with "(No Response)" answers, so the final round falls back to an earlier letter.
- An independent re-derivation on 50 random articles matched the parser in all 50 (`results/g3_parser_check.txt`).
- **The snapshot lags its date:** it holds no research article after October 2025 (D3 addendum), and the cohort
  thins from mid-2025 (697 articles in January 2025, 455 in July, 251 in October).

**Amendment notices** (`code/harvest_notices.py`). Total: 18,302 notices.
- 16,518 come from the corpus.
- 1,784 were fetched one at a time from journals.plos.org. These are every notice the PLOS search API lists from
  May 2019 that the corpus lacks (A2, A4).
- Each notice is linked to its article by the article DOI it names.
- Retraction Watch's open database (A5) was checked for retractions and EoCs of cohort articles that PLOS's notices
  missed. In the final harvest it added one EoC.

**Correction classes** (`code/class_definitions.txt`). Substantive, minor or unclear; unclear counts as minor in the
primary.
- Two candidates: the local language model (`code/classify_llm.py`, temperature 0) and keyword rules
  (`code/classify_rules.py`).
- They were validated on 300 corrections drawn at random from all harvested corrections. Two blind labellers
  (separate agent contexts, independently shuffled) agreed on 96.3% (κ = 0.93). A third blind pass settled the 11
  disagreements.
- The language model agreed better with the final labels (κ = 0.71, against 0.45 for the rules), so it classified
  all 16,145 corrections: 4,017 substantive, 11,609 minor, 519 unclear.
- The classes were frozen and committed (SHA256 in `results/tables/notice_classes.sha256`) before any notice was
  joined to the cohort. The 301 corrections added by D3 were classified the same way before linkage was re-run.

**Model** (`code/cox_analysis.py`).
- Cox proportional hazards, Breslow ties, stratified by journal × publication year.
- Covariates: the corresponding author's country (top 15 plus other); top-level subjects carried by at least 1% of
  the cohort; log number of authors; number of questionnaire rounds (1, 2, 3+); final-round reviewers (1, 2, 3+);
  log(1 + days from receipt to acceptance), with a missing indicator.
- Time runs from publication to the first substantive amendment, censored at the harvest date, 2026-12-05.
- Checks: before linkage, the code recovered known hazard ratios on synthetic outcomes (1.0 → 0.99; 1.5 → 1.54). A
  hand-written stratified Newton–Raphson fit matches the primary to 15 significant figures
  (`results/tables/cox_independent_check.json`).

## Results

### Primary

| | Articles | Events | Adjusted HR (95% CI) | Verdict |
|---|---|---|---|---|
| H1: retraction, EoC or substantive correction | 37,199 (8,884 exposed) | 480 (122 exposed) | 1.22 (0.97–1.52), p = 0.09 | Inconclusive |
| First version, before D3 | 37,199 | 464 | 1.23 (0.98–1.55) | Inconclusive |

![Cumulative incidence](results/figures/fig1_cumulative_incidence.png)

*Figure 1. Share of articles retracted, flagged or substantively corrected, by years since publication and by
exposure (unadjusted). After three years: 1.16% with an objection in the last reviewed round, 1.08% without.*

### Secondary analyses (reported, not confirmatory)

| Analysis | Events | HR (95% CI) |
|---|---|---|
| S1 retraction or EoC only | 281 | 1.01 (0.74–1.37) |
| S2 substantive correction only | 200 | 1.50 (1.08–2.10) |
| S3 minor correction only (negative control) | 937 | 1.05 (0.89–1.23) |
| S4 one objecting reviewer / two or more | 480 | 1.23 (0.97–1.55) / 1.14 (0.70–1.88) |
| S5 objection in any round, not only the final one | 480 | 0.97 (0.80–1.18) |
| S6 Q1 No/Partly only / Q2 No only | 480 | 1.17 (0.92–1.47) / 0.94 (0.66–1.34) |
| S7 data not fully available (Q3 No) | 480 | 0.90 (0.69–1.18) |
| S8 unclear corrections counted as substantive | 522 | 1.14 (0.92–1.43) |
| S9 paper-mill retractions and EoCs censored | 464 | 1.22 (0.97–1.54) |
| S10 PLOS ONE only | 463 | 1.22 (0.97–1.54) |
| S11 strata only, no covariates | 480 | 1.08 (0.88–1.33) |
| S12 Kaplan–Meier at 1 / 3 years, exposed vs not | | 0.39% vs 0.41% / 1.16% vs 1.08% |
| S13 E-value of the primary HR | | 1.73 (1.00 for the CI bound) |
| S14 Schoenfeld residuals vs log time, exposure | | r = 0.02, p = 0.67 (no sign of non-proportional hazards) |

![Forest plot](results/figures/fig2_forest.png)

*Figure 2. Hazard ratios for the primary and every secondary analysis. The dashed line marks the 1.5 threshold of H1.*

Further observations:
- **Splitting the outcome.** The point estimate is near 1.5 for substantive corrections and near 1 for retractions
  and EoCs, but the two intervals overlap.
- **Paper mills and compromised review.** S9 censors the 16 retractions and EoCs whose notices match its
  preregistered keywords; the primary barely moves. Notices that mention peer review in other words are far more
  common: 136 of the 281 first retractions or EoCs (S1's events), 107 (79%) of them in the unexposed arm, which holds 76% of
  the cohort. Where review itself was in
  doubt, the reviewers' answers are not a valid exposure. Censoring these notices (post hoc, reviewer-prompted; 135 primary events removed, since one article had an
  earlier substantive correction) gives
  1.28 (0.98 to 1.66), 345 events, still Inconclusive; S1 under the same censoring is 1.02 (0.67 to 1.56).
- **Earlier rounds.** An objection in any round (S5) shows no association (0.97, 0.80 to 1.18).
- **Two or more objecting reviewers** do not show a larger effect (S4), though few articles have them.

### Classifier validation (G4, G7)

| Against 300 adjudicated labels | κ (3 classes) | Substantive found (sensitivity) | Called substantive and right (PPV) |
|---|---|---|---|
| Language model (chosen) | 0.71 | 73.5% (75 of 102) | 90.4% (75 of 83) |
| Keyword rules | 0.45 | 78.4% (80 of 102) | 63.5% (80 of 126) |

The model misses about a quarter of substantive corrections, calling most of them minor. The classes were frozen
blind to exposure, so the misses should not differ by exposure. They thin the substantive-correction outcome and
pull its hazard ratio toward 1 rather than away from it.

### Linkage diagnostics (preregistered, no rule)

- 4,942 of the 18,302 notices (27.0%) concern a research article in the window; 1,475 notice–article links fall in
  the cohort.
- **Review history and retraction.** Among window articles later retracted, 28.7% (209 of 728) have a published
  review history, against 36.7% of all window articles. Retracted articles are under-represented in the cohort:
  either authors of weaker papers opt out of publishing reviews, or retraction removes the history. Either way, the
  cohort sees fewer of the retractions there are, which limits S1.
- **Cross-check with Retraction Watch.** For retracted window articles, PLOS's notices and Retraction Watch agree on
  680; 48 are in PLOS's notices only, and none in Retraction Watch only.

### Exploratory: where the objection sits (post hoc, reviewer-prompted; D4)

The independent reviewer split the exposed articles by whether the objecting round is the letter that accepted the
paper (1,199 articles) or an earlier letter followed by a revision with no further reviewer answers (7,685). Both indicators enter the
preregistered model together, with unexposed articles as the reference. The scripts are in
`review/reviewer_checks/` (`rc2_cox.py`, results in `rc2_results.json`). The split was made after the results were
known, and the first column rests on 31 events.

| Outcome | Objection in the accepting letter | Objection in an earlier letter |
|---|---|---|
| Primary (full model) | 1.83 (1.26–2.65), 31 events | 1.05 (0.81–1.36), 91 events |
| Primary, strata only | 2.06 (1.43–2.97) | 0.93 (0.74–1.17) |
| S1 retraction or EoC | 2.11 (1.37–3.23) | 0.67 (0.46–1.00) |
| S2 substantive correction | 1.07 (0.47–2.44) | 1.61 (1.12–2.31) |
| S3 minor correction (negative control) | 1.27 (0.91–1.77) | 1.00 (0.84–1.19) |

Restricting the cohort to the 18,503 articles whose final answers sit in the last decision letter gives 1.66 (1.13
to 2.45), from 264 events (31 exposed). The negative control is not clean in the first column (1.27, 0.91 to
1.77), so part of the difference may reflect papers that attract notices of every kind. The accepting-letter
definition is the one closest to the lead's idea of a standing objection; a follow-up study could preregister it.

### Exploratory: why adjustment raises the estimate (post hoc)

`code/exploratory_adjustment.py` adds one covariate group at a time to the strata-only model. It was written after
the primary results were known.

| Model | HR (95% CI) |
|---|---|
| Strata only | 1.08 (0.88–1.33) |
| + country | 1.07 (0.87–1.31) |
| + review time | 1.14 (0.93–1.40) |
| Full model without review time | 1.04 (0.83–1.30) |
| Full model without rounds and reviewers | 1.13 (0.92–1.39) |
| Full model | 1.22 (0.97–1.52) |

Exposed articles more often had a single questionnaire round (56% against 21%), and more rounds
go with more amendments. They also spent slightly longer in review (median 160 against 151 days), and in the full model longer review goes
with fewer amendments. Adjusting for both raises the exposure estimate.

The single-round difference follows from the exposure's definition: a one-round article is exposed exactly when
its first-round verdict was not all Yes. Rounds and review time are fixed before publication, so they are not
mediators; they are parts of the process that defines the exposure, and conditioning on them changes which
comparison is made. In the post hoc split above, the strata-only and adjusted estimates agree in direction for both
groups, so the gap between 1.08 and 1.22 comes mostly from the earlier-letter group. The preregistered model adjusts
for both; without review time the estimate is 1.04, so the 1.22 should be read as conditional on how long and how
many rounds the review took.

## What this does and does not show

**It shows:**
- The structured answers are usable at scale: 37,199 articles with parsed per-reviewer verdicts, linked to 18,302
  amendment notices.
- Across all substantive amendments, papers with an objection in the last reviewed round have at most a modestly
  raised hazard: the data are compatible with anything from no difference to about 1.5 times.
- Minor corrections show no association in the pooled analysis (1.05, 0.89 to 1.23), so a general tendency of some
  papers to attract notices of every kind does not explain the pooled estimate.

**It does not show:**
- That objections cause problems, or that editors were wrong to accept. An objection may mark weaker work,
  or work that draws closer scrutiny after publication.
- That the substantive-correction association (S2) is real. It is one of 14 secondary analyses.
- That retractions and EoCs are unrelated to objections. No association was detected (1.01, 0.74 to 1.37), but the
  interval is wide, and the post hoc split points in opposite directions for the two kinds of exposure.
- That editors accepted papers over objections that were still standing. For most exposed papers the objection
  predates a revision that drew no further reviewer answers.
- Anything about articles without a published review history (about 63% of window articles), or about PLOS journals
  that do not use the questionnaire (Biology, Computational Biology, Genetics, Medicine, Pathogens, NTDs).

## Limits

- **Opt-in review histories.** Authors choose whether to publish the reviews. Retracted articles have histories less
  often (28.7% against 36.7%), so the cohort under-represents the outcome S1 measures, and selection on hostile
  reviews could bias the HR either way.
- **When the exposure is read.** For 86.5% of exposed articles the objecting round precedes a revision that drew no
  further reviewer answers, so the exposure mixes objections the authors had a chance to answer with ones still on the page at acceptance
  (D4).
- **Stale answers.** A reviewer may leave "Partly" unchanged after the authors fix the problem. This adds noise and
  pulls the HR toward 1.
- **Exposure validity where review was compromised.** 136 of the 281 first retractions or EoCs (S1's events) mention concerns
  about the peer review itself; 79% of them are in the unexposed arm, close to its 76% share of the cohort. Where the
  review was not genuine, a reviewer's Yes is
  not a valid exposure.
- **Short follow-up for recent articles.** Retractions can take years, and 2025 articles have had about one year.
- **Snapshot lag.** The corpus holds no article after October 2025 and, until D3, missed notices from August to
  December 2025. The final harvest lists every notice from the search API. A notice the API omits would still be
  missed.
- **Correction classes come from the notice text.** The classifier misses about a quarter of substantive
  corrections. Those misses should not differ by exposure.
- **Country** is parsed from the corresponding (or first) author's first affiliation; 88 cohort articles have none,
  and about 115 China-affiliated articles with unusual spellings fall in "other" (re-coding them leaves the primary
  at 1.215).
- **Parser edge cases.** The reviewer's independent parser finds an extra final-round reviewer in 5 articles, 4 of
  which would become exposed; the effect on any estimate is negligible.
- **Some "substantive" corrections** fix typesetting or publisher errors that no reviewer could have flagged. This
  adds noise to S2.
- **Mostly PLOS ONE.** 94% of the cohort.

## Deviations

From `deviations.md`:
- **D1 (before any result).** Implementation choices that elaborate the plan:
  - fuller class definitions;
  - the language model's settings;
  - the notice volume once the full-document filter is applied;
  - the subject threshold, country aliases and the 0.5-day time offset;
  - the form of the parser check.
- **D2 (after linkage, before any HR was seen).** A secondary fit failed on a singular matrix. Binary covariates
  with no events among their carriers are now dropped, in every model. The primary model dropped none.
- **D3 (after the first results).** The snapshot holds no notice after October 2025. The harvest was extended to
  list every notice from May 2019 and fetch those missing: 405 notices, 301 of them corrections. Addendum 2:
  unsorted paging of the search API had dropped 10 notices; the listing is now sorted and checked. The first-version
  outputs are in `results/tables/v1/`. The primary moved from 1.23 (0.98–1.55) to 1.22 (0.97–1.52), and the verdict
  is the same in both.
- **D4 (after the independent review).** Report wording changed to describe the exposure as measured (86.5% of
  exposed articles take it from a round before a revision with no further reviewer answers); post hoc, reviewer-prompted analyses added
  and labelled (the split by where the objection sits; broader censoring of peer-review-related notices); claims
  about retractions softened; one coefficient without a stored table removed. The verdict is unchanged.

## How to reproduce

```
python3 -I code/parse_exposure.py                     # cohort and exposure from data/raw/allofplos.zip
python3 -I code/harvest_notices.py 2019-05-01         # notices (corpus + search API + fetch), Retraction Watch CSV
python3 -I code/make_g7_sample.py                     # 300-notice validation sample
python3 -I code/classify_llm.py data/corrections.jsonl data/classes_llm.json   # needs the local vLLM service
python3 -I code/select_classifier.py                  # after the G7 labels: kappa, choice, frozen classes
python3 -I code/extend_classes.py prepare|merge       # D3 notices (with classify_llm.py between)
python3 -I code/link_outcomes.py                      # events, analysis file, linkage diagnostics
venv/bin/python -I code/cox_analysis.py               # primary and secondaries
venv/bin/python -I code/check_cox_independent.py      # independent re-fit
venv/bin/python -I code/exploratory_adjustment.py     # post hoc decomposition
venv/bin/python -I code/figures.py
```

Gates:
- G2: `results/tables/coverage.json`.
- G3: `results/plausibility.md`, `results/g3_traces.txt`.
- G4/G7: `results/tables/classifier_selection.json`, `g7_agreement_AB.json`, `g7_final_labels.json`.
- G6: `results/attribution_ledger.csv`.

Python packages are pinned in `code/requirements.txt`.
