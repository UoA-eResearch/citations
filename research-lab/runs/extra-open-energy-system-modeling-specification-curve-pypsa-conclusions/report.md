# Do published conclusions from Europe's open power-system model hold across ten weather years and three cost years? Two of five hold in at least 80% of cells; the other three fail in every cell at one node per country

*Five headline conclusions from five PyPSA-Eur papers (Brown et al. 2018; Neumann & Brown 2020; Frysztacki et al.
2021; Neumann 2021; Neumann, Hagenmeyer & Brown 2022) were re-tested in today's PyPSA-Eur (v2026.09.0) at 40 nodes,
electricity only, greenfield except hydro and today's grid. Each was tested in 30 cells: 10 weather years (2009-2024,
the years with pre-built weather data) × 3 technology-cost years (2030, 2040, 2050), at the CO2 level its paper used.
That took 450 optimisations with Gurobi. Claims, thresholds, cells and the stopping time were preregistered
(plan.md, commit 7ad0b4e) before the first solve.*

**Verdict: H1 Refuted.** Two of the five decision claims are Robust (they hold in at least 80% of cells); the
preregistered rule needed four for Supported and calls two or fewer Refuted.

- **Robust: cross-border transmission lowers the cost of a 95%-clean system (C1, Brown et al. 2018).** Without
  cross-border lines, costs are 11.8-20.4% higher (median 15.8%) than with optimal transmission. The claim holds
  (at least half the published 27%) in 26 of 30 cells. The four misses are all at cost years 2040 or 2050.
- **Robust: ignoring transmission losses overstates grid expansion (C4, Neumann et al. 2022).** By 33.1-82.3% (median
  60.0%) against the published 20%, in all 30 cells.
- **Not reproduced: full national self-sufficiency adds more than 40% to the cost of a fully renewable system (C6,
  Neumann 2021).** It adds 22.1-34.9% (median 27.7%): always a cost, never above 40%.
- **Not reproduced: grid expansion of 50% lowers the cost of a 95%-clean system by around 16% (C3, Frysztacki et al.
  2021).** It saves 1.0-2.4% (median 1.8%) against the 8% needed. In every cell the +50% cap costs nothing extra
  (within 0.005% of optimal transmission), so this is the whole benefit of optimal expansion at this resolution. The plan expected a small effect here:
  the paper's 16% was at 256 nodes, where bottlenecks inside countries drive the benefit.
- **Not reproduced: within 10% of the least cost, wind, some hydrogen storage and some grid reinforcement are
  essential while batteries are not (C2, Neumann & Brown 2020).** Wind is essential in all 30 cells and batteries are
  not essential in 23. But the model can do without any hydrogen storage in 26 cells (at most 7.2% of the
  least-cost amount in the other 4), and without any grid expansion beyond today's in all 30. Without hydrogen it
  builds more batteries (in all 30 cells) and more wind (in 25), and relies on existing hydro reservoirs.
- **Weather and cost year rarely change a verdict.** No claim is Fragile. The three that fail do so in every cell,
  including weather year 2013, so the gap to the papers lies in what this grid held fixed or defined its own way:
  resolution, model version, today's cost data and grid, and how each statistic was computed. Weather and cost years move the magnitudes:
  - C4's weather-year medians span 48.0-81.7%;
  - C6's cost-year medians fall from 33.4% (2030 costs) to 23.7% (2050);
  - only C1 (4 cells) and the battery part of C2 (7 cells) change outcome between cells, plus hydrogen at 8% slack
    (secondary C5, 3 cells).
- **Two checks that do not change the verdict, and one that does.**
  - Without weather year 2009, whose load is synthetic (D4), every verdict is the same.
  - An exploratory cost basis (post hoc, D5) excludes the annualised cost of existing hydro plants and today's grid
    from both runs. On that basis C6 holds in 24 of 30 cells (Robust) and H1 would be Inconclusive. The paper's
    public code costs all assets at full capacity, as the preregistered basis does (ledger A12).

