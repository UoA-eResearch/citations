Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: energy-movement-rooftop-solar-equity-cost-shift

Started 2026-12-08 at about 23:55 NZDT. I am the reviewer of `review/review.md`, now checking D8 (commit 6af80238)
against the files. The new scripts are in `review/reviewer_checks/`:
- `d8_classifier_diff.py` and its `.txt` output;
- `d8_table_diff.txt`;
- `d8_recompute.py` and `d8_recompute.json`;
- `s7_parser_postfix.py` and its `.txt` output.

None of them imports lab code.

## Call: publish, after one consistency edit at publication

All six required and four recommended items are resolved, apart from the deviation count, which is resolved only
in part (item 6). The classifier fix changes no other EDB in any year the analysis uses, and every new number
reproduces from my own code. The edits introduced one inconsistency: the report counts nine deviations and cites
D9, but `deviations.md` ends at D8. Write a D9 or change the text before publishing.

## Did the classifier change touch any other EDB? No

- **What I compared.** I applied the old and new `kind()` rules, re-implemented from the diff, to every Schedule
  8(ii) component row of every EDB in DY2021, DY2022, DY2024, DY2025 and DY2026: 73,933 rows, network "All",
  latest version (`d8_classifier_diff.txt`).
  - 1,357 rows change class, 399 of them with non-zero revenue: Electra, Marlborough Lines, Network Waitaki,
    Scanpower, The Lines Company and The Power Company, all in DY2025.
- **Why the other EDBs are unaffected.** Only rows that are new-template, carry exactly the prefix "Distribution
  line charge revenue" or "Transmission line charge revenue", and belong to a residential group feed the D5a energy
  share (and so r, r_dist and r_strict). Of those, the only changes with non-zero revenue are Network Waitaki's
  DY2025 daily fixed charge, $10.86 M, which moves from unclassified to fixed.
  - Every change in the other five EDBs is in discount or variant prefixes ("… [Discounts]", "Distribution line
    discounts", "…$/kWh [Discounts]") or in combined "Total (distribution and transmission)" rows. D5a leaves all
    of these out of the share.
- **Other years.**
  - DY2022, used for S7, is old-template, and the new rule applies only to new-template rows (`if new …`).
  - DY2026 has no component rows; its scaled rate uses group totals only.
  - DY2024 matters only to the pilot, which was not re-run, and no row feeding a share changed there.
- **Output tables** (`d8_table_diff.txt`).
  - `edb.csv`, compared column by column with `data/v1_pre_d8/tables/edb.csv`: the only differences are Network
    Waitaki's r, r_dist and r_2026_scaled. All 29 EDBs still use the D5 share rule.
  - Every other build output is byte-identical (SHA-256), except the two tables D8 rewrote on purpose
    (`s11_edb_table.csv`, `s8_incidence.csv`).
  - `summary.json`: the analysis_set, H1, raw rate, S2, S3, S4 and S5 keys are unchanged. H1 does not read
    `edb.csv`.

## Required items

1. **Network Waitaki's rate: resolved.**
   - Waitaki: r 0.0447, r_dist 0.0384, scaled DY2026 rate 0.0546; C_e $3.34 / $5.35 / $8.02.
   - My recompute from the corrected `edb.csv` (`d8_recompute.json`) gives:
     - H2 20 / 13 / 8, median $7.24 / $11.59 / $17.39;
     - national AR $12,285,018 / $19,656,029 / $29,484,043 and C $6.27 / $10.03 / $15.04;
     - S9 $137.6 / $220.1 / $330.2 and S7 0.8953;
     - S6 DY2026 19 / 10 / 7, distribution-only 21 / 16 / 8, yield × 0.85 24 / 15 / 9, strict 16 / 11 / 6;
     - D5b 19 / 12 / 8 and 20 / 13 / 9.

     All of these equal `summary.json` and `d8_review.json`.
   - Every C_0.4 in `s11_edb_table.csv` matches mine (largest difference 0.0).
   - All 29 rows of Table 4 match `s11_edb_table.csv` (uptake share, r and C) and are ordered by C. The Waitaki row
     reads 3.1% / 0.045 / 5.35.
   - Energy shares run from 0.32 to 0.87, with a median of 0.54 and 19 of 29 above half, as the report says.
   - The meta description in `report.html` belongs to this study and reads "over $10 in 16 of 29 networks".
   - The verdict is unchanged: Refuted.
2. **S8 balance: resolved.** From my own unit table:
   - balanced, midpoint: −$6.56 / −$1.66 / +$0.87 / +$2.78 / +$4.16;
   - balanced, calibrated counts: −$6.93 / −$1.72 / +$0.95 / +$2.91 / +$4.35;
   - preregistered formula: −$9.62 / −$4.72 / −$2.32 / −$0.38 / +$1.60, with totals paid $16,619,342, saved
     $21,984,065 and AR $19,656,029.

   All equal `s8_incidence.csv` and `d8_review.json`; the balanced sum check is −4.7e−10. The Verdict bullet, the S8
   table (both rows), "In plain terms" ("about $4 … about $7") and "quintile-5 areas, on average" are all updated,
   and the report explains why the preregistered formula does not balance.
3. **The s = 0.25 leg: resolved.** The Verdict now reads "not fragile under the preregistered Tasman check; the
   s = 0.25 leg is thin". The figures reproduce: 20; 24 with yield × 0.85; 25 with the Westpower figure (6.13 kW,
   C $5.68 / $9.09 / $13.64), which the rule would call Inconclusive. The uniform cut needed is 11.45% with
   Westpower at the mean (report: 11.5%) and 29.95% without (report: 30%). At s = 0.30 and 0.35, 18 and 14 EDBs are
   under $10.
