Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Review: trust-review-mill-open-screen

Started 2026-12-08 18:55 NZDT. Independent in context only: same model as the lab agent, run as a fresh agent that
saw only the files. Scripts are in `review/reviewer_checks/` (aggregates only). Anything identifying is in
`data/review_notes/` (git-ignored). One web request was used, to PLOS's ethical-publishing policy page (finding 1).

## Verdict: publish with edits (the edits are required; the draft is not publishable as written)

The mechanics hold. I re-implemented the primary Cox model, the exact rate ratio, the outcome linkage and
containment, and they reproduce to the reported digits. The commit order matches the D-entries. "H1 Supported"
follows from the preregistered rule and from the lead's own operational wording (Retraction Watch reasons that
exclude peer review).

What does not hold is the reading the report gives that result. Five of the 7 exposed "non-peer-review" retractions
have notices citing peer-review integrity (1) or "manipulation of the publication process" (4). PLOS's policy puts
interference with peer review under that heading. Only 2 of the 7 have clearly unrelated stated reasons. The
headline, the standfirst and "In plain terms" ("reasons that had nothing to do with peer review (for example,
unreliable results)") say otherwise, and the report never mentions the event composition.

The verdict is also two events from Inconclusive. The flag's precision is understated: 0.653 is an unweighted share
from a sample stratified by containment band, and the design-weighted share is about 0.77. No verdict-tag change is
required, but the tag must carry the fragility.

## Findings

### 1. Major (interpretation): 5 of the 7 exposed events are process-manipulation or peer-review-integrity retractions

- **Evidence** (`outcomes_rederive.py`, `notice_phrases.py`, `rw_reasons.py`; re-derived from the raw `events.csv`,
  `notices.jsonl` and Retraction Watch CSV).
  - All 7 exposed qualifying events were decided by Retraction Watch (RW) reasons, as the rule says.
  - One event's notice states concerns about the integrity of the peer review process, but its RW reasons omit peer
    review. This is the residual risk named in plan section 7, and here it has happened.
  - Four notices give only "potential manipulation of the publication process", and three of those carry generic RW
    reasons ("Concerns/Issues about Article/Results").
  - PLOS's "Manipulation of the Publication Process" policy explicitly covers interfering with peer review and
    using third-party services that offer positive peer-review outcomes (PLOS ethical-publishing page, fetched
    2026-12-08).
  - Only 2 of the 7 have clearly unrelated stated reasons: one authorship and plagiarism, one statistical validity.
- **RW is consistent but not discriminating.** Across all 198 first retractions, 72 notices cite
  publication-process manipulation. RW gave a peer-review reason to all 39 whose text also names peer review, and to
  none of the 33 that do not. So the rule is applied consistently. But the qualifying side is "manipulation,
  unspecified", not "nothing to do with peer review".
- **Where exposure sits.** 8 of the 72 process-manipulation retractions fall on the 1.1% of articles that are
  exposed (crude ratio about 11.6). Among retractions with clearly unrelated reasons, 2 of 66 are on exposed
  articles (crude about 2.9). Exposed qualifying events carry no image or data duplication reasons; unexposed ones
  often do.
- **Reviewer sensitivities.** Post hoc, but each applies a text rule to all 198 retractions, not to chosen units.
  They use my own Cox code with the study's strata, covariates and clustering.
  - A: a notice naming peer review, reviewer or referee also makes the event competing (6 events move: 1 exposed,
    5 unexposed). HR 3.45 (1.56 to 7.63), 6 of 99 events. Supported. Exact RR 4.87 (1.97 to 10.13).
  - B: A, plus "manipulation of the publication process" notices made competing. HR 2.26 (0.56 to 9.08), 2 of 66
    events. Inconclusive. Exact RR 2.68 (0.45 to 8.85).
- **Timing does not rescue it.** For all 7 events, at least one flagging partner was published before the
  retraction (in fact all 11 flagging pairs I matched were). So the reuse was visible before PLOS acted, which is
  compatible with the detection pathway. In only 1 of the 7 event components was another article retracted.
- **Fix.**
  - Rewrite the title, the standfirst, "Verdict" and "In plain terms". The outcome is "retractions whose Retraction
    Watch reasons do not name peer review". State plainly that 5 of the 7 cite publication-process manipulation or
    peer-review integrity, and that on the 2 with clearly unrelated reasons the estimate is Inconclusive.
  - Delete "nothing to do with peer review (for example, unreliable results)".
  - Add A and B to the H1 table as post-result sensitivities, under a D-entry timed after H1.
  - Give the detection-pathway alternative this evidence in "What this does and does not show".
  - Cite the PLOS policy page in the ledger.
  - verdict_note, for example: "Supported by the preregistered rule on 7 events, but fragile: 5 of the 7 retractions
    cite publication-process manipulation or peer-review integrity; without those, Inconclusive."

### 2. Confirmed: the primary model, the exact ratio and the outcome counts reproduce

