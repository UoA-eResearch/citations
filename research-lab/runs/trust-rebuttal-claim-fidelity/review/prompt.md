You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens.

Study: /mnt/citations/research-lab/runs/trust-rebuttal-claim-fidelity/ (read-only except your output in review/).
Read plan.md, deviations.md (D1-D3), report.md, results/plausibility.md, results/tables/*.json, the code in code/,
and review/overclaim_check.md.

**The question.** F1000-platform journals (F1000Research, Wellcome Open Research, Gates Open Research, Open Research
Europe) publish each new article version with an "Amendments from Version N" note. H1: more than 5% of the
objectively checkable change claims in these notes (title changed; author, figure, table or reference added or
removed; external link added) describe a change the next public version does not contain.

**Design.** Rule-based extractor tuned on a 10% pilot set (D1); one claim per (version, type); a lenient structural
verifier (F found / U not found); stratified blind validation (160 U, 160 F, one per article; two Claude Sonnet 5.5
labeller roles with q2 options in opposite orders; Claude Opus 5.5 adjudicator on disagreements, answers shown
unattributed); θ = Σ_k N_k P̂(genuine and not | k) / Σ_k N_k P̂(genuine | k). D2 (before any label was scored): a link
filter fix found by the G3 re-implementation (15 LINK_ADD claims F to U, census stratum UL, 9 link items relabelled),
and the interval switched to the union of the plan's percentile bootstrap and a Jeffreys draw on synthetic coverage.

**Reported.** H1 Inconclusive: θ 4.9%, one-sided 95% bounds 3.7% to 6.6% (union; 3.7-6.3 percentile, 3.9-6.6
Jeffreys). Guards pass (kappa q2 0.73). S5 (UNCLEAR as not made) 8.1% (6.1 to 11.2). First run before the D2 fix
4.3% (D3). Validation: F 151 made / 3 unclear / 1 not / 4 not a claim; U 9 / 18 / 48 / 85; UL 0 / 0 / 12 / 3.

**What you can and cannot access.** If this VM is still up, `data/` holds the article XML (hard links to the
review-mill corpus), the claim files, packets, labels and adjudication files; never quote article text in your
review beyond a few words, and never name an article or author. If you are on a new machine, `data/` is gone: the
per-claim files and labels are in `archive/private_claims_labels.tar.zst.age`, which only the owner can decrypt; judge
from the committed tables, code and commit order, and say which checks you could not run.

Questions to answer:
1. **Timing.** Were plan.md (c6fdb4fd), the frozen code (3740912e) and D2 (852f836c) committed before what they
   claim to precede? Is anything in D2 plausibly result-driven, given what D2 says had been seen (pooled per-chunk
   label counts)? Is the union interval a fair repair or a choice that moves the verdict?
2. **Extractor and verifier.** Re-implement the verifier's comparison for a few claim types yourself. Is the lenient
   rule too lenient (a caption edit counts as a new figure; funder DOIs count as links)? Does the D2 link fix restore
   the plan's rule or change it? Is excluding supplementary items (79 claims) a scope rule or convenient?
3. **Validation.** Are the packets sufficient to judge q2 (lists only, no text)? Is the UNCLEAR category doing too
   much work (21 items; S5 flips the verdict)? Are the labellers truly blind to the verifier's call? Is a one-per-
   article sample with one F-stratum error (weight 13.2 claims) handled honestly in the interval?
4. **θ and interval.** Recompute θ by hand from validation.json and the N's. Check the bootstrap: does it resample
   articles and validation items as the plan says; is the Jeffreys draw coded correctly (results/tables/
   synthetic_coverage.json, code/synthetic_coverage.py vs code/analyse.py)? Is the reported coverage right?
5. **Secondaries.** S2/S3/S7 use a pooled validation correction: is that presented as raw differences only? S4, S8,
   S9 definitions; S6 empty (D3).
6. **Report.** Check every number against the tables. Is "not visible in the next version" fair? Spot-check the G6
   claims (F1000Research new-versions guidance; arXiv 2603.00003 abstract; Kuznetsov et al. 2022 abstract).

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
