# Do published conclusions from Europe's open power-system model hold across ten weather years and three cost years? Two of five hold in at least 80% of cells; the other three fail in every cell at one node per country

*Five headline conclusions from five PyPSA-Eur papers (Brown et al. 2018; Neumann & Brown 2020; Frysztacki et al.
2021; Neumann 2021; Neumann, Hagenmeyer & Brown 2022) were re-tested in today's PyPSA-Eur (v2026.09.0) at 40 nodes,
electricity only, greenfield except hydro and today's grid. Each was tested in 30 cells: 10 weather years (2009-2024,
the years with pre-built weather data) × 3 technology-cost years (2030, 2040, 2050), at the CO2 level its paper used.
That took 450 optimisations with Gurobi. Claims, thresholds, cells and the stopping time were preregistered
(plan.md, commit 7ad0b4e) before the first solve.*

**Verdict: H1 Refuted.** Two of the five decision claims are Robust (they hold in at least 80% of cells); the
preregistered rule needed four for Supported and calls two or fewer Refuted. Refuted here counts the conclusions that
carry over to this configuration. It is not evidence that weather or cost year overturns them: each of the three
failures fails in all 30 cells, and one of them (C3) was expected in advance to fail at this resolution. The choice
between Refuted and Inconclusive rests on C6 alone (last bullet).

- **Robust: cross-border transmission lowers the cost of a 95%-clean system (C1, Brown et al. 2018).** Without
  cross-border lines, costs are 11.8-20.4% higher (median 15.8%) than with optimal transmission. The claim holds
  (at least half the published 27%) in 26 of 30 cells. The four misses are all at cost years 2040 or 2050. On Brown
  et al.'s own accounting (post hoc, D6), which treats hydro plants as fully paid off (A13), the median is 20.9% against their 27%,
  and the claim holds in all 30 cells.
- **Robust: ignoring transmission losses overstates grid expansion (C4, Neumann et al. 2022).** By 33.1-82.3% (median
  60.0%) against the published 20%, in all 30 cells. The 20% is the paper's abstract; its text says models with
  losses build about 20% less grid, which is 25% as this ratio. The 10% threshold is cleared either way.
- **Not reproduced: full national self-sufficiency adds more than 40% to the cost of a fully renewable system (C6,
  Neumann 2021).** It adds 22.1-34.9% (median 27.7%): always a cost, never above 40%.
- **Not reproduced: grid expansion of 50% lowers the cost of a 95%-clean system by around 16% (C3, Frysztacki et al.
  2021).** It saves 1.0-2.4% (median 1.8%) against the 8% needed. In every cell the +50% cap costs nothing extra
  (within 0.005% of optimal transmission), so this is the whole benefit of optimal expansion at this resolution. The plan expected a small effect here:
  the paper's 16% was at 256 nodes, where bottlenecks inside countries drive the benefit.
- **Not reproduced: within 10% of the least cost, wind, some hydrogen storage and some grid reinforcement are
  essential while batteries are not (C2, Neumann & Brown 2020).** Wind is essential in all 30 cells and batteries are
  not essential in 23. The model can do without any grid expansion beyond today's in all 30 cells, at both 10% and
  8% above least cost. Hydrogen is a closer call: within 10% the model can do without any hydrogen storage in 26
  cells (at most 7.2% of the least-cost amount in the other 4), but within 8% only in 19. So dropping hydrogen
  entirely costs more than 8% extra in 11 cells and more than 10% in 4: hydrogen is harder to give up than grid
  expansion, but within the paper's 10% it can be dropped in most cells.
- **Weather and cost year rarely change a verdict.** No claim is Fragile. The three that fail do so in every cell,
  including weather year 2013, so the gap to the papers lies in what this grid held fixed or defined its own way:
  resolution, model version, today's cost data and grid, and how each statistic was computed. Weather and cost years move the magnitudes:
  - C4's weather-year medians span 48.0-81.7%;
  - C6's cost-year medians fall from 33.4% (2030 costs) to 23.7% (2050);
  - only C1 (4 cells) and the battery part of C2 (7 cells) change outcome between cells, plus hydrogen at 8% slack
    (secondary C5, 3 cells).
- **Checks made after the results (exploratory, D5 and D6).**
  - Without weather year 2009, whose load is synthetic (D4), every verdict is the same.
  - On each paper's own cost accounting the verdicts are unchanged. C1 holds in 30 of 30 cells with hydro treated as
    paid off, as Brown et al. did (A13). C6 holds in 0 of 30 with reservoir hydro uncosted, as in the model version
    the C6 paper used (median 30.4%; A12).
  - Two choices would make H1 Inconclusive, both through C6. Excluding the annualised cost of all existing hydro
    plants and today's grid from both runs makes C6 hold in 24 of 30 cells. Holding C6 to half its published
    magnitude (20%), the rule C1 passes under, makes it hold in all 30. The plan fixed the full 40% and the
    all-assets cost basis in advance, so the verdict stands.

