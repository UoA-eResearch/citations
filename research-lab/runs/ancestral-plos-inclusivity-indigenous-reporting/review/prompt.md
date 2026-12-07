You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time. State your model on the first line of review/review.md.

Study: /mnt/citations/research-lab/runs/ancestral-plos-inclusivity-indigenous-reporting/ (read-only except your
output in review/).

**The question.** In 2021 PLOS began asking some authors, including those of research conducted with Indigenous
populations or their lands, to complete an "Inclusivity in global research" questionnaire, published as Supporting
Information. Did the main text of PLOS papers on research with Indigenous peoples change, relative to six comparator
open-access journals, in reporting approval from an Indigenous community or governance body?
- **H1:** the difference-in-differences lies within ±5 points. A linear probability model with journal, year and
  region fixed effects and journal-year clusters; 2018-20 against 2022-25. The interval is widened by a synthetic-check
  factor. Supported if the 90% CI lies inside ±5 points; Refuted if the 95% CI lies wholly outside it.
- **H2:** fewer than 20% of eligible PLOS articles of 2022-25 include the questionnaire.

**Method.**
- Europe PMC retrieval with a frozen lexicon. JATS research articles only.
- Masked text (journal names, DOIs, URLs and dates removed).
- Qwen3-32B-AWQ (vLLM) classifies focus with prompt 1, and approval, data sovereignty and engagement with prompt 2.
  A "yes" counts only if its quote verifies, plus an approval-word rule (D2).
- G7: 160 articles stratified by classifier label and group; two blind Sonnet 5.5 labeller roles (8 agents each);
  an Opus 5.5 adjudicator (D5).

**Reported.** H1 Inconclusive, H2 Supported.
- **H1.** β +3.2 points; widened 90% CI −3.0 to +9.3 (factor 1.388, D4); 1,906 eligible articles; 62 clusters.
- **H2.** 43 of 355 (12.1%; Wilson 9.1 to 15.9%).
- **G7.** Kappa 0.90 (focus) and 0.97 (approval). Classifier approval recall is 0.53 in PLOS against 0.83 in the
  comparators; the plan's 2.5 flag is triggered.
- **S10.** The misclassification-corrected DiD is +1.6 points (90% −10.0 to +14.2). It was implemented after H1 was
  known (D6).

**What to read:**
- plan.md (7764734a), deviations.md D1-D6. Check with git that each was written before the results it claims to
  precede.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: labels.tsv, articles.tsv, analysis.json, s10.json, validation.json,
  synthetic_check_eligible.json, synthetic_check.json, coverage.json.
- code/: harvest.py, extract.py, classify.py, did.py, analyse.py, s10.py, validation.py, synthetic_check.py,
  labeller_brief.md.
- Data in data/ (git-ignored):
  - extract/ holds the masked texts.
  - labels/ holds the classifier JSON with quotes.
  - validation/ holds the packets, sample.tsv, labeller_A/B.jsonl, adjudicated.jsonl and adjudication_input.jsonl.
  - attribution_quotes/ holds the sources read for G6. The PLOS blog returned 403; do not try to get around that.

**Git.** Verify the order:
1. plan (7764734a);
2. retrieval code (29e4657e);
3. extraction and prompts (5a1ad345);
4. D1, estimators and the analysis code (4c457c64);
5. D2 frozen prompts (2a54cb7c);
6. D3 and D4 (e4b046b2);
7. D5 (9025ee3f);
8. labels (e7302e4b);
9. results (fe198520).

Check that analyse.py, did.py and classify.py did not change after they ran.

**Environment.**
- Use `data/venv-stats/bin/python -I` (statsmodels or numpy) or system `python3 -I`. Do not pip install, and do not
  read ~/.config.
- Never contact authors, journals or PLOS. Only light web fetches to check sources.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).
- Never commit or quote article text in your review beyond short phrases needed to make a point.

Check at least:
1. **H1 recomputation.** Recompute β and its clustered SE independently from labels.tsv and articles.tsv (do not
   reuse did.py). Check the widening and both verdict rules. Is the region fixed effect from the classifier itself
   (prompt 1) a problem?
2. **Synthetic check (D4).** Was the factor set before outcome labels were read? Does the eligible-panel re-run read
   only focus and region columns? Is the low power (96.9% Inconclusive at β 0) stated prominently enough?
3. **Classifier and G7.**
   - Blinding: check that the packets have no classifier output, and that the adjudicator did not see which
     labeller was which.
   - Re-derive the weighted precision, recall and specificity.
   - Is the differential recall (0.53 against 0.83) honestly handled?
   - Spot-check 5 classifier labels (at least 2 PLOS "no" articles) against the masked text.
4. **S10 (D6).** Is a post-result implementation acceptable here, and is it labelled as such? Is the formula right?
   Is the bootstrap reasonable? Does the report lean on S10 more than it should?
5. **Interpretation.**
   - The event-study pre-trend (2018 −7.9).
   - The S2 data-sovereignty fall (−5.5, 95% CI −10.2 to −0.8): is it framed as exploratory?
   - S11 selection.
   - Comparator mix by region.
   - Does anything in the title, verdict bullets or "In plain terms" imply PLOS papers or journals are better or
     worse?
6. **Report.** Check every number against the tables. Spot-check the G6 claims against the saved sources.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding.

Write review/review.md. Its first line is: "Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent,
<NZ date and time>." Then give a verdict (publish / publish with edits / fix first / do not publish), followed by
numbered findings, each with severity, evidence and the fix. Put supporting scripts in review/reviewer_checks/.
