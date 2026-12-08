You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/energy-movement-rooftop-solar-equity-cost-shift/ (read-only except your
output in review/).

**The questions.**
- **H1.** Is residential rooftop solar per household at least twice as common in the least deprived NZDep2023 quintile
  as in the most deprived?
  - Data: the EA's solar-by-street file, snapshot of 2026-12-05.
  - Model: NB2 count model, unit's solar count ~ NZDep quintile + TA fixed effects + urban-rural class, offset log
    households.
  - Rule: Supported if RR(Q1/Q5) ≥ 2.0 and the 95% CI lower bound is above 1.5; Refuted if the upper bound is below
    2.0. The verdict is fragile if the lower, upper or calibrated suppression treatment gives a different verdict.
- **H2.** Is the network revenue avoided by self-consumed residential solar under $10 a year per non-solar
  residential connection in at least 25 of 29 EDBs?
  - Formula: AR_e = s × r_e × K_e × Y_e, and C_e = AR_e / (N_e − S_e).
  - Inputs: DY2025 Schedule 8 rates, EA region-file capacity, PVGIS-ERA5 yields.
  - Rule: Supported if at least 25 at s = 0.40 and 0.60; Refuted if fewer than 25 at s = 0.40 and 0.25.

**Reported.**
- **H1 Supported, not fragile:** RR 2.41 (TA cluster bootstrap 2.08 to 3.02; 1,880 harmonised units). Lower 2.88,
  calibrated 2.53, upper 2.19.
- **H2 Refuted:** 12 of 29 EDBs under $10 at s = 0.40 and 19 at 0.25. National C is $10.10 and AR $19.8 million.
- **Secondaries:**
  - S4: RR falls to 1.34 with owned and separate-house shares.
  - S7: DY2022 / DY2025 AR ratio 0.90.
  - S8: net −$9.62 (Q1) to +$1.60 (Q5) a household.
  - S9: $222 per solar ICP.
- **D6 (post-result):** Westpower's 40.5 kW per residential installation; capping it would not change H2.

**What to read:**
- SCOPING.md and plan.md (committed 1cd88c9c before any deciding join; check in git).
- deviations.md: D1-D3 are claimed before any deciding data, D4-D5 after the deciding build but before any H1/H2
  statistic, and D6 after the result. D7 is a pre-review wording pass: G5 had covered only the title and plain terms; it now
  covers Verdict, Abstract and the scope section (83 rows), and one G3 sentence was corrected. Check it too.
  - Commit order: plan 1cd88c9c → build and D1/D2 c1feec58 → code and G3 ranges 2691bc59 → synthetic and D3
    e1c9b16f → D4 712ff2a6 → D5 2a06b716.
  - Results, report and ledger are uncommitted at review time. Check file mtimes against 2a06b716 (09:27 NZDT).
  - In particular, check that D4 (harmonised units) and D5 (energy share on group totals; Tasman split) could not
    have been steered by any H1 or H2 number. D5 says no r_e, C_e or count had been printed. Is that credible from
    the code and the `data/edb_v1_before_D5.csv` timestamp and contents?
- report.md and report.html, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/summary.json and results/tables/: h1_rr.csv, s11_edb_table.csv, edb.csv, s3_decile_rr.csv,
  s8_incidence.csv, solar_sa2.csv, sa2_covariates_units.csv, sa2_unit_concordance.csv, coverage.json,
  build_summary.json, synthetic_summary.json, synthetic_wald.csv, synthetic_bootstrap.csv (if present).
- code/: fetch.py, build.py, model.py, analyse.py, synthetic_check.py, pvgis.py. Logs are in logs/.
- Raw data (git-ignored): data/raw/ (manifest.tsv with SHA-256), including snapshots/, comcom/ (the Schedule 8
  parquet), census/, nzdep/, sa2/ and pvgis/.

**Environment.** Use `venv/bin/python -I` (pandas, numpy, statsmodels, geopandas, shapely, matplotlib) and system
`python3 -I`.
- Do not install anything, and do not read ~/.config.
- Do not re-download data, and contact no one.
- The bootstrap is expensive; for any refit use B ≤ 199.
- Never unpickle anything.

Check at least:
1. **H1 from raw.**
   - Rebuild unit counts for a handful of units from the street file, including a multi-SA2 unit.
   - Refit the primary NB2 yourself, without importing model.py.
   - Is the D4 harmonisation (5% overlap, connected components, population-weighted NZDep score) sound? Could the
     unit definition or the deprivation assignment of merged units bias the RR?
   - The bootstrap's own coverage of a true RR of 2.0 under the midpoint was 0.77 (100 replicates), with every miss below 2.0.
     Does that, or the −6% suppression bias, threaten "Supported"?
2. **H2 inputs.**
   - Recompute r_e for at least three EDBs from the parquet (one with discount rows, Electra, and one D5b Tasman EDB),
     without importing build.py.
   - Is the D5a energy share applied to group totals a fair reading of "variable line-charge rate"?
   - Is the residential-group classifier right for odd labels?
   - Do the K_e mapping of 39 network reporting regions to 29 EDBs and the Tasman split hold up?
   - Is Westpower's 40.5 kW per installation handled honestly (D6)? Are there other EDBs where the EA's "Res"
     segment looks contaminated?
3. **Inference and framing.**
   - Is "Refuted" for H2 robust, given that s is assumed? Is "not fragile" right?
   - Are S8's even re-spread and the household/ICP mismatch stated strongly enough?
   - Is the "transfer, not net cost" caveat adequate?
   - S4 overlaps NZDep (NZDep includes a tenure item). Is the S4 wording descriptive enough?
   - Is the S9 comparison with Concept Consulting fair?
4. **Report.**
   - Check every number against summary.json and the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement.
   - Check the framing toward deprived communities: no stigma, and no household-level claim.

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
> Report any gate that is missing or hollow as a finding. This study has no labelled sample or validation metric, so
> G4 and G7 should be marked not applicable, if you agree.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
