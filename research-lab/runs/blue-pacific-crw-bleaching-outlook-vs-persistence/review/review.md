Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Independent review: `blue-pacific-crw-bleaching-outlook-vs-persistence`

Review started 2026-12-08 at about 19:25 NZDT. The usage limit stopped it at about 19:30, and it resumed at 22:51.
A first version was saved at about 22:54, and this final version at about 22:58 NZDT. Independence is in context
only: I am the same model as the lab agent, and I saw the files, not its reasoning.

**Where the numbers are.** Every number quoted below is in a `review/reviewer_checks/` output:
- `rc1_out.json` and `rc1_mine.csv` (script `rc1_recompute.py`): truth, P_O, window rule, orientation and composite
  checks rebuilt from the raw files;
- `rc2_out.json` (`rc2_bss_bootstrap.py`): BSS, bootstrap at several block lengths, year bootstrap, reliability,
  AUC, E1 and an alternative E2;
- `rc3_out.json` (`rc3_baseline.py`): the baseline re-implemented from plan.md, plus a leakage check;
- `rc4_out.json`: BSS with my cell sets;
- `rc5_out.json`: every report-table value, reliability under the S10 mappings, G6 spot checks;
- `rc6_a5_regions.txt`, `rc7_invariants_traces.txt`, `rc8_misc.txt`.

I did not use `crw_lib`, `baseline.py` or `score.py`. The only lab outputs I read in were `pairs.csv`, for
comparison, and the summary JSON files, for the number checks.

## Verdict: **publish with edits**

**H1 Inconclusive is correct and robust.** I rebuilt from the raw files, independently:
- the truth;
- the outlook probability;
- the window rule;
- the baseline;
- the BSS and its bootstrap.

All of them reproduce the lab's values. The verdict holds:
- at every block length from 13 to 104 issues;
- under a whole-calendar-year bootstrap;
- with a different point-in-polygon rule;
- under the ×1.75 widening.

No reading of the data gives Supported or Refuted. **The commit order and freeze are as claimed.** No leakage was
found. The edits are about wording: two claims in "In plain terms" and the verdict bullets are firmer than their
intervals allow, the "overforecasting" result needs its reference frame, and "frozen now" for H2 is not true. They
also add short statements of method. No verdict tag changes.

**Required edits:** findings 4, 5 and 6. **Recommended:** findings 3, 7, 8, 9 and 10.

## Findings

### 1. The primary result reproduces independently (no action; evidence for publication)
- **Truth E.** My own parser, D4 window rule and "d − 6 ≥ start_time, d < stop_time" scan match `pairs.csv` in
  **12,009 of 12,009** comparable pairs. That is all 35 stations except Nauru, whose fallback cell I did not rebuild.
- **Window rule.** It reproduces `start_time` and `stop_time` in **396 of 396** primary-period issues.
- **Drops.** They match `coverage.json`: 1 late issue (IC 2019-08-11, 268 days) and 15 ending after the 2026-12-03
  cutoff. My rebuild finds the same 683 pairs with a missing day in the window.
- **Baseline.** My re-implementation from plan.md's text reproduces `p_b` and `p_c` to within **5 × 10⁻⁷** (the
  CSV's rounding) in every year from 2019 to 2026. The training sizes and rates match `summary.json` `fits`: 61,145
  rows and 0.110 for 2019, rising to 0.132 for 2026. **Zero training rows** have a window ending after 1 January of
  the issue year. Features stop at T0. RONI is the season ending two months before T0's month, with NDJ mapped to
  January of the next year.
- **BSS.** BS 0.1314 / 0.1112, **BSS −0.1812** (`rc2_out.json`). My circular block bootstrap (own code, different
  RNG) at L = 52 gives −0.632 to +0.157, against the lab's −0.639 to +0.169.
- **Freeze.**
  - The commits run in order: plan 6880f3b3 (03:08) → 9da34280 (03:24) → e772c56a (03:41:57) → af1c8933 (03:50) →
    2e770766 (05:30).
  - `code/` at 2e770766 differs from e772c56a only by the new `exploratory.py` and by `figures.py`. After 2e770766
    the only change is `build_report_html.py`.
  - The `results/tables/primary/` files were written from 04:50 to 05:27, so issues.json, pairs.csv and
    summary.json all postdate the freeze; `exploratory.json` was rewritten at 07:37, after the secondary run, as D5
    says.
