# Deviations: review-mill open screen

Each entry gives an NZ timestamp (from `date`) and whether it came before or after the results it could affect.

## D1. Implementation details of extraction and cleaning (2026-12-07 00:09, before any full-corpus detection, before any outcome linkage)

- **PLOS segmentation, generalised.** Plan section 1 described the PLOS ONE layout: free text under "Comments to the
  Author", up to the next `**********`. Other PLOS journals (NTDs, Pathogens, Computational Biology) put the
  questionnaire in several sections, each with its own `Reviewer #n:` answers. The segmenter therefore:
  - starts at the first of "Reviewer's Responses to Questions", "Reviewers' comments:" or "Comments to the
    Author(s)", and stops at the identity question;
  - takes each `Reviewer #n:` segment up to the next label or the next `*****` separator, whichever comes first;
  - drops one-word questionnaire answers (Yes, No, Partly, N/A, I Don't Know, No Response);
  - joins each reviewer's remaining segments in order.

  This was found on the 2% pilot (plan section 6).
- **Author responses excluded by title** as well as by article type ("Author response to Decision Letter n"), so that
  an author's reply quoting the reviewers is never read as a report. The pilot counts did not change: article type
  already excluded them.
- **The "lines beginning with >" rule has nothing to act on.** Extraction collapses whitespace, so line structure is
  lost. The quoted-passage rule (8 or more words in double quotation marks) still applies.
- **F1000 reports deduplicated by report id.** A version's XML repeats the reports on all earlier versions.
  Article identity removes the version suffix, including old-style `.vN` suffixes (fixed 00:13, before any full run),
  so versions of one article never pair with each other. All versions are fetched: in 2 of 273 multi-version
  articles checked, the latest version's XML lacked earlier reports.
- **Covariates parsed by this run.** Corresponding-author country and top-level subjects are parsed with the same
  rules as the PLOS study's `parse_exposure.py`.
- **Signed names hashed.** They are hashed (blake2b, 8 bytes) in `clean.py` before S5 uses them; raw names stay in
  `data/`.
- **Code environment.** The run's `venv` was built with uv from `code/requirements.txt` (the PLOS run's pins).

## D2. Publisher-template list frozen from the pilot (2026-12-07 00:09, before any full-corpus detection, before any outcome linkage)

- **What the pilot found.** On the 2% pilot, before any template removal, 589 pairs reached containment 0.50, and
  almost all of them shared PLOS NTDs section prompts ("Summary and General Comments: Use this section to..."). The
  pilot's flagged pairs were read only to find publisher-authored text, as plan section 6 allows.
- **The frozen list.** `code/boilerplate.txt` (45 passages; SHA-256 prefix
  ee9677558fe666ff) holds only publisher-authored text:
  - PLOS questionnaire, instruction and data-policy text;
  - the PACE figure-tool notice;
  - PLOS ONE's publication criteria;
  - the NTDs-style section prompts;
  - the "(No Response)" placeholder.

  Reviewer-written phrases, however generic ("all comments have been addressed"), are not on it. The passages are
  removed from the normalised text.
- **F1000 questionnaire stripped by structure.** It differs by article type. Extraction removes the trailing run of
  (paragraph containing "?", answer of at most 12 words) pairs that ends each report before "Reviewer Expertise".
- **Pilot after D1-D2.** 3,387 reports of at least 100 words; 1 pair at containment 0.30 or above, and it shares
  authors (excluded by rule); none flagged at 0.50. Few duplicates are expected in a 2% sample, because both members
  of a pair must fall in it.
- **Recall on the pilot corpus** (cap 500): 1.00 for 1,997 planted pairs with containment 0.50 or above. The plan's
  check is repeated on the full corpus before linkage.

## D3. PLOS Medicine and PLOS Biology letter layouts (2026-12-07 00:20, after the first full PLOS extraction, before any full-corpus cleaning or detection, before any outcome linkage)

- **How it was found.** A G2 coverage check of the first full extraction (00:12) sampled 1,500 articles. Of decision
  letters carrying `Reviewer #n` labels, 114 of about 2,900 (4%) gave no segment, almost all from PLOS Medicine
  and PLOS Biology.
