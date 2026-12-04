You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/trust-plos-reviewer-verdicts-predict-amendments/ (read-only except your
output in review/).

**The question.** PLOS publishes reviewers' structured answers per round. Are research articles accepted while a
final-round reviewer still answered No or Partly to Q1 ("technically sound, data support the conclusions?") or No to
Q2 ("statistics appropriate?") later retracted, flagged with an expression of concern (EoC) or substantively
corrected more often?
- **Cohort:** allofplos snapshot dated 2026-01-21. Research articles, epub 2019-05 to 2025-12, with a published
  review history and parsed Q1 answers: 37,199 (8,884 exposed). In practice the snapshot ends in October 2025.
- **Outcome notices:**
  - corpus notices;
  - every notice listed by the PLOS search API since 2019-05-01 and missing from the corpus, fetched from
    journals.plos.org;
  - Retraction Watch for missed retractions and EoCs.
- **Correction classes:** a local LLM (vLLM nemotron_3_nano_omni, temperature 0) chosen over keyword rules. Kappa
  against 300 G7 labels: 0.71 against 0.45. The G7 labels come from two blind labellers (κ 0.93) plus a blind
  adjudicator on 11 disagreements.
- **Model:** Cox, Breslow, strata journal × year, covariates as in plan.md section 0.

**Reported.** H1 Inconclusive, HR 1.215 (0.968–1.524), 480 events (122 exposed).
- S1 retraction/EoC 1.006; S2 substantive corrections 1.505 (1.077–2.103); S3 negative control 1.045.
- Strata-only 1.083. The post hoc decomposition attributes the rise to review time and rounds.
- v1, before D3: 1.233 (0.980–1.552).

**Commit order to verify in git** (all on main):
1. plan 8b35769
2. harvest code dde3193
3. classifiers, linkage and Cox code bbae792
4. harvest done and D1 8808800
5. selection code 6e9bd73
6. G3 expected ranges 1c9945a
7. classes frozen 6ce8c50
8. v1 results 00b6948
9. D3 d905bed
10. v2 results 9cd6f8e
11. G3 values and exploratory dc09e13

Check that nothing that decides H1 changed between 7 and 10 except what D2 and D3 state. D2 is in the commit at 8.

**What to read:**
- Documents: plan.md, deviations.md (D1–D3), report.md, results/plausibility.md, results/g3_traces.txt,
  results/g3_parser_check.txt, results/attribution_ledger.csv, review/overclaim_check.md (and
  overclaim_check_first_pass.md).
- results/tables/: cox_results.json, verdicts.json, linkage.json, harvest.json, coverage*.json,
  classifier_selection.json, g7_agreement_AB.json, g7_final_labels.json, notice_classes.csv (+ .sha256),
  g3_outcome_check.json, cox_independent_check.json, exploratory_adjustment.json, synthetic_cox.csv, and v1/.
- code/: parse_exposure.py, harvest_notices.py, classify_rules.py, classify_llm.py, classify_prompt.txt,
  class_definitions.txt, make_g7_sample.py, labeller_brief.md, select_classifier.py, extend_classes.py,
  link_outcomes.py, cox_analysis.py, check_cox_independent.py, synthetic_cox.py, exploratory_adjustment.py,
  g3_*.py, coverage_all.py, figures.py.
- Data in data/ (git-ignored):
  - raw/allofplos.zip;
  - cohort.csv, notices.jsonl, events.csv, analysis.csv, retraction_watch.csv;
  - g7/ (labels_A, labels_B, labels_C, final_labels);
  - classes_llm*.json, classes_rules.json;
  - external/ (the two Barnett & Spick PDFs and the Zheng abstract, for G6).

**Environment.** `venv/bin/python -I` (numpy, pandas, scipy, statsmodels, matplotlib) and system `python3 -I`
(standard library).
- Do not pip install. Do not read ~/.config or ~/gurobi.lic. Do not re-download the corpus.
- At most a handful of single requests to api.plos.org or journals.plos.org, if you must check a notice.
- The vLLM service on localhost:8000 may be used for a small re-classification check (≤ 50 calls).
- The lab never contacts PLOS, reviewers or authors.
- Name no individual reviewer, editor or author in your review. Quote no notice or paper text beyond a few words.

Check at least:
1. **Exposure.**
   - Re-derive final-round Q1/Q2 answers for 20 random cohort articles from the raw XML, with your own code.
   - Look at how "final round" handles acceptance letters, renumbered reviewers, reviewers who skip Q2, and
     "(No Response)".
   - Is any exposed/unexposed label driven by parsing artefacts?
2. **Notices and linkage.**
   - Are related-article links the right join? Check notices that name several articles, and notices whose
     related DOI is a non-research item.
   - Check notice dates against article dates, the Retraction Watch merge (date parsing, nature field), and the
     paper-mill keyword censoring (S9).
   - Spot-check D3: are there months where the search API and corpus still disagree after v2?
3. **Classification.**
   - Was G7 genuinely blind and independent?
   - Spot-check 20 LLM-classified correction notices from cohort-linked events, stratified by class.
   - Is misclassification plausibly non-differential by exposure? Could classification be correlated with the
     same features that drive exposure?
4. **Model.**
   - Re-implement the primary yourself; do not reuse the study's functions.
   - Check strata, covariate construction (country aliases, subject threshold, review-days handling), time zero,
     censoring at 2026-12-05, the +0.5-day offset, and the D2 drop rule.
   - Is the Wald CI appropriate with 122 exposed events? Is the verdict boundary (upper bound 1.524 against 1.5)
     robust to reasonable choices, such as profile-likelihood CI or Efron ties? Report the numbers, but the
     preregistered rule governs.
5. **D3.**
   - Was making v2 primary justified, or should v1 govern?
   - Was anything else changed after the first results?
   - Is the effective cohort end (October 2025) handled honestly?
6. **Adjustment and interpretation.** Review rounds and time in review are concurrent with the exposure. Are they
   confounders, mediators or colliders here? Is the report's framing of the strata-only 1.08 against the adjusted
   1.22 fair? Is the S2 against S1 contrast overplayed?
7. **Report.**
   - Check every number against the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement.
   - Check that exploratory and post-result material is labelled everywhere it appears.
   - Confirm no reviewer or editor is named anywhere in outputs.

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

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