![Specification curves](results/figures/fig1_spec_curves.png)

## In plain terms

Models of Europe's electricity system estimate how many power lines, wind farms and storage plants a clean system
needs. Their conclusions often rest on a single year of weather (2011 or 2013 in three of the studies we re-tested).
We re-tested five conclusions from studies built on PyPSA-Eur, a widely used open model, against ten weather years
and three sets of cost forecasts: 450 runs of a simplified version with one point per country.

Two conclusions held up almost everywhere. Trade between countries makes a nearly clean power system cheaper: going
it alone cost about 16% more, or about 21% if existing hydro dams count as paid for, as the original study assumed
(it found 27%). And a model that ignores the electricity lost in long power lines builds too much grid.

Three did not hold in any run. Full national self-sufficiency in a 100% renewable system cost 22-35% more, not over
40%. Expanding the grid saved only about 2%, not 16%, as we expected: with one point per country, the model cannot see
bottlenecks inside countries. And within 10% of the cheapest cost, the model could always avoid
new power lines, and in 26 of 30 runs avoid hydrogen storage, though within 8% it needed some in 11.

Weather and costs shifted the numbers but rarely flipped a conclusion; the failures lie in things held fixed, such as
the coarse geography and today's cost data (which matters most was not tested). The self-sufficiency result, and
with it the overall verdict, also depends on how existing dams and power lines are costed and on how strict the
pass mark is. This does not show that the original studies were wrong, only that these conclusions did not all
carry over to today's model at this level of detail.

## What was asked

PyPSA-Eur is the open model of the European power system behind dozens of studies (the model paper, Hörsch et al.
2018, has 280 citing articles in OpenAlex; ledger A7). Its headline conclusions often come from a single weather year
(2011 or 2013 in three of the studies tested here). Specification-curve and multiverse studies of energy models exist (e.g. Frey et al.
2025 for Germany, A10; Schyska et al. 2021, A11), but we found no study that re-tested published PyPSA-Eur conclusions
across weather and cost years.

**H1 (preregistered):** published qualitative conclusions of PyPSA-Eur studies survive variation in weather year and
cost year in a standard coarse configuration. Supported if at least 4 of 5 decision claims are Robust, Refuted if at
most 2 are, Inconclusive otherwise. The scouted version of this lead was phrased the other way round (at least half
the conclusions would cross their threshold in at least 20% of cells, over more axes); judged that way, three of five
do, in every cell.

**The claims** (ledger A1-A6), each tested at its paper's CO2 level:

| claim | paper | statement | statistic per cell | holds if |
|---|---|---|---|---|
| C1 | Brown et al. 2018 | without cross-border transmission, costs are 1.27 × those with optimal transmission (electricity only, 95% cut) | cost(autarky) / cost(optimal) − 1 | ≥ 13.5% |
| C6 | Neumann 2021 | no trade of power between countries adds costs beyond 40% (fully renewable) | same, zero emissions | ≥ 40% |
| C3 | Frysztacki et al. 2021 | expanding the grid (today's against +50%) lowers costs by around 16% (95% cut) | 1 − cost(+50%) / cost(today's) | ≥ 8% |
| C4 | Neumann, Hagenmeyer & Brown 2022 | disregarding losses overestimates optimal grid expansion by 20% (zero emissions) | volume(lossless) / volume(with losses) − 1 | ≥ 10% |
| C2 | Neumann & Brown 2020 | within 10% of the optimum, wind, some hydrogen storage and some grid reinforcement are essential; batteries are not | near-optimal minimum of each, against its least-cost value | wind, hydrogen and grid essential (minimum ≥ 10% of least-cost) and batteries not |

A claim is **Robust** if it holds in at least 80% of the cells where all its runs solved, **Fragile** at 20-80%, and
**Not reproduced** below 20%. Secondary (no decision): C3b, the first 9% of extra grid ("saves up to 8%"), and C5,
Neumann & Brown 2023 at 8% slack.

## How it was done

