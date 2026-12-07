You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time. State your model on the first line of review/review.md.

Study: /mnt/citations/research-lab/runs/energy-movement-edb-peak-forecast-calibration/ (read-only except your output
in review/).

**The question.** Do New Zealand's 29 electricity distributors over-forecast peak demand in their asset management
plans (AMPs)? The forecasts are checked against the peaks the same distributors later disclosed, for whole networks
and for zone substations, using plans of 2013-2021 and five-year horizons.

**Data and definitions.** The source is the Commerce Commission consolidated EDB information disclosure parquet,
release 2026-09-01.
- **Network.**
  - Forecast: 12c(ii) "Maximum coincident system demand" for vintage v, horizon h = fcast_yr − disc_yr.
  - Realised: 9e(ii), same description, `network = 'All'`, for disclosure year v + h.
- **Substation.**
  - Forecast: 12b(i) utilisation +5 × firm capacity +5 in vintage v.
  - Realised: "Current Peak Load" ("Current peak load" for 2025-26) in vintage v + 5, at the same substation,
    matched by normalised name (exact, then rapidfuzz token_set_ratio ≥ 90, one-to-one within the EDB).
- **Statistic.** r = ln(forecast ÷ realised), as a pooled median. CIs come from an EDB-clustered percentile bootstrap
  (2,000 resamples, seed 20261205).
- **Exclusions:** |r| > ln 3; firm capacity +5 = 0 or missing; non-positive values.

**Reported.** H1 Refuted, H2 Refuted, H3 Supported.
- **H1** (h = 5, bar ln 1.05 = 0.0488): median 0.0256 (0.0104 to 0.0397), 256 pairs, 29 EDBs.
- **H2** (bar ln 1.08 = 0.0770): 0.0600 (0.0429 to 0.0727), 4,321 pairs, 28 EDBs; match rate 96.6%.
- **H3** (bar 0.05): constrained minus unconstrained median = 0.0519 (0.0301 to 0.0704). There are 793 constrained
  and 3,521 unconstrained pairs.

Exploratory (D3, after results):
- the H3 gap tracks forecast utilisation (E3) and shrinks in the S6/S7 subsets (E2);
- plans of 2022-2025 over-forecast more at h = 1-4 (E4);
- for the same target years 2025-26, plans of 2022-2024 over-forecast by 7-10%, against 1-3% for 2020-21 plans
  (E7).

**What to read:**
- plan.md, committed as 643e4e2c before any demand value was read, and SCOPING.md.
- deviations.md: D1 precedes the results; D2.1 precedes them; D2.2-D2.4 and D3 follow them. D4 is a pre-review wording
  pass: G5 extended to Key results and the scope section (96 rows); S2, the excluded-substation count and the H3
  scope heading were corrected. Check that pass too.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: analysis.json, explore_checks.json, report_numbers.json, coverage.json, coverage_build.json,
  hand_traces.json, synthetic_checks.json, fuzzy_matches.csv, edb_centroids.json, prospective_frozen.csv,
  prospective_seal.json.
- code/: lib.py, build_pairs.py, weather.py, analyse.py, synthetic_checks.py, gates.py, explore_checks.py,
  figures.py, numbers.py.
- Data in data/ (git-ignored):
  - raw/EDB_ID_Full.parquet, raw/zone_substations_2026.gpkg;
  - raw/ID_Determination_2021-12-09.pdf and raw/ID_Determination_2026-08-13.pdf;
  - network_pairs.csv, substation_pairs.csv, hdd.csv.
- Determination quotes are in data/attribution_quotes/.

**Git.** Read-only git is fine. Verify the order of work:
- plan (643e4e2c);
- then code, synthetic check, G3 ranges and D1 (57b2e323), before any demand value was printed.

After 57b2e323, build_pairs.py should differ only by the `AS` alias fix (D2.1).

**Environment.**
- Use `venv/bin/python -I` (numpy, pandas, pyarrow, duckdb, rapidfuzz, pyproj, matplotlib) or system `python3 -I`.
- Do not pip install. Do not read ~/.config.
- Never contact the Commerce Commission, any distributor, Transpower or anyone else.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).

Check at least:
1. **Year alignment.** This is the crux. Is a 12c forecast for fcast_yr y correctly compared with 9e for disc_yr y?
   - Use the determinations: the 2026 consolidation's definition of "Current year" for prospective disclosures, and
     the 12c and 9e schedule layouts.
   - Is the h = 0 result (median r exactly 0) evidence for the alignment, or could an off-by-one alignment also
     produce it?
   - Do the same for 12b: is the +5 utilisation forecast in vintage v aimed at the peak reported as "Current Peak
     Load" in vintage v + 5?
2. **Independent recomputation.** Rebuild the H1 and H2 pairs from the raw parquet with your own code, without
   reusing lib.py or build_pairs.py, and recompute the three statistics and the cluster bootstrap.
   - Check the duplicate-row handling for 9e (sub-networks) and for 12b.
   - Check the utilisation > 3 percent rule.
   - Check the |r| > ln 3 rule, and whether the substation pair counts reconcile with coverage.json.
3. **Substation matching.** Judge a sample of fuzzy matches in fuzzy_matches.csv, at least 40, and say how many are
   wrong. Also check:
   - whether exact matches on generic names could pair different substations;
   - whether the 1,832 firm-capacity exclusions bias H2 or H3.
4. **The utilisation +5 denominator.** Is utilisation +5 relative to firm capacity +5, or to current firm capacity?
   Check the 2021 definition, the 12b template and S6. Does the answer change H2?
5. **The 2025-26 "Current peak load".** It is defined as the peak load "forecasted for the current year". Is
   scoring against it acceptable? E1 drops it. Should the confirmatory H2 have excluded it?
6. **H3 interpretation.** Is calling the gap "mostly mechanical, or at least cannot be told apart from mechanics" fair,
   given E2 and E3? Is H3 "Supported" applied as preregistered (diff 0.0519 against a 0.05 bar)? Is the report candid
   about how close that is?
7. **The exploratory recent-plan finding (E4, E7).**
   - Is it computed correctly, and are its caveats adequate (few target years, few pairs at h = 3-4)?
   - Does the title give it too much weight?
8. **Report.**
   - Check every number against report_numbers.json and analysis.json.
   - Check that "In plain terms" is accurate and the verdict bullets match the preregistered rules.
   - Check the Buller 2026 value.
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
> Report any gate that is missing or hollow as a finding. G7 does not apply: there is no labelled sample. For G4, the
> fuzzy-match list is the only validation-like step: your item 3 judgement is its audit.

Write review/review.md. Its first line is: "Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent,
<NZ date and time>." Then a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
