# G4 audit brief (plan section 2)

You are auditing a seeded random sample of rows from a table of seasonal rainfall outlooks transcribed from the
Island Climate Update bulletin. For each audit row, check the three printed probabilities (below, normal, above)
against the bulletin itself. You work only from the material below, in
`/mnt/citations/research-lab/runs/blue-pacific-icu-outlook-proper-score-verification/`:

- `data/audit/key.csv`: one line per audit row. `aid` is the audit id. `p_below`, `p_normal` and `p_above` are the
  values in the frozen table, rescaled to sum to 1; `sum_raw` is the printed sum, usually 100. Multiply each by
  `sum_raw` to get the printed integers, for example 0.25 × 100 = 25. `method` says where to look:
  - `strip`: the printed row, cut from the page, labelled with its `aid` in red, in `data/audit/strips_NN.png` (12
    per sheet, in `aid` order). In side-by-side layouts the strip runs to the page edge and may also show the SST
    table's values. The rainfall value is the **first** set of numbers after the island-group name.
  - `html`: the raw table-row text from the issue's HTML page, in `data/audit/html_rows.txt`, keyed by `aid`.
  - `image`: the two page halves listed in `data/audit/image_rows.csv` (`data/pages_B/<issue>_top.png` and
    `_bottom.png`). Find the rainfall outlook table, not the SST table, and the row for that island group.
  - `page`: the full page image `data/pages/<issue>.png`. Find the rainfall outlook table and the row.
- Open nothing else in the run folder: no other CSV, JSON, log, PDF, HTML or code.

Write `data/audit_checked.csv` with the header `aid,printed_b,printed_n,printed_a,match,note`:
- `printed_*` are the integers you read in the bulletin for that row;
- `match` is 1 if all three equal the table's values (after multiplying by `sum_raw` and rounding), otherwise 0;
- `note` is empty unless something needs saying, such as an unreadable digit (write `?` in that field and
  `match` 0) or a row you could not find.

Your final reply gives the number of rows checked, the number with `match` 0, and the `aid` of each mismatch with
what the table says and what the bulletin says. Do not describe anything else on the pages, in particular any text
about observed rainfall.
