Confirmation pass on the PyPSA-Eur specification-curve study. You reviewed the draft (commit 45efdd9) and wrote
review/review.md. The fixes are logged as D6 in deviations.md and are in the commit that adds this file. Check that
each finding is fixed as stated, that the fixes introduced no new error, and that every new number matches its table.
Same environment rules as before: pixi python only, no solves, no pip, never read ~/.config or ~/gurobi.lic, and one or
two processes at a time. Be economical.

What was done, finding by finding:

1. **Cost basis.**
   - Ledger A12 is corrected: same formula, but the pinned v0.1.0 gives reservoir hydro zero capital cost, and
     "only cost computation" is dropped. A13 is added (Brown et al. treat all hydro as amortised).
   - `code/exploratory.py` gains a reservoir-only basis ("br"), giving C1 29/30 at a 17.6% median and C6 0/30 at a
     30.4% median (range 24.6-37.8%). These match your cost_basis_check.
   - The report's verdict block, exploratory section and limits now state each paper's own basis, and the C1 bullet
     gives 20.9% (labelled post hoc). plausibility.md section 4 is corrected.
   - G5 row "The paper's public code costs all assets at full capacity" is gone; its replacements are labelled.
2. **Verdict meaning.**
   - The verdict line now says Refuted counts conclusions reproduced, that none of the three failures depends on
     weather or cost year, and that C3 was expected.
   - The C6 rule-type check (≥ 20%: 30/30) is added to `exploratory.py` and the report, labelled post hoc.
   - The report says the Refuted/Inconclusive choice rests on C6 alone.
   - leads.json will get the preregistered H1 as `hypothesis`, keeping the scouted wording in a note, and a
     `verdict_note` carrying the distinction (at publication, not yet).
3. **Hydrogen near the line.** The C2 bullet, the table row and plain terms give the 8% counts: positive in 11 cells,
   so dropping hydrogen costs more than 8% in 11 and more than 10% in 4. I did not adopt "nearly reproduced". In 19
   cells hydrogen can be dropped even within 8%, so the report says "harder to give up than grid expansion, but within
   the paper's 10% it can be dropped in most cells".
4. **Substitution table.**
   - It is captioned as one feasible system, not a unique or cheapest one.
   - The curtailment row is dropped, and the line-loss dump is stated (280 against 35 TWh, 2019 / 2040), with a hedge
     that it is unlikely to change a minimum.
5. **Retries.** `coverage.json` records the six as planned fallbacks (via `code/coverage_stages.py`). The report names
   them and flags the four tier-1 values as upper bounds under looser tolerances.
6. **Hydrogen measure.** A limits bullet is added.
7. **Process wording.**
   - The analyse.py sentence now mentions the D3 edit.
   - G5 row 5's backing now gives the first solve as 23:36:09.
   - The "three studies" backing is now Brown 2018, Frysztacki 2021 and Neumann 2021.
8. **C4.** The abstract and body phrasing are both given (+25% as a ratio). The two-tangent loss model is stated, and
   ledger A4 notes the body phrasing.
9. **Gas.** The report says 39 of 40 nodes, with none in Croatia (a single-node country; cause not traced).
10. **Licence logs and reproducibility.** No change; logs stay untracked and out of archives.
11. **Quotations.** Two quotations of paper text in report.md and plausibility.md were paraphrased.

Re-run `python3 -I research-lab/tools/overclaim_check.py RUN_DIR --verify` and
`python3 -I research-lab/tools/attribution.py check RUN_DIR`. Spot-check the new report numbers against
`results/tables/exploratory.json` and `claims.csv`, and read plain terms (297 words) for accuracy.

Write review/confirmation.md:
- a verdict (confirmed: publish / publish after the listed edits / not confirmed);
- for each finding, fixed or not;
- any new problem, with severity and fix.
