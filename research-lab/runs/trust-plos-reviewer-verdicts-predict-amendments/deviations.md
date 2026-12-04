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

## D3 — notices from late 2025 were missing; the harvest is extended (2026-12-05 11:14 NZDT; AFTER the first results)

**Found after the first linkage and Cox run** (H1 HR 1.233, 95% CI 0.980–1.552), while checking why Retraction Watch
added 19 of the 198 cohort retractions (G3). 18 of those 19 are dated September–December 2025. Month by month, the
search API and the corpus agree exactly up to July 2025. From August 2025 the corpus holds fewer notices, and from
November 2025 none:

| Month | Corrections (API / corpus) | Retractions | EoCs |
|---|---|---|---|
| 2025-08 | 104 / 90 | 26 / 25 | 8 / 8 |
| 2025-09 | 103 / 79 | 25 / 8 | 3 / 1 |
| 2025-10 | 115 / 51 | 34 / 20 | 3 / 3 |
| 2025-11 | 81 / 0 | 14 / 0 | 3 / 0 |
| 2025-12 | 118 / 0 | 33 / 0 | 17 / 0 |

The snapshot (dated 2026-01-21) lags its date by about three months. The plan's source 2 started at 2026-01-01 "to
overlap the snapshot", so about 300 corrections, 80 retractions and 20 EoCs were in neither source. Retraction Watch
caught some of the retractions but none of the corrections.

**Fix.** `code/harvest_notices.py` takes the listing start as an argument. v2 lists every notice of the three types
from the window start (2019-05-01) and fetches each one the corpus lacks, under the same rules and parser. Classes
already frozen are unchanged. Corrections new in v2 are classified by the classifier G7 chose (the LLM, same prompt
and settings: `code/extend_classes.py`) before linkage is re-run. All first-version outputs are kept in
`results/tables/v1/` and `data/v1/`.

**Which version is primary.** v2. The gap broke the plan's stated intent, a harvest that overlaps the snapshot,
and is not an analytic choice. The report gives both versions side by side. The v1 result above was known when this
entry was written.

**D3 addendum (same time).** The snapshot holds no research article after October 2025 either, and October is
partial (870 window articles, against 1,400–2,500 in other 2025 months). The cohort's effective end is therefore
October 2025, not December. This changes no rule. Missing articles are absent from both arms, and their exposure
is never observed.

**D3 addendum 2 (11:28 NZDT; before any v2 linkage).** The first v2 harvest found 18,292 notices. That is
395 more than v1, yet 405 notices were new, so 10 notices from v1 were missing. All 10 are dated 2026-05-28.
v1's listings fit on one page per type. v2's correction listing (5,404) runs to six pages, and the query had no
sort order, so Solr's paging returned some documents twice and dropped others. The query now sorts by id, and the
listing asserts that its unique ids equal the API's count. The harvest is re-run; fetched XML files are cached.
The first v2 attempt is kept in data/v2a/.