![Specification curves](results/figures/fig1_spec_curves.png)

## In plain terms

Computer models of Europe's electricity system are used to explore how many power lines, wind farms and storage
plants a clean system needs. Conclusions from such models often rest on a single year of weather (2011 or 2013 in three of the studies we
re-tested). We took
PyPSA-Eur, a widely used open model, and re-tested five conclusions from studies built on it. We ran each against ten
different weather years and three sets of cost forecasts, 450 model runs in all, in a simplified version of the model
with one point per country.

Two conclusions held up almost everywhere. First, letting countries trade electricity makes a nearly clean power
system cheaper: going it alone cost about 16% more in our runs (the original study found 27%). Second, a model that
ignores the electricity lost in long power lines builds too much grid.

Three did not hold in any run. Full national self-sufficiency in a 100% renewable system cost 22-35% more, not over
40%. Expanding the grid saved only about 2%, not 16%, which we expected beforehand: with one point per country, the
model cannot see bottlenecks inside countries. And the model could avoid building hydrogen storage, or any new power
lines, while staying within 10% of the cheapest cost. Instead of hydrogen it built more batteries, usually more wind
farms, and relied on existing hydro dams.

Weather and cost assumptions shifted the numbers but rarely flipped a conclusion. The three failures must come from things
this study held fixed, such as the coarse geography and today's cost data; which of these matters most was not
tested. They do not show that the original studies
were wrong; they show these conclusions did not carry over to today's model at this level of detail.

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
  and storage are built from scratch, as in the papers. Only hydro plants and today's grid exist. "Today's grid" is
  PyPSA-Eur's default: OpenStreetMap plus projects under construction or planned.
- **15 runs per cell.** Five at the 95% cut: optimal transmission, no cross-border transmission, and grid volume
  capped at today's, 1.09 × and 1.5 × today's. Ten at zero emissions: optimal; no cross-border; lossless; four
  near-optimal minimisations (wind, hydrogen storage, grid expansion, batteries) at 10% above the least cost; and
  three at 8%.
- **The 95% cap** is 5% of PyPSA-Eur's 1990 electricity baseline (74.35 Mt a year; D1). For a no-cross-border run, the
  annualised cost of the removed cross-border lines is subtracted, since the papers' comparators have none.
- **Solving.** Gurobi 13 (barrier), three solves at a time. A solve that did not end optimal was retried once with
  PyPSA-Eur's numeric-focus settings. The grid ran from 2 December 23:23 to 5 December 05:52 NZDT (54.5 hours, median
  15 minutes per solve), well before the preregistered stopping time of 6 December 12:00.
- **Analysis.** `code/analyse.py` was committed before any network existed, then run once.

## Results

**Coverage (G2):** builds 30/30, solves 450/450, claim cells 150/150. Six of the analysed solves needed the
numeric-focus retry, and all of those succeeded. The cost invariants hold in all 300 checks (G3; `results/plausibility.md`).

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
| hydrogen storage | essential | zero (below 1e-9) in 26 cells; 1.2-7.2% in the other 4 | 0 of 30 |
| grid expansion beyond today's | essential | zero (below 2e-8) in every cell | 0 of 30 |
| battery storage | not essential | median 2.7%, at most 13.5% | 23 of 30 |

![Near-optimal minima](results/figures/fig2_near_optimal.png)

What replaces hydrogen storage, traced in weather 2023 / cost year 2050 (`results/plausibility.md`):

| | least cost | hydrogen minimised |
|---|---|---|
| hydrogen storage | 54 TWh | 0 |
| offshore wind | 34 GW | 107 GW |
| onshore wind | 472 GW | 673 GW |
| curtailment | 241 TWh | 495 TWh |
| batteries | 1.7 TWh | 2.1 TWh |

