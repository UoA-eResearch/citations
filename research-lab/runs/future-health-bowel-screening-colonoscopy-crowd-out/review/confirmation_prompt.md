# Confirmation pass: bowel screening and colonoscopy crowd-out (D3)

You reviewed draft 507274d on 2026-12-05 (your `review/review.md`: publish with edits, 11 findings). The lab applied
fixes as D3 in commit 07a461d3. This is the confirmation pass: check that each finding is fixed correctly and that
the fixes add no new error or overclaim. Be economical: only one review runs at a time.

Same rules as before:
- Read-only except your output in review/.
- Do not pip install, re-download data, or read ~/.config or ~/gurobi.lic.
- Never unpickle anything.

**What to read:**
- `git diff 507274d 07a461d3 -- research-lab/runs/future-health-bowel-screening-colonoscopy-crowd-out`
- deviations.md D3, which maps each finding to its fix.
- New: `code/postreview_checks.R` and `results/tables/postreview_checks.json` (the S3 pre-period half and the
  ATT(g, t) cell counts; they ran in Docker image lab-r-did:1).
- report.md, results/plausibility.md (section 4 is new), results/attribution_ledger.csv, results/tables/coverage.json,
  review/overclaim_check.md.

**Check:**
1. For each of your findings 1-11: fixed / partly fixed / not fixed, with a one-line reason. Check every new number
   against your own reviewer_checks outputs or the stored tables. The lab says it used yours for:
   - the leave-one-out range −5.50 to −0.27;
   - Kish effective n 7.97;
   - region-level p 2/6;
   - masking by numerator −2.53 / −2.38 / −2.23.
2. New text: overstatement, blame on named districts (step changes must read as possible recording changes), and
   "In plain terms" (150-300 words, no unexplained jargon).
3. G5: `python3 -I research-lab/tools/overclaim_check.py RUN_DIR --verify` passes; re-label any row you disagree with.
   G6: `python3 -I research-lab/tools/attribution.py check RUN_DIR` passes.
4. Anything else that would stop publication.

Write `review/confirmation.md`: a final verdict (publish / publish with edits / fix first), then the per-finding
table, then any new findings (severity, evidence, fix). Your final message: the verdict line plus one line per
finding that is not fully fixed.
