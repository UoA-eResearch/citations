You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/energy-movement-methanex-gas-circuit-breaker/ (read-only except your output
in review/).

**The question.** How much gas did Methanex (Motunui + Waitara Valley) release in dry periods from 2018 to 2025, and
in the winter of 2024? How much of it did gas-fired power stations take up? The comparison is 7 PJ, the driest-year
LNG need in Concept Consulting's most stressed 2028 scenario for MBIE.

**Data and definitions.**
- **The panel.** The Gas Industry Co daily workbook (`Prod_Cons`, TJ/day, 2018-01-01 to 2026-12-03) gives:
  - M = Methanex;
  - G = Huntly + TCC + Stratford peaker + Junction Road + Te Rapa;
  - F = ten field columns.
- **Storage.** National storage S(t) is seven lakes' HMD active storage (Mm³) times each lake's median GWh/Mm³ ratio
  from the HMD derived scheme-capacity file.
- **Episodes.** An episode is at least 21 consecutive days with S below its date-wise 2000-2025 10th percentile
  (±7-day pooling), with episodes merged across gaps of fewer than 7 days.
- **Release.** R = Σ(baseline − M), where the baseline is the median M over the 90 days before the window.
- **Pass-through.** β = −b from OLS of ΔG on ΔM, ΔF and day-of-week dummies. CIs come from a week-block bootstrap
  (2,000 resamples, seed 20261205).

**Reported.** H1 Refuted, H2 Supported, H3 Refuted.
- **H1** (1 Jul - 31 Oct 2024):
  - R = 6.61 PJ against the 7 PJ bar, with a baseline of 78.0 TJ/day;
  - β = 0.67 (−0.79 to 1.15);
  - S1 alternative baselines give 3.8, 11.1 and 12.8 PJ.
- **H2.** Episodes: 2018-01 (no baseline, D2), 2018-10 (1.13 PJ), 2020-08 (1.09), 2021-02 (2.83) and 2024-07
  (1.90, which overlaps H1 and so is excluded from H2).
- **H3.** Pooled β = 0.26 (0.09 to 0.46).
- **Mass balance** (S6, Jul-Oct 2024 against the prior 90 days): M −54.8, G +4.9, F −20.4, residual +29.5 TJ/day.
- **S2.** The ratio around 13 Aug 2024 is 0.25 (−0.24 to 0.74). S4 (May-Jun 2026) is 3.60 PJ, descriptive.

**What to read:**
- plan.md, committed as 1cddfff3 before any value was read, and SCOPING.md.
- deviations.md: D1 and D2 are claimed to precede the results they touch; D3 follows them. D4 is a pre-review
  wording pass: G5 was extended to Key results and the scope section (107 rows), and two factual errors and one
  unsupported heading were corrected. Check that pass too.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: analysis.json (and analysis_v1.json), episodes.json, coverage*.json, panel_checks.json,
  specific_energy.json, hand_traces.json, synthetic_checks.json, explore_checks.json, windows.csv.
- code/: lib.py, build_panel.py, storage.py, analyse.py, synthetic_checks.py, gates.py, explore_checks.py,
  figures.py.
- Data in data/ (git-ignored): raw/ProductionConsumption.xlsx, raw/hmd/*.csv, panel.csv, storage_daily.csv.
- Source quotes are in data/attribution_quotes/. They include local PDFs of the Electricity Authority's Review of
  winter 2024 and of MBIE document 32086.

**Git.** Read-only git is fine. Verify the order of work:
- plan (1cddfff3);
- code, synthetic check and G3 ranges (766bc85c);
- panel and storage built, with the D2 rule (56564ebc);
- only then analyse.py.

Check that analyse.py changed after 56564ebc only by the bool() cast (D3).

**Environment.**
- Use `venv/bin/python -I` (numpy, pandas, openpyxl, matplotlib) or system `python3 -I`.
- Do not pip install. Do not read ~/.config.
- Never contact Gas Industry Co, the Electricity Authority, MBIE, Methanex or anyone else.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).

Check at least:
1. **Panel.** Re-read a few days from the raw xlsx independently, and check the column sets for M, G and F against
   plan.md. Is any power station or field missing from G or F that the workbook has? Are any zero runs likely to be
   missing data rather than true zeros, and would that move R or β?
2. **Storage and episodes.** Re-derive the specific-energy ratios, S(t), the date-wise 10th percentile and the
   episodes independently. Do the episode dates hold? Does the 2018-01 left edge, or the D2 rule, matter? Is the
   seven-lake construction a reasonable stand-in for national controlled storage?
3. **H1-H3 recomputation.** Recompute R and β for H1, H2's episodes and H3's pooled fit, with your own code. Check:
   - the week-block bootstrap, including how it resamples within episodes for H3;
   - the first-difference construction at window edges;
   - each verdict against its preregistered rule, including whether H1's "Refuted" (R < 7) is applied as written.
4. **Interpretation.** Is the claim that H1's pass-through CI is wide because four days carry 93% of ΔM variation
   right? Does the regression in first differences answer the question the hypothesis poses ("75% of the daily
   reduction reappeared on the same days")? Are Table 2's mass-balance numbers right, and is "the rest went to
   other users, gas storage or pipeline stock" a fair reading of the residual?
5. **D1 and the baseline.**
   - The plan predicted that the volume arm would fail, about 4 PJ. D1 withdrew that before any value was read,
     because the EA review does not date the move to one train. Check the EA text (paragraphs 4.7 and 9.8).
   - Is the report candid enough that "Refuted" turns on the preregistered baseline (6.61 against alternatives of
     3.8, 11.1 and 12.8)?
6. **Report.**
   - Check every number against the tables.
   - Check that the title, verdict bullets and "In plain terms" are accurate.
   - Check the 7 PJ framing: a draft slide-pack scenario, not a target.
   - Check the 2025-2026 idle-spell paragraph (read after the results, D3).
   - Spot-check the G6 claims against the quote files and PDFs.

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
> Report any gate that is missing or hollow as a finding. G4 and G7 do not apply here: there is no classifier and no
> labelled sample. The synthetic check stands in for G4.

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
