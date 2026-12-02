# Scoping before the plan (2026-11-26)

Lead: `extra-open-energy-system-modeling-specification-curve-pypsa-conclusions` (value 7, cost 6). Chosen as the
next lead after the OpenNeuro multiverse was published: the Signature Research Area queue is exhausted for now
(`movement-akl-crl-full-timetable-reliability` is collecting data until Auckland Transport announces the full CRL
timetable; `frontier-photonic-inverse-design-seed-budget` was skipped on 22 October), and in the general ranking
the ten leads above or level with it were skipped earlier (README). It ties with
`extra-open-energy-system-modeling-reproducibility-rerun-audit` (7/6); this one goes first because the audit's
main mitigation, notifying authors, is something the lab does not do.

Nothing in this file involves a model run, a solved network or a result. `plan.md` comes next and must be committed
before any solve.

## Novelty (OpenAlex, 2026-11-26)

Close work found, none of it conclusion-centric:
- Frey et al. 2025, Nat. Commun. (10.1038/s41467-025-67593-9): 11,000+ scenarios for the German power system,
  varying inputs and method choices, evaluated on several criteria. A scenario-space method, not a re-test of
  published claims from other studies.
- Gøtske et al. 2024, Nat. Commun. (10.1038/s41467-024-54853-3): a sector-coupled European system designed against
  60 weather years.
- van Greevenbroek et al. 2025, Nat. Sustain. (10.1038/s41893-025-01556-2), and Grochowicz et al. 2023: near-optimal
  spaces across weather years.
- Karkossa et al. 2026, arXiv:2610.39859: which wind and solar modelling choices matter for European system
  configuration.
- Müller et al. 2026, arXiv:2606.16469: probabilistic technology tipping points.

Open so far: taking a handful of published qualitative claims of PyPSA-Eur-based studies and asking, claim by claim,
in what share of a defensible specification grid each one survives. To check before the plan: the papers citing
Frey et al. 2025 and Karkossa et al. 2026, and a full-text search for "specification curve" or "multiverse" with
PyPSA.

## Feasibility probes (metadata only)

- **Weather years without a Copernicus key:** PyPSA's data archive (`data.pypsa.org/workflows/cutout/v1.0`,
  dataset "cutout v1.0", added 2026-01-13 in `pypsa-eur/data/versions.csv`) serves pre-built
  `europe-<year>-sarah3-era5.nc` cutouts for 2009, 2010, 2012, 2013 and 2019–2024 (2011 and 2014–2018 return 404);
  about 6.6 GB each. Eight or more weather years are available without an account.
- **Download speed:** 200 MB in 12 s from data.pypsa.org (about 17 MB/s), so ten cutouts take about an hour.
- **Machine:** 28 cores, 93 GB RAM; /mnt/data has 183 GB free (the lead estimates 110 GB).
- **Still to check:** the technology-data releases (cost vintages) and which PyPSA-Eur version each can drive; HiGHS
  solve times at 37 and 60 nodes, 3-hourly, electricity only; whether each candidate claim can be expressed in the
  electricity-only model (a hydrogen-backbone claim needs the sector-coupled model, which is far heavier).

## Update 2026-11-27: novelty closed, claim pool, cost axis

**Novelty passes.** The 16 works citing Frey et al. 2025 include one more scenario-space method (Fattahi et al. 2026,
Adv. Appl. Energy, 10.1016/j.adapen.2026.100308: 13,200 runs of a Dutch model) and nothing that re-tests published
claims. A full-text search for PyPSA together with "specification curve", "multiverse", "robustness of conclusions"
or "published claims" (2023 on) returns three unrelated works.

**Claim pool (to be fixed by rule in plan.md).** Articles citing the PyPSA-Eur paper (Hörsch et al. 2018,
10.1016/j.esr.2018.08.012; OpenAlex W2805137640; 280 articles), in citation order, whose own model is PyPSA-Eur for
Europe and whose abstract states a conclusion about the power system. Read so far (abstracts; full texts of five from
arXiv, kept outside git):
- Brown et al. 2018 (962): "in all scenarios, an expansion of cross-border transmission reduces system costs"; the
  electricity-only scenario's ratio of costs without to with optimal transmission is 1.27 (one node per country, 95%
  CO2 cut). The comparator is *no* cross-border transmission; the standard workflow's lowest level is today's grid,
  and "expansion from today's grid lowers cost" holds in any linear model by construction.
- Neumann & Brown 2020 (242; 100 nodes, 2-hourly, 80/95/100% cuts): within 10% of the optimum, wind (onshore or
  offshore), some hydrogen storage and some grid reinforcement are essential. Needs minimisation runs (MGA).