- **Invariants and traces.** The G3 invariants hold in all 13,149 rows. My rebuild gives the same P_O and E for the
  Fiji 2021-11-21 trace (1.0, 1) and the Marshall Islands 2020-03-08 trace (0.8, 0) (`rc7_invariants_traces.txt`).

### 2. The block-length near tie (D4) cannot change the verdict (no action; one sentence suggested)
| Inference | 95% interval |
|---|---|
| Block bootstrap, L = 13 | −0.530 to +0.081 |
| Block bootstrap, L = 26 | −0.608 to +0.125 |
| Block bootstrap, L = 52 | −0.632 to +0.157 |
| Block bootstrap, L = 104 | −0.667 to +0.178 |
| Whole-calendar-year bootstrap (8 years) | −0.551 to +0.118 |

Every upper bound is above +0.05, and every lower bound is far below it. So the 0.808 against 0.800 tie that chose
L = 52 over L = 26 does not matter. The ×1.75 widening was fixed in D3 before any primary result, and it can only
widen. **Suggested:** one line in the report saying that the verdict is the same at L = 13 and L = 26.

On the synthetic design (brief item 4):
- The A1 and A0 pairs have less year-to-year heterogeneity than the real comparison. The outlook's BSS by calendar
  year runs from −1.08 (2019) to +0.47 (2024) (`rc2_out.json` `year_bootstrap.bss_by_year`), so real coverage may
  be below 81-87%.
- The year bootstrap gives no sign that the reported interval is too narrow relative to year-level resampling,
  however.
- The widening rule was a reasonable check, set before the results.

### 3. The forecast extraction is right, and P_O is a lower bound on the event probability CRW's ensemble implies (minor; add a sentence)
- **Orientation.** There are 0 violations of "the level does not rise with p" in 68.0 million valid cell-issues. In
  35.7 million of them the 10% level is above the 100% level.
- Liu et al. 2018 (local PDF text, Version 3 section) defines the 90% layer as the level that 26 of 28 members "met
  or exceeded". "Highest p with level ≥ 3" is therefore the right reading. It is floored to 10% steps: the member
  fraction lies in [p, p + 0.1).
- **The composite is the maximum of the weekly layers.** At 50%, `CRW_BAA_FourMonth` equals the maximum of the
  in-window weekly layers in every valid cell of all 396 issues. These are weeks 2-14 to 2-19, depending on window
  length. This is Liu et al.'s "highest weekly probability" (ledger A7).
- So P_O is the highest weekly probability, floored. That is a lower bound on the ensemble's probability of "Alert
  Level 1 at some time in the window", which is the event verified here. The overforecasting is therefore not
  created by the extraction; the extraction, if anything, understates the outlook's implied probability.
- **Fix:** say this in "Data and method". It strengthens the reliability result, and it tells readers that CRW's
  probability is defined week by week, not for the whole window.

