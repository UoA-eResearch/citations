You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/energy-movement-hydro-inflow-stationarity-backtest/ (read-only except your
output in review/).

**The question.** New Zealand's electricity risk curves model inflow uncertainty from historical inflow records
(SOSFIP 2026, clause 6.1(c)). Would a trend-aware ensemble have forecast the low quantiles of 52-week national hydro
inflow energy better than an ensemble that counts every past year equally? The study ran a rolling-origin backtest.
- **Data:** Electricity Authority HMD release 20251231, daily natural inflows for nine controlled lakes, 1931-2025.
  Each is converted to energy with the lake's scheme specific energy (today's configuration).
- **Origins:** 2,548 (52 a year, 1976-2024). Members are every prior year from 1932, at the same calendar window.
- **Ensembles:**
  - E0, equal weight;
  - E1, the last 40 years;
  - E2, members shifted by the Theil-Sen slope of that origin's own members on year.
- **Statistic:** type-7 quantiles; pinball loss; R = 1 − ΣL(E2)/ΣL(E0).
- **Inference:** circular block bootstrap of 3 origin years.

H2 compares the South Island May-September share of annual energy inflow, 1981-2025 against 1932-1976.

**Reported.** H1 Refuted (fragile), H3 Refuted (fragile), H2 Supported.
- H1 (τ = 0.10): R −0.0409 (95% CI −0.1511 to +0.0464).
- H3 (τ = 0.04): R −0.0621 (−0.1885 to +0.0332).
- Both become Inconclusive when the intervals are widened ×1.38, the D2 calibration sensitivity check.
- H2: Δ +3.40 points (+1.00 to +5.89), 31.0% → 34.4%.
- E2 wins in 35 of 49 origin years, but three dry years outweigh the rest.
- On synthetic histories, the bootstrap covers the population R in 88.5% of cases (D2).

**What to read:**
- plan.md: committed and pushed as cd017ab before any data were downloaded. Check this in git.
- deviations.md:
  - D1 and D2 are claimed to come before the real backtest;
  - D3 is labelled post-result.

  Check the commit order: plan cd017ab → code f3b348c → D2 rule 57ed2c0 → D2 outcome and the widening 409b342 → then
  `results/tables/backtest_results.json` first created. The backtest outputs are not yet committed: check their file
  mtimes against those commits' times.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md (and
  overclaim_check_first_pass.md).
- results/tables/: backtest_results.json, backtest_origins.csv, verdicts.json, h2_shares.csv, lake_trends.csv,
  year_loss_differences.csv, exploratory_winter.json, synthetic_check.csv, synthetic_blocks.csv, coverage.json,
  specific_energy.csv.
- results/g3_traces.txt, results/g3_checks.txt.
- code/: fetch.py, build_series.py, bt_lib.py, backtest.py, synthetic_check.py, synthetic_blocks.py,
  exploratory_winter.py, g3_traces.py, g3_checks.py, year_losses.py, figures.py.
- Data in data/ (git-ignored):
  - raw HMD files in data/raw/, with hashes in results/raw_sha256.txt;
  - energy_daily.csv and quality_daily.csv;
  - data/report2.txt, a pdftotext of HMD Report 2;
  - data/external/sosfip2026.txt.

**Environment.** `venv/bin/python -I` (numpy, matplotlib) and system `python3 -I` (standard library only).
- Do not pip install. Do not read ~/.config.
- Do not re-download data, except one single request if you must check a source.
- The lab never contacts the Electricity Authority, Transpower or researchers.

Check at least:
1. **Series and energy.**
   - Are the nine series the right ones?
   - Are they non-overlapping (Report 2's site table, D1)? Look especially at Wānaka (an outflow), Manapōuri
     against Te Anau, Pūkaki against Tekapo, and Ōhau.
   - Is the specific-energy choice (latest row) sound?
   - Independently recompute a few days of national energy from the raw CSVs.
2. **Leakage.** Do any member windows, slopes or quantiles use data from on or after the origin? Check the
   month-day grid, leap years and the last origins, whose outcome windows end in December 2025.
3. **Estimator as coded against plan.md.** Check:
   - the E2 shift (sign, and Y − y);
   - Theil-Sen over all pairs;
   - the type-7 quantile, the pinball loss and CRPS;
   - the bootstrap (circular, blocks of whole origin years);
   - the H2 period bootstrap;
   - the Diebold-Mariano lag.

   Re-implement the primary R yourself. Do not reuse the study's functions.
4. **Calibration (D2).**
   - Is the synthetic design a fair test (whole-year resampling)?
   - Is "covers population R" the right target?
   - Was the block-length rule fixed before its result?
   - Is the ×1.38 widening a sensible, pre-result sensitivity check, or should the headline verdict be
     Inconclusive rather than "Refuted (fragile)"? Give a reasoned recommendation.
5. **H2.** Could reconstruction of the early record (code 320 throughout) or the choice of calendar year produce
   the shift? Is the claim "every South Island lake" supported by lake_trends.csv?
6. **Report.**
   - Check every number against the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement. Look especially at any implied claim
     that trend-aware methods cannot help, and at the security-of-supply interpretation of the seasonal shift.
   - Check that the exploratory D3 result is labelled everywhere it appears.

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
> Report any gate that is missing or hollow as a finding. G4 and G7 do not apply (no labelled data); say so if you
> agree.

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
