# Deviations from plan.md

## D1 — 2026-12-03 00:04 NZDT — before any claim statistic (implementation brought in line with the plan)

Found when the first e100 run failed: the hook found no CO2 constraint to set to zero, because the network had no
emitting technology at all.

1. **Gas plants missing.** The plan makes OCGT and CCGT extendable everywhere. In PyPSA-Eur v2026.09.0, extendable
   conventional generators are only attached where an existing plant is. The hydro-only plant filter therefore
   removed gas entirely, so the "95%" runs could not burn any gas. Fixed with `everywhere_powerplants: [OCGT, CCGT]`,
   which adds zero-capacity gas at every node (39 of 40) after the filter.
2. **CO2 cap too loose.** The plan defines the cap relative to 1990 **power-sector** emissions. The configs used
   v2026.09.0's relative budget, whose 1990 baseline is economy-wide (cap 230 Mt, about three times too loose). Fixed
   with an absolute cap: 5% of PyPSA-Eur's electricity baseline `co2base` of 1.487 Gt (v0.13.0 config), i.e.
   74.35 Mt per year. The zero cap of the e100 runs is unaffected.

Consequences:
- The first seven solves (weather 2013, cost year 2030) were stopped or discarded. They are kept outside the results
  in `/mnt/work/pypsa/discarded_D1/`, and none of their outputs was read (only solver status lines).
- The builds of 2013, 2021 and 2012 were redone from the plant list onward.
- No threshold, cell, claim or stopping time changed.

## D2 — 2026-12-03 01:30 NZDT — weather year 2024 load (before any 2024 result; no effect on load values)

The three 2024 builds failed: PyPSA-Eur's synthetic load, used to fill gaps in the reported load, covers 1941-2023
only, and the script indexes it by the run's snapshots. For 2024 alone, `load.supplement_synthetic` is switched off.

The supplement is the last step of `build_electricity_demand.py`. It fills only values still missing after
PyPSA-Eur's own interpolation (gaps of up to 6 hours) and week-copy filling (`combine_first`). A test build with the
supplement off passed the script's own assertion that no value is missing: 34 countries, 8,760 hours, the same
country set as 2023. The 2024 load is therefore the one the plan's setting would produce if the synthetic data
reached 2024. The other nine years keep the default.

The scheduler was restarted to pick this up. The new instance adopts the solves and build that were running (it
reads their launches from `grid_log.jsonl` and waits on their processes), so nothing was solved twice. It dropped and
then requeued the 2024 cells. No threshold, cell, claim or stopping time changed.

## D3 — 2026-12-03 01:55 NZDT — analysis check of autarky flow (found by the G3 mechanics check; no claim statistic computed)

`code/analyse.py` measured cross-border flow in the autarky runs as the largest |p0| on cross-border lines. In
PyPSA's loss approximation, a line's p0 also carries half its loss variable. On the idle cross-border lines of the
autarky runs the solver sets that variable positive: both ends draw power into "losses" (up to 10 MW at the 95% cut
and 20 MW at zero emissions in weather 2013 / cost year 2030; 1.5 and 2.7 TWh a year). Net flow, (p0 − p1) / 2, is
exactly zero there and DC links carry nothing, so no electricity crosses a border. The dump is free, like curtailing
wind or solar, which already costs nothing, so it does not change the cost of a run. The invariant now uses net flow;
with p0 it would have failed every autarky run. `code/plausibility_checks.py` (new, G3) prints the mechanics of one
cell without any claim quantity.

## D4 — 2026-12-03 02:08 NZDT — weather year 2009 load (before any 2009 result)

The three 2009 builds failed PyPSA-Eur's check that the load has no missing values. `build_electricity_demand.py` in
v2026.09.0 reads reported load only for 2010-2025, so for 2009 the synthetic load (which covers 1941-2023) supplies
all of it. That dataset has no Kosovo. In 2010-2023 the script fills Kosovo with its 2024 profile; for 2009 that
fill cannot place values, and Kosovo stayed empty.

`code/setup/patches/0002-load-xk-before-2010.patch` fills Kosovo in such a year with the same 2024 profile, after the
synthetic step. Years that built without it have no missing values, so they are unaffected (the patch acts only on
missing values).

