# Plan (preregistration): do published PyPSA-Eur conclusions survive a grid of weather and cost years?

Lead `extra-open-energy-system-modeling-specification-curve-pypsa-conclusions`. Written 2026-12-02 (NZDT) after
`SCOPING.md`, before any solve of the grid below.

**Seen before this plan:** the abstracts and full texts of the six claim papers (ledger A1-A6); PyPSA-Eur's code and
default configuration; solve times and solver statuses of the timing probe; and two objective values of one probe
network, both disclosed in `SCOPING.md`: the cuOpt optimum and Gurobi's sub-optimal value. That probe used PyPSA-Eur's
default configuration (today's wind, solar and conventional plants kept, 2050 costs, CO2 cap zero, 2013 weather,
optimal transmission). The grid below is greenfield, so that network is **not** one of its cells. No claim quantity
(a cost ratio, an expansion volume, a near-optimal minimum) has been computed for any network.

## 0. Design

**Model.** PyPSA-Eur v2026.09.0 (commit c820901, plus `code/setup/patches/0001`, which fixes the live Instrat price
download and does not touch the electricity model). Electricity only (`sector.enabled: false`), 40 nodes (the
version's minimum: one per country or synchronous zone), 3-hourly time averaging, technology-data v0.15.0 (the
version's default), overnight foresight. Generation and storage are built greenfield, as in the claim papers: only
hydro plants (power plant filter `Fueltype == 'Hydro'`) and today's transmission grid exist. "Today's grid" is
PyPSA-Eur's default: the OpenStreetMap network plus the projects it adds (TYNDP 2020, German NEP and manual entries
under construction, in permitting or confirmed). Today's wind and solar
are not imposed. Extendable: solar, single-axis solar, onshore wind, three offshore wind types, OCGT, CCGT, battery
and hydrogen stores. Linearised power flow, transmission losses as two tangents, PyPSA-Eur's seeded cost noise
(seed 123).

**Solver.** Gurobi 13 (the owner's academic licence), barrier, crossover off, PyPSA-Eur's `gurobi-default` option
set, 8 threads, 2-hour limit. In the probe this set solved the 40-node network to optimality in 649 s. Three solves
run at a time. A solve that does not end optimal is retried once with PyPSA-Eur's `gurobi-numeric-focus` set. If it
still fails, it is recorded as failed and its cell drops out of the claims that need it (listed, never silent).
PyPSA-Eur already refuses solutions with a solver warning.

**Specification grid (cells).** Weather year × cost year:
- weather years: the ten for which PyPSA's archive serves pre-built ERA5/SARAH3 cutouts (2009, 2010, 2012, 2013,
  2019-2024; ledger A8). Load comes from the same year (PyPSA-Eur's default, with synthetic load filling gaps);
- cost years: 2030, 2040, 2050 (technology-data v0.15.0 projections; SCOPING.md explains why release vintages are
  not an axis).

That makes 30 cells. Each claim is tested in every cell, at the CO2 level its paper used.

**Runs per cell** (code: `code/make_configs.py`, `code/specvariant.py`). The CO2 cap is relative to 1990 power-sector
emissions.

| run | CO2 cap | transmission | used by |
|---|---|---|---|
| e95-vopt | 95% cut | cost-optimal expansion | C1, C3 (reference) |
| e95-autarky | 95% cut | no cross-border flow or expansion | C1 |
| e95-v1.0 | 95% cut | volume at most today's | C3 |
| e95-v1.09 | 95% cut | volume at most 1.09 × today's | C3b (descriptive) |
| e95-v1.5 | 95% cut | volume at most 1.5 × today's | C3 |
| e100-vopt | zero | cost-optimal expansion | C2, C4, C6 (reference) |
| e100-autarky | zero | no cross-border flow or expansion | C6 |
| e100-lossless | zero | cost-optimal, losses switched off | C4 |
| e100-mga10-wind, -h2, -grid, -battery | zero | cost-optimal; minimise target with total cost at most 1.10 × e100-vopt | C2 |
| e100-mga8-wind, -h2, -grid (tier 2) | zero | as above with 1.08 | C5 |

Notes on the table:
- "Volume" is the sum of length × capacity over AC lines and DC links.
- "Autarky": at 40 nodes every AC line and 43 of the 50 DC links cross a border. The 7 links inside a country stay.
- Near-optimal budget: PyPSA's own formula, total cost = capex + opex (checked against `optimize_mga` on a test
  network).

