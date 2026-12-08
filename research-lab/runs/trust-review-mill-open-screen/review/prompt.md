You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/trust-review-mill-open-screen/ (read-only except your output in review/).

**The question.** Is a near-duplicate peer-review report, one whose text largely reappears in a report on a different
paper, a marker of PLOS papers that are later retracted for reasons other than peer review?
- **Corpora:**
  - C1, PLOS research articles e-published 2019-05 to 2025-12 with a published review history (allofplos snapshot
    of 2026-01-21; the outcome cohort, 46,895 articles);
  - C2, the F1000 platforms (HRB Open Research refused, D6);
  - C3, eLife public reviews 2023-2025.
- **Detection:**
  - cleaning: publisher text, quotations and reference strings removed;
  - reports of 100+ words kept, as sets of hashed word 5-grams;
  - candidates: pairs sharing 3+ shingles of document frequency ≤ 500;
  - flag: containment C(a|b) ≥ 0.50 against a report on a different article with no shared author (surname plus
    initial).
  - An article is exposed if it has at least one flagged report.
- **Outcome:** the first retraction whose Retraction Watch reasons (or notice text) do not mention peer review.
  Peer-review retractions are competing events.
- **Model:** Cox model, stratified by journal × e-publication year, adjusted for country and subject, robust
  variance by duplicate-graph component.
- **H1:** Supported if HR ≥ 3 and the lower bound > 1; Refuted if the upper bound < 3; Inconclusive otherwise. Plan
  section 5: if the flag's precision is below 0.70, the flag is reported as noisy and S2 at 0.60 is shown beside the
  primary. The verdict rule is unchanged.

**Reported.**
- **H1 Supported:** HR 3.79 (1.82 to 7.90), with 7 of 105 qualifying events among 501 exposed articles. Exact
  conditional rate ratio 5.36 (2.34 to 10.59; 7 observed, 1.31 expected).
- **G7:** two blind labellers agreed 93.5% (kappa 0.868) on 200 pairs. Precision of the flag 98/150 = 0.653
  (0.574 to 0.725), below 0.70, so the flag is called noisy. S2 at 0.60: 3.06 (1.22 to 7.67) on 4 events.
- **D10 (exploratory, after H1):** all 12 pairs behind the 7 events were labelled reused reviewer text.
- **S7 (positive control):** 23 of 36 PLOS articles in Oviedo-García et al.'s review-mill set are exposed, against
  a base rate of 1.12%. None of the 7 events is in that set (D11 fixed F1000 version-DOI matching after H1).
- **S1:** 0.51% of PLOS reports flagged; 1.12% of PLOS articles exposed.

**What to read:**
- plan.md, then deviations.md (D1-D9 claimed before outcome linkage; D10-D11 after).
- **Commit order in git.** Check that it matches what the D-entries claim:
  - plan 786be32e → code and D1 5d60a1f4 → D3 066deb30 → driver a5b6db5e → D5 4646dd1f → D6 5443cee0;
  - exposure frozen 51d63de1 (D7, SHA-256 ac9418f6...) → D8 9963b5be → validation D9 6acbddb2;
  - outcomes and H1 7d4de373 → D10 and S1/S6 4b697dce → the draft commit.
  - Check that `code/link_outcomes.py` refuses a table whose SHA differs from D7's, and that `data/exposure.tsv`
    still hashes to it.
  - Check that the validation labels (`data/validation/labels_*`) predate the outcome linkage (`data/outcomes.tsv`,
    `logs/`).
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: h1.json, validation.json, error_audit.json, explore_event_pairs.json, positive_control.json,
  prevalence.json, linkage.json, detect.json, recall_cap500.json, synthetic_h1.json, coverage.json,
  hand_trace_summary.json.
- code/: clean.py, detect.py, recall_check.py, link_outcomes.py, h1.py, synthetic_h1.py, validation.py,
  adjudication_packet.py, explore_event_pairs.py, positive_control.py, prevalence.py, coverage_build.py,
  hand_trace.py, boilerplate.txt.
- data/ (git-ignored): cleaned reports, pairs.tsv, exposure.tsv, outcome tables, validation packets and labels,
  hand traces, the OSF supplement.

**Environment.** `venv/bin/python -I` (numpy, scipy, pandas, statsmodels, matplotlib).
- Do not pip install. Do not read ~/.config.
- Do not re-download corpora. One single request is allowed if you must check a source.
- The lab never contacts publishers, reviewers, authors or the review-mill paper's authors.

**Confidentiality (strict).** Your review.md and anything in review/reviewer_checks/ are committed to a public
repository, so they must never contain:
- a reviewer's name;
- a flagged article's DOI or title;
- more than a few words of any report text.

Refer to pairs and articles by validation token or by row number in a git-ignored file. Put anything identifying in
`data/review_notes/` (git-ignored).

**Check at least:**
1. **Detection as coded against plan.md section 2.**
   - Re-implement containment for 10 flagged and 10 unflagged candidate pairs from the cleaned texts, with your own
     code.
   - Check the author rule (normalisation, and what happens with missing author lists) and the different-article
     rule (two records of one paper? D9 found 5 such pairs).
   - Does the recall check (2,000 planted pairs) test the candidate step fairly?
2. **Exposure and leakage.**
   - Could anything outcome-related have entered detection or cleaning? For example, retraction notices in the
     corpus, or PLOS's retraction-check boilerplate (D9 lists it among template residue).
   - A report can be flagged by a partner published after it. Is that a leak with respect to retraction, or only
     a definitional choice? Check whether reports on retracted articles were removed or altered in allofplos.
3. **Outcome linkage.**
   - Re-derive the 7 exposed events and the 105 qualifying events independently from the raw outcome files and
     the Retraction Watch CSV.
   - Check the peer-review reason rule on all 7 exposed events and on 10 random unexposed events.
   - Are retractions for duplicate or manipulated review always classed as competing events? Search reasons and
     notice text for "review" variants that the rule could miss.
4. **Estimator.**
   - Refit the primary Cox model yourself (statsmodels PHReg or your own partial likelihood), with the same
     strata, covariates and clustering.
   - Is dropping the four country indicators with no events legitimate?
   - With 7 events, is the robust interval trustworthy? The synthetic check (synthetic_h1.json: true HR 1 →
     Supported 1 of 200) bears on this. Does the exact conditional RR support the same verdict?
   - Would the verdict survive dropping the largest component, or any single event?
5. **Validation (G7, G4).**
   - Were the labellers truly blind to bin, exposure and outcome? D8 says the first token scheme leaked the bin and
     was replaced before labelling. Check the packets.
   - Spot-check 10 labelled pairs against the texts.
   - Is the D10 exploratory pass labelled exploratory everywhere it is used?
   - Precision falls to 0.42 at containment 0.90-1.00. Does that undermine the threshold design, and does the
     report say so?
6. **Interpretation.**
   - Is the noisy-flag caveat strong enough for a "Supported" headline on 7 events?
   - Is the detection-pathway alternative (investigations of reused reviews lead to retractions on other grounds)
     given due weight?
   - Is S7 described correctly, given that the known mill's retractions are competing events?
   - Is any statement about venues (Wellcome Open Research has the highest flagged share) or about trends
     stigmatising or unsupported?
7. **Report.**
   - Check every number against the tables.
   - Check the title, verdict and "In plain terms" for overstatement, including implied claims about misconduct by
     anyone.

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

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/. Keep anything identifying out of
both.
