# Confirmation pass: hydro inflow stationarity backtest (D4)

You reviewed draft 37b911e on 2026-12-05 21:51 (your `review/review.md`: publish with edits, 8 findings). The lab
applied fixes as D4 in commit 14063d91. This is the confirmation pass: check that each finding is fixed correctly and
that the fixes add no new error or overclaim. Be economical: only one review runs at a time.

Same rules as before:
- Read-only except your output in review/.
- Do not pip install, re-download data, or read ~/.config or ~/gurobi.lic.
- The GPU jobs on this machine are not yours: do not touch them.

**What to read:**
- `git diff 37b911e 14063d91 -- research-lab/runs/energy-movement-hydro-inflow-stationarity-backtest`
- deviations.md D4, which maps each finding to its fix.
- New code and outputs:
  - `code/postreview_checks.py` and `results/tables/postreview_checks.json`, the lab's re-derivation with the study's
    helpers and seed;
  - `code/postreview_rc3_refuted_error_rate.py`, your rc3 script copied unchanged except the header and RUN path,
    with the lab's rerun in `results/tables/postreview_simulations.txt`.
- report.md, results/figures/fig4_lake_trends.txt, review/overclaim_check.md.

**Check:**
1. For each of your findings 1-8: fixed / partly fixed / not fixed, with a one-line reason. Check every new number
   against your own outputs (rc1/rc2/rc3) or the stored tables. The lab's one-sided miss rates come from the stored
   D2 intervals in synthetic_check.csv: 3.0% above and 8.5% below; ×1.38 gives 97.5% / 94.5%. These differ slightly
   from yours (2.5% / 9.0%; 98.0% / 94.5%), which you computed from re-bootstrapped stored losses. Say whether the
   report's wording holds under both.
2. New text:
   - Look for overstatement, especially "the bound that decides Refuted is calibrated", "largely by construction",
     and the H2 two-step description.
   - Check that "In plain terms" is 150-300 words with no unexplained jargon.
   - Check that every post-result addition is labelled D4.
3. Gates:
   - G5: `python3 -I research-lab/tools/overclaim_check.py RUN_DIR --verify` passes; re-label any row you disagree
     with.
   - G6: `python3 -I research-lab/tools/attribution.py check RUN_DIR` passes.
4. Anything else that would stop publication.

Write `review/confirmation.md`: a final verdict (publish / publish with edits / fix first), then the per-finding
table, then any new findings (severity, evidence, fix). Your final message: the verdict line plus one line per
finding that is not fully fixed.
