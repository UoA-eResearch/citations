# Deviations from plan.md

## D1 — 2026-12-05 09:30 NZDT — quality-code rule for secondary 8, structural check, and the G3 benchmark (before any backtest)

All made from the HMD methodology reports and file metadata. No inflow value, trend or loss has been looked at.

- **Structural check (plan section 0): no change needed.** HMD Report 2's site table describes the nine series as
  non-overlapping:
  - Manapōuri 99550 is "local inflows with no Mararoa input" and excludes Te Anau;
  - Natural Pūkaki 98770(1) excludes Tekapo's outflow;
  - Wānaka's outflow does not include Hāwea, which joins the Clutha downstream;
  - Ōhau 98614(3) is the Ōhau inflow routed through Ōhau B and C.

  Natural Taupō 62790 excludes the Tongariro Power Development diversions, which the report describes as "less flow
  than the actual total inflow". That understates Taupō's energy and becomes a limit, not a change.
- **Secondary 8: quality codes.** Report 2 assigns quality codes to whole periods, and most lakes carry 320
  ("manufactured via calculations or models") for 1931-2025, so dropping every synthetic-coded year would drop
  everything. The rule fixed in `code/backtest.py` drops member years whose window contains any day coded:
  - 100 (missing);
  - 310 (correlation);
  - 330 (median flow);
  - 335 (small gap filling);
  - 340 (replicated);
  - 350 (unknown origin).

  Codes 200 (actual), 301 (arithmetic), 320 and 325 (manufactured, the base code of whole series) are kept. In the
  built series, only Waikaremoana carries any such day (code 335).
- **Specific energy.** The latest dated row for each lake is used. For six lakes it is dated 2030-12-31, but its
  ratio is identical to the latest row on or before 2025-12-31 (checked for all nine).
- **G3 benchmark (plan section 5).** No published figure for mean controlled-lake natural inflow energy was found
  in the time available. The check is therefore a range: mean annual NZ energy inflow should lie between 10 and 24
  TWh. The upper end is the order of total annual hydro generation (about 24-26 TWh, MBIE), which also includes
  run-of-river tributaries. This is weaker than the planned comparison, and the report says so.
