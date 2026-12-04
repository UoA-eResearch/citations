# Plausibility gate (G3)

Written 2026-12-05 (NZDT), after `code/analyse.py` ran and before `report.md`. Sources: `results/tables/runs.csv`,
`claims.csv`, `summary.json`; `results/g3_traces.txt` (hand traces); `results/g3_mechanics_all_cells.txt` (mechanics of
all 30 cells from `code/plausibility_checks.py`).

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | notes |
|---|---|---|---|---|
| Least-cost system cost, 95% cut (e95-vopt) | EUR 63-83 per MWh of load (medians 80 / 72 / 67 for cost years 2030 / 2040 / 2050) | Brown et al. 2018, electricity-only, 95%, optimal transmission: EUR 179 bn a year for 3,153 TWh, i.e. about EUR 57/MWh (ledger A1). today's technology-data releases (v0.14-v0.15) have 2050 investment costs about 1.26 × those of the earlier releases v0.9-v0.13 (A9), so today's data should give higher costs than older studies; above EUR 57/MWh is expected | yes | The 2030 cost year is dearest, as cost projections fall over time |
| Least-cost system cost, zero emissions (e100-vopt) | EUR 73-99 per MWh (medians 95 / 85 / 78) | Above the 95% case: the last 5% of emissions is the dearest to remove | yes | ratio of the medians e100 / e95: 1.17-1.19 |
| Load | 2,955-3,305 TWh a year | Brown et al. 2018: 3,153 TWh (30 countries); PyPSA-Eur's 34 countries | yes | Weather-year load varies by about ±6% |
| Wind and solar shares, e100-vopt | wind 36-61%, solar 29-54% of load | Neumann & Brown 2020: wind dominant in fully renewable optima (about 750 GW, two-thirds of the optimal layout's wind kept at 10% slack); solar share rises with cheaper solar | yes | Wind share falls and solar share rises with later cost years in every weather year |
| Wind capacity, e100-vopt | 389-1,045 GW | Neumann & Brown 2020: about 750 GW at 100 nodes | yes | |
| Gas at 95% cut | 6.1% of load from about 136-138 GW of gas plants (2013 cell); CO2 exactly at the 74.35 Mt cap | A 5% residual cap is filled by gas used as back-up | yes | Cap binds in every e95 run (section 3) |
| C1 statistic (95%, autarky against optimal transmission) | 12-20% (median 16%) | Published 27% at 30 nodes (A1). One node per country suits this claim. Today's cost data (cheaper storage and solar relative to the paper) make self-sufficiency easier | yes | Falls with cost year: medians 19 / 16 / 14% for 2030 / 2040 / 2050 |
| C6 statistic (zero emissions, autarky against optimal transmission) | 22-35% (median 28%) | Published "beyond 40%" at 200 nodes (A6) | plausible, below published | Falls with cost year (medians 33 / 28 / 24%). The sign holds in every cell. See section 4 for the cost basis |
| C3 statistic (95%, cost saved by +50% grid over today's) | 1.0-2.4% (median 1.8%) | Published 16% at 256 nodes (A3). The plan expected much smaller effects at 40 nodes, where intra-country bottlenecks are invisible. "Today's grid" here also includes the TYNDP 2020 and NEP projects under construction or planned | yes, as expected in advance | The +50% limit never changes the cost: cost(v1.5) = cost(vopt) within 5e-5 in all 30 cells. At 40 nodes the cost-optimal 95% grid stays within 1.5 × today's, so C3 measures the whole benefit of optimal expansion |
| C4 statistic (zero emissions, lossless against lossy expansion volume) | 33-82% (median 60%) | Published 20% at 250 nodes (A4). Losses grow with line length; at 40 nodes lines join country centres and are long, so ignoring losses should matter more per line. Neumann et al. 2022 report consistent results across 100-250 nodes and note that aggregation lengthens lines | plausible, above published | Same sign in every cell |
| C2 hydrogen minimum within 10% of least cost | zero (below 1e-9 of least-cost value) in 26 of 30 cells; 1.2-7.2% in the other four | Neumann & Brown 2020 found some hydrogen essential, and describe the substitute: cutting hydrogen infrastructure goes with excess generation capacity and much more curtailment | yes, traced below; at 8% slack the minimum is above zero in 11 cells (D6) | Weather 2023 / cost year 2050 (one feasible system within the budget, not a unique one): the minimise-hydrogen run has 0 GWh of hydrogen, 107 GW of offshore wind (34 GW at least cost), 673 GW onshore (472), curtailment 495 TWh (241), batteries 2.1 TWh (1.7). No load-shedding generator exists in the model, and gas capacity and output are 0 under the zero CO2 cap. Europe's existing hydro reservoirs (104 GW, 149 TWh) provide seasonal storage in every run |
| C2 grid-expansion minimum within 10% | zero (below 2e-8 of least-cost value) in every cell | At least cost, expansion is 85-175 TWkm over today's 146 TWkm | yes, traced below | Weather 2023 / cost year 2050: the minimise-grid run keeps today's grid and builds more hydrogen (82 against 54 TWh), batteries and solar instead |
| C2 wind minimum within 10% | 21-41% of least-cost wind (median 30%) | Neumann & Brown 2020: more than 500 GW, about two-thirds of the optimal wind, must stay at 10% | plausible, lower than published | Wind remains essential in every cell |
| C2 battery minimum within 10% | median 2.7% of least-cost batteries, at most 13.5% | Published: not essential | yes | Not essential in 23 of 30 cells |

## 2. Three units traced end to end

Seed 20261205 (fixed before drawing), `random.Random(seed).sample` over the 150 cell × decision-claim units.
`code/g3_traces.py` reads the solved networks and recomputes each statistic with code written apart from
`analyse.py`: costs summed component by component (capital cost × optimal capacity for every generator, storage
unit, store, line and link, plus marginal cost × weighted dispatch), not PyPSA's statistics module.

| unit | raw input | intermediate values | output | matches the pipeline? |
|---|---|---|---|---|
| weather 2013, cost year 2030, C4 | `w2013-e100-lossless` and `w2013-e100-vopt` networks, `solved_2030.nc` | expansion over today's: 214.26 TWkm lossless, 150.20 TWkm with losses | 214.26 / 150.20 − 1 = 0.42657 ≥ 0.10, holds | yes: claims.csv 0.42657, holds (difference 0) |
| weather 2023, cost year 2050, C2 | e100-vopt and the four e100-mga10 networks | least-cost total EUR 227.341 bn/a; each near-optimal run costs exactly 1.1000 × that. Minima: wind 108.7 GW of 506.1 (0.215, essential); hydrogen 1.6e-10 GWh of 54,030 (not essential); grid 1.6e-6 TWkm of 90.43 (not essential); battery 40.0 GWh of 1,668 (0.024, not essential) | wind yes, hydrogen no, grid no, battery not essential: claim does not hold | yes: claims.csv holds = False |
| weather 2013, cost year 2040, C1 | e95-autarky and e95-vopt | totals by hand EUR 281.784 and 230.951 bn/a; the autarky run's 71 cross-border AC lines and 43 DC links cost EUR 13.046 bn/a, subtracted as preregistered | (281.784 − 13.046) / 230.951 − 1 = 0.16361 ≥ 0.135, holds | yes: claims.csv 0.16361, holds (difference 1.7e-6) |

The by-hand costs equal PyPSA's statistics capex + opex to 1.7e-6 relative, so the statistics module includes the
annualised cost of existing (non-extendable) hydro plants and of today's grid capacity, as the preregistered
definition intends.

## 3. Invariants asserted in code

| invariant | where asserted (file:line) | holds? |
|---|---|---|
| counts reconcile between stages: 30 builds → 450 solves → 150 cell × claim units, none dropped | `code/coverage_stages.py`; `results/tables/coverage.json` | yes: 30/30, 450/450, 150/150 |
| cost(v1.0) ≥ cost(v1.09) ≥ cost(v1.5) ≥ cost(vopt) in every cell (tolerance 1e-4 × optimum) | `code/analyse.py:143-147` | yes, 30 of 30 |
| autarky total ≥ vopt total, and zero net cross-border flow (D3) | `code/analyse.py:148-152` | yes, 60 of 60 |
| every near-optimal run costs at most (1 + slack) × its cell's optimum | `code/analyse.py:153-158` | yes, 210 of 210 |
| CO2 exactly at the 74.35 Mt cap in every e95 run, zero in every e100 run | `code/plausibility_checks.py` (all cells, `results/g3_mechanics_all_cells.txt`) | yes: 360 of 360 tier-1 runs within 0.01 Mt of their cap (tier-2 near-optimal runs share the e100 network and cap) |
| volume limits bind: v1.0 and v1.09 at their limit; v1.5 at or below | same | yes: v1.0 and v1.09 at volume / limit 1.0000 in 30 of 30 cells; v1.5 at 0.845-1.000 (binding in 1 cell); autarky cross-border flow and expansion exactly 0 in 60 of 60 runs; 210 of 210 budget and invariant lines True |
| the setting / version / subset used is the one plan.md names: v2026.09.0 + patch 0001 (price download, before the plan) and patch 0002 (D4); configs generated by `code/make_configs.py`; 10 weather × 3 cost years | `configs/`, `results/grid_log.jsonl` | yes |
| no NaN reaches a primary statistic | `code/analyse.py:181` drops non-numeric before medians; every decision-claim row in claims.csv has a numeric statistic and a boolean `holds` | yes (150 of 150) |
| joins neither duplicate nor drop units | runs.csv has 450 unique (year, cost year, variant) rows; claims.csv has one row per cell × claim | yes |
| analysed networks are the post-D1 solves | file times of the 2013 / 2030 networks (00:14-01:25 on 3 Dec, after the D1 restart at 00:04); the discarded first solves sit in `/mnt/work/pypsa/discarded_D1/` | yes |

## 4. Things that surprised me, and what I did about them

1. **Hydrogen and grid minima of zero.** Checked that this is a real substitution, not a loophole: no load-shedding
   generator exists, gas plants have zero capacity and output under the zero cap, and the hydrogen measure covers the only hydrogen storage component in the model (Stores with carrier
   H2; in the traced cell the electrolysis and fuel-cell links fall to 0.1 GW with the store at zero). The substitute is the one Neumann &
   Brown 2020 themselves describe: more wind, more curtailment, and the existing hydro reservoirs. Added after review
   (D6): a near-optimal run's objective counts only the minimised quantity, so the rest of the system is one feasible
   point within the budget, not a unique one, and energy can be discarded as line losses at no cost (280 TWh against
   35 TWh at least cost in weather 2019 / cost year 2040, minimise-hydrogen run). Curtailment figures from these runs
   are therefore not comparable. The reviewer checked a second cell (2019 / 2040) for loopholes and found none.
2. **The C6 ratio depends on what counts as cost.** Existing hydro plants carry EUR 56.3 bn a year of annualised
   capital cost and today's grid EUR 12.5-15.1 bn, in both terms of the ratio. An exploratory re-computation (not
   preregistered, `code/exploratory.py`, run after the preregistered results were known) gives C6 holding in 27% of
   cells with hydro excluded, and in 80% with hydro and today's grid excluded. Corrected after review (D6): the C6
   paper's code (fneum/equity-and-autarky, ledger A12) uses the same full-capacity formula, but the PyPSA-Eur version
   it pins gave reservoir hydro zero capital cost. On that basis (reservoir hydro, EUR 24.1 bn a year, excluded) C6 is
   30.4% median and holds in 0 of 30 cells. Brown et al. 2018 treat all hydro as amortised (A13); on that basis C1 is
   20.9% median and holds in 30 of 30. Each paper's verdict is unchanged on its own basis; C6 passes only if today's
   grid is excluded too. The preregistered verdict stands; the report shows the sensitivity.
3. **The +50% grid limit never binds on cost.** In every cell the cost-optimal grid at 95% fits within 1.5 × today's
   (cost(v1.5) = cost(vopt) within 5e-5), so the C3 statistic is the whole benefit of optimal expansion over today's
   grid at this resolution: 1.0-2.4%, far below 8%.
