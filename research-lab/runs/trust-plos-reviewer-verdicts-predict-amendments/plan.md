# Plan (preregistration): do reviewers' unresolved objections at acceptance predict later amendments in PLOS?

Lead: `trust-plos-reviewer-verdicts-predict-amendments`. Written 2026-12-05 (NZDT). It is committed before any
amendment notice is read, harvested or linked to an article.

## What had been seen before this plan

- **By the scout (2026-12-02):**
  - that allofplos.zip exists, and that its PLOS XML carries peer-review sub-articles;
  - Barnett & Spick's (2026) count of about 188 retractions among PLOS articles with open review.
- **By me (2026-12-05), corpus and APIs:**
  - downloaded allofplos.zip (snapshot dated 2026-01-21; 387,836 article XML files). Its SHA256 is in
    `results/raw_sha256.txt`;
  - read one article's review history (journal.pone.0284923) to learn the layout: decision letters as
    sub-articles, a four-question reviewer questionnaire, and one "Reviewer #k: answer" paragraph per reviewer;
  - read that article's affiliation, date and subject markup.
- **By me, notice feasibility counts (no notice linked to any article):**
  - the PLOS search API lists 4,115 corrections across all PLOS journals published since 2026-01-21. I read the
    field list of one of them;
  - Crossref lists 3,555 PLOS updates since 2026-01-21, of all types. I read one record.
- **By me, the cohort and exposure parser** (`code/parse_exposure.py`, research articles only; it reads no notice).
  Its summary is in `results/tables/cohort_summary.json`:
  - 127,668 research articles were published 2019-05-01 to 2025-12-31. 46,895 have a published review history,
    and 37,199 have parsed questionnaire answers. 94% of those 37,199 are PLOS ONE; the rest are Global Public
    Health, Digital Health, Climate, Mental Health, Water, Sustainability and Transformation, and Complex Systems;
  - 8,884 (23.9%) meet the primary exposure definition;
  - journals without the questionnaire (Biology, Computational Biology, Genetics, Pathogens, NTDs, Medicine) have
    no parsed answers;
  - 1,129 letters contain the Q1 text but no answer, almost all "(No Response)".
- **Not seen:** any notice linked to any cohort article, and any outcome rate overall or by exposure.

## 0. Design

**Cohort.** PLOS research articles (`article-type="research-article"`) with:
- an electronic publication date from 2019-05-01 to 2025-12-31;
- a published peer-review history;
- at least one letter with a parsed answer to Q1.