### 4. "The outlook overforecasts" needs its reference frame where the headline text states it (moderate; required wording)
- **The numbers are right** (`rc2_out.json`, `rc5_out.json`):
  - bins 0.5, 0.9 and 1.0 verify at 0.283, 0.670 and 0.827;
  - mean P_O is 0.349, against an event rate of 0.252;
  - reliability is 0.0257 against 0.0117, which is **0.0141 of the 0.0202 Brier gap**; the resolution gap is 0.0051.
  - "Calibration explains most of the gap" is therefore supported. My alternative E2, which bins both forecasts at 11
    levels, gives −0.050 (the lab's isotonic version −0.073), so the baseline keeps a small edge after
    recalibration.
- **But two things limit the claim.**
  - **The baseline is fitted to the verifying station series itself.** It learns each region's mapping from
    conditions at issue to its 5 km, 90th-percentile Alert Level, which the 0.5-degree outlook cannot do.
  - **The size of the overforecast depends on the mapping.** With the centroid cell (S10), the 0.5, 0.7 and 0.9 bins
    verify at 0.424, 0.491 and 0.746 (mean probability 0.284). With the maximum over cells they verify at 0.282, 0.349
    and 0.597.
- The direction (probabilities too high) holds under all three mappings. The size does not: part of the gap is
  representativeness, not forecast error.
- "In plain terms" says flatly: "it gives high chances too often. When it said 90%, heat came about two times in
  three".
- **Fix (required):**
  - In "In plain terms" and the verdict bullet, say "against these regional station records".
  - Add to "What this does and does not show": the baseline is trained on the verifying station series, an advantage
    the outlook does not have, and the size of the overforecast depends on how cells are mapped to regions (the
    centroid cell's 90% forecasts verify about 75%).
  - Re-label G5 rows 20 and 49 from Supported to Partially supported.

### 5. Subset and lead-time claims are firmer than their intervals (moderate; required wording)
- **"NOAA's forecast scored better than the simple one when El Niño was already under way and during the record
  2023-25 bleaching years"** (plain terms; G5 row 53, and similar in the verdict bullets).
  - El Niño is a point estimate on 49 issues, with no interval.
  - 2023-25 is +0.15 (−0.37 to +0.48).
  - By calendar year the event years are mixed: 2023 +0.02, 2024 +0.47, 2025 −0.27.
  - The hedge "these smaller samples are less certain" is too weak.
  - **Fix:** "NOAA's forecast had the better point estimate when ...; neither difference is statistically clear."
    Re-label row 53 Overstated.
- **"It did worse further ahead and around Hawai'i"** (G5 row 54).
  - The unwidened intervals exclude 0: lead month 3 upper bound −0.023, lead month 4 −0.018, Hawai'i −0.072.
  - The report itself says these intervals under-cover. Widened ×1.75, the upper bounds become +0.314, +0.320 and
    +0.482 (`summary.json` `hi_w`; `rc8_misc.txt`), all across 0.
  - **Fix:** "Its point estimates were worse further ahead and around Hawai'i, but not clearly so once the intervals
    are widened for their known under-coverage." Make the same change in the verdict's "Patterns" bullets. Re-label
    row 54 Partially supported.

### 6. "This summer's forecasts, frozen now" is not true (moderate; required wording)
- `data/raw/manifest_prospective.tsv` is empty.
- `code/fetch.py` says the prospective fetch is to be "run in 2027".
- Nothing is frozen now. The protection for H2 is the 14-day `date_issued` rule and the server Last-Modified time at
  a 2027 download, and that is adequate.
- **Fix:** "We will score this summer's forecasts, as issued, once the results are in (about July 2027)." Re-label
  G5 row 56 Overstated.

### 7. Cell membership on polygon edges depends on the implementation (minor; state it)
- The station polygons are 0.025-degree staircases, so 0.5-degree cell centres (x.25, x.75) can fall exactly on an
  edge.
- My `matplotlib.path` membership differs from the lab's ray casting at **24 of 35 stations**. For example, Papua New
  Guinea has 125 cells against 113, Phoenix Islands 4 against 8, and Palau 3 against 5 (`rc1_out.json` `cells` against
  `lab_cells`).
- P_O differs in **668 of 12,009 pairs**. The primary BSS moves only from −0.1812 to **−0.1823** (`rc4_out.json`).
- This changes nothing here, but it is a reproducibility trap for H2 and for anyone using another library.
- **Fix:** one sentence in "Limits": cells whose centres fall on a polygon edge are assigned by the code's
  ray-casting rule; another rule changes about 5% of P_O values and moves the BSS by 0.001.

### 8. The reprocessed sample (S9) on its own falls just inside the "Supported" rule (minor; for honesty)
- S9 gives −0.230, with an unwidened upper bound of **+0.041 < 0.05** and a widened bound of +0.244.
- Under the H1 rule, then, the reprocessed sample alone would read "Supported, fragile".
- The report's "the reprocessed sample therefore agrees with the as-issued one" is fair in direction. Saying this
  shows the one reading that comes closest to a non-Inconclusive verdict.
- **Fix:** add half a sentence in the S9 bullet.

### 9. G1: RONI revisions are missing from the leakage audit and the limits (minor)
- The audit covers revisions to the station series but not to RONI.
- RONI is used in its current form for every season. It is recomputed from current SST analyses; ledger A6 notes
  "values may be revised".
- Like the station revisions, this can only favour the baseline.
- **Fix:** add RONI to the "baseline edge from revisions" limit in the report.

### 10. Small inaccuracies (minor)
- **"Baseline underforecasts in every bin"** (D6's confirmation list; G5 row 84's backing) is not quite true. In the
  top bin the mean is 0.974 and 238 pairs verified at 0.966 (`rc7_invariants_traces.txt`). Say "in every bin up to 0.9".
- **Labels in "What this does and does not show."**
  - "Even with both perfectly recalibrated in-sample ... (E2)": E2 is an in-sample binned or isotonic fit, not a
    perfect one, and the sentence should carry "exploratory, post hoc" as the E1 sentence does.
  - Elsewhere E1 and E2 are labelled post hoc (verdict bullets; Results heading "post hoc, D5").
- **Station fallback in `coverage.json`.** It reports `stations.fallback: 0`, but Nauru uses the planned
  nearest-cell fallback. Plan section 7 also promised cells per station, fallbacks and monotonicity counts in
  `coverage.json`. They are in `pairs.csv`, `issues.json` and plausibility.md instead. Record the Nauru fallback in
  `coverage.json`, or say where these counts live.
- **Stale climatology.** The climatology reference (S1) is the 1985-to-last-year base rate, about 0.11-0.13
  (`rc8_misc.txt`), against an event rate of 0.252. "Beat climatology" is therefore against a stale climatology. The
  report's "a climatology of past seasons" is accurate, but a reader may miss the point. The same staleness explains
  the baseline's underforecasting: a 10-year training window would have had rates of 0.18-0.25 (`rc3_out.json`
  `recent10_train_rates`), which supports the report's "Baseline training" limit.

## Gate checks

- **G1.** The audit is real. The `date_issued` rule, the 1 January training cutoff and features at T0 are all
  verified in code and in my re-implementation (0 leak rows). The missing item is RONI revisions (finding 9).
  - Missing-day drops are decided from data inside the outcome window. These are 683 pairs, about 5%, mostly a one-day
    gap on 2025-01-05 at 17 stations. The report says that a link to heat stress was not checked. That is acceptable.
  - I found no label-correlated field in the baseline.
- **G2.** `coverage.json` exists and adds up: 380 × 37 = 14,060 pairs, of which 13,149 are kept, 683 dropped for a
  missing day and 228 for a missing feature. No unplanned fallback entered a statistic. The Nauru fallback is planned
  but not recorded there (finding 10).
- **G3.** Three hand traces are present, and I reproduced two independently (the third is the Nauru fallback). The
  invariants hold (0 failures). The expected ranges were committed at af1c8933, before the primary run.
- **G4.** Not applicable: there is no labelled validation metric. I agree.
- **G5.** `overclaim_check.py --verify` passes (87 rows). I re-label four rows:
  - row 53: Overstated;
  - row 54: Partially supported;
  - row 56: Overstated;
  - rows 20 and 49: Partially supported (findings 4-6).
  The rest are honest.
- **G6.** `attribution.py check` passes (15 claims). Spot checks:
  - **A2:** `valid_min` 0 and `valid_max` 4 in the file attributes. Confirmed.
  - **A3:** the window rule matches 396 of 396 issues. Confirmed.
  - **A4:** station BAA codes reach 7, consistent with 3-7 meaning Alert Levels 1-5 (`rc5_out.json`). Confirmed.
  - **A5:** 8 + 9 + 17 + 3 = 37 Pacific island stations, 214 worldwide (`rc6_a5_regions.txt`). Confirmed.
  - **A7:** "highest weekly probability" and "met or exceeded" are in the local Liu PDF text. The v5 composite
    matches it (finding 3). Confirmed, with its version condition stated.
  - A8 and A15 cite the same source for nearly the same claim. That is harmless.
- **G7.** Not applicable: there are no labels. I agree.

## Brief items not covered above
- **Antimeridian** (`rc9_out.txt`; `crw_lib` imported there only to read off the lab's cell sets for comparison).
  In 0-360 longitude, no Pacific ring spans more than 8.75 degrees.
  - Fiji's cells run from 176.75 to 181.75 degrees east, across 180. Both methods find 53 cells, 51 of them in
    common; the 2 that differ each way are edge cases.
  - Wallis and Futuna (3 cells) and Northern Tonga (2) are identical under both methods.
  - Southern Tonga differs by one edge cell (15 against 16).
  - The antimeridian handling works. The remaining differences are finding 7's edge rule, not wrapping errors.
- **The 90th-percentile mapping** is a fair choice, made in advance. S10 shows the range (−0.08 to −0.31), and
  finding 4 shows its effect on calibration.
- **Report numbers.** I checked every number in the verdict, the Results tables, S9, E1, E2, the by-station
  paragraph and "Limits" against `summary.json`, `exploratory.json`, the secondary summary and my own recomputation
  (`rc2_out.json`, `rc5_out.json`). All agree after rounding.
- **Plain terms.** The section has 283 words. The page's meta description is this study's own. Nothing in the title,
  verdict or "In plain terms" says the outlook is useless or that managers should ignore it, and "It does not show
  that the outlook is useless" is stated explicitly. The over-firm wording is in findings 4-6.
