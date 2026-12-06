You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/future-health-waitlist-validation-sweeps/ (read-only except your output in
review/).

**The question.** New Zealand's first specialist assessment (FSA) health target improved from 61.5% (June 2024) to
66.1% (June 2026) waiting under four months. Health NZ also ran "waitlist validation" (contacting long-waiters and
removing those who no longer need care). Did the improvement come in abrupt one-month drops in district × specialty
long-waiter counts, as clean-up sweeps would leave? Frame: interpretation of a target, not an allegation against any
district.

**Data and definitions.**
- **Source.** Health NZ waitlist detailed data extract, Q4 2025/26 vintage (FSA Waitlist sheet: month-end ×
  district × specialty, U = waiting under 120 days, T = total; "<5" masked). Four earlier vintages for S5 only.
- **Long-waiter count.** L = T − U.
- **Detector (D1, decided on synthetic data before any count was tabulated).** r(t) = ln((L(t)+1)/(L(t−1)+1)); e(t) =
  r(t) − median of r over t±6 excluding t (at least 6 defined). A month is flagged if L(t−1) ≥ 20, e < ln 0.85, and e
  is below the cell's 1st percentile of baseline e (Feb 2015-Dec 2023, excluding Mar 2020-Dec 2021).
- **Netted share (D1).** A_net = A × max(0, 1 − r_base/r_win), where A = flagged drop volume / national fall F, and
  r_base is the leave-one-year-out baseline flag rate.
- **Uncertainty.** District-cluster percentile bootstrap (20 districts, 2,000 resamples, seed 20261205).

**Reported.** H1 Refuted, H2 Refuted, H3 Inconclusive.
- **H1a:** A_net 0.00 (0.00 to 0.00); raw A 0.30 (0.15 to 2.94).
- **H1b:** rate ratio 0.31 (0.19 to 0.49); window 50 of 4,978 (1.0%) against baseline 186 of 5,781 (3.2%).
- **H2:** 0 of 4 named South Island districts flagged in Dec 2025 or Jan 2026; Southern not flagged.
- **H3:** W 0.43 (0.21 to 1.00), 19 drops tested.

Exploratory (D3, after the results):
- the confirmatory detector catches only 1.5-7.8% of simulated 20-60% removals in the real series;
- a "15% rule alone" detector catches 72-99%, and gives 20.3% of window cell-months against 24.1% in 2022-2023
  (ratio 0.84, 0.74 to 0.95);
- the national count fell from a January or February peak to June in 2025 and 2026, unlike 2022-2024;
- South Canterbury's FSA long-waiter total fell from 309 to 66 in June 2026.

**What to read:**
- plan.md (committed e4be95e3 before any FSA count was tabulated) and SCOPING.md.
- deviations.md: D1 precedes the results; D2-D4 follow them. D5 is a pre-review wording pass: G5 extended to the
  scope section (87 rows); two sentences corrected (2022-2024 Jan-Jun falls; H2 'not falling at all'). Check it too.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: analysis.json, explore_checks.json, report_numbers.json, synthetic_checks.json, coverage.json,
  coverage_build.json, hand_traces.json, rates_by_period.csv, threshold_summary.json, flags_window.csv,
  h3_conversion.csv, monthly_national.csv.
- code/: lib.py, synthetic_checks.py, analyse.py, gates.py, explore_checks.py, figures.py, report_numbers.py.
- Data in data/ (git-ignored): data/raw/*.xlsx (five vintages; hashes in results/raw_sha256.txt), and the source
  documents in data/attribution_quotes/.

**Git.** Read-only git is fine. Verify the order of work:
- plan (e4be95e3);
- then lib.py, synthetic_checks.py, analyse.py, D1 and G3 ranges (d7dc48c7), before analyse.py ran on the real data.

After d7dc48c7, analyse.py should differ only by the S8_2016_2019 addition (D4), and lib.py only by the vintage label (D2).

**Environment.**
- Use `venv/bin/python -I` (numpy, pandas, openpyxl, matplotlib) or system `python3 -I`.
- Do not pip install. Do not read ~/.config.
- Never contact Health NZ, any district or anyone else.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).
- In your scripts, put `sys.path.insert(0, code_dir)` only AFTER importing numpy/pandas, or avoid importing from
  code/ at all (a `numbers.py` once shadowed the standard library there; it is now `report_numbers.py`).

Check at least:
1. **Was D1 legitimate?** The detector and the H1a statistic were changed after preregistration but before any real
   count was tabulated, on the strength of a synthetic check.
   - Is the synthetic check's evidence for the change sound (code/synthetic_checks.py)?
   - Is the netted share a fair stand-in for the plan's share, or does it make H1a's refutation nearly automatic?
     Netting turns any non-excess of flags into zero.
   - Would the plan's original detector (S9: ratio 1.33, 1.04 to 1.69) have changed the verdicts? Is the report
     candid about that?
2. **Power.** The confirmatory detector is nearly blind in the real data (injection recall ≤ 7.8%). Given that, are
   "Refuted" verdicts for H1a, H1b and H2 justified, or should any be Inconclusive?
   - Does the post-result 15%-rule check (V3) carry the weight the report puts on it? Is its comparison period
     (2022-2023) a fair baseline?
   - What does the 15% rule's own power imply about how large an excess of sweeps the data could hide?
3. **Independent recomputation.** Rebuild L from the raw xlsx with your own code, without reusing lib.py.
   - Recompute the window and baseline flag counts for the confirmatory detector and the 15% rule.
   - Recompute F, and the H2 district e values for Dec 2025 and Jan 2026.
   - Check the masking rules ("<5"), the clip at zero for imputed rows, and the window boundaries (D over Jul 2024-Jun
     2026).
4. **H2.**
   - Is "the counts themselves did not fall" correct for all four named districts?
   - Is the test aimed at the right list? The project covers both FSA and treatment lists.
   - Is the timing right? The project was announced 27 Nov 2025 and was expected to take about a month.
5. **H3.**
   - Is the FSA→elective mapping (plan.md section 3) sensible?
   - Is the placebo comparison (0.67 for unflagged falls) correctly computed and fairly described?
6. **Exploratory claims.** Check:
   - the January-to-June pattern and the flagged-volume shares (827 of 11,591; 629 of 13,741);
   - the South Canterbury June 2026 description, which must be neutral and not an attribution;
   - whether any exploratory finding is given more weight than it can bear.
7. **Report.**
   - Check every number against report_numbers.json, analysis.json and explore_checks.json.
   - Check that "In plain terms" is accurate and the verdict bullets match the preregistered rules.
   - Check the framing avoids blaming districts.
   - Spot-check the G6 claims against the source copies in data/attribution_quotes/.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding. G7 does not apply: there is no labelled sample. For G4, the
> synthetic check and the injection-recall test are the error audits of the detector.

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
