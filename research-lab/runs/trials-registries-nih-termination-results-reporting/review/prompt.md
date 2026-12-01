You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/trials-registries-nih-termination-results-reporting/ (read-only except your
output in review/).

**The question.** Did ClinicalTrials.gov trials linked to NIH grants terminated in 2025 submit results on time (12
months after actual primary completion + 30 days) less often than other NIH-linked trials? Exposure from Grant Witness
(intention to treat, reinstatements kept); link via registry NIH secondary IDs (grant serial = institute code + six
digits); coarsened exact matching on institute, phase group, probable ACT and due half-year; risk difference with a
grant-clustered bootstrap; a placebo window before the terminations. The topic is politically salient: check the
wording is neutral.

**Reported:** H1 Inconclusive. Primary (due Mar 2025 - Oct 2026): matched RD -2.2 pp (95% CI -15.5 to +10.5), 68
exposed vs 2,102. Placebo (due 2023-2024): -15.6 pp (-33.6 to +0.7). DiD +13.4 (-7.1 to +35.1). With certified trials
-0.4; logistic OR 0.81 (0.47-1.39). Funding mentions in stopping reasons 36% vs 25% (rule; audited sample 30% vs 20%);
staleness 6% vs 4%. On-time reporting rose from 16% (2015) to 67% (2026) across all NIH trials.

**What to read:** plan.md (committed and pushed as bdd890b before any outcome field was read; check that claim in git
and in `data/outcomes.meta.json`); report.md; results/plausibility.md; results/attribution_ledger.csv;
review/overclaim_check.md; results/tables/ (cohort_counts.json, primary.json, analysis_set.csv, strata_primary.csv,
coverage.json, g3_traces.json, g4_whystopped_audit.json); code/ (fetch_cohort.py, link.py, fetch_outcomes.py,
analyse.py, figures.py); review/labels/ (blind labels). Data in data/ (git-ignored): cohort_design.jsonl,
outcomes.jsonl, cohort.csv, gw/ (Grant Witness), whystopped_key.csv.

**Git.** Read-only git is fine. Verify that the plan preceded the outcome pull and that the analysis follows the plan
(windows, exposure, outcome definition, certification exclusion, matching, decision rule, seed).

**Environment.** This run's venv: venv/bin/python -I (numpy, pandas, statsmodels, scipy). Do not pip install. You may
query the public ClinicalTrials.gov API v2 sparingly (browser-like user agent) to spot-check records; do not download
bulk data. Do not read ~/.config. The lab never contacts trial teams or NIH.

Check at least:
1. Exposure: Grant Witness status and date rules; grant-serial parsing (false links, e.g. a serial matching a
   different institute's grant; multiple grants per trial); intention to treat; exclusion of freeze-only links.
2. Outcome: earliest of resultsFirstSubmitDate and submissionTracking dates; the 30-day grace; whether pending-QC or
   reset submissions are handled sensibly; certifications (dispFirstSubmitDate) and their exclusion.
3. Due dates: month-only dates read as the last day of the month; trials whose completion dates changed after
   termination; whether the window rule could select on the outcome.
4. Matching and statistics: strata, weighting, the cluster bootstrap (resampling by first exposed grant), the decision
   rule as written in plan.md versus as coded; power statement.
5. Placebo and trend: is the placebo comparison valid given the strong secular trend; does matching on due half-year
   remove it?
6. Secondaries: staleness definition; the funding-mention rule and its audit (two blind labellers, adjudication).
7. Report: every number against the tables; the title, standfirst and "In plain terms" for neutrality and accuracy.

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