- **Model.** PyPSA-Eur v2026.09.0 (commit c820901 plus a fix to a broken price download), electricity only, 40 nodes
  (one per country or synchronous zone, the version's minimum), 3-hourly steps, technology-data v0.15.0. Generation
  and storage are built from scratch, as in the papers. Only hydro plants and today's grid exist, plus zero-capacity
  gas options at 39 of the 40 nodes (D1). "Today's grid" is PyPSA-Eur's default: OpenStreetMap plus projects under
  construction or planned.
- **15 runs per cell.** Five at the 95% cut: optimal transmission, no cross-border transmission, and grid volume
  capped at today's, 1.09 × and 1.5 × today's. Ten at zero emissions: optimal; no cross-border; lossless (all other
  runs use PyPSA-Eur's default loss approximation with two tangents); four near-optimal minimisations (wind, hydrogen storage, grid expansion, batteries) at 10% above the least cost; and
  three at 8%.
- **The 95% cap** is 5% of PyPSA-Eur's 1990 electricity baseline (74.35 Mt a year; D1). For a no-cross-border run, the
  annualised cost of the removed cross-border lines is subtracted, since the papers' comparators have none.
- **Solving.** Gurobi 13 (barrier), three solves at a time. A solve that did not end optimal was retried once with
  PyPSA-Eur's numeric-focus settings. The grid ran from 2 December 23:23 to 5 December 05:52 NZDT (54.5 hours, median
  15 minutes per solve), well before the preregistered stopping time of 6 December 12:00.
- **Analysis.** `code/analyse.py` was committed before any network existed and run once on the finished grid. Its
  only change, a four-line fix to the autarky flow check made after the first cell solved and before any claim
  statistic, is D3.

## Results

**Coverage (G2):** builds 30/30, solves 450/450, claim cells 150/150. The cost invariants hold in all 300 checks
(G3; `results/plausibility.md`). Six analysed solves came from the preregistered numeric-focus retry, which uses
looser solver tolerances, and are recorded as planned fallbacks: minimise hydrogen at 10% slack in 2020 / 2030 and
2020 / 2050, minimise batteries in 2021 / 2040 and 2021 / 2050, and minimise hydrogen at 8% slack in 2019 / 2040 and
2020 / 2030. The first four are two of the four positive hydrogen minima and two of the seven cells where batteries
count as essential, so those four values are upper bounds found under looser tolerances. No verdict depends on them:
C2 fails on grid expansion in every cell.

| claim | cells | holds | median statistic | range | published | verdict |
|---|---|---|---|---|---|---|
| C1 transmission at 95% | 30 | 26 (87%) | 15.8% | 11.8-20.4% | 27% | **Robust** |
| C4 losses and grid expansion | 30 | 30 (100%) | 60.0% | 33.1-82.3% | 20% | **Robust** |
| C6 autarky at 100% | 30 | 0 | 27.7% | 22.1-34.9% | > 40% | Not reproduced |
| C3 +50% grid at 95% | 30 | 0 | 1.8% | 1.0-2.4% | about 16% | Not reproduced |
| C2 near-optimal must-haves | 30 | 0 | see below | | | Not reproduced |

The published sign holds in every cell for C1, C6, C3 and C4.

**C2, part by part** (minimum within 10% of least cost, as a share of the least-cost value):

| part | published | result | cells matching the paper |
|---|---|---|---|
| wind capacity | essential | minimum 21.1-41.1% of least-cost wind (median 29.8%) | 30 of 30 |
| hydrogen storage | essential | zero (below 1e-9) in 26 cells; 1.2-7.2% in the other 4. At 8% slack: above zero in 11 cells, at most 16.0% | 0 of 30 |
| grid expansion beyond today's | essential | zero (below 2e-8) in every cell | 0 of 30 |
| battery storage | not essential | median 2.7%, at most 13.5% | 23 of 30 |

![Near-optimal minima](results/figures/fig2_near_optimal.png)

What replaces hydrogen storage in one cell, weather 2023 / cost year 2050 (`results/plausibility.md`). A near-optimal
run minimises only hydrogen within its cost budget, so this is one feasible system, not a unique or cheapest one:

| | least cost | hydrogen minimised |
|---|---|---|
| hydrogen storage | 54 TWh | 0 |
| offshore wind | 34 GW | 107 GW |
| onshore wind | 472 GW | 673 GW |
| batteries | 1.7 TWh | 2.1 TWh |

Existing hydro reservoirs (104 GW, 149 TWh) are in every run. Neumann & Brown 2020 describe the same kind of
substitution: less hydrogen goes with extra generation capacity and much more curtailment. Across all 30 cells the
hydrogen-minimising runs have more batteries than the least-cost run (30 of 30) and more wind (25). Because their
objective counts only hydrogen, these runs also discard energy freely, including as line losses (280 TWh against
35 TWh at least cost in weather 2019 / cost year 2040), so curtailment is not compared here. Energy can be discarded
at no cost through curtailment and spillage in every run anyway, so this extra sink is unlikely to change a minimum.
In the 2023 / 2050 cell, the grid-minimising run builds more hydrogen storage (82 against 54 TWh), batteries and
solar instead.

**How the magnitudes move** (medians):

| claim | cost year 2030 | 2040 | 2050 | spread of weather-year medians |
|---|---|---|---|---|
| C1 | 19.0% | 15.5% | 14.4% | 12.7% (2019) - 17.2% (2010) |
| C6 | 33.4% | 27.7% | 23.7% | 25.9% (2022) - 29.0% (2024) |
| C3 | 2.0% | 1.7% | 1.6% | 1.2% (2023) - 2.1% (2012) |
| C4 | 56.4% | 61.5% | 64.1% | 48.0% (2010) - 81.7% (2012) |

As technology costs fall, the value of cross-border trade falls with them (C1, C6): cheaper solar and storage make
self-sufficiency easier. The weather year matters most for C4.

**Secondary results.**
- **C3b:** the first 9% of extra grid saves 0.7-1.5% (median 1.1%), against "up to 8%".
- **C5** (8% slack): wind essential in 30 of 30 cells, hydrogen in 3 (2022 / 2040, 2022 / 2050, 2020 / 2050), grid
  in 0. All three hold together in no cell.
- **Least-cost systems:**
  - At the 95% cut they cost EUR 63-83 per MWh of load (medians 80 / 72 / 67 for cost years 2030 / 2040 / 2050),
    against about 57 in Brown et al. 2018 (A1), which used older cost assumptions; today's technology-data release is
    dearer than its predecessors (A9).
  - At zero emissions they cost EUR 73-99 per MWh.
  - Wind supplies 36-61% of load at zero emissions; its share falls, and solar's rises, with each later cost year in
    every weather year.

**Exploratory (not preregistered).**
- **Without weather year 2009** (D4: synthetic load), 27 cells: C1 holds in 23 (85%), C4 in 27, and C6, C3 and C2 in
  none. H1 is Refuted as before.
- **Cost basis** (D5 and D6, post hoc). The preregistered total cost includes annualised capital costs that are the
  same whatever the model builds: EUR 56.3 bn a year for existing hydro (EUR 24.1 bn of it for reservoirs), and
  EUR 12.5-15.1 bn for today's grid capacity. The table removes them from both runs of each ratio, step by step.

| basis | C1 holds | C1 median | C6 holds | C6 median | H1 |
|---|---|---|---|---|---|
| preregistered (all assets) | 26 of 30 | 15.8% | 0 of 30 | 27.7% | Refuted |
| reservoir hydro excluded: the C6 paper's model (A12) | 29 of 30 | 17.6% | 0 of 30 | 30.4% | Refuted |
| all existing hydro excluded: Brown et al.'s accounting (A13) | 30 of 30 | 20.9% | 8 of 30 | 34.9% | Refuted |
| hydro and today's grid excluded | 30 of 30 | 31.1% | 24 of 30 | 44.4% | Inconclusive |

On each paper's own accounting its verdict is unchanged: C1 is Robust on Brown et al.'s, and C6 is Not reproduced on
the C6 paper's (range 24.6-37.8%). The C6 paper's code costs every asset at its full optimal capacity, existing ones
and today's grid included, as the preregistered basis does; but the model version it pins gave reservoir hydro no
capital cost, where today's model charges EUR 24.1 bn a year (A12). C6 passes only when today's grid capacity is
excluded as well.

- **Rule type for C6** (D6, post hoc). C1 passes at half its published magnitude, while C6 is held to the paper's full
  40%. Under the half-magnitude rule (at least 20%), C6 would hold in all 30 cells (minimum 22.1%) and H1 would be
  Inconclusive. The plan used the paper's figure as the threshold because the paper states it as a bound, though it
  reads as a value taken from the paper's Figure 4 rather than a threshold the paper argues for.

So the choice between Refuted and Inconclusive rests on C6 alone, through two choices fixed before the data: the
all-assets cost basis and the full 40% threshold. Both were preregistered, so the verdict stands; both alternatives
are shown so that readers can apply their own.

## What this does and does not show

- **It tests today's model, not the original studies.** The papers used PyPSA-Eur versions from 2018-2023, older cost
  data, and other grids and resolutions. A "Not reproduced" verdict says the conclusion does not carry over to today's
  model at this resolution. It does not say the paper was wrong.
- **Resolution is the axis this grid could not vary.** At 40 nodes, bottlenecks inside countries are invisible. The
  C3 result was expected to be small for that reason. C6 and C2 were made at 200 and 100 nodes. How far resolution
  explains their gaps is not tested here. C1, made at one node per country, is the closest like-for-like comparison.
- **"Today's grid" has grown.** It now includes projects under construction or planned (TYNDP 2020, German NEP). A
  larger starting grid leaves less benefit for expansion (C3) and makes it easier to avoid expansion (C2).
- **The cost basis and the pass mark matter for C6.** On the preregistered basis, and on the C6 paper's own
  (reservoir hydro uncosted), C6 is Not reproduced. With existing hydro and today's grid treated as sunk, or with C6
  held to half its published magnitude as C1 is, it would be Robust and H1 Inconclusive.
- **Near-optimal tests are single minimisations.** "Essential" is a threshold chosen in the plan (10% of least cost).
  The grid minima are zero up to solver tolerance at both 10% and 8% slack, so no threshold decides them. Hydrogen
  depends on the slack: zero in 26 cells at 10%, but above zero in 11 at 8%. Each near-optimal run is one feasible
  system within its budget; what it builds besides the minimised quantity is not unique.
- **Hydrogen is measured as stored energy.** This study minimises the energy capacity of hydrogen stores, with
  electrolysers and fuel cells sized separately. The paper reports storage in GW of power; PyPSA-Eur of that period
  appears to have modelled hydrogen as a storage unit with a fixed ratio of energy to power, as the C6 paper's
  configuration does (inferred, not confirmed in the C2 paper's code).
  Separate sizing may make it easier to do without a store.
- **Six analysed solves used the retry's looser tolerances,** four of them in cells with a non-zero hydrogen or
  battery minimum (Results). No verdict depends on them.
- **Weather years are the ten with pre-built data;** 2011 and 2014-2018 are missing. One of the ten (2009) has
  synthetic load; leaving it out changes nothing.
- **Electricity only, at fixed CO2 levels.** Brown et al.'s headline result is sector-coupled; only its
  electricity-only scenario was tested. Neumann & Brown 2020 also report 80% and 95% cuts.

## Process and deviations

- `plan.md` was committed at 23:22 on 2 December 2026 (`7ad0b4e`), and `code/analyse.py` at 23:24 (`b0aa050`), both
  before the first solve of the grid.
- **D1 (before any claim statistic):** gas plants were missing from the greenfield build and the 95% cap used an
  economy-wide baseline. Both were fixed (zero-capacity gas options at 39 of the 40 nodes: PyPSA-Eur's option added
  none in Croatia, a single-node country, for a reason we did not trace; an absolute cap of 74.35 Mt). The first
  seven solves were discarded unread.
- **D2 and D4 (before any result for those years):** load fixes for 2024 (synthetic supplement off) and 2009 (Kosovo
  filled with the same 2024 profile used in 2010-2023). 2009's load is otherwise the synthetic series.
- **D3 (before any claim statistic):** the autarky flow check now uses net flow, because a line's p0 includes half its
  loss variable.
- **D5 (after the results):** the exploratory analyses above, and gate and figure scripts.
- **D6 (after the results, in response to the review):** corrected the claim that the preregistered basis matches the
  C6 paper's model (it matches the formula, but that model left reservoir hydro uncosted); added each paper's own
  cost basis, the C6 rule-type check and the hydrogen counts at 8% slack, all post hoc; recorded the six retried
  solves as planned fallbacks; reworded the verdict, the hydrogen results and the substitution table. No
  preregistered statistic or verdict changed.

## Reproducing it

The solved networks (about 50 MB each) are not in git and existed only on the lab's VM. Re-solving needs a Gurobi
licence and about 55 hours on a 32-core machine running three 8-thread solves at a time.

```bash
# PyPSA-Eur v2026.09.0 at commit c820901, with code/setup/patches/0001 and 0002 applied; pixi environment
python code/make_configs.py          # 450 run configs (configs/)
python code/run_grid.py              # scheduler: builds and solves in the preregistered order, logs results/grid_log.jsonl
python code/analyse.py               # preregistered analysis -> results/tables/runs.csv, claims.csv, summary.json
python code/coverage_stages.py       # G2 -> results/tables/coverage.json
python code/plausibility_checks.py 2013 2030   # G3 mechanics for one cell (all 30: results/g3_mechanics_all_cells.txt)
python code/g3_traces.py             # G3 hand traces (seed 20261205)
python code/exploratory.py           # D4-D6 exploratory analyses
python code/figures.py               # figures
```