## 1. Claims, statistics and decision rules

**Total system cost** = PyPSA statistics capex + opex, in EUR per year. For an autarky run, the annualised cost of
the removed cross-border lines and links is subtracted. Each paper's comparator has no cross-border capacity at all.

**Expansion volume** = sum of length × (capacity − today's) over AC lines and DC links, in TWkm.

**Rules.**
- A magnitude claim **holds** in a cell if its statistic has the published sign and at least half the published
  magnitude.
- A threshold claim holds if it clears the paper's threshold.
- **Essential** means the near-optimal minimum is positive and at least 10% of the least-cost value. **Not
  essential** means the minimum is below 10% of the least-cost value (or the least-cost value is zero).

| claim (ledger) | paper's statement | statistic per cell | holds if |
|---|---|---|---|
| C1 (A1) | Brown et al. 2018, electricity-only: costs without cross-border transmission 1.27 × those with optimal transmission | e95: cost(autarky) / cost(vopt) − 1 | ≥ 0.135 |
| C6 (A6) | Neumann 2021, fully renewable: no cross-border trade adds costs beyond 40% | e100: cost(autarky) / cost(vopt) − 1 | ≥ 0.40 |
| C3 (A3) | Frysztacki et al. 2021, 95% cut: grid expansion (today's grid against +50%) lowers costs by around 16% | e95: 1 − cost(v1.5) / cost(v1.0) | ≥ 0.08 |
| C4 (A4) | Neumann et al. 2022, 100% cut: disregarding losses overestimates optimal grid expansion by 20% | e100: volume(lossless) / volume(vopt) − 1 | ≥ 0.10 (if volume(vopt) is zero: holds if volume(lossless) > 0) |
| C2 (A2) | Neumann & Brown 2020, within 10% of the optimum: wind, some hydrogen storage and some grid reinforcement are essential; batteries are not | e100, 10%: minima of wind (GW), hydrogen storage (GWh), expansion volume (TWkm), battery (GWh) | wind, hydrogen and grid essential **and** battery not essential (the four parts are also reported separately) |

**Secondary, reported but not decision claims:**
- C3b: 1 − cost(v1.09) / cost(v1.0), against Frysztacki's "the first 9% of additional capacity saves up to 8%".
- C5 (A5): Neumann & Brown 2023, within 8%: grid reinforcement, long-term (hydrogen) storage and wind are important.
  Tier-2 runs, essential as defined above. Its paper's statements are shares over cost samples, which this grid does
  not reproduce.
- For every claim, the share of cells where the published sign holds.

**Per-claim verdict.** Over the cells where the claim can be assessed (all its runs optimal):
- **Robust** if it holds in ≥ 80% of them;
- **Fragile** if it holds in 20-80%;
- **Not reproduced** if it holds in < 20%.

A claim with fewer than 15 assessable cells gets no verdict.

**Hypothesis H1.** Published qualitative conclusions of PyPSA-Eur studies survive variation in weather year and cost
year in a standard coarse configuration.
- **Supported** if at least 4 of the 5 decision claims are Robust.
- **Refuted** if at most 2 are Robust.
- **Inconclusive** otherwise, or if fewer than 3 claims get a verdict.

**Expectations stated in advance.** The two grid-expansion claims, C3 and C4, were made at 250-256 nodes, where
intra-country bottlenecks drive the benefit of expansion. At 40 nodes those bottlenecks are invisible, so smaller
effects are expected there. A Fragile or Not-reproduced verdict for them is primarily a statement about resolution,
and the report will say so. C1 and C6 compare countries and suit a one-node-per-country model (Brown et al. used one).

**Order and stopping rule.**
- Builds and solves go weather year by weather year in this fixed order: 2013 first (the year most claim papers
  used), then a shuffle seeded with 20261203: 2021, 2012, 2022, 2020, 2010, 2023, 2024, 2019, 2009.
- Within a year, all three cost years and all tier-1 runs are done. Near-optimal runs follow their e100-vopt
  reference. Tier 2 starts only after every tier-1 year is done.
- **No new solve is launched after 2026-12-06 12:00 NZDT.** The VM allocation ends on 2026-12-09, and analysis, report
  and review must fit before then.
- The analysis uses every cell complete at that point. The stopping time is fixed here and does not depend on results.

## 2. Leakage audit (G1)

- No claim statistic has been computed. The two objective values seen belong to a probe network that is not a cell
  (it is brownfield), and a single objective value cannot decide any claim: every claim compares two runs or uses a
  near-optimal minimum.
- Thresholds, definitions, cells, order and stopping time are fixed here, before the first build of the grid.
- `code/analyse.py` is committed before it is run on solved networks. The solved networks stay outside git (about
  50 MB each); the per-run summary table is committed.

## 3. Other gates

- **G2:** `tools/coverage.py` stages: cells planned, builders done, runs launched, runs optimal, runs failed (with
  reason), and assessable cells per claim.
- **G3:** `results/plausibility.md` before the report. It records:
  - least-cost system cost per MWh, against the published range (Brown et al. 2018: EUR 179 bn per year for Europe's
    electricity at 95%);
  - wind and solar shares against the claim papers;
  - one cell traced by hand: the CO2 constraint's right-hand side; zero cross-border flow in the autarky runs; binding
    volume limits; near-optimal total cost ≤ (1 + slack) × the optimum;
  - invariants: cost(v1.0) ≥ cost(v1.09) ≥ cost(v1.5) ≥ cost(vopt) in every cell (the second is guaranteed by
    construction), and cost(autarky) ≥ cost(vopt) before the subtraction.
- **G4/G7:** no labelled or classified data in this study; not applicable.
- **G5/G6:** overclaim check and attribution ledger before the review.

## 4. Compute and data

- CPU: 28 cores, 93 GB RAM, three Gurobi solves at a time (5-6 GB each, plus the PyPSA model).
- Builds: PyPSA-Eur's data archive (`code/setup/archive_sources.yaml`); ten cutouts of about 6.6 GB each.
- Tier 1: 360 solves at about 11-13 minutes each, about 26 hours. Tier 2: 90 more.
- All inputs are open; the only licence is Gurobi's.
- Software: PyPSA 1.2.4, linopy 0.8.0, Gurobi 13 (pixi environment of v2026.09.0).

## 5. Limits stated in advance

- **Resolution.** 40 nodes and 3-hourly steps, against 37-1,024 nodes and 1-3 hourly steps in the papers.
  Resolution is the biggest axis this grid cannot vary.
- **Different model versions and cost data.** The papers used PyPSA-Eur versions from 2018-2023 and older cost
  data. This study asks whether the conclusions hold in today's model across weather and cost years. It does not
  re-run the original studies.
- **Electricity only.** Brown et al. 2018's headline is sector-coupled; only its electricity-only scenario is tested.
- **Fixed CO2 levels.** Each claim is tested at its paper's level (95% or 100%). Neumann & Brown 2020 also report
  80% and 95%.
- **Near-optimal tests are single minimisations, not the whole near-optimal space.** "Essential" uses a 10%
  threshold chosen here.
- **Weather years** are the ten served pre-built; 2011 and 2014-2018 are missing.
- **Partial grid.** If the stopping time cuts the grid, the verdicts rest on fewer weather years. The count is
  reported with every verdict.
