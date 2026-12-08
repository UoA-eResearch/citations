# Deviations

Each entry has an NZ timestamp and says whether it came before or after the results it could affect.

## D1 — Download order (2026-12-06 03:11 NZDT, before any results)

Plan section 5 lists the primary-file download after the code commit. The outlook server gives about 40-130 KB/s per
connection (one 0.35 MB file takes 3-12 s), so the roughly 4,000 primary files take about 4-5 hours on one stream,
and the lab VM ends on 2026-12-09. The primary files are therefore downloaded now, on one stream, while the pilot
files (IC 2011) and then the rest of the secondary sample download on the other (two streams at most, as planned).
The download script checks only each file's first four bytes (the HDF5 signature) and writes its size, SHA-256 and
server time to `data/raw/manifest_primary.tsv`. No code opens a primary file's contents until the analysis code is
committed and the block length is logged (plan section 3).

## D2 — More download streams for the outlook files (2026-12-06 03:14 NZDT, before any results)

Measured over the first 20 minutes, one stream from the outlook server ran at about 20 KB/s (18 s per file), which
would put the primary download at over 13 hours. Four streams of separate years (2019-20, 2021-22, 2023-24,
2025-26) now fetch the primary files, beside the one pilot/secondary stream (five at once, against two in plan section
6). Each stream still pauses between files and is capped at 14 hours. Each writes its own manifest
(`data/raw/manifest_primary_<first year>.tsv`). Nothing else changes.

## D3 — Block length from the synthetic check, and a widening sensitivity (2026-12-06 03:24 NZDT, before any primary result)

**What the synthetic check found** (plan section 3; `results/tables/synthetic_check.json`). The panel held 34,125
pseudo-issue rows, 975 weeks and an event rate of 0.143. There were 400 histories of 7 whole years, with 999
replicates each.

| Block (issues) | A1 coverage | A1 truth above / below | A0 coverage | A0 truth above / below |
|---|---|---|---|---|
| 13 | 0.890 | 0.060 / 0.050 | 0.748 | 0.150 / 0.103 |
| 26 | 0.885 | 0.063 / 0.053 | 0.813 | 0.128 / 0.060 |
| 52 | 0.875 | 0.070 / 0.055 | 0.798 | 0.150 / 0.053 |

Population BSS: A1 = 0.225 (baseline against climatology), A0 = −0.004.

**Block length.** No block length reached 93% in both pairs, so the plan's fallback rule applies. **L = 26** has the
highest minimum coverage (0.813). Every interval in the report will carry this note: in the synthetic check the
nominal 95% intervals covered the truth 81-89% of the time.

**Widening sensitivity (new, S13), fixed before any primary result.** `code/synthetic_widen.py` replays the same
histories at L = 26. It finds the smallest factor k (grid 1.00-4.00, step 0.05) such that widening each interval
symmetrically about the point estimate (lower = BSS − k(BSS − lo), upper = BSS + k(hi − BSS)) covers the population
BSS in at least 95% of histories in both pairs.
- **k95 = 1.75**: coverage A1 0.975 (truth above / below 0.018 / 0.008) and A0 0.955 (0.033 / 0.013).
- k93 = 1.55.

**Rule (fixed now).**
- H1 is still decided by the plan's rule on the unwidened L = 26 interval.
- The report also applies the same rule to the interval widened by k = 1.75.
- If the two disagree, the verdict is labelled **fragile** and both are reported.
- The same widened interval is shown for H2 when it is scored.

## D4 — Composite window rule from the pilot; synthetic check rerun (2026-12-06 03:41 NZDT, before any primary result)

**What the pilot found** (plan section 5 check; 26 issues of 2011, secondary sample).
- The composite always starts 8 days after the IC Sunday (the Monday that begins weekly layer 2).
- It does **not** always last 112 days. The 2011 issues ran 98, 105, 112, 119 or 126 days.
- The rule: the composite ends on the last Sunday of the fourth calendar month, counting from the month that holds
  the Sunday ending the first composite week. The stop time is that Sunday plus one day.
- The rule reproduces every pilot issue's `start_time` / `stop_time`. It also reproduces the window dates in the file
  names of all 288 issues in the year listings fetched so far (2011, 2012, 2019, 2021, 2023, 2025). The names give
  the first week-ending Sunday and the last Sunday.

