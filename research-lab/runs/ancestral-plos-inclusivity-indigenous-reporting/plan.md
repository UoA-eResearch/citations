# Preregistration: did PLOS's Inclusivity in Global Research policy change how papers on research with Indigenous peoples report Indigenous community approval? A difference-in-differences evaluation, 2018-2025

Lead: `ancestral-plos-inclusivity-indigenous-reporting` (ancestral-futures). Written 2026-12-07, NZDT. The lead check
and probes are in `SCOPING.md`. This plan is committed before any candidate article is retrieved, before any
article text is read, and before any classifier output exists.

## 0. What had been seen before this plan

- **From the lead's scouting (2026-12-02, Europe PMC):**
  - 1,488 PLOS ONE papers mention the questionnaire;
  - only 33 of them have Indigenous-lexicon terms in Methods;
  - 652 PLOS ONE papers from 2022-2025 have such terms in Methods, against 328 in 2018-2020.

  The lead read this as uptake of about 5% where the policy names Indigenous research, and predicted little change
  in the main text.
- **This study's probes (SCOPING.md):** hit counts only, per journal and period, for a narrow phrase lexicon in the
  ABSTRACT and METHODS fields. No article was opened, and no outcome was looked at.
- **The policy text** (PLOS ONE best-practices page) and the 2021 announcement year (Odeny and Bosurgi 2022).

## 1. Question and hypotheses

**Question.** In 2021 PLOS began asking authors of some papers to complete an "Inclusivity in global research"
questionnaire, published as Supporting Information. Research "conducted with Indigenous populations or their lands"
is one of the named triggers. Did the main text of PLOS papers on research with Indigenous peoples change, relative
to comparable open-access journals, in reporting approval from an Indigenous community or governance body?

**H1 (primary, from the lead).** The difference-in-differences in the share of eligible articles reporting
Indigenous community or governance approval lies within ±5 percentage points. The comparison is PLOS journals
against comparator journals, 2018-2020 against 2022-2025.
- Model: β from the linear probability model in section 4.
- **Supported** (equivalence): the 90% CI for β lies entirely within (−0.05, +0.05). This is two one-sided tests
  at α = 0.05.
- **Refuted:** the 95% CI for β lies entirely outside [−0.05, +0.05].
- **Inconclusive:** otherwise.

**H2 (uptake, with a rule).** Fewer than 20% of eligible articles published 2022-2025 in the four PLOS journals of
the main analysis include the completed questionnaire as Supporting Information.
- **Supported** if the Wilson 95% upper bound is below 20%. **Refuted** if the lower bound is at least 20%.
  **Inconclusive** otherwise.
- The lead's pilot (33 of 652) makes Supported likely; the rule is stated so that the uptake figure is reported on
  the study's own eligible set.

## 2. Data

### 2.1 Journals (frozen)

- **Treated:** PLOS ONE (1932-6203), PLOS Medicine (1549-1676), PLOS Neglected Tropical Diseases (1935-2735) and
  PLOS Biology (1545-7885).
- **Comparators:** BMC Public Health (1471-2458), BMJ Open (2044-6055), International Journal of Environmental
  Research and Public Health (1660-4601), Frontiers in Public Health (2296-2565), International Journal for Equity in
  Health (1475-9276) and BMC Health Services Research (1472-6963).
- **Not in the main analysis:**
  - PLOS Global Public Health (2767-3375) started in 2021, so it has no pre-period. It is reported descriptively.
  - Scientific Reports (2045-2322) is partly treated by Nature Portfolio's 2022 inclusion and ethics statement. It
    is S5.
- **Years:** publication years 2018-2020 (pre) and 2022-2025 (post), from Europe PMC's `pubYear`. 2021 is excluded.

### 2.2 Retrieval

Europe PMC REST search, cursor pagination, `resultType=core`. One query per journal and year:

`(TITLE:(LEX) OR ABSTRACT:(LEX) OR METHODS:(LEX)) AND ISSN:"<issn>" AND PUB_YEAR:<year> AND OPEN_ACCESS:y AND HAS_FT:y`