Existing hydro reservoirs (104 GW, 149 TWh) are in every run. Neumann & Brown 2020 describe the same substitution
("excess generation capacities and multiplied amounts of curtailment"); in today's model with today's costs it fits
inside the 10% budget. In the same cell, grid expansion is replaced by more hydrogen storage (82 against 54 TWh),
batteries and solar.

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
- **Cost basis** (D5, post hoc). The preregistered total cost includes annualised capital costs that are the same
  whatever the model builds: EUR 56.3 bn a year for existing hydro, and EUR 12.5-15.1 bn for today's grid capacity.
  The table below removes them from both runs of each ratio.

| basis | C1 holds | C1 median | C6 holds | C6 median | H1 |
|---|---|---|---|---|---|
| preregistered (all assets) | 26 of 30 | 15.8% | 0 of 30 | 27.7% | Refuted |
| existing hydro excluded | 30 of 30 | 20.9% | 8 of 30 | 34.9% | Refuted |
| hydro and today's grid excluded | 30 of 30 | 31.1% | 24 of 30 | 44.4% | Inconclusive |

The C6 verdict, and with it the choice between Refuted and Inconclusive, depends on this accounting. The only cost
computation in the C6 paper's public code costs every generator, storage unit, line and link at its full optimal
capacity, existing ones included (A12). That is the preregistered basis, so it stays the decision basis.

## What this does and does not show

- **It tests today's model, not the original studies.** The papers used PyPSA-Eur versions from 2018-2023, older cost
  data, and other grids and resolutions. A "Not reproduced" verdict says the conclusion does not carry over to today's
  model at this resolution. It does not say the paper was wrong.
- **Resolution is the axis this grid could not vary.** At 40 nodes, bottlenecks inside countries are invisible. The
  C3 result was expected to be small for that reason. C6 and C2 were made at 200 and 100 nodes. How far resolution
  explains their gaps is not tested here. C1, made at one node per country, is the closest like-for-like comparison.
- **"Today's grid" has grown.** It now includes projects under construction or planned (TYNDP 2020, German NEP). A
  larger starting grid leaves less benefit for expansion (C3) and makes it easier to avoid expansion (C2).
- **The cost basis matters for C6.** On the preregistered basis C6 is Not reproduced; with existing assets treated as
  sunk it would be Robust. The basis was fixed in advance and matches the paper's code, but the verdict is sensitive
  to it.
- **Near-optimal tests are single minimisations.** "Essential" is a threshold chosen in the plan (10% of least cost).
  The minima for hydrogen and grid are zero up to solver tolerance, so this threshold does not decide them.
- **Weather years are the ten with pre-built data;** 2011 and 2014-2018 are missing. One of the ten (2009) has
  synthetic load; leaving it out changes nothing.
- **Electricity only, at fixed CO2 levels.** Brown et al.'s headline result is sector-coupled; only its
  electricity-only scenario was tested. Neumann & Brown 2020 also report 80% and 95% cuts.

## Process and deviations

- `plan.md` was committed at 23:22 on 2 December 2026 (`7ad0b4e`), and `code/analyse.py` at 23:24 (`b0aa050`), both
  before the first solve of the grid.
- **D1 (before any claim statistic):** gas plants were missing from the greenfield build and the 95% cap used an
  economy-wide baseline. Both were fixed (gas at every node; an absolute cap of 74.35 Mt). The first seven solves were
  discarded unread.
- **D2 and D4 (before any result for those years):** load fixes for 2024 (synthetic supplement off) and 2009 (Kosovo
  filled with the same 2024 profile used in 2010-2023). 2009's load is otherwise the synthetic series.
- **D3 (before any claim statistic):** the autarky flow check now uses net flow, because a line's p0 includes half its
  loss variable.
- **D5 (after the results):** the exploratory analyses above, and gate and figure scripts.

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
python code/exploratory.py           # D4/D5 exploratory analyses
python code/figures.py               # figures
```