4. **Limits: resolved.** "It does not show" gains two bullets. One says the rate is an all-hours average, giving
   Vector's 1.8c against 3.5c and Westpower's 12.5-13.2c against 11.6c, and links this to the thin s = 0.25 leg.
   The other says C_e is an upper figure because recovery runs across all consumer classes.
5. **Synthetic numbers: resolved.** Data and method gives 67% and −6.9%, matching `synthetic_summary.json`
   (0.67 and −0.0693), and labels −6.2% as from the superseded run. "Exact counts" says about 7%. No other 6.2% or
   65.5% remains in the report; the 6.2% in Table 4 is Aurora's uptake share. D3 and D7 keep their original text,
   which is the correct historical record, and D8 item 5 corrects them.
6. **Wording: resolved, except the deviation count, which is resolved only in part.**
   - The S4 wording is resolved: it now reads "consistent with ownership and housing type being strongly
     associated with uptake … S4 has no income variable".
   - "A model with tenure and housing type but no NZDep" now appears in both the abstract and S4.
   - The deviation count is now wrong the other way. The report says "Nine deviations are recorded", the header
     says "(D8, D9)" and the Deviations list ends with "D9 … see deviations.md". `deviations.md` has D1-D8 only
     (`grep -c '^## D'` gives 8). See the edit below.

## Recommended items

1. **Suppression wording: resolved.** "In plain terms" now reads "Each of the four ways we tried of counting the
   streets where counts are hidden…". The Verdict bullet lists the four treatments, which is acceptable.
2. **S7 parser caveat: resolved.** The report cites my pre-fix check and says so. After the fix, one parsing rule
   on the same 25 EDBs gives DY2022/DY2025 = 1.073, a fall of about 7% rather than about 6%; the two rules mixed
   give 1.112 (`s7_parser_postfix.txt`). This is optional. If it is changed, the report should say "about 6-7%".
3. **Coverage stage for the units: resolved.** The report now says "H1 uses 1,880 of 1,980 harmonised units: 99
   have no NZDep decile and 1 has no households". This matches `coverage.json`.
4. **G3 invariants: resolved.** Both are in `results/plausibility.md` and both hold: Σ paid = Σ saved = AR in the
   balanced S8, and every energy share lies strictly between 0 and 1.
5. **S9 system-size note: added.**

**Gates.**
- G5 passes (142 rows, `--verify`).
- G6 passes (13 claims).
- The G2 coverage report is unchanged and complete.
- "In plain terms" is 297 words, inside the 300-word limit.

## Problems the edits introduced

1. **(Required at publication) Deviation count and the D9 reference.** Write a D9 entry for this confirmation pass,
   even if it records only "no change", or change "Nine" to "Eight" and remove the "(D8, D9)" and "D9" references.
   Also change "Confirmation pass … pending" in the Review section to this pass's outcome.
2. **(Optional) The first-version rows in `results/plausibility.md` section 2 are not labelled as such.** Section 2
   keeps them: r_e 0.026 to 0.141 (beside a new "r_e after D8" row), national AR $19.8 million, S9 $222, and the
   Westpower check's "20 and 13". These are a faithful record of the first run. A one-line note that section 2
   shows first-version values, except the rows marked D8, would stop them being read as current.
3. **(Optional) The S7 caveat says "about 6%"; after the fix it is about 7%** (recommended item 2).

Nothing else changed in H1. The H2 verdict, the D5b verdicts and the S6 conclusions at s = 0.40 are as before the
fix, with every count one higher or unchanged. All the new numbers I checked agree to the stated rounding with
`summary.json`, `d8_review.json`, `s11_edb_table.csv`, `s8_incidence.csv` and my own outputs.