LEX is the frozen lexicon below (Europe PMC syntax; phrases quoted, * truncation):
- indigenous, aboriginal, "torres strait", "first nations", "first peoples", "native peoples";
- maori, "tangata whenua", iwi, hapu;
- inuit, metis, "american indian*", "alaska native*", "native american*", "native hawaiian*", "pacific islander*";
- sami, saami;
- adivasi, "scheduled tribe*", "orang asli".

"Ethnic minorit*" is deliberately not included.

Records keep: PMCID, DOI, title, journal ISSN, pubYear, pubType. A failed query is logged as an error and the job
exits non-zero; an empty result is recorded as zero hits.

**Article type.** Kept if the JATS `article-type` is `research-article`. Reviews, editorials, letters, corrections,
protocols (`article-type` or title containing "protocol") and commentaries are dropped and counted.

**Full text.** The JATS XML of the latest version in the PMC open-access S3 bucket, using the RO census helper. An
article absent from the bucket falls back to Europe PMC's `fullTextXML`. If both fail, the article is dropped and
counted (G2).

### 2.3 Text given to the classifier

From the JATS, `code/extract.py` builds two texts per article. Journal identity and dates are **masked**: journal
and publisher names, "PLOS", "BMC", "BMJ", "MDPI", "Frontiers", "Springer Nature", DOIs, URLs, received, accepted and
published dates, and every `supplementary-material` element and its caption. The classifier cannot see treatment
status (G1).
- **Eligibility text:** title, abstract, keywords, then the methods sections (sections whose title or `sec-type`
  matches method, material, participant, setting, design, procedure or data), up to 1,500 words.
- **Outcome text:**
  - every paragraph from methods sections;
  - sections or back-matter notes whose title matches ethic, declaration, approval, consent, acknowledg, funding,
    contribution, statement, note, positionality, reflexiv or governance;
  - any other body paragraph containing one of: ethic, approv, consent, permission, endorse, council, elder,
    community, governance, partner, consult, iwi, hapu, tribal, tribe, IRB, committee, protocol, sovereignty,
    CARE, OCAP, Indigenous, Aboriginal, Māori/Maori, First Nations, Inuit, Métis/Metis;
  - in that order, de-duplicated, truncated at 6,000 words.

**Deterministic fields** (no model):
- **Questionnaire present (H2):** any `supplementary-material` label, caption or title, or any body text, matching
  "inclusivity in global research", "inclusivity in global health" or "PLOS questionnaire on inclusivity", case and
  hyphen insensitive.
- **Indigenous-organisation affiliation (S3):** any author affiliation string containing Aboriginal, Torres Strait,
  Indigenous, First Nations, Inuit, Métis/Metis, Māori/Maori, iwi, Tribal/Tribe, "Native American", Sámi/Sami or
  "Native Hawaiian", or naming an Aboriginal Community Controlled Health Organisation.

### 2.4 Classification (local LLM)

**Model and settings.**
- Qwen3-32B-AWQ (revision 0499c3ac83fdef8810b907a23894ba91e95eddd8) served by vLLM 0.33.0 (OpenAI-compatible).
- Temperature 0, thinking disabled (`enable_thinking: false`), JSON output, max model length 16,384 tokens.

**Prompt 1, eligibility** (on the eligibility text). Returns:
- `focus`, one of:
  - **indigenous_focus:** Indigenous people are the study population, a community partner, or a main comparison
    group, or the research is on Indigenous lands or territories or uses Indigenous knowledge or data;
  - **variable_only:** Indigenous status appears only as one variable or subgroup among others, in a study not
    about Indigenous peoples;
  - **not_indigenous:** for example, "indigenous" refers to species, plants, microbes, breeds or local
    populations in a non-ethnic sense.
- `region` of the Indigenous population(s): Australia, New Zealand, Canada, United States, Latin America and
  Caribbean, Nordic and Arctic Europe, Asia, Africa, Pacific (other), Multiple, Unclear.

