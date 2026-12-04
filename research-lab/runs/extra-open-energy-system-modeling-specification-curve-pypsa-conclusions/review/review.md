# Independent review: PyPSA-Eur specification curve (H1 Refuted, 2 of 5 Robust)

Reviewer: Fable 5.2, fresh context, 2026-12-05 (NZDT). No optimisation was run. Supporting scripts and their outputs
are in `review/reviewer_checks/`.

## Verdict: publish with edits

The preregistered numbers are right. I recomputed every statistic in the report from `runs.csv` with separate code
and found no mismatch. The implementation matches the plan, and I found no loophole behind the zero minima in a second
cell. The H1 label follows mechanically from the preregistered rule.

The edits are about what the label is allowed to mean, and one factual claim in the verdict block that is partly
wrong (finding 1). None changes a preregistered verdict. Findings 1-4 should be fixed before publication; 5-11 are
minor.

## Findings

### 1. Major: the claim that the preregistered cost basis "matches the paper's code" is only half right (ledger A12, verdict block, G5 row 28)

**Evidence.**
- The formula matches. `cost_by_country` and the imported `aggregate_costs` (PyPSA-Eur `scripts/_helpers.py`, called
  at `notebooks/plotting.py` line 228 for the total-cost plot) both cost every asset at full optimal capacity.
- The inputs do not match. The repository pins PyPSA-Eur at commit `ae092f0` (v0.1.0). There,
  `scripts/add_electricity.py` lines 424-425 give reservoir hydro a capital cost of zero unless the config sets
  `hydro_capital_cost`. The repository's `config.pypsaeur.yaml` (hydro block, lines 164-170) does not set it. So the
  C6 paper's totals carry no reservoir capex. Today's model always charges it (`add_electricity.py` line 881):
  EUR 24.1 bn a year of the EUR 56.3 bn "existing hydro" (pumped hydro 13.6, run-of-river 18.6).
- A12 also says `cost_by_country` is "the only cost computation in that repository's code". That is false:
  `aggregate_costs` is used in the same file.
- For C1, Brown et al. 2018 treat all hydro as fully amortised (arXiv text, footnote to the cost table;
  `data/attribution_quotes/brown2018.raw.txt` line 615). Their 179 and 228 exclude hydro capex, so the paper's own
  basis for C1 is the report's "existing hydro excluded" row, not the preregistered one.

**What it does to the numbers** (`reviewer_checks/cost_basis_check.py`, output in `cost_basis_check.txt`):