**Changes, as plan section 5 provides.**
- Pseudo-issue windows for the baseline follow this rule (`crw_lib.crw_window`) instead of a fixed 112 days.
- The scoring code checks every issue's attributes against the rule and drops (and counts) any issue that differs.
- Truth windows were already taken from each file's attributes, so they are unchanged.
- Lead-month windows (S5) stay fixed 28-day blocks, which match the weekly layers.

**Synthetic check rerun with these windows.** Its first outputs are kept as `*_v1_fixed112d.json`.
- Panel: 34,195 rows, 977 weeks, event rate 0.142.
- Coverage at L = 13 / 26 / 52:
  - A1 0.883 / 0.885 / 0.868;
  - A0 0.743 / 0.800 / 0.808.
- Again no block reached 93% in both pairs. The fallback rule now picks **L = 52**: its minimum coverage is 0.808,
  against 0.800 at L = 26. This is a near tie; the rule is applied as written.
- Widening at L = 52: **k95 = 1.75** (unchanged). At k = 1.75, coverage is A1 0.958 (truth above / below the
  interval 0.028 / 0.015) and A0 0.953 (0.038 / 0.010). k93 = 1.60.
- **These values replace D3's L = 26.** The D3 rule (unwidened interval decides; widened by 1.75 as a check; label
  "fragile" if the two disagree) is unchanged.

**Pilot checks.**
- No monotonicity violations.
- Nauru is the only study station whose polygon holds no valid 0.5-degree cell; it falls back to the nearest cell.
- A hand trace (Solomon Islands, IC 2011-10-02) reproduced the pipeline's P_O = 0.9 and E = 0.

**What the pilot showed.** In the reprocessed 2011 issues the outlook scored far below the baseline (BSS −2.06 on 26
issues, event rate 0.034). This was seen before the primary run. It is secondary-sample (S9) material and changes
nothing in the primary analysis.

## D5 — After the primary results (2026-12-06 05:30 NZDT; every item here comes after the primary results)

1. **No interval for subsets shorter than one block.** The El Niño-at-issue subset (S6) holds 49 issues, fewer than
   one 52-issue block. Each bootstrap replicate then holds every issue, so the "interval" collapses to the point
   estimate. The report gives the point estimate only for any subset with fewer issues than one block. S7 (131
   issues, about two and a half blocks) keeps its interval, flagged as resting on very few blocks.
2. **More streams for the secondary download.** Three more streams (2016, 2017, 2018-19) joined the single
   secondary stream once the primary download had finished. This is operational only.
3. **Exploratory recalibration (post hoc, labelled as such).** The primary run shows the outlook overforecasting at
   every level from 0.2 up, and the baseline underforecasting, with similar ROC AUC (0.90 and 0.91). Two analyses,
   chosen after seeing this, ask how much of the Brier gap is calibration:
   - **E1, out of sample.** Each of the outlook's 11 probability levels is mapped to its observed frequency in the
     reprocessed secondary sample (IC 2011 to 2019-04-21), smoothed as (k + 0.5) / (n + 1). The mapping is applied
     to the primary pairs and scored against the baseline with the same block bootstrap. The secondary files were
     written in July-August 2019, so a forecaster could have built this table only from then on. That is labelled.
   - **E2, an in-sample "oracle" bound.** Each forecast is recalibrated on the primary pairs themselves: binned
     for the outlook, isotonic regression for the baseline. The BSS of the recalibrated outlook against the
     recalibrated baseline compares the two on discrimination alone. It is a bound, not a forecast that anyone could
     have issued; it is reported as a point estimate.

   Neither changes H1, which stays decided by the preregistered comparison.

## D6 — Pre-review wording pass (2026-12-07 07:22 NZDT; after the results, before the independent review; no verdict changes)

G5 was extended to "Results", "What this does and does not show" and "Limits" (87 rows), because both earlier
reviews in this lab found disputed sentences outside the default sections. Every number in the scope and limits
sections was checked against `results/tables/primary/summary.json`, `exploratory.json`, `coverage.json` and
`synthetic_check.json`. Two sentences changed:
1. "It beat climatology (+0.24) ... and it scored well when El Niño was under way and in the 2023-25 event" now gives
   the interval, which crosses zero (−0.11 to 0.49). The subset figures are now called point estimates: El Niño
   +0.46 on 49 issues, and 2023-25 +0.15, interval −0.37 to 0.48.
