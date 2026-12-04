You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/extra-open-energy-system-modeling-specification-curve-pypsa-conclusions/
(read-only except your output in review/).

**The question.** Do five published conclusions of PyPSA-Eur studies hold in today's PyPSA-Eur (v2026.09.0, 40 nodes,
electricity only, greenfield except hydro and today's grid) across 30 cells: 10 weather years × 3 technology-cost
years? Each claim is tested at its paper's CO2 level with 15 runs per cell (450 Gurobi solves), using a per-cell rule
(at least half the published magnitude, or the paper's threshold). A claim is Robust if it holds in ≥80% of cells,
Fragile at 20-80% and Not reproduced below 20%. H1 (conclusions survive) is Supported if ≥4 of 5 are Robust and
Refuted if ≤2 are.

**Reported:** H1 Refuted (2 Robust).
- **Robust:**
  - C1 (Brown et al. 2018): autarky +15.8% median, holds in 26/30;
  - C4 (Neumann et al. 2022): lossless overstates expansion by 60.0% median, 30/30.
- **Not reproduced:**
  - C6 (Neumann 2021): autarky at zero emissions +27.7%, against a threshold of 40%;
  - C3 (Frysztacki et al. 2021): +50% grid saves 1.8%, against 8%; expected small at 40 nodes;
  - C2 (Neumann & Brown 2020): the near-optimal minima of hydrogen storage and grid expansion are zero in 26/30 and
    30/30 cells.
- **Exploratory (post hoc, D5):** excluding the capex of existing hydro and today's grid makes C6 Robust (24/30), so
  H1 would be Inconclusive. The report argues the preregistered basis matches the C6 paper's code (ledger A12).

**What to read:**
- plan.md (commit 7ad0b4e) and code/analyse.py (b0aa050), both committed before the first solve. Check in git
  against results/grid_log.jsonl.
- deviations.md (D1-D5), report.md, results/plausibility.md, results/attribution_ledger.csv,
  review/overclaim_check.md.
- results/tables/: runs.csv, claims.csv, summary.json, coverage.json, exploratory.json, exploratory_cost_basis.csv.
- results/g3_traces.txt and results/g3_mechanics_all_cells.txt.
- code/: make_configs.py, specvariant.py (the variant hook: CO2 cap, autarky, volume limits, lossless, MGA budget and
  objective), run_grid.py, analyse.py, exploratory.py, g3_traces.py, plausibility_checks.py, coverage_stages.py,
  figures.py.
- configs/ (450 run configs) and code/setup/patches/.
- **Model and networks:**
  - PyPSA-Eur is at /mnt/work/pypsa/pypsa-eur-v2026.09.0 (scripts, config).
  - Solved networks: /mnt/work/pypsa/pypsa-eur-v2026.09.0/results/w<weather year>-<run>/networks/solved_<cost year>.nc.
  - The first 2013/2030 solves, discarded under D1, are in /mnt/work/pypsa/discarded_D1/.
  - Paper texts (arXiv versions) are in data/attribution_quotes/ (git-ignored; never quote them into committed files).

**Environment.**
- Python with PyPSA: /mnt/work/pypsa/pypsa-eur-v2026.09.0/.pixi/envs/default/bin/python. Loading a network takes a
  few seconds.
- Do not pip install. Do not run any new optimisation: the Gurobi licence is the owner's, and the preregistered
  stopping time forbids new solves after 2026-12-06 12:00 NZDT.
- Keep to one or two Python processes at a time. Do not read ~/.config or ~/gurobi.lic.
- Put supporting scripts in review/reviewer_checks/. Re-implement checks independently rather than importing the
  study's functions.

Check at least:
1. **Specification against the plan.**
   - Do the configs and specvariant.py implement each run as plan.md describes:
     - the 95% cap of 74.35 Mt (D1);
     - autarky (no cross-border flow or expansion; domestic DC links kept);
     - volume limits;
     - lossless;
     - the MGA budget ((1 + slack) × the least-cost capex + opex);
     - MGA objectives that minimise exactly the quantity that is later measured (wind = all onshore and offshore
       generators; hydrogen and batteries = Store energy; grid = expansion volume over today's)?
   - Greenfield: only hydro plants exist, plus gas at every node after D1.
2. **Statistics against the plan.**
   - Total system cost (PyPSA statistics capex + opex, existing assets included).
   - The autarky subtraction of cross-border line and link capex. Is it right given how autarky is imposed (lines kept
     at today's capacity with zero flow?)
   - Expansion volume (s_nom_min / p_nom_min as today's).
   - The essential / not-essential rule with minima of 1e-17.
   - Verdict thresholds and H1 as coded.
3. **Are the zero minima real?** Hydrogen at zero within 10% of least cost, and grid expansion at zero. One cell
   (2023/2050) was traced; check at least one other independently.
   - Look for a loophole: load shedding, a gas or CO2 leak, hydrogen stored in another component, a budget that is
     looser than intended.
   - Check whether the MGA budget's reference cost is the same cell's e100-vopt total, computed the same way.
4. **Deviations.** Were D1-D4 made before any claim statistic, as stated (git timestamps, grid_log)? Did D1 bring the
   implementation in line with the plan or change the design? Is D5's post hoc cost-basis analysis labelled
   adequately, and does it belong in the verdict block?
5. **Verdict framing.**
   - H1 counts Robust claims, but the three failures are uniform across all 30 cells. They are not fragile to
     weather or cost year; they fail outright in this configuration. Is "Refuted" a fair reading of "conclusions
     survive variation in weather year and cost year", and does the report make the distinction clearly enough?
   - The lead's scouted hypothesis was phrased the other way round; check the report handles this honestly.
   - Is the resolution caveat (40 nodes against 100-256 in the papers) given the right weight for C3, C6 and C2?
   - The cost-basis sensitivity: the report says the C6 paper's code uses full-capacity costs (ledger A12). Check that
     claim against the code at the cited commit, and whether it fairly represents the paper's Figure 4.
6. **Numbers.** Every number in report.md against the tables. Check the G3 hand traces are independent of
   analyse.py. Check "weather and cost year rarely change a verdict" and the cost-year trend statements.
7. **Plain terms.** Check the title, verdict block and "In plain terms" for accuracy and fairness to the original
   authors.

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
> Report any gate that is missing or hollow as a finding. (G4 and G7: no labelled or classified data in this study;
> say whether you agree they do not apply.)

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