| basis | C1 median | C1 holds | C6 median | C6 holds |
|---|---|---|---|---|
| preregistered | 15.8% | 26 of 30 | 27.7% | 0 of 30 |
| reservoir hydro capex out (the C6 paper's configuration) | 17.6% | 29 of 30 | 30.4% (range 24.6-37.8%) | 0 of 30 |
| all hydro capex out (Brown et al.'s basis) | 20.9% | 30 of 30 | 34.9% | 8 of 30 |

C6 stays Not reproduced on its paper's own basis, and C1 stays Robust on its paper's own basis. The argument for
keeping the preregistered verdict survives, and is stronger when made correctly.

**Fix.**
- Rewrite the A12 sentence in the verdict block, the exploratory section, the "cost basis" limit and
  `plausibility.md` section 4: the paper's code uses the same formula, but its model gave reservoir hydro no capital
  cost; on that basis C6 is 30.4% median and holds in 0 of 30 cells.
- Add that row to the exploratory table, labelled post hoc.
- Correct A12 (drop "the only cost computation"; add the submodule commit and the config as evidence).
- Add a ledger row for Brown et al.'s amortised hydro, and say in the C1 bullet and in plain terms that on the
  paper's basis the figure is about 21% against 27%, not 16%.
- Re-label G5 row 28 as Partially supported, with the fix.

### 2. Major: "H1 Refuted" needs its meaning stated in the verdict line, and the lead's verdict tag will otherwise mislead

**Evidence.**
- H1 is worded as survival under "variation in weather year and cost year". No claim is Fragile. The three failures
  are uniform over all 30 cells, 2013 included. The study's evidence on weather and cost year is that they almost
  never flip an outcome (4 C1 cells and 7 battery cells). Read as plain English, the data favour H1's sentence; the
  preregistered count calls it Refuted because the count measures reproduction in this configuration, not
  sensitivity to the two axes.
- The plan itself predicted the C3 failure as a resolution effect (plan section 1, "Expectations stated in advance"),
  yet C3 counts fully towards Refuted. With one failure expected by design, Supported needed all four others.
- The label is not robust to two defensible choices, both of which give three Robust claims and so Inconclusive:
  - the cost basis without hydro and today's grid (already in the report);
  - the rule type for C6. C1 passes on "at least half the published magnitude" at 58% of its published value. C6 is
    held to the full 40% and fails at 69% of it (27.7 / 40). Under the half-magnitude rule (at least 20%) C6 holds in
    30 of 30 cells (minimum 22.1%). The paper's sentence reports a point reading from its Figure 4, not a threshold
    it argues for (`neumann2021.raw.txt` lines 532-534). The plan fixed this in advance, so the verdict stands, but
    the report does not mention it.
- `leads.json` still holds the scouted hypothesis, which runs the other way (conclusions flip in at least 20% of
  cells). A `verdict_tag` of "Refuted" beside that text would say the opposite of the finding. The report's sentence
  on this ("judged that way, three of five do, in every cell") is honest but easy to miss.

**Fix.**
- Verdict line: say that Refuted is the preregistered count of claims reproduced, that none of the three failures
  is caused by weather or cost year, and that one of them (C3) was expected in advance.
- Add the C6 rule-type sensitivity beside the cost-basis one, labelled post hoc, and say plainly that the choice
  between Refuted and Inconclusive rests on C6 alone.
- At publication, replace the lead's `hypothesis` with the preregistered H1 (keeping the scouted wording in a note),
  and write a `verdict_note` that carries the distinction, e.g. "2 of 5 reproduce at 40 nodes; failures are uniform,
  not weather- or cost-driven; C6 decides Refuted against Inconclusive".

### 3. Moderate: the hydrogen result is close to the 10% line, and the report presents it as clear-cut

**Evidence** (`reviewer_checks/tables_check.py`).
- At 10% slack the hydrogen minimum is zero in 26 cells and positive in 4. At 8% slack it is positive in 11 cells
  (up to 16.0% of the least-cost amount) and essential in 3. Removing hydrogen storage therefore costs roughly
  8-10% in this model, depending on the cell.
- Every near-optimal run sits exactly on its budget (cost ratio 1.10000 or 1.08000 in all 210 runs).
- So the paper's qualitative point (hydrogen is hard to drop) is nearly reproduced; it fails on where the line is
  drawn. Grid expansion is different: its minimum is zero at both slack levels in every cell.

**Fix.** In the C2 bullet, the C2 table and plain terms, say that doing without hydrogen uses nearly the whole 10%
budget, and that at 8% slack hydrogen cannot be removed in 11 of 30 cells. Keep "the model could avoid any new power
lines" as the firm part. Plain terms should also say "in 26 of 30 runs" for hydrogen.

### 4. Moderate: the near-optimal runs are arbitrary points in the budget, so "what replaces hydrogen" is one solution among many

**Evidence** (`reviewer_checks/loophole_2019_2040.txt`, cell 2019 / 2040).
- The near-optimal objective contains only the minimised quantity, and the solves end at a barrier point with no
  crossover. Everything not minimised is whatever the interior point leaves.
- In the minimise-hydrogen run, line losses are 280 TWh against 35 TWh at least cost (the free loss dump of D3,
  now on working lines), and 8.6 TWh passes through electrolysers and fuel cells with a store of zero.
- The same holds for the traced 2023 / 2050 table (offshore wind 34 to 107 GW, curtailment 241 to 495 TWh) and for
  "more batteries in all 30 cells, more wind in 25".
- The minima themselves are unaffected.

**Fix.** Caption the substitution table and the two sentences as "one feasible system within the budget, not a
unique or least-cost one". Drop or qualify the curtailment row, since dumped losses are not counted in it.

### 5. Minor: the retried solves coincide with the non-zero minima

**Evidence.** Six analysed solves used the numeric-focus settings (looser feasibility and optimality tolerances).
The four in tier 1 are 2020 / 2030 and 2020 / 2050 minimise-hydrogen, which are two of the four cells with a positive
hydrogen minimum, and 2021 / 2040 and 2021 / 2050 minimise-battery, which are two of the seven "battery essential"
cells. Their first attempts ended in "Numerical trouble encountered". These minima are upper bounds reached under
different tolerances. No verdict depends on them (C2 fails on grid in every cell).

**Fix.** Name the six runs in the report and flag these four values. Record them in `coverage.json` as planned
fallbacks (it says fallback 0) with the reason.

### 6. Minor: hydrogen is measured differently from the paper

**Evidence.** The paper's figure axes give storage in GW of power capacity (`neumann2020.raw.txt` lines 1267-1285),
which points to storage units with a fixed energy-to-power ratio, as in the PyPSA-Eur of that time (the C6
repository's config, from the same period, has `Store: []`). I did not confirm this in the paper's code. This study minimises tank energy (Stores) with electrolysers and
fuel cells sized freely. Free sizing makes it cheaper to keep a small tank or none.

**Fix.** Add one sentence to the limits.

### 7. Minor: process wording

- "`code/analyse.py` was committed before any network existed, then run once" omits that its autarky-flow invariant
  was edited at 01:40 on 3 December (commit 37a04f6, D3), after the 2013 / 2030 cell had solved. I checked the diff:
  four lines, the invariant only, no claim statistic. Say so in that sentence.
- G5 row 5 gives the first solve as 23:23. That is the scheduler start; the first solve launched at 23:36:09. The
  claim it backs is still true (plan 23:22:44, analysis code 23:24:30).
- G5 row 30 backs "three of the studies" with Neumann & Brown 2023, a secondary paper. The third decision paper with
  a single stated year is Neumann 2021 (2013, from its repository config).

### 8. Minor: C4 wording

The paper's body says the more accurate models have about 20% less reinforcement (`neumann2022.raw.txt` line 1676),
which is +25% as this study's ratio; the abstract says 20%. The threshold of 10% is cleared either way (minimum
33.1%). No change needed beyond noting that "with losses" here is PyPSA-Eur's default two-tangent approximation.

### 9. Minor: gas at 39 of 40 nodes (D1)

One node has no gas option in the 95% runs. In the autarky run a country without gas has a harder 95% case. I did
not identify the node. State which it is and whether it is a single-node country.

### 10. Note: solver logs hold licence details

`results/gridlogs/*.log` print the Gurobi licence lines (466 files). They are untracked (`*.log` is ignored) and
`secret_check.sh` prints 0. Keep them out of any archive bundle.

### 11. Note: reproducibility ends with the VM

The solved networks are the only evidence behind `runs.csv`, and they are not archived. The report says so. If any
of findings 1-4 needs a number from a network, take it before 2026-12-09.

## What I checked and found sound

- **Specification against the plan.**
  - `specvariant.py` is unchanged since the plan commit (7ad0b4e).
  - Configs carry the absolute cap of 0.07435 Gt, gas at every node, and `transmission_losses: 0` only for lossless.
  - Autarky (2019 / 2040): 71 of 71 AC lines and 43 of 50 DC links are cross-border; net flow and expansion on them
    are exactly zero; 2.4 TWh is dumped as "loss" on idle lines at no cost.
  - The budget: model objective plus installed capex equals statistics capex + opex (188.47 + 70.07 = 258.54 bn),
    so the constraint is on the measured total, and the reference is the same cell's e100-vopt.
  - Each minimised quantity is the measured one (the grid objective equals today's 146.3 TWkm at the minimum).
  - Greenfield holds: only run-of-river, reservoirs and pumped hydro have existing capacity.
- **Statistics.** All of C1, C6, C3, C3b, C4, the C2 and C5 parts, the cost-year and weather-year medians, costs per
  MWh, shares and the "more batteries / more wind" counts reproduce from `runs.csv` (differences below 1e-15 against
  `claims.csv`). The autarky subtraction removes exactly today's cross-border capacity at its capital cost, as planned.
- **Zero minima, second cell (2019 / 2040).** No load-shedding generator, load fully served, CO2 and gas output zero,
  hydro inflow identical across runs (353.8 TWh), system energy balance closes, hand-summed cost 1.099998 and
  1.100001 × the optimum, hydrogen store 3e-15 GWh, expansion 8e-11 TWkm, no line below today's capacity.
- **Deviations.** D1-D4 predate any claim statistic by the git and scheduler-log times. D1 brought the build in line
  with the plan's text (gas extendable; power-sector baseline) and changed no rule. Three of the nine retries in the
  log belong to the discarded pre-D1 solves, so "six" in the report is right. D5 is labelled post hoc.
- **Gates.**
  - G1: real; I found no leak. The 01:40 mechanics check printed two least-cost totals and booleans for one cell,
    no claim number, and no choice was made afterwards.
  - G2: present, counts reconcile (see finding 5 for the fallback count).
  - G3: three traces with separately written cost code; they share the cross-border and expansion expressions with
    `analyse.py`, which my own recomputation covers. Invariants hold.
  - G4 and G7: I agree they do not apply.
  - G5: passes mechanically; rows 5, 28 and 30 need the changes above.
  - G6: `attribution.py check` passes (12 claims, titles are the right works). Spot-checked A1, A2, A3, A4, A6 and
    A12 against the texts and the code: A1-A4 and A6 are accurate in role and conditions; A12 is not (finding 1).
- **Report page.** The meta description is this study's own.