**Questionnaire.** Questions are matched by their text, because later rounds renumber them:
- **Q1** "Is the manuscript technically sound, and do the data support the conclusions?" (Yes / Partly / No / I
  Don't Know);
- **Q2** "Has the statistical analysis been performed appropriately and rigorously?" (Yes / No / I Don't Know /
  N/A);
- **Q3** data availability;
- **Q4** intelligibility.

The **final reviewer round** is the last decision or acceptance letter with at least one parsed Q1 answer.

**Primary exposure.** An unresolved objection at acceptance: in the final reviewer round, at least one reviewer
answered No or Partly to Q1, or No to Q2. The editor accepted over a standing objection. This is fixed when the
article is published, so there is no immortal time.

**Outcome.** Time from electronic publication to the first substantive amendment: a retraction, an expression of
concern (EoC), or a substantive correction (definition below). Follow-up is censored at the data cutoff, the date of
the notice harvest, written to `results/tables/harvest.json`.

**Notice sources** (harvested once, after this plan is committed):
1. allofplos notices: XML files with article-type correction, retraction or expression-of-concern, linked by their
   `related-article` xlink to the corrected article's DOI. Notice date = its electronic publication date.
2. Later notices, published from 2026-01-01 onward to overlap the snapshot. The PLOS search API lists notice DOIs by
   article type and date. Each notice's XML is then fetched once from journals.plos.org: one stream, at least 0.5 s
   between requests, a 3-hour cap. It is parsed exactly as in source 1. Duplicates (same notice DOI) are dropped.
3. **Retraction Watch** (Crossref's open CSV): retractions and EoCs of cohort DOIs that sources 1-2 missed are added,
   dated by the Retraction Watch notice date. The count added is reported.

**Correction classes.**
- **Substantive:** the correction changes or replaces data, numerical results, statistical values, the content of a
  figure or table, a methods detail that affects results, or the conclusions. This includes replacing a figure
  because its content was wrong (duplicated panels, wrong image, wrong values).
- **Minor:** author names or order; affiliations; funding; competing interests; ethics, consent or data-availability
  statements; references; typographical errors; figure resolution or formatting only; legend or label wording that
  does not change the data.
- **Unclear:** cannot be told from the notice. Counted as minor in the primary, and as substantive in S8.

**Classifiers and their validation (fixed before linkage, blind to exposure):**
- **Two candidate classifiers:**
  - (a) the local LLM served on this VM (vLLM, `nemotron_3_nano_omni`), temperature 0, with a fixed prompt in
    `code/classify_prompt.txt`;
  - (b) a keyword rule set in `code/classify_rules.py`.
- **Validation sample:** 300 correction notices drawn at random from all harvested correction notices (seed
  20261205), whether or not they link to the cohort.
- **G7 labelling:** two blind, independent labellers (fresh agent contexts, the same brief, independently shuffled
  order) label the sample. A third blind pass adjudicates disagreements. `tools/agreement.py` reports agreement and
  kappa.
- **Selection rule:** the classifier with the higher Cohen's kappa against the adjudicated labels classifies every
  correction notice. A tie goes to the rules. Both classifiers' confusion matrices are reported (G4).
- **Order:** classification of every notice is frozen in `data/notice_classes.csv` before any notice is joined to
  the cohort.

**Model.** Cox proportional hazards, with Breslow ties and strata = journal × publication year. Covariates:
- corresponding-author country, as the 15 most frequent countries in the cohort plus "other" (missing goes to
  "other");
- indicators for each top-level PLOS subject (Discipline-v3);
- log(number of authors);
- number of questionnaire rounds (1, 2, 3+);
- number of reviewers in the final round (1, 2, 3+);
- log(1 + days from received to accepted), with missing values imputed at the cohort median plus a missing
  indicator.

The software is statsmodels PHReg, versions pinned in `code/requirements.txt`. The primary statistic is the hazard
ratio (HR) for the exposure, with a Wald 95% CI.

## 1. Hypotheses and decision rules

**H1 (primary).** Articles accepted over an unresolved objection have an adjusted hazard of a substantive amendment
at least 1.5 times higher.
- **Supported:** HR ≥ 1.5 and the 95% CI lower bound > 1.
- **Refuted:** the 95% CI upper bound < 1.5. The association is credibly weaker than 1.5×, including no
  association or the reverse.
- **Inconclusive:** otherwise.
- **Confounding guard:** the negative control (S3) is the same model with minor-only corrections as the outcome. If
  its HR is ≥ 1.25 and its lower bound is > 1, a Supported H1 is reported as Inconclusive. The guard cannot turn
  Refuted into anything else.

This differs from the lead's wording ("falsified if the point estimate is below 1.5 or the interval includes 1"). It
uses the lab's standard three-way rule, so an imprecise result between 1 and 1.5 is Inconclusive, not Refuted.

## 2. Secondary analyses (reported, not confirmatory)

1. **S1:** retraction or EoC only.
2. **S2:** substantive corrections only.
3. **S3, the negative control:** minor-only corrections (also the guard above).
4. **S4, dose:** the number of objecting reviewers in the final round (0, 1, 2+), as categories.
5. **S5:** an objection in any round, not only the final one.
6. **S6:** Q1-only exposure (No or Partly), and Q2-only (No).
7. **S7:** Q3 "No" (data not fully available) in the final round.
8. **S8:** Unclear corrections counted as substantive.
9. **S9, paper mills:** retractions and EoCs whose notice text names a paper mill, manipulated or compromised peer
   review, or a third party are censored at their notice date instead of counted. The keyword list is fixed in
   `code/link_outcomes.py` before linkage.
10. **S10:** PLOS ONE only.
11. **S11:** the strata-only model (no covariates).
12. **S12:** Kaplan-Meier cumulative incidence at 1 and 3 years by exposure.
13. **S13:** the E-value of the primary HR.
14. **S14:** Schoenfeld-residual check of proportional hazards for the exposure (reported; no change to the
    primary).

## 3. Checks before linkage

- **Parser checks (G3):** three articles traced by hand from raw XML to exposure. The parser's answer counts are
  reconciled with the raw "Reviewer #k:" lines on a random 50 letters.
- **The classifier validation and selection above.**
- **Linkage diagnostics** (preregistered; reported, no rule):
  - the share of notices whose related article is a research article in the window;
  - the share of linked notices that point to cohort articles;
  - the share of window research articles with a review history among articles that were later retracted, against
    all of them. Retraction could remove a review history, which would bias S1 toward the null; this checks for it.

## 4. Leakage audit (G1)

- **Time.** The exposure is read from the review history published with the article, which comes before any
  notice. The outcome is a later notice. Time zero is publication, and the exposure is known then.
- **Classification is blind to exposure.** Notices are classified and frozen before they are joined to the cohort.
  The validation sample is drawn from all notices.
- **Selection.**
  - Authors opt in to publishing the review history. Those with hostile final reviews may opt out, which reduces
    exposure prevalence and could bias the HR either way. This is stated as a limit.
  - Retraction might remove a review history. Section 3 checks this.
- **The current-version problem.** The corpus holds each article's current XML. A correction could in principle
  edit the article, though not, as far as is known, the review history. Exposure is read only from the review
  sub-articles.
- **No reviewer or editor is named in any output.** Results are aggregates.

## 5. Other gates

- **G2:** `results/tables/coverage*.json`: cohort parse (history without Q1, letters without answers),
  notice harvest (listed, fetched, failed, parsed), linkage (linked, unlinked), and classification (failed calls).
- **G3:** `results/plausibility.md`:
  - overall amendment rates against published figures (PLOS ONE retraction and correction rates);
  - three traced articles, from raw XML through exposure, linked notices and event time;
  - invariants: notice date ≥ publication date (or flagged); no event after the cutoff; one first event per
    article.
- **G4:** confusion matrices of both classifiers against the adjudicated labels (denominator 300).
- **G5 and G6:** before review.
- **G7:** as in section 0.

## 6. Compute and stopping rule

- Inputs: the corpus (9.7 GB, already downloaded), about 5,000 notice fetches, and the Retraction Watch CSV
  (about 60 MB).
- The local LLM runs on this VM's GPU, through the already-running vLLM service.
- One harvest and one analysis. Any change after linkage is a D-entry labelled as after the results.

## 7. Limits stated in advance

- **Associations, not causes.** A standing objection could mark weaker work, or work that draws closer scrutiny
  after publication.
- **Opt-in review histories, mostly PLOS ONE.** Results may not carry to other journals or to articles without a
  published history.
- **Stale answers.** A reviewer may leave "Partly" unchanged after a fix, which adds noise and biases toward 1.
- **Short follow-up for 2024-2025 articles.** Retractions can take years.
- **Correction classes depend on the notice text.** A notice may not say how much a change matters.
- **Country** comes from the first affiliation of the corresponding author (or the first author when none is
  marked). It is a parsed field.
