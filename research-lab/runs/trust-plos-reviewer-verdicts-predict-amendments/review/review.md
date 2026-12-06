# Independent review: PLOS reviewer verdicts and later amendments

Reviewer: fresh Fable 5.2 agent, 2026-12-06 (NZDT). Scripts and outputs are in `review/reviewer_checks/`
(`rc1`–`rc6`, `rc2_results.json`). All reviewer analyses below are post hoc and exploratory.

## Verdict: publish with edits

The preregistered verdict, **H1 Inconclusive**, stands. I reproduced the primary with my own code, and the verdict
survives every reasonable variant I tried. The process claims (commit order, frozen classes, D2, D3) check out.

The report's wording does not stand as written. Findings 1 to 3 must be fixed before publication: the exposure is
described as something it mostly is not, and two statements about retractions are contradicted once that is
taken into account.

## What I verified and found sound

- **Commit order.** The 11 commits are on `main` in the stated order. Between commits 7 and 10 the only changes
  that touch H1 are the D2 drop rule (in commit 8) and the D3 harvest change. `link_outcomes.py`,
  `parse_exposure.py`, the prompt and the class definitions are unchanged.
- **Frozen classes.** `v1/notice_classes.csv` is byte-identical to the file at commit 7. v2 changes none of the
  15,844 classes and adds 301 (41 substantive, 254 minor, 6 unclear). The SHA-256 matches.
- **Primary model.** My own stratified Newton–Raphson fit, with the design rebuilt from the raw columns, gives HR
  1.2147 (0.9681–1.5241): identical to the report.
  - Efron ties: the same to four decimals (16 tied event times).
  - Profile-likelihood CI: 0.965–1.520. The upper bound stays above 1.5.
  - Strata journal × month: 1.24 (0.99–1.56).
  - More country aliases (curly-apostrophe variants of China and others): 1.215 (0.968–1.524).
  - No event falls on day 0, so the +0.5-day offset is inert. D2 dropped nothing from the primary.
  - S1, S2 and S3 reproduce exactly.
- **Exposure parser.** My independent parser, run on all 37,199 articles, agrees on exposure for 37,194. A random
  20 match 20 of 20.
- **Linkage.** Every cohort link is of type corrected-article, retracted-article or object-of-concern. No notice
  naming several articles touches the cohort. No event precedes publication (shortest lag 9 days).
- **D3.** Three months spot-checked against the search API match the harvest exactly (September 2025 corrections
  103, April 2026 retractions 60, August 2026 EoCs 32). Making v2 primary is justified: the change is a
  completeness fix with no analytic freedom, both versions are shown, and the verdict is the same.
- **G7.** The labeller files hold only id, title and text, in different orders. The 11 disagreements were
  adjudicated. Only 27 of the 300 sampled notices link to the cohort.
- **Classification spot-check.** Of 20 cohort-linked corrections: 8 of 8 minor correct, 4 of 4 unclear
  reasonable, 6 of 8 substantive correct (two are formatting or typesetting fixes). This is in line with the
  reported 90% PPV.
- **G6.** The ledger passes the tool. I checked A6, A7, A8 and A9 against the stored sources and A2 against the
  API: all hold.
- **Report numbers.** Every number I checked matches the tables, except the one in finding 7. The page's meta
  description is this study's own. No reviewer or editor is named in any output.

## Findings

### 1. Major: for 87% of exposed articles the objection predates a revision the reviewers never re-assessed

**Evidence** (`rc1_exposure.py`, `rc1b.py`, `rc6_more.py`).
- The plan's "final reviewer round" is the last letter with a parsed Q1 answer. For 7,685 of the 8,884 exposed
  articles (86.5%), that letter is not the last decision letter: at least one author response follows it.
- In a random 400 of these, the last decision letter is an acceptance with no reviewer text at all in 370 (92.5%).
  The editor accepted the revision without sending it back.
- 4,898 exposed articles (55%) take their exposure from Decision Letter 0, the first-round verdict on the original
  submission.
- Only 1,199 exposed articles (13.5%) have the objection in the letter that accepted the paper.

So the report's description, "accepted while a reviewer still answered No or Partly", "a reviewer's last answer",
"the editor accepted over a standing objection", is accurate for about one exposed article in seven. For the rest
the exposure is "an objection in the last reviewed round, followed by a revision that only the editor assessed".
The plan's "stale answers" limit describes a different thing (a reviewer who re-answers without updating).

The definition is the preregistered one, so the verdict is unaffected. The interpretation is.

**Fix.** Describe the exposure as it is in the title, standfirst, verdict bullets, "In plain terms" and Limits,
with the 86.5% / 13.5% split. Stop saying "standing objection at acceptance" without qualification. Re-label G5
rows 1, 3, 6, 25 and 28 (currently "Supported").

### 2. Major: the two kinds of exposure behave differently, and the pooled 1.22 hides it

**Evidence** (`rc2_cox.py`, full preregistered covariates, both indicators in one model, reference = unexposed).

| Outcome | Objection in the accepting letter (1,199 articles) | Objection in an earlier letter (7,685) |
|---|---|---|
| Primary | 1.83 (1.26–2.65), 31 events | 1.05 (0.81–1.36), 91 events |
| Primary, strata only | 2.06 (1.43–2.97) | 0.93 (0.74–1.17) |
| S1 retraction or EoC | 2.11 (1.37–3.23) | 0.67 (0.46–1.00) |
| S2 substantive correction | 1.07 (0.47–2.44) | 1.61 (1.12–2.31) |
| S3 minor correction (negative control) | 1.27 (0.91–1.77) | 1.00 (0.84–1.19) |