2. "The gaps are outages, not related to heat stress" was not checked. It now reads "look like station outages;
   whether they relate to heat stress was not checked".

Confirmed in the same pass:
- 0.5-0.9 bins verify at 0.283-0.670, and 0.9 at 0.67;
- reliability 0.0257 against 0.0117, so 0.014 of the 0.020 Brier gap;
- AUC 0.901 and 0.914;
- E1 +0.03 and E2 −0.07;
- S10 −0.08 to −0.31;
- 81-87% coverage at block 52;
- La Niña 221 of 380;
- 683 and 228 pairs dropped;
- the baseline underforecasts in every bin.
3. **G6 gap found (2026-12-07 07:23).** The report cited Skirving et al. 2020 for "the same family of sea-surface temperature data
   that starts the outlook", but the work was in neither the ledger nor the references. It is resolved:
   doi:10.3390/rs12233856, OpenAlex W3107846761. Its abstract supports only the truth half: CRW's v3.1 heat-stress
   suite is built on CoralTemp. The outlook files state that they are built from CFSv2-predicted SST. The sentence
   now claims only the truth half, and ledger row A15 is added.

## D7. Fixes after the independent review (2026-12-08 22:59 NZDT; AFTER the results; review by Claude Opus 5.5: publish with edits)

The review (`review/review.md`) reproduced the primary result from the raw files with independent code and found
no error that changes a number or the verdict. H1 stays Inconclusive. Wording fixes, all applied to `report.md`
(first version kept as `data/report_v1_pre_d7.md`):
1. **Overforecasting** is stated "against these regional station records" (verdict bullet, plain terms, "It shows").
   A new "does not show" bullet says that the baseline is trained on the verifying station series and that the size
   of the overforecast depends on the cell mapping. Lab check from `pairs.csv` (Hawai'i rows excluded): 90% forecasts
   verify 0.670 with the 90th-percentile mapping, 0.746 with the centroid cell, 0.597 with the maximum.
2. **Subset and lead-time claims** carry their widened intervals (lead months 3 and 4 widened upper bounds +0.314 and
   +0.320; Hawai'i +0.482; `summary.json` `hi_w`). El Niño and 2023-25 are described as point estimates whose
   differences are not clear.
3. **H2:** "frozen now" was untrue (`data/raw/manifest_prospective.tsv` is empty; the prospective fetch runs in
   2027). Plain terms now say the forecasts will be scored as issued.
4. Minor: what CRW's probability means (highest weekly layer, a lower bound on the window probability; reviewer's
   check); cells on polygon edges (reviewer's rule differs at 24 of 35 stations, BSS −0.1823); S9 alone would just
   meet "Supported" (upper +0.041) but not after widening (+0.244); RONI revisions added to the baseline-revision
   caveat; E2 labelled exploratory in "What this does and does not show"; the climatology's mean of 0.117 against an
   event rate of 0.252 (lab, `pairs.csv` `p_c`); block length immaterial (reviewer's `rc2_out.json`).
5. **Coverage.** Nauru uses the planned nearest-cell fallback in all 380 issues (`pairs.csv` `fallback`), but
   `coverage.json` (written by the frozen `score.py`) counts station fallbacks as 0. The file is left as generated;
   the report's Limits and `results/plausibility.md` state the correct count.
6. D6's confirmation list says "the baseline underforecasts in every bin"; the accurate statement is "in every bin up
   to 0.9, about right above it" (decile bins: top bin mean 0.951, observed 0.962; the reviewer's finer top bin
   0.974 against 0.966). D6 is left as written; this item corrects it.

## D8. Confirmation-pass edits (2026-12-08 23:03 NZDT; AFTER the results; confirmation by Claude Opus 5.5: publish with edits)

The confirmation (`review/confirmation.md`) found every new number matched its source, and asked for one change:
1. Plain terms: the lead-time and Hawai'i results are unclear because their widened intervals cross 0, not because
   the samples are small (the lead-month comparisons use all 380 issues). Now "but not clearly so once the known
   uncertainty in these estimates is allowed for". Two sentences were shortened to keep plain terms under 300 words.
Optional edits also taken:
2. The D7 Nauru note moved out of the expected-range table (section 1 of `results/plausibility.md`, restored as
   committed before the run) into section 2 as a row added after review.
3. "The one met or exceeded by at least that share of ensemble members" in the CRW-probability limit.
