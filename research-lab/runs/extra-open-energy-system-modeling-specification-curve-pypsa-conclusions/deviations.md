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