- **Why.** Those journals open the reviewer section with "Comments from the reviewers:" or "REVIEWS:" instead of
  the PLOS ONE-style headers.
- **Change to the start marker.** `START_RE` adds both. "REVIEWS:" matches upper case only.
- **Change to the end marker.** `END_A` adds four markers that close those journals' reviewer sections:
  - "Any attachments provided with reviews can be seen";
  - "Requests from the editors:";
  - "To submit your revised manuscript";
  - "General editorial requests:".

  A rule ending the block at any dashed line was tried and dropped: it truncated PLOS NTDs letters (169 of 10,151
  sampled letters changed, 5% of words lost).
- **Effect.** In two random samples of 3,000 articles from the other journals, the segments are identical to
  before. PLOS Medicine and Biology gain about 2,050 letters (6,629 reports); 2 of those reports keep a fragment of
  editor-policy text.
- **Full re-extraction (00:22).** 2,006 letters moved from no segment to sectioned; reports rose from 174,519 to
  179,926; structured letters were unchanged (71,571); 46,895 articles with a review history, as before.
- **First version kept.** The first extraction's outputs are kept as `data/*_plos_v1.*`.

## D4. Estimator fixes from the synthetic check (2026-12-07 00:20, before any outcome linkage)

`code/synthetic_h1.py` found two faults in `h1.py` before it had seen any real outcome:

