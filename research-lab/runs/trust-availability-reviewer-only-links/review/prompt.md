You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens.

Study: /mnt/citations/research-lab/runs/trust-availability-reviewer-only-links/ (read-only except your output in
review/). Read plan.md, SCOPING.md, deviations.md (D1-D11), report.md, results/plausibility.md,
results/tables/*.json, the code in code/, and review/overclaim_check.md.

**The question.** Reviewer-only links (OSF `view_only`, figshare `/s/`, Dryad share links, Zenodo token or preview
links, Mendeley Data drafts) let peer reviewers see unpublished data. When they appear in a published article's
data-availability statement, do they still lead to the data? H1: reviewer-only pointers fail (F1: gone, empty or
login-only, and no public successor linked to the article) at least 3 times as often as DOI pointers to the same
repositories, standardised by repository x year band. H2: at least 5% of reviewer-only pointers fail. H3
(prospective, not judged now): OSF private projects reached by view-only links still serve files after OSF goes
read-only (re-check after 2027-03-01).

**Design.** Europe PMC open-access articles, 2015-2026; RO group = every article from five pattern queries (21,988);
DOI group = seeded 2,000-article samples per repository from DOI-prefix queries (9,988). Regex extraction, primary
scope = availability sections. One resolve-and-inspect checker per repository, the same code path for both groups,
2026-12-06 to 12-08 (D5 fixed figshare throttling read as login and typographic dashes mid-run; affected targets
re-checked, first versions kept as `*_v1.jsonl`, never read: D7). Successor search on article DOIs (DataCite,
Zenodo, figshare, Dryad), random order, stopped at its 15:00 deadline with 8,097 of 10,590 article DOIs searched; D7
fixed the rule for unreached articles before any statistic, D8 implemented it (cell-wise imputation of the
no-successor share) and added S9 bounds. R = observed RO F1 / expected at DOI-group stratum rates; article-cluster
percentile bootstrap, B = 2,000.

**Reported.** H1 Refuted: R 1.86 (1.42 to 2.51); observed 1,341.4, expected 722.1; S1b lower bound > 1. H2
Supported: 9.4% (8.85 to 10.0%). S9 bounds: R 1.64 to 1.90, H2 7.0% to 9.8%, verdicts unchanged. S7 unchanged. S3:
5.9% of checked DOI-form pointers are reserved but never registered (handle responseCode 100), and 267 of the DOI
group's 380 raw failures are such DOIs. S4: 2,930 OSF at-risk pointers frozen for H3
(results/tables/osf_at_risk_frozen.csv). G7 (D10, D11): 300-item stratified sample, browser capture on
12-08, two blind Claude Sonnet 5.5 labeller roles (four packets each), kappa 0.97, 290 usable; pipeline fail/ok
agreement RO-FAIL 53/73 (0.73), RO-OK 67/71, DOI-FAIL 74/75, DOI-OK 68/71. RO-FAIL precision < 0.85, so by the
committed correction (0033d429) H1 is fragile (corrected R 1.32, range 0.52 to 3.07) and H2 holds (11.1%, 7.5% to
18.0%). Errors: 18 figshare /s/ links called FAIL_EMPTY that list files (intermittent file test, folders ignored); 6
OSF OK calls the capture cannot confirm (overview page). E1 (exploratory, after all results): re-check of all 532
figshare FAIL_EMPTY links found files behind 365; R 1.51 (1.15 to 2.03), H2 7.6% (7.1% to 8.2%)
(results/tables/e1_summary.json; code/e1_apply.py has a --null mode that reproduces the confirmatory numbers).

**Commit order.** Plan 6057e49f (12-06 10:36); pipeline code and D1-D3 fd3bc741 (11:09); D4 and validation tooling
fe2caf67 (11:16); D5 e336289d, c6d0c608 (20:48, 20:56); D6 6073989a (12-07 17:21); D7 e87c0a95 (12-08 08:01); archive
73d6f24e (15:11); D8 7dd820d6 (15:14); main analysis 44ebf393 (15:27); G3/G6/figures, D10 and labeller brief
6c01cb38 (15:37); G7 correction script 0033d429 (15:37, before any label).

**What you can and cannot access.** If this VM is still up, `data/` holds the check files, pointers (with keys),
successor results, the G7 sample, evidence, packets and labels. Never write a key, a reviewer-only URL, an article
identifier or an author name into your review; refer to pointers by validation id (v001-v300) or by aggregate. Do not
visit reviewer-only links yourself. You may re-query public DOIs and public APIs sparingly (a handful of calls). If
you are on a new machine, `data/` is gone: the private files are in `archive/private_checks_pointers.tar.zst.age`,
which only the owner can decrypt; judge from the committed tables, code and commit order, and say which checks you
could not run.

Questions to answer:
1. **Timing.** Were the plan, the code and each deviation committed before what they claim to precede? Is D5 (made
   while checks ran) or D7/D8 (the unreached-search rule) plausibly result-driven? Does anything in D10 touch a
   confirmatory number? Is E1 (D11) a fair exploratory check, and is the report's balance between the plan's
   fragility call and E1 right?
2. **Comparability.** Is the DOI group a fair comparison (sampled from DOI-prefix queries, so it can include DOIs
   printed in non-data contexts within availability sections; never-registered DOIs count as FAIL_GONE under the
   plan)? Does S3 change how H1 should be read? Is the repository x year standardisation coded as the plan says
   (MIN_STRATUM 30, pooled fallback)?
3. **Checker validity.** Re-implement or read each repository's state logic. In particular: figshare `/s/` pages via
   Playwright (public-versus-private decision), Dryad share-link redirects, Zenodo restricted records, Mendeley
   drafts, OSF depth-3 file search. Figshare announced a platform upgrade from 30 November to 14 December 2026 (a
   banner on its pages; v001's evidence shows it): could API v2 behaviour during that window have misclassified
   figshare DOIs or `/s/` items? Use G7's figshare items and, if useful, a few public API calls.
4. **Successor search and D7/D8.** Is the cell-wise imputation unbiased under the random search order? Check the
   code in analyse.py (impute_pending) and the S9 bounds. Are successors only accepted when linked to the article
   DOI, and could a successor be matched wrongly?
5. **Validation (G4, G7).** Is the capture independent of the pipeline (different route, no pipeline state shown)?
   Are the labellers blind and the order-swap probes honest? Check g7_validation.json and g7_corrected.json against
   the plan's rule (precision below 0.85 in either group triggers audit-corrected values and a fragility call).
   Captures were made one to two days after the checks: how much disagreement could be genuine change?
6. **Report.** Check every number against results/summary.json, report_numbers.json, coverage.json, g3_checks.json
   and the G7 tables. Is anything overstated (e.g. "data lost", publisher counts read as rates, the OSF removal
   timeline)? Spot-check the G6 claims (COS OSF changes page; handle.net response codes; Federer 2022 abstract; the
   UKRN working paper on Zenodo).

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check the claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding.

Write review/review.md. Its first line is: "Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent,
<NZ date and time>." (If the reviewer is another model, name it exactly.) Then give a verdict (publish / publish with
edits / fix first / do not publish), followed by numbered findings, each with severity, evidence and the fix. Put any
scripts in review/reviewer_checks/ (caches there are git-ignored); never write to /tmp.
