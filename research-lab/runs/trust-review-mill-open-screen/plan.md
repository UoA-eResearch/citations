# Preregistration: an open screen for near-duplicate peer-review reports, and whether a flag predicts retraction

Lead: `trust-review-mill-open-screen` (advancing-trust-in-knowledge). Written 2026-12-06, NZDT. The scoping and lead
check are in `SCOPING.md`. This plan is committed before any report text is compared across manuscripts, and before
any flag is linked to any outcome.

## 0. What had been seen before this plan

- **The PLOS corpus and outcomes.** Both were used in `trust-plos-reviewer-verdicts-predict-amendments` (allofplos
  snapshot dated 2026-01-21, SHA-256 `431fb8d5e3706cab777cc7171872f2a389a713874a7144b2a1710fd9bed36f53`; notice
  harvest to the 2026-12-05 cutoff; Crossref's Retraction Watch CSV fetched 2026-12-05).
  - That study read only the reviewers' structured answers (Q1-Q4), never the free-text comments, and nothing was
    ever compared across manuscripts.
  - Known counts: 46,895 research articles with a published review history; 198 retracted; 181 of those in
    Retraction Watch, 90 with a reason naming peer review.
  - That study's result: an objection in the last round gave a hazard ratio of 1.22 for any substantive amendment
    (Inconclusive). It says nothing about duplicate reports.
- **Layout.** One PLOS ONE decision letter was read tonight to confirm where the free-text comments sit.
- **F1000 and eLife.** One document each was fetched as a reachability probe; neither was read.
- **MDPI.** It refused every request (403), so it is out of reach (`SCOPING.md`).
- Nothing else about duplicate reports in these corpora is known to the lab.

## 1. Data

**C1, PLOS (the outcome cohort).**
- Research articles in the allofplos snapshot, e-published 2019-05-01 to 2025-12-31, with a published peer-review
  history: the same cohort as the PLOS study, rebuilt by this run's code.
- A **report** is one reviewer's free-text comments in one decision letter: the text after that reviewer's
  `Reviewer #n:` label in the "Comments to the Author" section, up to the next `**********` separator.
- Letters are taken from every round. Editor text, the questionnaire and its answers are not reports.
- A reviewer who chose to sign is recorded from the identity item (`Reviewer #n: Yes: <name>`). The name is used
  only for S5, hashed in memory, and never written to `results/`.

**C2, F1000 platform (comparison corpus).**
- Reviewer reports in the version XML of every article version on F1000Research, Wellcome Open Research, Gates Open
  Research, HRB Open Research and Open Research Europe, published 2013-01-01 to 2025-12-31.
- Versions are enumerated from Crossref (prefix 10.12688).
- Fetching uses one stream, at least 0.5 s between requests, resumable, with a 12-hour cap.

**C3, eLife reviewed preprints (comparison corpus).**
- Public reviews (`Reviewer #n (Public review)`) from the Enhanced Preprints API, for reviewed preprints of
  2023-01-01 to 2025-12-31.
- eLife assessments are excluded: they are editor-written in a fixed vocabulary.
- Fetching uses one stream, at least 0.5 s between requests, with a 6-hour cap.

**Outcomes** (PLOS only, reused unchanged from the PLOS run):
- that run's notice events (allofplos notices, fetched notices to 2026-12-05, Retraction Watch additions);
- the notice texts;
- the Retraction Watch CSV of 2026-12-05.

**Out of reach.** MDPI review_report pages: every request returned 403. The requirement is recorded in `SCOPING.md`.

## 2. Cleaning, shingling and detection

These rules are fixed here. The pilot (section 6) may add **publisher-authored** template sentences to the
boilerplate list, and nothing else. It does that before the full run, logged as a D-entry with the list committed.

**1. Cleaning, in order.**
- Strip markup and apply NFKC.
- Remove publisher text: the PLOS questionnaire and its answers; the F1000 report questionnaire ("Is the work
  clearly and accurately presented...", the "Competing Interests", "Reviewer Expertise" and "I confirm that I have
  read this submission..." lines); and the boilerplate list.
- Remove quoted passages: text inside double quotation marks of 8 or more words, and lines beginning with `>`.
- Remove reference strings: lines or sentences holding a DOI, a URL, or a pattern of `Author et al.` followed by a
  year. They are first recorded per report as a **citation-request co-signal**, the count of DOIs or references in a
  sentence that also contains cite, citing, citation, reference or "add".
- Lower-case the text, map digits to 0, drop punctuation and collapse whitespace.

**2. Length.** Keep reports with at least 100 words after cleaning.

**3. Shingles.** The set of word 5-grams, each hashed to 64 bits (blake2b, fixed key 0).

**4. Candidates.** Pairs of reports on **different articles** that share at least 3 shingles of corpus document
frequency at most 500 (that is, appearing in at most 500 reports).

**5. Exact verification.** For each candidate pair, containment C(a|b) = |S_a ∩ S_b| / |S_a| over all shingles.

**6. Flagged report.** Report a is flagged if some report b exists where:
- b is on a different article;
- the two articles share no author (normalised to ASCII-folded surname plus first initial);
- C(a|b) ≥ 0.50.

The partner may be in any of C1-C3, and may have been published before or after a.

**7. Exposure** (article level, C1). The article has at least one flagged report.

**8. Duplicate graph.** Articles are nodes, and flagged pairs (after the author rule) are edges. Connected components
define clusters for robust variance; unflagged articles are singletons.

**Recall check (G3, before linkage).**
- Plant 2,000 synthetic duplicates into a copy of the cleaned corpus. Each copies a random real report of at least
  100 words onto a random other article, then perturbs it: 0-40% of sentences deleted, reordered, or replaced with
  text from a third report.
- Recall of step 4 for planted pairs with true containment ≥ 0.50 must be at least 0.99.
- If it is not, the frequency cap is raised (1,000, then 2,000) until it is. This is logged before any outcome is
  linked.

## 3. Hypothesis and decision rules

**H1 (primary).** Among C1 articles, exposed articles have a hazard of retraction for reasons other than peer review
at least 3 times that of unexposed articles.

**Outcome.**
- The event is the first retraction whose reasons do not concern peer review.
- With a Retraction Watch record: the event qualifies if none of its `Reason` entries contains "Peer Review" (this
  covers Fake Peer Review and Concerns/Issues with Peer Review).
- Without one: the event qualifies if the notice text contains none of "peer review", "peer-review" or "reviewer"
  (case-insensitive).
- A retraction that does not qualify censors follow-up at its date (a competing event).
- Time runs from e-publication to the event. Follow-up is censored at 2026-12-05.

**Model.**
- Cox proportional hazards (statsmodels `PHReg`, Breslow ties).
- Stratified by journal × e-publication year.
- Adjusted for:
  - corresponding-author country: the 10 most frequent in C1, plus other or missing;
  - six top-level subject indicators: Medicine and health sciences, Biology and life sciences, Engineering and
    technology, Physical sciences, Social sciences, Computer and information sciences.
- Robust (sandwich) standard errors clustered by duplicate-graph component.
- 95% Wald interval on the log hazard ratio.

**Low-event rule.**
- Applies if fewer than 5 qualifying events fall among exposed articles.
- The primary estimate is then an exact conditional rate ratio: observed against expected exposed events. Expected
  events = Σ over journal × year strata of exposed person-time × the unexposed event rate.
- The interval is a mid-p 95% interval from the Poisson distribution of the observed count.
- The decision thresholds are the same.

**Decision.**
- **Supported:** the hazard ratio is at least 3.0 and its lower 95% bound is above 1.
- **Refuted:** the upper 95% bound is below 3.0.
- **Inconclusive:** otherwise.

## 4. Secondary analyses (reported, not confirmatory)

| | Analysis |
|---|---|
| S1 | **Prevalence.** Flagged reports ÷ reports of at least 100 words, and exposed articles ÷ articles with any such report. By corpus (PLOS journal, F1000 venue, eLife) and by year, with Wilson intervals. Within-corpus against cross-corpus pairs |
| S2 | **Thresholds.** H1 re-estimated at containment 0.40 and 0.60 |
| S3 | **All-reason retraction.** Circular: PLOS's 2026 duplicate-review actions carry peer-review reasons. Reported, never decisive |
| S4 | **Expression of concern (any reason)** as the outcome. Partly circular in the same way |
| S5 | **Excluding self-reuse.** Pairs where both reports carry the same signed reviewer name are dropped before exposure is formed |
| S6 | **Network and co-signal.** Component size distribution; share of flagged against unflagged reports with a citation-request co-signal; top journals by flagged share |
| S7 | **Positive control.** If the article list of Oviedo-García, Aquarius & Bishop (2026) is openly available, the share of its articles in C1-C3 that are flagged. Otherwise reported as not possible |
| S8 | **Unadjusted.** Kaplan-Meier cumulative incidence by exposure, and the unadjusted stratified hazard ratio |

## 5. Validation of the flag (G4, G7)

**Sample** (seed 20261207), drawn after detection and before linkage:
- 150 flagged pairs, stratified evenly over containment 0.50-0.70, 0.70-0.90 and 0.90-1.00, and spread over the
  three corpora in proportion;
- 50 near-threshold pairs, containment 0.30-0.50.

**Labellers.** Two independent blind labellers (fresh agents, the same brief), each with an independently shuffled
pair order and the A/B side order swapped between them. They see the two cleaned texts and nothing else: no
containment score, journal, DOI, name, date or outcome. Each pair is labelled:
- **A, reused reviewer content:** the shared passage is reviewer-authored commentary;
- **B, shared template or quoted guidance:** publisher text, a reporting guideline, or a policy that cleaning missed;
- **C, other:** for example, the same manuscript under two DOIs, or too short to tell.

**Reporting.**
- A third blind pass adjudicates disagreements (`tools/agreement.py --merge`).
- Report agreement, kappa, and the precision of the flag (share A among flagged pairs) with a Wilson interval, per
  corpus. Each labeller's precision is a sensitivity.
- The error audit (G4) lists every B and C flagged pair with its reason.
- **No rule changes after validation.** If precision is below 0.70, the report states that the flag is noisy, and S2
  at 0.60 is shown beside the primary result; the verdict rule is unchanged.

## 6. Pilot

- **Sample.** 2% of C1 articles (seed 20261206), plus the first 2,000 reports fetched from each of C2 and C3.
- **Used for:** checking segmentation and the publisher-template list, and timing detection.
- **Not used for:** no exposure is linked to outcomes in the pilot, and the pilot's flagged pairs are not inspected
  for content beyond identifying publisher-authored template sentences.

## 7. Leakage audit (G1)

- **Outcome-correlated fields.**
  - Retraction status, notices and Retraction Watch rows are read only by `code/link_outcomes.py`. That script runs
    after the exposure table is frozen (its SHA-256 recorded in `deviations.md`).
  - The detector never reads notices.
  - A retracted article keeps its review history in allofplos: all 198 of the PLOS study's retracted articles had
    one.
- **Circularity.**
  - Retractions and EoCs issued because of review manipulation, including PLOS's 2026 duplicate-review actions, are
    the screen's own target. The primary outcome excludes peer-review reasons for that reason, and S3 and S4 are
    labelled circular.
  - **Residual risk:** a notice whose stated reason omits peer review although the review was the trigger. It would
    inflate H1, and it is named as a limit.
- **Same-manuscript artefacts.**
  - Pairs within one article (several rounds, several reviewers) are excluded by construction.
  - The no-shared-author rule removes resubmissions and author overlap.
  - Validation category C catches the rest.
- **Publication timing.** Exposure is a property of the article's own published reports, fixed at publication. The
  partner report may be later, which affects detection but not timing: no follow-up time depends on the partner.
- **Labellers.** Inputs hide the containment, any identity and the outcome. Pair order and A/B order are shuffled per
  labeller (the order-swap probe), and agreement is reported.
- **Names.** Reviewer names are used only in memory for S5. No list of flagged DOIs is committed, published or put in
  LFS.

## 8. Stopping rule and caps

- Fetching: C2 12 h, C3 6 h; whatever is fetched by then is the corpus, with coverage in G2.
- Detection: 12 h cap.
- The primary model runs once, after the exposure table and outcome-linkage code are committed.
- Analysis is due by 2026-12-08 12:00 if the machine allows. If the lab's machine ends first, the run continues on a
  new machine from committed code. Every input can be downloaded again.

## 9. Limits stated in advance

- **MDPI is missing,** and it is the largest open review corpus. The screen covers PLOS, the F1000 platform and
  eLife.
- **Power is limited** (about 100 qualifying events). Inconclusive is the likely H1 verdict unless the effect is
  large.
- **Containment flags text reuse, not misconduct.** Reviewers may legitimately reuse their own generic comments; S5
  and validation category A against B address this only in part.
- **Opt-in bias.** PLOS publishes a review history only when the authors opt in, so articles whose authors expected
  scrutiny may be missing.
- **Identity is not checked.** Signed names are self-reported, and unsigned reviewers cannot be linked across
  reports.