- **Robust interval.** statsmodels' `PHReg` cluster-robust covariance returns NaN when any row is never in a risk
  set at an event time: `score_residuals` marks such rows NaN. Every real cohort has such rows (strata with no
  events, rows censored before their stratum's first event). Such rows contribute exactly zero to the score, so
  `h1.robust_se` computes the Lin-Wei sandwich with them set to 0. On data where statsmodels' value is defined, the
  two agree to 16 digits.
- **Failed fits.** With no exposed events the Hessian is singular and the fit raised an error. `cox()` now reports
  a failed fit (NaN), and the preregistered low-event rule decides. Fits use Newton-Raphson (at most 100
  iterations).

## D5. Cox optimiser (2026-12-07 00:34, before any outcome linkage)

- **What the first full synthetic run showed** (`results/tables/synthetic_h1_v1.json`; 200 cohorts per true HR,
  shaped like the PLOS cohort):
  - true HR 1: the low-event rule decided in 99% of cohorts; false "Supported" in 1%;
  - true HR 3: false "Refuted" in 2%;
  - true HR 8: plain Newton-Raphson from zero failed with a singular Hessian in 42.5% of cohorts, which then fell
    through to "Inconclusive".
- **Change.** `h1.fit_params` maximises by BFGS, then polishes with Newton from the BFGS solution. It accepts the
  result only if the largest absolute score is below 1e-4. On the failing cohorts BFGS and L-BFGS agree to 3
  decimals.
- **Re-run (00:52).** The synthetic check was re-run on the fixed code (`synthetic_h1.json`; the report gives both
  runs). No fit failed when there were exposed events. Verdicts by true HR:
  - HR 1: "Supported" 0.5%, "Refuted" 33.5%, "Inconclusive" 66%;
  - HR 3: "Supported" 42%, "Refuted" 2.5%;
  - HR 8: "Supported" 98%.

  Interval coverage of the decision estimate was 0.99, 0.945 and 0.905 at HR 1, 3 and 8. The shortfall at HR 8
  is consistent with the simulated shared frailty within components. At this cohort's expected size, a true HR of
  3 is about as likely to come out Inconclusive as Supported: the plan's power caveat, now quantified.

## D6 — HRB Open Research refused; fetch resumed for the two venues not yet tried (2026-12-07 07:20 NZDT; before any F1000 or eLife report text is extracted, and before detection or any outcome)

- **What happened.** The F1000-platform fetch works through the venues in turn.
  - F1000Research (16,449 versions) and Gates Open Research (847) finished by 05:21.
  - From the first HRB Open Research version, every request returned 403: 39 versions in a row, each tried three
    times. The fetcher then waited 3 minutes per version, so it had stalled.
  - A single re-check at 07:20 got a Cloudflare bot challenge ("Just a moment...").
  - The fetcher was stopped at 07:19 by killing its Python child (PID 4007807); the timeout wrapper (4007805)
    exited with it.
- **Decision.** HRB Open Research (1,020 versions) joins MDPI as out of reach. The refusal is not circumvented: no
  other client, user agent, header or route.
  - One request each to Open Research Europe and Wellcome Open Research returned 200 at 07:20. Those two sites had
    not been tried.
  - The fetch resumes for those venues only, with the same client, one stream and at least 0.5 s between requests.
    It stops at the original 12-hour cap end, 2026-12-07 11:49 (started 2026-12-06 23:49).
  - Code change: `fetch_f1000.py fetch --skip-venue NAME --until YYYY-MM-DDTHH:MM`.
- **Effect.** Plan section 8 makes whatever is fetched by the cap the corpus, with coverage in G2.
  - HRB reports cannot be a source of reused text, so cross-corpus detection is a little less sensitive.
  - F1000 venues provide exposure sources only. No outcome is measured on them; H1 is on PLOS.
  - G2 will report coverage by venue.
- **eLife** finished at about 04:40: 8,356 of 8,356 targets listed ("elife fetch finished").

## D7. Exposure table frozen (2026-12-07 11:52 NZDT; after detection, before the G7 sample is labelled and before any outcome linkage)

`code/run_full.sh` ran from 11:46 to 11:51 (PID 26326, `logs/run_full.log`) with no deviation from its script.
- **Extraction.** F1000 platform: 25,244 versions listed; 1,324 without XML. Of those, 1,022 are HRB Open Research
  (39 refused with 403, 983 not tried; D6) and 302 have no XML link in Crossref, so they could never be fetched.
  That leaves 16,078 articles, 13,862 with reports, 41,728 reports. eLife: 4,067 reviewed preprints, all with
  reports (19,427).
- **Cleaning.** 241,081 reports read; 157,439 kept at 100 words or more (PLOS 108,145; F1000 30,589; eLife
  18,705); 45 boilerplate lines removed.
- **Recall check** at cap 500: recall 1.0 at containment 0.50 on 2,000 planted passages, so cap 500 passes the 0.99
  rule.
- **Detection.** 157,439 reports on 62,279 articles. 5,075 verified pairs at containment 0.30 or more; 265 pairs
  sharing an author were excluded by rule. Flagged reports at the primary 0.50: PLOS 550, F1000 133, eLife 5
  (0.40: 768, 199, 6; 0.60: 374, 77, 5). 237 components with more than one report.
- **Frozen:** `data/exposure.tsv`, SHA-256 `ac9418f69079c5811d21680358a83499915d8aa696377b3df812ec3e273a8425`.
  `code/link_outcomes.py` must check this hash before it reads any outcome. The table itself stays in `data/`
  (git-ignored) because it identifies reports; only aggregates are committed.
- **Next, in plan order:** the G7 validation sample (seed 20261207), two blind labellers, adjudication; then
  outcome linkage and `code/h1.py`.

## D8. Validation item tokens made random (2026-12-07 11:53 NZDT; before the validation sample is drawn or any packet written)

`code/validation.py packets` built each item token from a fixed prefix plus the pair's row number in
`sample.tsv`. That file is written bin by bin (containment 0.50-0.70, 0.70-0.90, 0.90-1.00, then 0.30-0.50), so a
labeller could have read each pair's containment bin from its token, against plan section 5 ("no containment
score"). Tokens are now 8 random hex digits from a separate seeded generator (20261207 + 99), unique and unrelated
to sample order. Nothing else in the sample, packets or labels changes.

## D9. Validation results and error audit (2026-12-07 12:01 NZDT; after labelling, before any outcome linkage; no rule changed)

- **Labelling.** Two blind labellers (eight fresh agents, one per 50-item packet per labeller; same brief; labeller
  2 saw the A/B sides swapped and a different order) labelled all 200 pairs. Agreement 93.5%, Cohen's kappa 0.868
  (checked with `tools/agreement.py`). The 13 disagreements went to a third blind pass (`code/adjudication_packet.py`:
  new random tokens and order, sides drawn at random, no score or prior label shown). All 11 flagged-pair
  disagreements were B against C; the adjudicator chose C for all 11, so the A count is the same under either
  labeller and after adjudication.
- **Precision of the flag** (share A among the 150 flagged pairs): 98 of 150, 0.653 (Wilson 0.574 to 0.725). Below
  0.70, so plan section 5 applies as written: the report states that the flag is noisy and shows S2 (containment
  0.60) beside the primary result. The verdict rule is unchanged. By corpus pair: PLOS-PLOS 79 of 130 (0.608);
  F1000-F1000 15 of 15; F1000-PLOS 4 of 4; eLife-eLife 0 of 1. By bin: 0.50-0.70 0.86, 0.70-0.90 0.68, 0.90-1.00
  0.42. Near-threshold pairs (0.30-0.50): 37 of 50 A.
- **Error audit (G4).** 52 flagged pairs are B or C (ids, bins and labels in `results/tables/error_audit.json`;
  labellers' reasons stay in `data/validation/` because they may echo report text).
  - B (26): PLOS pairs whose only overlap is publisher text the D2 template list did not remove: the figure-tool,
    data-policy, protocols and retraction-check notes appended to reports, or the reviewer-form questions; one
    decision-letter template and one automated screening-tool preamble.
  - C (26): 5 pairs are the same review of the same manuscript under two records (identical manuscript-specific
    text); 2 share only section headings. In the other 19 the labellers saw no shared passage in the 600-word
    excerpts. Most of these pair a long review with a short one carrying the PLOS questionnaire, so the overlap
    most probably lies past the excerpt cut and is template text. This is a limit of the validation design (the
    600-word cut was fixed in the plan), not a rule change; such pairs are counted as not A.
- **Implication, stated before linkage.** Residual PLOS template text is the main source of false flags, and it
  is concentrated at high containment. The exposure is therefore noisy in the direction of non-differential
  misclassification, which would bias the hazard ratio towards 1. S2 at 0.60 does not remove template pairs
  (precision 0.42 in the 0.90-1.00 bin), so neither the primary nor S2 is a clean exposure.

## D10. Exploratory blind labels for the pairs behind the exposed events (2026-12-07 12:04 NZDT; after the H1 result; post hoc, no verdict)

H1 came out at HR 3.79 (1.82 to 7.90) on 7 qualifying events among 501 exposed articles (`results/tables/h1.json`),
with the flag's precision at 0.653 (D9). Whether the 7 events were flagged by reused reviewer text or by template
residue decides how to read that. 12 flagged pairs touch the 7 events; 2 were in the validation sample and were
both final A. `code/explore_event_pairs.py` sends the other 10 to two fresh blind labellers under the same brief
(new tokens, labeller 2 with swapped sides and another order), and reports counts only. This is post hoc and
exploratory: it cannot change the H1 verdict, and the report will label it so.

## D11. S7 positive control run; F1000 DOI matching fixed (2026-12-07 12:07 NZDT; after H1; S7 is secondary)

- **Source.** The open data of Oviedo-García, Aquarius & Bishop (2026) are on OSF (project k5acw, Supplement 1.csv,
  SHA-256 `f6e8a2f1...`, downloaded 2026-12-07). So S7 is possible. `code/positive_control.py` reads only the
  reviewed-article DOI and publisher columns; no reviewer name is read or written.
- **Fix (post-result, mechanical).** The first run matched 36 of the target set's articles, all PLOS: the list gives
  F1000 *version* DOIs, while the exposure table uses article DOIs. The script now strips the version suffix with the
  rule `extract.py` uses, which adds the 4 F1000Research articles. Nothing else changed.
- **Result.** 170 reviewed articles (MDPI 75, PLOS 36, BMC 16, AME 16, BMJ 11, Qeios 7, F1000 4, others 5); 40 are in
  C1-C3. Exposed at 0.50: PLOS 23 of 36, against a PLOS base rate of 1.12%; F1000 0 of 4 (base rate 0.94%). At
  0.40: 28 of 40; at 0.60: 14 of 40.
- **Overlap with H1 (checked privately, counts only).** None of the 7 exposed qualifying events is in the target
  set. The 36 PLOS target-set articles carry 4 retractions, all with peer-review reasons (so they are competing
  events under H1, not qualifying ones), and 2 expressions of concern. The H1 signal is therefore not the known mill
  found again.

## D12. Fixes after the independent review (2026-12-08 19:17 NZDT; AFTER the H1 result; prompted by the review, Claude Opus 5.5, publish with edits, required)

The review (`review/review.md`) reproduced H1 (HR 3.787, 1.82 to 7.90), the exact ratio and the outcome counts with
independent code, and found that the report misdescribed the events. No rule changes; the verdict tag stays Supported
by the preregistered rule, now labelled fragile. First version kept as `data/report_v1_pre_d12.md`.

1. **What the events are.** `code/d12_reclassify.py` (lab code; uses h1.py's cox() and exact_rr(); aggregates only)
   applies text rules to the first-retraction notice of all 198 retracted cohort articles:
   - exposed qualifying events: 1 notice names peer review or reviewers, 4 cite only manipulation of the publication
     process, 2 neither; 72 of the 198 notices cite publication-process manipulation;
   - A (notices naming peer review, reviewer or referee made competing): HR 3.45 (1.56 to 7.63), 99 events, 6
     exposed, Supported; exact RR 4.87 (1.97 to 10.13);
   - B (A plus publication-process-manipulation notices): HR 2.26 (0.56 to 9.08), 66 events, 2 exposed,
     Inconclusive; exact RR 2.68 (0.45 to 8.85).
   The PLOS policy under that heading (ledger A15, fetched 2026-12-08) covers inappropriately influencing peer review
   outcomes and interfering with the review process. The plan (section 7) named this residual risk; it was not
   checked before the draft. All seven events have a flagging partner published before the retraction (lab check).
2. **Fragility.** Leave-one-out (each exposed event censored at its date): HR 3.22 to 3.28, Supported in 7 of 7;
   leave-two-out: 2.68 to 2.75, Inconclusive in 21 of 21. The S2 thresholds share the same events.
3. **Design-weighted precision.** The G7 sample took 50 pairs per band; weighting the band precisions (0.86, 0.68,
   0.42) by the 1,375 flagged pairs (924, 264, 187) gives 0.766 (normal 95% CI 0.694 to 0.837). 0.653 stays as the
   sample share. The plain-terms fractions now say about three in four and about a quarter.
4. **Wording.** The 19 no-overlap pairs and 2 heading-only pairs were checked by the reviewer on full texts: all
   journal-side template. Wellcome Open Research: 136 of 148 flagged pairs are same-signed-reviewer reuse (lab
   count). "Clusters link more than one article". "Stricter measure" removed (report and plausibility.md). A1 is read
   from the abstract. The hash guard checks the command-line value (plausibility.md corrected). A sentence on the
   0.90-1.00 band's template-dominated notes.

## D13. Confirmation-pass edits (2026-12-08 19:21 NZDT; AFTER the H1 result; confirmation by Claude Opus 5.5: publish with edits)

The confirmation (`review/confirmation.md`) found every D12 figure equal to the reviewer's own outputs and asked for
four wording fixes, all applied; no number or verdict changes:
1. "Order of work": the linkage script checks the table against the hash given on its command line (D7's was passed).
2. The recall-check sentence: planted copies have up to 40% of their 20-word chunks deleted, reordered or replaced
   (`code/recall_check.py`); D12's "exact copies only" was wrong.
3. Plain terms: "In a check added after the result" restored before the D10 sentence.
4. Gates: G6 has 15 claims. Optional edits also taken: D12 named in the Deviations opening sentence, and "for reasons
   not recorded as peer review" added to the title.