- Frysztacki et al. 2021 (177; 37-1,024 nodes, 2013 weather, 95% cut): grid expansion lowers costs by about 16%
  (256 nodes, today's grid against +50%); the first 9% of extra capacity saves up to 8%. Its resource-resolution and
  bottleneck claims need up to 1,024 nodes.
- Schlott et al. 2018 (125): needs climate-model weather; Grochowicz et al. 2023 (107): needs near-optimal-space
  intersections over 41 years.
- Neumann et al. 2022 (104; 250 nodes, 2-hourly): disregarding transmission losses overestimates optimal grid
  expansion by 20%. A paired lossless/lossy run.
- Rahdan et al. 2024 (96; 181 nodes, 2-hourly): distributed PV lowers power-sector system cost by 1.4%. Needs the
  experimental distribution-grid configuration; to check.
- Neumann & Brown 2023 (71): within 8% of the optimum, some grid reinforcement, long-term storage and large wind
  capacities are important. MGA again.
- Skipped for scope: reviews, sector-coupled-only claims (Neumann et al. 2023 Joule, Victoria et al. 2020 and 2022,
  Hofmann et al. 2025), other regions, other models.

Many "adding option X lowers cost" claims are guaranteed in a linear model (adding an option cannot raise the
optimum), so only their magnitudes, and claims about which technologies are needed, can fail.

**The cost axis has to change.** The technology-data releases that PyPSA-Eur v2026.09.0 supports (v0.13.2-v0.15.0)
are not five vintages: for the key technologies, the 2050 costs of v0.9.2, v0.11.0 and v0.13.x are identical, and
v0.14.0/v0.15.0 are the same numbers scaled by about 1.26 (a currency-year change to EUR 2025), which leaves a
cost-optimal solution nearly unchanged. Published studies differ instead in the cost year they assume. Within v0.15.0,
2030 to 2050 costs fall unevenly (solar -25%, battery storage -47%, electrolysis -33%, onshore wind -7%), so the
cost axis will be the cost year (2030, 2040, 2050).

## Update 2026-12-02: solver timing (no model output read)

- The 40-node, 3-hourly, electricity-only LP has 7.27 million rows and 3.22 million columns (3.14 million and 2.31
  million after presolve). 40 is v2026.09.0's minimum: one node per country or synchronous zone.
- HiGHS's default interior-point method (threads 4) ran 4 days 19 hours from 2026-11-27 without finishing. The run
  had no time cap.
- The pixi environment's HiGHS 1.13.1 was built without HiPO, so requesting it fell back to parallel dual simplex,
  still at 522,538 primal infeasibilities after 54 minutes. Stopped.
- With the solvers at hand, the planned grid of more than 1,000 solves is not feasible. Next: test a HiPO-enabled
  highspy wheel, HiGHS PDLP, and NVIDIA cuOpt (PDLP on the A100) on the same LP with a hard time cap, and consider
  temporal segmentation. Only solve times are read.

## Update 2026-12-02 (later): GPU solver works

- With the owner's permission the vLLM container was stopped (`docker stop vllm`; restart with `docker start vllm`).
  NVIDIA cuOpt 26.10 (open source, `cuopt-cu12`) solved the 40-node LP, exported to MPS (581 MB) from
  `n.optimize.create_model()`, to optimality (relative tolerance 1e-4) in **769 s** on the A100; PDLP won the
  concurrent race against barrier and dual simplex.
- **Disclosure:** the cuOpt log printed that solve's objective value (one total-cost figure for 2013 weather, 40
  nodes, optimal transmission expansion, default CO2 budget and cost year). It was seen before the plan. It is a single
  cell of the grid and no claim test can be computed from it (every claim compares two solves or uses near-optimal
  runs); it is recorded here and will be listed in plan.md's "seen before this plan".
- HiGHS PDLP on 16 CPU threads ran 41 minutes on the presolved LP (2.2 million rows) without converging and was
  stopped. The PyPI highspy wheel (HiGHS 1.16) also lacks HiPO.
- The owner supplied a Gurobi academic WLS licence (`~/gurobi.lic`); Gurobi barrier timing (8 threads, crossover off)
  is under way.
- At about 13 minutes per solve on one GPU, the planned grid (about 120 specifications x 11 solves) would take about
  12 days; near-optimal solves warm-started from the optimum, or Gurobi solves running in parallel on the CPU, may cut
  that. Decided once Gurobi's time is known.

## Update 2026-12-02 (night): Gurobi probe, VM end date

- Gurobi 13 barrier (8 threads, crossover off, tolerances 1e-5) stopped after 727 s and 92 iterations with status 13
  (sub-optimal): primal infeasibility rose over the last iterations, a numerical stall rather than a time limit.
- **Disclosure (second value seen):** the end of that log, read to diagnose the stall, printed its sub-optimal
  objective for the same single cell as the cuOpt value above (2013 weather, 40 nodes, optimal transmission, default
  CO2 budget and cost year), within 0.3% of it. Same cell, no claim test computable; listed in plan.md's "seen before
  this plan". From here on, probes write only status, time and iteration counts, and logs are not read.
- Re-probing with PyPSA-Eur's own option sets (`gurobi-default`, `gurobi-numeric-focus`), 8 threads each, 40-minute cap.
- The VM allocation ends 2026-12-09 (owner, 2026-12-02). The plan's grid must be sized so that solves, analysis,
  report and review finish before then, with margin; a grid that cannot finish is not started.
- Probe outcome (status and time only): `gurobi-default`, 8 threads, optimal (status 2) in 649 s, 114 barrier
  iterations; `gurobi-numeric-focus`, 8 threads, stopped at the 40-minute cap (status 9) after 60 iterations. The
  default set is the plan's solver; numeric focus is kept only as the one retry, with its 2-hour limit.
