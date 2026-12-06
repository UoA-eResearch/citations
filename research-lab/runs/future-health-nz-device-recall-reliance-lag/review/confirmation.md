# Confirmation pass: NZ device recall reliance lag

Reviewer: the same Fable 5.2 reviewer as `review.md`, 2026-12-07 (NZDT). Revision checked: HEAD (D5 in 0c2c616e,
S5 sentence in 5f6cf0d5) against the reviewed draft 2b54211c. New script: `review/reviewer_checks/rc7_confirm.py`.

## Verdict: publish with edits

All nine findings are fixed or honestly re-scoped, every new number in `report.md` matches my rc outputs, and no
verdict changed. Four small edits remain (N1 to N4 below). None needs another review pass; N1 should be done before
publication because it fixes a frozen definition that cannot be tightened once 2027 data exist.

## Per finding

| # | Finding | Status | Note |
|---|---|---|---|
| 1 | 7-day median mixes two groups; "not understated" | Fixed | Verdict bullet, exploratory table and plain-terms sentence added. 1,567 / 14 (10 to 18), 826 / 1, 198 / 11.5, 1,435 / 10, 1,191 / 326 / 50 and the over-90 shares all match rc5. "Errors push both ways" replaces the old claim. No sentence now says or implies the median is a lower bound. `verdict_note` is not yet in `leads.json`; it must carry the split at publication, as D5 says |
| 2 | "Different subset" reading | Fixed | 3 against 7 on the same 1,974 actions; 574; 316 of 443; 617 with median 8. All match rc1 and rc5 |
| 3 | Recall interval | Fixed | Stated as conditional, with 203,633, 0 of 160, 0.83 and 0.37; 92.3% called an upper figure |
| 4 | S4, S5 "upper bounds" | Fixed, one sentence to soften (N2) | 323 (33.7%), 38, 625 (65.2%), 294 (69.5%) match rc4 and rc6. "Upper bound" is gone from S4, S5 and "It does not show" |
| 5 | S5 firm-name match; H4 | Partly | Caveat is in S5 with correct counts. The H4 sensitivity is logged before any H4 data, but its definition is not yet applicable as written (N1) |
| 6 | G1 wording | Fixed | 297 of 15,236, 71 of 2,697, 10 of 400 match rc3; layout disclosure added; plan left frozen, correction in D5 |
| 7 | H3 implant sensitivity | Fixed | 150 of 249; 99 implants, 2 (−1 to 8); IVD with issue text 1 (−3 to 4). In the verdict block and Key results; verdict kept |
| 8 | D1 pilot figures | Fixed | D5 item 8 gives 1,288 / 5,268 / 1,053 against the tuning build |
| 9 | Disclosures | Fixed | 8% and 0.818 beside the CI; pace stated (the transcripts I read agree: about 2.5 to 3 minutes per instance); embargo clause removed with a note; G5 extended to 90 rows and passes `--verify`. Old row 30 was rewritten, which is better than re-labelling |

Other checks:
- `report.html` matches `report.md`: every number in the markdown appears in the HTML, the new passages are present
  and the removed phrases are gone. The meta description is this study's own. The only code change since the draft
  is two CSS lines in `build_report_html.py`.
- H1, H2 and H3 statistics and verdicts are unchanged from the reviewed draft.

## New findings

### N1. Medium — the H4 sensitivity cannot be applied as written (fix before publishing)

Evidence: D5 item 5 excludes recalls "whose only matching Pharmac brands are single-word strings that are also
supplier names on the 1 February 2027 schedule, or firm cores in the matcher's alias table".
- Supplier names are multi-word ("… New Zealand Ltd"), so a single-word brand never equals one literally; the rule
  must mean the firm core.
- "bd" (18 of the S5 matches) is an alias *key*, not a core; its core is "becton". As written it is not excluded.
- "ge healthcare" (18) and "boston scientific" (8) are two words and are firm names; as written they stay in.

Fix (still before any H4 data): define it mechanically. For example: a matching brand is a firm-name brand if,
after `norm_text`, `firm_core(brand)` equals the `firm_core` of any `SupplierName` on the schedule used, or the
brand (or its first one or two tokens) is a key or a value in `firm_aliases.tsv`, or every token of the brand is in
`match.STOP` or equals such a core. A recall is excluded when all its matching brands are firm-name brands. State
that the word count is not part of the test.

### N2. Low — S4 "The true share lies in that range" contradicts the S5 wording

Evidence: `report.md` S4, first bullet. Missed links can put the true share above 66.5%, and rule links are 96%
correct, not 100%, so 33.7% is not a floor either. The S5 bullet already says "neither bounds the true gap".

Fix: "The share depends on how many language-model links are correct; missed links could raise it further."
The same applies, more weakly, to "S4 and S5 give a range between the all-links and rule-links figures" under "It
does not show": say "figures under two link definitions", not a range that contains the truth.

### N3. Low — the split table's CIs come from the reviewer's bootstrap, unstated

Evidence: the text under the main table says CIs are from the run's cluster bootstrap; the exploratory table's
CIs are from my rc5 (cruder first-token clusters, another seed). With the run's own `cluster_boot` and `nz_core`
(`rc7_confirm.py`) the rows are 14 (10 to 18), 1 (0 to 1), 11.5 (8 to 14) and **10 (7 to 13)**, so one lower bound
moves from 8 to 7. Nothing else changes.

Fix: use 7 to 13 (in the verdict bullet, the table, D5 item 1 and G5 row 18) or add "CIs from the reviewer's
bootstrap" under the table.

### N4. Low — "In plain terms" is now 319 words

The lab's limit is 150 to 300. Trim about 20 words.