- **Cox model** (`cox_refit.py`: independent stratified Breslow partial likelihood, Newton-Raphson, Lin-Wei
  cluster-robust sandwich).
  - HR 3.787 (1.82 to 7.90), 7 of 105 events, 46,368 clusters, 13 covariates after the drop rule. Maximum absolute
    score 1e-9.
  - The model-based interval is 1.73 to 8.30.
- **Exact conditional RR:** 5.36 (2.34 to 10.59), with 7 observed against 1.307 expected.
- **Outcome counts:** 198 retracted, 105 qualifying, 93 peer-review, 181 decided by RW, 17 by notice text. All 7
  exposed events and all 105 qualifying events re-derived independently.
- **Peer-review rule on unexposed events.** Among the 98 unexposed qualifying events, 5 notices name peer review
  (decided by RW) and 29 cite publication-process manipulation; the other 64 give unrelated reasons.
- **Freeze and order.**
  - `data/exposure.tsv` still hashes to D7's `ac9418f6...`.
  - Detection, cleaning, linkage and `h1.py` code are unchanged since the freeze; `h1.py` changed only before
    linkage (D4, D5).
  - The validation labels (11:58:51) and the adjudication (12:00:56) predate `outcomes.tsv` (12:02:15).
  - The commit order matches the brief.

### 3. Moderate: the verdict is two events from Inconclusive

- **Events.**
  - Leaving out any single exposed event gives HR 3.22 to 3.28 (lower bounds 1.43 to 1.48): Supported in all 7
    cases.
  - Leaving out any two gives 2.68 to 2.75: Inconclusive in all 21 cases (`leave_two_out.py`).
- **Other cuts.**
  - Dropping the largest component (23 exposed PLOS articles, no events): 3.95 (1.90 to 8.21).
  - Dropping any one event's component: 3.25 to 3.42, still Supported.
  - Without country adjustment: 4.76 (2.30 to 9.85).
  - Only articles with a report of 100+ words (n = 44,823): 3.79 (1.81 to 7.94).
- **Nested thresholds.** The S2 thresholds are not independent confirmation: the 0.40 analysis adds one event to
  the same 7, and the 0.60 analysis keeps 4 of them.
- **Fix.** Put "fragile" beside the verdict and report the leave-two-out result. Reword "The association holds at
  the other two thresholds" to say the event sets are nested.

### 4. Moderate (validation, G7 and G4): precision is an unweighted share of a band-stratified sample

- **Evidence** (`weighted_precision.py`).
  - The sample takes 50 pairs per containment band. The population of 1,375 flagged pairs is 924 in 0.50-0.70,
    264 in 0.70-0.90 and 187 in 0.90-1.00.
  - Weighting the band precisions (0.86, 0.68, 0.42) by population gives about 0.77 (approximately 0.69 to 0.84).
    The 0.653 over-weights the worst band, which holds 14% of flagged pairs but 33% of the sample.
  - So "right about two times in three" and "about a third were not reused reviewer writing" overstate the error
    rate. The plan's below-0.70 trigger is not clearly met. Showing S2 does no harm.
- **Fix.**
  - Report the weighted precision as the estimate of "share A among flagged pairs" and keep 0.653 as the sample
    share.
  - Restate the plain-terms fractions (about three in four; about a quarter).
  - Note that the exposure-relevant quantity, the share of exposed PLOS articles with at least one A pair, was not
    estimated.

### 5. Minor (validation): the 19 "no visible overlap" C pairs are PLOS template fragments, now checked

- **Evidence** (`label_spotcheck.py`). I checked the 21 C pairs other than the 5 same-record pairs: the 19, plus
  the 2 labelled "headings only".
  - In all 21, the shared low-frequency 5-grams lie beyond the 600-word excerpt of the longer report.
  - In 20, the shared text is PLOS data-policy, questionnaire or figure-tool wording. In the remaining one it is an
    editor's decision-letter template.
  - These fragments have document frequency of 50 or less, so they pass the 500 cap.
  - The short partners are 100-125-word reports made up mostly of that residue.
  - D9's guess is therefore right, and all 21 are journal-side template (B in substance). The report says it "was
    not checked": update that.
- **Spot-check of 10 random flagged pairs on full texts:** all 10 labels are consistent with the shared text (7 A,
  1 B, 2 C).
- **Same-manuscript pairs.** The 5 "same review under two records" pairs have disjoint author keys and
  near-identical full texts: 4 PLOS pairs, 3 of them across two journals, and 1 eLife pair. The different-article
  rule cannot catch these by construction. None is behind an event.
- **Threshold design.** Precision of 0.42 at 0.90-1.00 means very high containment mostly marks short
  template-dominated notes or duplicated records, not mills. The report gives the band precisions but not this
  lesson for the design (an upper band or a template-frequency filter). Add one sentence.

### 6. Moderate (interpretation, stigma): the Wellcome Open Research statement omits the obvious explanation

- **Evidence.** 136 of the 148 flagged Wellcome-Wellcome pairs are the same named (signed) reviewer reusing their
  own text, and the labelled pairs I read are formulaic reports on a formulaic article series. "The F1000-platform
  pairs that were labelled were all reused text" reads as a mill signal. It is mostly open, signed self-reuse.
