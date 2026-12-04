# Deviations from plan.md

## D1 — implementation choices that elaborate the plan (2026-12-05 10:52 NZDT; before any classification result, linkage or outcome)

The plan's design is unchanged. These are the concrete choices made while writing the code. Each was fixed before
any notice was classified by the chosen classifier, and before any notice was linked to the cohort.

1. **Correction-class definitions.** `code/class_definitions.txt` spells out the plan's classes with more examples.
   - Substantive adds units, sample sizes, and an underlying dataset or data file replaced by different data.
   - Minor adds corresponding author or e-mail, author contributions, acknowledgements, the article title or
     keywords, and a supporting file that is missing or misnamed but supplied unchanged.
   - It adds the rule that a notice correcting several things is substantive if any one of them is.
   - The same text is given to both labellers and to the LLM classifier.
2. **LLM classifier details.** The notice body is cut at 6,000 characters. The model's thinking mode is switched off
   (`enable_thinking: false`), with at most 16 output tokens. A call that fails three times is recorded as an error,
   not as a class.
3. **Notice volume.** The plan expected about 5,000 fetches. The search API's full-document filter
   (`fq=doc_type:full`) leaves 1,379 notices published since 2026-01-01 that are not in the corpus: 845
   corrections, 314 retractions and 220 EoCs. Without the filter, counts include section-level documents and are
   inflated. All 1,379 were fetched and parsed (`results/tables/coverage_harvest.json`).
4. **Cox covariates.**
   - Subject indicators are kept for top-level subjects carried by at least 1% of the cohort. Rarer subjects add
     near-empty columns.
   - Country strings are normalised for common aliases before the top 15 are chosen (USA / United States, UK /
     England / Scotland / Wales, P.R. China / China, Korea / Republic of Korea, The Netherlands).
   - A received-to-accepted interval that is negative is treated as missing, like an absent date.
   - Event and censoring times are days + 0.5, so an amendment on the publication day has a positive time.
5. **Parser check (G3).** The plan asked for answer counts reconciled on a random 50 letters. Instead,
   `code/g3_parser_check.py` re-derives the final round, its Q1 answers and the exposure independently for 50 random
   cohort articles. It splits on the letters' `**********` separators rather than the question regexes. Result:
   50 of 50 match (`results/g3_parser_check.txt`).
6. **Synthetic check of the Cox code** (`code/synthetic_cox.py`, committed in bbae792). Simulated outcomes use the
   real cohort's covariates and exposure. A true HR of 1.0 was estimated at 0.985 to 0.990, and 1.5 at 1.535 to
   1.539, with CI coverage of 92% to 100%. No real outcome was used.

## D2 — covariates with no events are dropped (2026-12-05 11:09 NZDT; after linkage, before any hazard ratio was seen)

The first run of `code/cox_analysis.py` fitted the primary model, then stopped with a singular matrix in one of the
secondary outcome models (S1, S2, S3, S8 or S9) before printing anything. A binary covariate whose carriers (or
non-carriers) have no events for an outcome has no finite coefficient. The fix applies one rule to every model,
the primary included: such covariate columns are dropped, never the exposure, and each model records what it
dropped in `_dropped_covariates` in `cox_results.json`. The report states whether the primary's covariate set
changed.
