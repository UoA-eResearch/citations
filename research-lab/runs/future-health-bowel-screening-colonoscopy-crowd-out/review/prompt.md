You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/future-health-bowel-screening-colonoscopy-crowd-out/ (read-only except your
output in review/).

**The question.** Did each New Zealand district's go-live in the National Bowel Screening Programme (staggered,
July 2017 to May 2022) lower the share of surveillance colonoscopies done or still waiting within 84 days? The
comparison is with districts not yet live. Data: Health NZ's Power BI diagnostic wait-time dashboard, snapshot
2026-12-05, 20 former DHBs × 138 months. Method:
- Callaway-Sant'Anna (R `did` 2.5.1, Docker): not-yet-treated comparison, doubly robust without covariates,
  universal base period, unbalanced panel;
- fixed pre-period weights; district-clustered bootstrap; t(15) critical values (D2);
- Waitematā excluded (pilot site); window to April 2022.

H3 is an exact permutation test for the 2025-26 age-58 extension (two regional waves). H4 (age 56) is prospective.

**Reported.** H1 Inconclusive, H2 Inconclusive, H3 Inconclusive, H4 Pending.
- Primary ATT(0-11): −2.09 points (95% CI −12.14 to +7.96), pre-trend average +5.31 (−10.34 to +20.96);
  anticipation-6 check −11.11 (−26.67 to +4.44).
- Urgent: −6.17 (95% −15.91 to +3.57; 90% −14.18 to +1.84).
- H3: D = −9.17, p = 0.17.
- Randomisation p = 0.80; the shuffled estimates have sd 7.88, against a bootstrap SE of 4.72.
- National totals match the Ministry's January 2021 report within 1 point.

**What to read:**
- plan.md: committed and pushed as 7fde05f before any outcome value was viewed. Check this in git, and check what
  `code/snapshot.py` prints.
- deviations.md (D1, D2: claimed to be made on synthetic data before any outcome).
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md (and
  overclaim_check_first_pass.md).
- results/tables/: did_results.json, verdicts.json, extension.json, coverage.json, cohorts.csv, event_study.csv,
  attgt_surv.csv, ri_permutations.csv, h3_per_district.csv, synthetic_*.csv.
- code/: build_panel.py, did_lib.R, did_analysis.R, extension_test.py, verdicts.py, g3_traces.py, figures.R and the
  synthetic_*.R pilots.
- Data in data/ (git-ignored): raw Power BI JSON in data/raw/ (hashes in results/snapshot_sha256.txt), the decoded
  diagnostic_extract.csv, panel.csv, and the Ministry PDF in data/external/.

**Git.** Read-only git is fine. Verify:
- that the plan preceded the analysis, and that code 3ac6ed9 was committed before results/tables/did_results.json
  existed;
- that D1 and D2 are justified by synthetic evidence alone.

**Environment.**
- Docker image `lab-r-did:1` (R 4.5.2, did 2.5.1). Run it as
  `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $RUN:/work -w /work lab-r-did:1 Rscript ...`.
- System python3 -I (standard library only).
- Do not pip install. Do not read ~/.config. Do not re-download the dashboard. The lab never contacts Health NZ or
  clinicians.

Check at least:
1. **Data.** The decoding of the Power BI response, i.e. the dictionary and repeat-bitmask handling in
   `code/snapshot.py`: are masked `<5` cells and zero denominators handled as the plan says? Is the
   numerator/denominator the published masked measure? Re-derive a few cells from the raw JSON independently.
2. **Treatment timing.** Go-live dates against the ledger source (B1); the cohort months; the Waitematā exclusion;
   the month-0 convention.
3. **Estimator as coded against plan.md.** Check:
   - control group, base period, weights, balance_e = 11 (16 districts), window t ≤ 88, Bay of Plenty set to g = 0;
   - the pre-trend average and its SE (via `did:::mboot` on the averaged influence function);
   - the t(15) intervals;
   - the D1 consistency rule in verdicts.py.

   Re-implement at least the primary point estimate independently, e.g. from the 2×2 cell means and cohort weights.
4. **Inference.** Bootstrap SE versus the randomisation spread (4.72 against 7.88): is the report's reading right?
   Is the RI permutation scheme sensible, given that it permutes g including Bay of Plenty's? Is the power statement
   (about 14 points) right?
5. **H3.** The early and late lists; the windows; the weights; the exact enumeration; the verdict rule.
6. **Report.** Check every number against the tables. Check the title, verdict bullets and "In plain terms" for
   accuracy and for any implied claim of no effect. Check the framing of named small districts (West Coast,
   Tairāwhiti) for stigma.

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
> Report any gate that is missing or hollow as a finding. G4 and G7 do not apply (no labelled data); say so if you
> agree.

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
