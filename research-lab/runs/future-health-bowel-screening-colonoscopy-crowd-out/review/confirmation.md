# Confirmation pass: bowel screening and colonoscopy crowd-out (D3, commit 07a461d3)

Reviewer: Fable 5.2 (the reviewer of draft 507274d), 2026-12-06 (NZDT).

## Verdict: publish

All eleven findings are addressed, and the fixes add no error or overclaim. Every new number matches my own outputs
(`review/reviewer_checks/`) or the stored tables. The verdicts are unchanged (H1, H2, H3 Inconclusive; H4 Pending).
Three optional wording touches are listed at the end; none needs another pass.

**Checked.**
- `git diff 507274d 07a461d3`: plan.md and the analysis code are untouched. The only code added is
  `code/postreview_checks.R`; the only table changes are `postreview_checks.json` and a new block in `coverage.json`.
- G5: `overclaim_check.py --verify` passes (45 rows). G6: `attribution.py check` passes (9 claims).
- "In plain terms" is 296 words, with no unexplained jargon.

## Findings 1-11

| # | finding | status | reason |
|---|---|---|---|
| 1 | "16 districts with all twelve months" | fixed | Bullet, method and table footnote now say MidCentral is absent at e = 5-7 (−1.36 without it) and, for H2, that West Coast contributes nothing and 9 of 16 are complete (−7.77 and −6.52). All match `reimpl.py` and `h2_contrib.py`. Missing cells (3 and 15 of 168) match mine and are in `coverage.json`. |
| 2 | power figure | fixed | "At least about 14, nearer 24 on the randomisation spread", in both places and under Deviations. (2.131 + 0.866) × 7.88 = 23.6. |
| 3 | step changes | fixed | The table in plausibility.md section 4 matches `misc_checks.py` row for row. The report limit gives Canterbury's step (−1.64, pre-trend +8.82) and the leave-one-out range (−5.50 to −0.27), all as in `reimpl.py`. |
| 4 | "not alarming"; missing half of S3 | fixed | Heading rewritten. The e = −6 to −1 average is −5.91 (−14.92 to +3.09) in `postreview_checks.json`, by the same influence-function route as the pre-trend average; it equals my hand average of the six stored event-time values. The g−7 rows are footnoted. |
| 5 | bootstrap against randomisation spread | fixed | The regional-shock guess is withdrawn in plausibility.md. Kish 7.97, Canterbury 27.1%, unweighted 4.54 against 3.79 and p = 0.236 all match. The weight is now described as people waiting plus scoped, with the three values. |
| 6 | masking by numerator | fixed | The rule is stated correctly; −2.53, −2.38 and −2.23 match; "at most 0.4" is right (0.44). |
| 7 | H3 wording and limits | fixed | "Down 1 point while it rose 8 elsewhere"; region-level p = 2/6; the birthday phase-in is in ledger B3 and the limits; "on-time share" is used in the plain summary. |
| 8 | blindness claims | fixed by disclosure | D3 item 8 records all three points. `snapshot.py`'s docstring is left as committed, which is the right call after the fact. |
| 9 | D1 as coded | fixed by disclosure | D3 item 9 states that the guard is applied to the main specification only. No verdict depends on it. |
| 10 | gates | fixed | G2 has the cell counts; G3's invariant is marked "partly"; roles are filled for B1-B5; my four G5 re-labels were met by rewriting the sentences, and I agree with the new labels. |
| 11 | framing | fixed | Step changes read as possible recording or list-management changes, "the lab cannot tell which, and they say nothing about the named districts' care". No district is blamed. |

## New findings

None that stops publication. Three optional touches (low):

1. **Table marks.** The ‡ note sits on the H2 row only. West Coast's masked base month applies equally to the S3b
   row, and S8 (surveillance minus urgent) inherits the urgent gaps. Adding ‡ to those two rows would be consistent.
2. **"Most of that is a steady slide ... not a change after it"** (pre-go-live bullet). The numbers support it
   (−10.2 at e = −1 against −11.1 over months 0-11), but with intervals this wide "much of that" is safer.
3. **"With only four regions the test could never have been decisive"** (plain summary). It is the region-level
   test that could not reach 0.05; the preregistered district-level test could have. "A test by region could
   never..." is exact.