Restricting the cohort to the 18,503 articles whose final answers are in the last decision letter gives 1.66
(1.13–2.45), from 264 events (31 exposed).

This split is mine, made after seeing the results, with 31 exposed events. It is a hypothesis, not a finding, and
the negative control is not clean in the first column. But it is the construct H1 was written about, and it
points the opposite way to the report's reading of S1 and S2.

**Fix.** Add the split as a clearly labelled post hoc, reviewer-prompted exploratory table (a D-entry), with its
event counts and the caveat above. Do not change the verdict. Consider a follow-up lead that preregisters the
accepting-letter definition.

### 3. Major: statements that retractions "do not differ" are overstated

**Evidence.** "It shows: Retractions and EoCs do not differ", "There is no sign that it flags the papers that end
up retracted" and "any difference sits in corrections" rest on S1's pooled 1.01 (0.74–1.37). That interval allows
a 26% lower to 37% higher hazard, and finding 2 shows the pooled figure averages 2.11 and 0.67. "The outcome
splits" is also built on two overlapping intervals; the report says so once, in Results, but not in the verdict
or the plain summary.

**Fix.** Move "Retractions and EoCs do not differ" out of "It shows". Replace with "no association was detected
(HR 1.01, 0.74 to 1.37)". Remove or soften the last two sentences of "In plain terms". Re-label G5 rows 32, 33,
35 and 36.

### 4. Moderate: S9 censors 16 notices, but 136 of 283 cohort retractions and EoCs cite peer-review concerns

**Evidence** (`rc4_peerreview.py`). The preregistered keyword list matches "compromised peer review" and similar.
It misses the commonest wordings, such as concerns about "peer review integrity" or the "reliability of the peer
review process". 136 of the 283 retraction and EoC events mention peer review; S9 flags 16. Where the review
itself is in doubt, the reviewers' Yes answers are not a valid exposure measurement, and these articles sit mostly
in the unexposed arm (107 of 136).

Censoring every first retraction or EoC that mentions peer review (`rc6_more.py`): primary 1.28 (0.98–1.66), 345
events; S1 1.02 (0.67–1.56), 145 events. The verdict is unchanged.

**Fix.** Keep S9 as preregistered, but stop writing that censoring "retractions and EoCs whose notices name paper
mills or compromised review barely moves the primary" as if it covered them. State the 16 against 136, add the
broader version as post hoc, and add the exposure-validity point to Limits.

### 5. Moderate: the adjustment discussion misses why rounds and exposure are coupled

**Evidence.** The report notes that 56% of exposed articles have one questionnaire round against 21% of unexposed
(confirmed: 56.2% and 20.7%). This is a consequence of the definition in finding 1, not a separate fact: a
one-round article is exposed exactly when the first-round verdict was not all Yes. Rounds and review time are
fixed before publication, so they are not mediators. They are components of the same process, and conditioning
on rounds changes which comparison is made. With the split of finding 2, the strata-only and adjusted estimates
agree in direction for both groups, so the 1.08-against-1.22 gap is mostly about the earlier-letter group.

The S5 comment ("objections that were later resolved carry no signal") also over-reads: S5 mainly adds articles
whose reviewers later answered Yes, and its 0.97 (0.80–1.18) is not evidence of no signal.

**Fix.** Explain the coupling in the exploratory section. Reword the S5 comment to "shows no association".

### 6. Minor: G5 is incomplete

**Evidence.** `overclaim_check.md` has 36 rows covering the title, standfirst, verdict and "In plain terms". It
does not cover "What this does and does not show", where the strongest overstatement sits (finding 3), or the
"Further observations" bullets.

**Fix.** Extend G5 to those sections after the rewrite and re-run `--verify`.

### 7. Minor: one reported number has no stored table

**Evidence.** "HR 0.47 per unit of log days in the full model" appears in the report, but no file in
`results/tables/` holds the review-time coefficient. `cox_results.json` stores exposure coefficients only.

**Fix.** Write the covariate coefficients of the primary model to a table, or drop the number.

### 8. Minor: parser and covariate details

**Evidence.**
- My parser finds an extra final-round reviewer in 5 articles; 4 of them flip from unexposed to exposed (three
  PLOS Digital Health, one PLOS Complex Systems). I did not diagnose the cause. The effect on any estimate is nil.
- 518 exposed and 505 unexposed articles have a later letter with the Q1 text but no parsed answer (mostly "(No
  Response)"), so their "final round" falls back to an earlier letter. This is part of finding 1.
- About 115 China-affiliated articles with curly-apostrophe or unusual spellings fall in "other" (no effect: see
  above).
- The cohort thins well before October 2025 (697 articles in January 2025, 455 in July, 251 in October), so
  "effectively ends in October 2025" understates the lag.
- Several "substantive" corrections fix typesetting or publisher errors that no reviewer could have flagged. This
  adds noise to S2.

**Fix.** Note these in Limits. No re-run needed.

## Gate summary

| Gate | Status |
|---|---|
| G1 | Real. It misses the issue in finding 1 (the exposure is read at a round before the final revision) and finding 4 (exposure validity where review was compromised) |
| G2 | Present; no fallback entered a statistic. The cohort row could separate the "(No Response)" fallbacks |
| G3 | Three traces and invariants hold. It caught the D3 gap, which is the gate working |
| G4 | Confusion matrices with a denominator of 300 for both classifiers |
| G5 | Passes its own tool but is incomplete and too generous (findings 1, 3, 6) |
| G6 | Passes; 5 claims spot-checked |
| G7 | Two blind labellers, κ 0.93, adjudication on 11 |
