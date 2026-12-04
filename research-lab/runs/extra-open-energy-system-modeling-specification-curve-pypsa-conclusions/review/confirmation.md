# Confirmation pass: PyPSA-Eur specification curve

Same reviewer (Fable 5.2), 2026-12-05 11:55 NZDT, against commit 792f34a and D6. No optimisation was run.

## Verdict: confirmed, publish

All eleven findings are fixed as stated. The two small edits under "New problems" are worth making on the way out,
but neither needs another pass.

## Checks re-run

- `overclaim_check.py --verify`: G5 passed (52 rows; the row I disputed, on the paper's code, is replaced by corrected sentences).
- `attribution.py check`: G6 passed (13 claims).
- New numbers against `results/tables/exploratory.json`, all matching:
  - reservoir-only basis: C1 29 of 30, median 17.6%; C6 0 of 30, median 30.4%, range 24.6-37.8%;
  - all hydro excluded: C1 30 of 30, median 20.9%; C6 8 of 30, median 34.9%;
  - hydro and grid excluded: C6 24 of 30;
  - C6 at the 20% rule: 30 of 30, minimum 22.1%;
  - hydrogen: positive in 4 cells at 10% slack and 11 at 8%, 7 between, at most 16.0% at 8%, essential in 3.
- These also equal my own first-pass figures (`reviewer_checks/cost_basis_check.txt`, `tables_check.py`).
- `coverage.json`: solves 444 ok plus 6 planned fallbacks, 450 in all.
- Croatia: confirmed in a solved network. Its one electricity node is the only one without a gas option.
- `report.html` carries the new sections and this study's own meta description.
- Plain terms: 297 words, accurate, and now fair to the original authors on C1 (about 21% on their accounting) and
  on hydrogen (26 of 30 runs; 11 at 8%).

## Findings from the review

| # | finding | status |
|---|---|---|
| 1 | Cost basis and ledger A12 | Fixed. A12 corrected, A13 added, reservoir-only row in the table, verdict block and limits reworded. The verdict argument is now stated correctly |
| 2 | Meaning of "Refuted" | Fixed in the report: the verdict line carries the distinction, the C6 rule-type check is shown as post hoc, and "rests on C6 alone" is stated. The `leads.json` part (preregistered H1 as `hypothesis`, a `verdict_note` with the distinction) is still to do at publication |
| 3 | Hydrogen close to the line | Fixed. The 8% counts are in the bullet, the table and plain terms. The chosen wording is accurate; I accept it in place of "nearly reproduced" |
| 4 | Substitution table | Fixed. Captioned as one feasible system, curtailment row dropped, loss dump stated with a suitable hedge |
| 5 | Retried solves | Fixed. Named in the report, flagged as upper bounds, recorded in `coverage.json` |
| 6 | Hydrogen measure | Fixed, with one overstatement (new problem 1) |
| 7 | Process wording | Fixed (D3 edit in the analysis sentence; G5 rows 5 and 41 backing) |
| 8 | C4 wording | Fixed (both phrasings, two-tangent model, A4 note) |
| 9 | Gas at 39 of 40 nodes | Fixed and verified |
| 10 | Licence lines in solver logs | No change needed; logs remain untracked |
| 11 | Reproducibility | No change needed; stated in the report |

## New problems

1. **Minor: the hydrogen-measure bullet states an unconfirmed point as fact.** It says PyPSA-Eur of that period
   modelled hydrogen as a storage unit with a fixed energy-to-power ratio. My review inferred this from the paper's
   GW axes and the C6 repository's config, and said it was not confirmed in the C2 paper's code. **Fix:** write
   "appears to have modelled" or cite the C2 paper's own configuration.
2. **Minor: ledger A13's `checked_at` is 07:20, after the commit that contains it (07:10:56).** The time was not
   taken from the clock. **Fix:** correct it (the ledger file was last written at 07:09).

## At publication

- Set the lead's `hypothesis` to the preregistered H1, keep the scouted wording in a note, and write the
  `verdict_note` so that "Refuted" cannot be read as "weather or cost year overturns the conclusions".
- Take any further number that needs a solved network before the VM ends on 2026-12-09.