- **Fix.** Say that most of the venue's flagged pairs are same-signed-reviewer reuse (the S5 notion). Otherwise
  drop the venue ranking from the report.

### 7. Minor: other checks that passed or barely matter

- **Containment.** Recomputed on string 5-grams (no hashing) for 10 flagged, 10 unflagged and 11 event pairs, from
  texts cleaned by the study's `clean()`. The difference from `pairs.tsv` was 0.0000 in every case
  (`containment_check.py`).
- **Event pairs (D10).** I read the shared passages of the event pairs. They are reviewer-written generic
  critiques and acceptance boilerplate, consistent with D10's A labels, and not publisher templates.
- **Author rule.**
  - No flagged pair involves an empty author list (7 PLOS and 31 F1000 articles have none). Keys are ASCII.
  - 185 of the 265 excluded pairs share exactly one surname-plus-initial key. 127 share only keys among the 200
    most common, 41 of those at 0.50 or more.
  - Some are probably namesakes, so a few true exposures are lost (towards the null).
- **Recall check.** It is fair for what it claims, but nearly trivial. A planted copy makes the source's unique
  shingles df = 2, so it passes unless all shared shingles exceed the cap. It exercises neither paraphrase nor
  reuse families larger than the cap. State this in one line.
- **Leakage.**
  - PLOS's "cited retracted papers" note is about references, not the article's own status. It is calendar-driven
    (absorbed by journal-year strata) and causes B flags, not outcome leakage.
  - The allofplos snapshot (2026-01-21) predates 5 of the 7 events, so those review texts could not have been
    altered by the retraction.
  - The later-partner design is definitional, and no event depends on a partner published after its retraction.
- **Covariate drop.** Dropping the four zero-event countries is legitimate. The limiting alternative (removing those
  7,719 rows, the coefficient going to minus infinity) gives 3.64 (1.75 to 7.55).
- **Robust interval with 7 events.** The robust, model-based and exact intervals all clear 1. The synthetic "1 of
  200 Supported at HR 1" mostly reflects the exact rule (used in 99.5% of null cohorts), so it says little about
  the Cox interval itself. At HR 3, Cox coverage was 0.965.
- **The SHA guard** in `link_outcomes.py` compares the table against the hash given on the command line, not a
  hard-coded D7 value. `linkage.json` records the right hash, so this is procedural only. `plausibility.md` should
  not say "refuses unless the SHA-256 matches D7".
- **Labeller packets** carry no score, DOI, bin or date. D8's random tokens are in place, and `sample.tsv` is
  band-ordered but unseen. Residual template wording ("plos org") reveals the journal family. This is unavoidable
  and harmless to precision.

### 8. Minor (report and G6): unsupported comparatives and small wording

- **"Stricter measure".** "Sits at the low end of that range with a stricter measure" (Prior work and
  plausibility.md) is unsupported. Cosine above 0.75 on round-1 reports is not ordered against containment of 0.50
  over all rounds, and the ledger (A13) itself says the measures and datasets differ. Drop "stricter" and note
  "all rounds against round 1".
- **Network counts.** "237 clusters link more than one report" should read "more than one article". The components
  are of articles.
- **A1 is abstract-only.** The 195/170/186 figures are from the abstract. The report should not lean on the paper
  beyond that.

### 9. Gates

- **G1:** real, and it named the exact residual risk of finding 1. The draft then failed to check it.
- **G2:** passes (`tools/coverage.py`).
- **G3:** three hand traces and the invariants hold, but one invariant is overstated (finding 7). Both "stricter"
  claims need correcting (finding 8).
- **G4:** passes, with a judgeable denominator (150). The 19 unchecked C pairs are now checked (finding 5).
- **G5:** passes mechanically (`--verify`, 49 rows), but I re-label these rows:
  - 3 and 14 (precision fractions): Overstated (finding 4);
  - 10 ("nothing to do with peer review"): Overstated (finding 1);
  - 19 ("retracted for reasons other than peer review"): Partially supported (finding 1);
  - 20 ("holds at the other two thresholds"): Partially supported (nested events, finding 3).
- **G6:** `attribution.py check` passes (14 claims). Spot-checked A1, A2, A3, A13 and A14 for role and conditions:
  consistent, except the "stricter" gloss on A13. A5 is correctly marked unused.
- **G7:** two blind labellers, blind adjudication and agreement (93.5%, kappa 0.868) all reported. The labellers
  are same-model subagents, which the report states.

## Required edits before publication (summary)

1. Finding 1: rewrite the title, standfirst, verdict box and "In plain terms"; add the A/B sensitivities and the
   event composition (D-entry after H1); cite the PLOS policy; set verdict_note to carry the fragility.
2. Finding 3: leave-two-out result and the nested thresholds.
3. Finding 4: weighted precision, and the plain-terms fractions.
4. Finding 6: the Wellcome self-reuse explanation, or drop the venue ranking.
5. Findings 5, 7 and 8: the small wording corrections listed above; update `overclaim_check.md` and
   `plausibility.md`.