**Prompt 2, outcomes** (on the outcome text, for indigenous_focus and variable_only articles). Returns:
- `community_approval` (yes/no), with an `evidence` quote. Yes if the article reports approval, permission,
  endorsement or support for the research from an Indigenous community, organisation or governance body. That
  includes:
  - tribal councils, tribal IRBs and Nations;
  - Aboriginal Community Controlled Health Organisations, and Aboriginal or Torres Strait Islander health ethics
    committees (for example AH&MRC);
  - iwi, hapū, Māori ethics or advisory bodies, and Inuit or First Nations governance bodies;
  - Indigenous community councils, elders' councils, or a named Indigenous community's leadership.

  Approval from a university or hospital ethics committee alone is **no**, as is consultation without stated
  approval, endorsement or permission.
- `data_sovereignty` (yes/no + quote): the article states adherence to CARE, OCAP, Māori data sovereignty or
  similar Indigenous data-governance principles, or an Indigenous data-governance arrangement.
- `engagement` (yes/no + quote): the article describes Indigenous community engagement or partnership in
  designing or conducting the research (S-outcome only).

**Quote verification.** A "yes" counts only if its quote, after whitespace and case normalisation, is a substring
of the outcome text. A failed match sets the outcome to "no" and is counted as fallback reason "quote not found"
(G2). This is the only planned fallback.

**Failures.** Invalid JSON is retried once with the same prompt. A second failure drops the article and counts it
(G2).

**Pilot (before the main run, separate data).** About 60 research articles from journals outside the analysis
(International Journal of Circumpolar Health 2242-3982, Rural and Remote Health 1445-6354, Australian and New Zealand
Journal of Public Health 1753-6405), 2019-2024.
- The prompts may be revised on the pilot only. The frozen prompts are committed (SHA-256 in a D-entry) before any
  analysis-journal article is classified.

### 2.5 Validation (G7)

A stratified random sample of 160 analysis-journal articles (seed 20261207), drawn after classification:
- 60 classified indigenous_focus with community_approval yes, 60 indigenous_focus with no, 20 variable_only and 20
  not_indigenous;
- each stratum split evenly between PLOS and comparator journals where possible.

