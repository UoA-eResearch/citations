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