What this means for 2009, stated because it differs from the other nine years: 33 of the 34 countries' 2009 load is
the weather-driven synthetic series, not reported load (Kosovo is the 2024 profile, as in 2010-2023). Its level
matches the other years: 3,244 TWh in total, against 3,191-3,295 TWh for 2010, 2012, 2013 and 2019 (Germany 510 TWh,
against 497-537). The plan's wording ("PyPSA-Eur's default, with synthetic load filling gaps") covers this, since the
gap is the whole year. As an exploratory check, not a preregistered one, the report also gives every verdict without
2009. No threshold, cell, claim or stopping time changed. The scheduler was restarted (running solves adopted).

## D5 — 2026-12-05 06:43 NZDT — analyses added after the preregistered results (labelled exploratory in the report)

`code/analyse.py` ran unchanged at 06:23-06:31 on 2026-12-05. Added afterwards, none of which changes a preregistered
statistic, threshold or verdict:

1. **Without weather year 2009** (`code/exploratory.py`): announced in D4 as exploratory, before any 2009 result.
2. **Cost basis of C1 and C6** (`code/exploratory.py`), thought of after the results were known: the preregistered
   total system cost includes the annualised capital cost of the existing hydro plants (EUR 56.3 bn a year, the same in
   every run) and of today's grid capacity (EUR 12.5-15.1 bn) in both terms of each ratio. Two variants exclude them.
   This is post hoc. The preregistered basis matches the only cost computation in the C6 paper's public code (ledger
   A12), so it remains the decision basis.
3. **Figures** (`code/figures.py`, from `claims.csv` only), **coverage stages** (`code/coverage_stages.py`), **hand
   traces** (`code/g3_traces.py`, seed 20261205) and the mechanics check over all 30 cells (G3): gate and
   presentation scripts, not analyses.

## D6 — 2026-12-05 07:08 NZDT — changes after the independent review (all after the results)

The Fable 5.2 review (`review/review.md`, 2026-12-05) found no error in any preregistered statistic and asked for
edits. Changes, none of which alters a preregistered statistic, threshold or verdict:

1. **Cost basis of the C6 paper corrected.** D5 and the report said the preregistered basis matches the C6 paper's
   code. It matches the formula only: the PyPSA-Eur version that code pins (ae092f0, v0.1.0) gives reservoir hydro
   zero capital cost unless configured, and its config does not configure it, while today's model charges EUR 24.1 bn
   a year. Ledger A12 is corrected, A13 added (Brown et al. 2018 treat all hydro as amortised), and
   `code/exploratory.py` gains a basis that excludes reservoir hydro only. On each paper's own basis its verdict is
   unchanged (C6 0 of 30, median 30.4%; C1 30 of 30, median 20.9%). Post hoc.
2. **C6 rule type** (`code/exploratory.py`): at half its published magnitude (20%), the rule C1 is judged by, C6
   would hold in 30 of 30 cells and H1 would be Inconclusive. Post hoc; the plan's full 40% stands.
3. **Hydrogen at 8% and 10% slack** (`code/exploratory.py`, from `claims.csv`): the minimum is above zero in 11
   cells at 8% and in 4 at 10%, so dropping hydrogen costs between 8% and 10% extra in 7 cells. Reported beside C2.
4. **Retried solves.** The six analysed solves from the preregistered numeric-focus retry are now recorded in
   `coverage.json` as planned fallbacks (`code/coverage_stages.py`) and named in the report. Four of them are
   non-zero hydrogen or battery minima; no verdict depends on them.
5. **Wording.** The verdict states that Refuted counts conclusions reproduced and that none of the three failures
   depends on weather or cost year; the substitution table is captioned as one feasible system and its curtailment
   row dropped (near-optimal runs can discard energy as line losses at no cost); the C4 published figure, the
   two-tangent loss model, gas at 39 of 40 nodes (none in Croatia), hydrogen measured as stored energy and the D3
   edit to `code/analyse.py` are stated; two quotations of paper text were paraphrased.

First-version outputs are in git (commit 45efdd9).

## D7 — edits from the confirmation pass (2026-12-05 11:53 NZDT; after review)

The confirmation pass (review/confirmation.md) confirmed every D6 fix and asked for two minor edits:
1. **Hydrogen-measure limit.** The report now says PyPSA-Eur of the C2 paper's period "appears to have modelled"
   hydrogen as a fixed-ratio storage unit, and that this is inferred, not confirmed in that paper's code.
2. **Ledger A13 `checked_at`.** The time written (07:20) was later than the commit that contains it (792f34a,
   07:10:56). It did not come from the clock. It now says the check was before 07:10 and the minute was not
   recorded.

No number or verdict changed.