**Labelling.**
- Two blind labellers (independent subagents) each read the masked eligibility text and outcome text of every
  sampled article (the classifier's inputs; 2.3). They code focus and community_approval (with a quote), without
  seeing the classifier's output or the other labeller.
- Text outside the outcome text can only be lost by the 6,000-word truncation, since every paragraph with an
  approval keyword is included. The number of truncated articles is reported, by group.
- Disagreements go to a third adjudicating subagent, which sees both labels and the text but not the classifier.

**Reported.**
- Agreement between labellers (Cohen's κ) and the classifier's precision and recall against the adjudicated
  labels, overall and by PLOS against comparators, weighted back to the strata.
- If the classifier's community_approval precision or recall is below 0.70 in either group, or the two groups
  differ by more than 0.15 in recall, the report says so beside H1. S10 corrects for misclassification.

## 3. Secondary analyses (no verdicts)

| | Analysis |
|---|---|
| S1 | Event study: year-by-PLOS interactions (2018, 2019, 2022-2025; 2020 the reference), to check pre-trends |
| S2 | DiD for data_sovereignty |
| S3 | DiD for an Indigenous-organisation author affiliation (deterministic) |
| S4 | H1's model on indigenous_focus plus variable_only articles |
| S5 | Scientific Reports as a third arm: PLOS against Scientific Reports, and Scientific Reports against the comparators |
| S6 | Leave one comparator journal out (six refits) |
| S7 | Wild cluster bootstrap by journal (Webb weights, 9,999 draws, seed 20261207) for β |
| S8 | H1's model without the region fixed effects, and with article-level HC1 standard errors |
| S9 | PLOS ONE as the only treated journal |
| S10 | Misclassification-corrected β: each group's outcome share corrected with the validation sample's sensitivity and specificity for that group |
| S11 | Within PLOS, 2022-2025: community_approval with and without the questionnaire (descriptive; uptake is self-selected) |
| S12 | engagement outcome DiD |
| S13 | PLOS Global Public Health, 2022-2025: questionnaire uptake and outcome share (descriptive) |

## 4. Model

Linear probability model, one row per eligible (indigenous_focus) research article:

  y = journal FE + year FE + region FE + β · (PLOS × post) + ε

- y is community_approval (0/1).
- post is 1 for 2022-2025 and 0 for 2018-2020.
- Region FE are the eight regions plus Multiple and Unclear.
- **Primary CI:** cluster-robust (CR1) standard errors, clustered by journal × year (70 clusters at most), with a t
  reference on G − 1 degrees of freedom. Treatment varies at journal × period, and journal-year shocks are the main
  dependence.
- With only 10 journals (4 treated), clustering by journal alone is unreliable. S7 reports the wild cluster bootstrap
  by journal, and the report says if it would change the verdict.
- **Estimator check before the main run:** `code/synthetic_check.py` simulates outcomes on the real eligible panel
  (journals, years, regions) with known β ∈ {0, 0.05, 0.10}, journal and journal-year random effects at assumed values
  (journal SD 0.05, journal-year SD 0.03, baseline 0.25). It reports the coverage of the primary
  CI and of S7 over 1,000 replicates. It runs on the structure only (journal, year and region counts), before any
  outcome is classified. If the primary CI's coverage is below 0.90, the CI is widened by the factor that restores
  0.95, as a pre-committed rule, and the report states it.

## 5. Gates

- **G1:** section 6.
- **G2:** `results/tables/coverage.json`, with stages for retrieval (per journal-year query), article type, full
  text, classification and quote verification.
- **G3:** `results/plausibility.md`, with three articles traced end to end (query hit, JATS, both texts, the model's
  JSON, the quote check, the row in the model). Invariants: every analysed article is a unique PMCID; counts
  reconcile between stages; no 2021 rows; no NaN in the model matrix.
- **G4:** the validation in 2.5, with denominators.
- **G5, G6:** as METHODS.md.
- **G7:** 2.5.

## 6. Leakage audit (G1)

- **Treatment visible to the classifier.** Journal names, publisher boilerplate, dates, DOIs and supplementary
  captions (which carry the questionnaire's name) are masked. House style differs: PLOS uses an "Ethics statement"
  paragraph, BMC a "Declarations" section. That could still cue the model, so validation is reported by group (2.5).
- **Outcome defined by the policy itself.** The questionnaire lives in Supporting Information, which is not in the
  outcome text, so a questionnaire cannot be counted as an approval statement. A main-text sentence citing the
  questionnaire is masked by the same rule.
- **Retrieval.** It uses title, abstract and methods fields, the same for both groups. Europe PMC's METHODS tagging
  may be less complete for some publishers or years, which would change who is retrieved. The share retrieved by
  METHODS alone is reported by journal and period.
- **Thresholds.** The ±5-point margin is the lead's. The 20% bar for H2 is set here, after the lead's pilot (stated
  in section 0).

## 7. Limits stated in advance

- **Reporting, not practice.** Community approval may be obtained and not reported, or reported only in the
  questionnaire, which is outside the outcome.
- **Self-selection of venue.** Authors choose journals. A change in who submits Indigenous research to PLOS after
  2021 would show up in β.
- **Comparators may change their own policies.** BMJ, BMC, MDPI and Frontiers guidance is not tracked month by month.
  S6 shows how much any one comparator drives β.
- **Classifier errors.** Measured in 2.5 and corrected in S10, but not removed.

## 8. Stopping rule and resources

- Retrieval and JATS fetch: hours, on CPU and network. Classification: one GPU window on the A100, with the owner's
  `vllm` container stopped for at most 4 hours and restarted by a trap.
- If the GPU window cannot be completed before the VM ends on 2026-12-09, the study stops at the last committed
  stage and resumes on a new machine with a GPU. The plan is unchanged.

## 9. Care

The study reads published articles only. It records Indigenous-organisation affiliations at the organisation level
and never infers any individual's identity. It reports aggregates by journal group and region, not lists of
articles. Journal editors, the CONSIDER authors and Indigenous research governance bodies are the natural audience.
The lab contacts no one.
