# Confirmation pass: PLOS reviewer verdicts and later amendments

Reviewer: the same Fable 5.2 reviewer as `review.md`, 2026-12-07 (NZDT). Checked: commit `5f121197` (D4) against
draft `a204126`; `report.md`, `report.html`, `deviations.md` D4, `review/overclaim_check.md`.

## Verdict: publish

All eight findings are fixed. H1 Inconclusive is unchanged and correctly stated. The four new points below are
minor wording edits; they need no further review pass.

## Findings from the first review

| # | Finding | Status | Note |
|---|---|---|---|
| 1 | Exposure described as a standing objection at acceptance | Fixed | Title, standfirst, verdict, "In plain terms", Method and Limits describe the last reviewed round, with 7,685 (86.5%) / 1,199 (13.5%) and the 370-of-400 sample. The only remaining "accepted over an unresolved objection" is the quoted preregistered H1, and "It does not show" now says outright that editors did not demonstrably accept over standing objections |
| 2 | Pooled 1.22 hides two groups | Fixed | New section labelled post hoc and reviewer-prompted. All ten cells, the restricted 1.66 (18,503 articles, 264 events, 31 exposed) and the 31 / 91 events match `rc2_results.json`. The unclean negative control (1.27) is stated. The verdict pointer calls it a hypothesis, not a finding. Event counts are given for the primary row only, which is acceptable |
| 3 | "Retractions and EoCs do not differ" overstated | Fixed | Moved to "It does not show" as "no association was detected (1.01, 0.74 to 1.37)". The verdict bullet says the intervals overlap. The old closing sentences of "In plain terms" are gone |
| 4 | S9 flags 16 of the peer-review notices | Fixed | S9 kept as preregistered. "136 of the 281 first retractions or EoCs" is correct: my rc4 output gives 283 notices and 281 first events per article, with 136 mentioning peer review in each count (107 unexposed, 29 exposed). The broader censoring (1.28, 0.98–1.66, 345 events; S1 1.02, 0.67–1.56) matches rc6. The Limits entry is added. See N2 and N3 |
| 5 | Rounds–exposure coupling; S5 over-read | Fixed | The coupling is explained, and S5 reads "shows no association (0.97, 0.80 to 1.18)". See N1 |
| 6 | G5 incomplete | Fixed | 63 rows; `overclaim_check.py --verify` passes. "What this does and does not show" and "Further observations" are covered, and the new post hoc sentences carry "Exploratory-labelled" |
| 7 | "HR 0.47 per unit of log days" without a table | Fixed | Removed from `report.md` and `report.html` |
| 8 | Parser and covariate details | Fixed | "(No Response)" fallbacks (518 / 505), thinning (697 / 455 / 251), about 115 China articles (primary stays 1.215), 5 parser cases and typesetting corrections are in Method or Limits, and all match my outputs |

## Other checks

- **Numbers.** Every number new to `report.md` matches `rc2_results.json`, the rc4 and rc6 outputs and
  `results/tables/`. The primary, secondaries and v1 figures are unchanged from the draft.
- **Remaining implications.** No sentence still implies that editors accepted papers over standing objections, or
  that retractions are unrelated to objections.
- **`report.html`.** It carries all the revised text I searched for and none of the removed text. Its meta
  description is this study's own, in the revised wording.
- **"In plain terms".** 254 words, no unexplained jargon.
- **D4.** Timestamped, labelled post-result, and it says what changed and that the verdict did not.
- **No names.** No reviewer or editor is named in the report or in the committed reviewer scripts.

## New findings (all minor; edit without another pass)

**N1. Minor: a leftover paragraph in "Exploratory: why adjustment raises the estimate".**
- Evidence: the section's last paragraph ("Rounds and review time are part of the review process … may not be
  confounders in the usual sense …") is the draft's text. It now follows the new paragraph that says the same
  thing more precisely ("they are not mediators; they are parts of the process that defines the exposure").
- Fix: delete the old paragraph, keeping its one new fact ("Without review time the estimate is 1.04") in the new
  one.

**N2. Minor: "mostly in the unexposed arm" suggests a skew that is not there.**
- Evidence: 107 of the 136 (79%) are unexposed, and 76% of the cohort is unexposed (28,315 of 37,199). The crude
  rate ratio is 0.86. The statement is true but reads as evidence of imbalance.
- Fix: in "Further observations" and Limits, add "close to the unexposed share of the cohort (76%)", or drop
  "mostly".

**N3. Minor: "Censoring all 136 … 345 events".**
- Evidence: 480 − 345 = 135. One of the 136 articles had an earlier substantive correction, which stays as its
  primary event.
- Fix: write "Censoring these notices" or state that 135 primary events are removed.

**N4. Minor: the Limits entry "When the exposure is read" asserts something not observed.**
- Evidence: "the exposure mixes objections that were addressed with ones that were not". Whether a revision
  addressed the objection is not measured.
- Fix: "mixes objections the authors had a chance to answer with ones still on the page at acceptance".
