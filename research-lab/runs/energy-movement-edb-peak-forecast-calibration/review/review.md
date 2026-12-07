Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent, 2026-12-08 03:10 NZDT.

# Review: energy-movement-edb-peak-forecast-calibration

## Verdict: fix first, then publish

The three confirmatory verdicts survive every check I ran:
- the year alignment is right;
- H1 reproduces exactly from my own rebuild, and H2 and H3 to within a few pairs;
- the determinations support the definitions;
- the hashes match.

Four problems still have to be fixed before publication:
- H3 is presented with too little candour about how close it is;
- 18 Powerco forecast rows were silently dropped, and they are also missing from the hashed prospective freeze;
- the "utilisation > 3 means percent" rule manufactures most of the "entry errors";
- about 10% of fuzzy substation matches are wrong.

Fixing the Powerco rows needs a re-run and a re-seal (a post-result D-entry). The other fixes are wording plus
reported sensitivities. I expect the verdicts to stand. All my scripts are in `review/reviewer_checks/`, and their
outputs are quoted below.

## Findings

### 1. H3 "Supported" holds by 0.19 log points, and the report doesn't say so (major; wording)

**Evidence.** The H3 difference is 0.05185 against a bar of 0.05. The preregistered rule needs only point ≥ bar and
lower CI > 0, so Supported is correctly applied. But the margin is tiny, and the interval (0.030 to 0.070) is as
consistent with a 3-point gap as with a 7-point one. Reasonable alternatives move the point estimate by about ±0.003
around the bar (`stats.py`, `fuzzy_judge.py`, `util_rule.py`, `tidr_peak.py`):

| Variant | H3 difference |
|---|---|
| as reported | 0.0519 |
| my independent rebuild (different fuzzy tie-breaks) | 0.0518 (CI 0.027 to 0.069) |
| without the 23 wrong fuzzy pairs (finding 4) | 0.0512 |
| misread proportions re-read (finding 3) | 0.0528 |
| leave Orion NZ out | **0.0499** (Inconclusive) |
| leave WEL Networks out | **0.0496** (Inconclusive) |
| E2 and E3 subsets (report) | 0.021 to 0.047 |

The report says H2 is "the narrowest call in the study". That is wrong: H2's upper bound clears its bar by 0.0042, but
H3's point estimate clears its bar by only 0.0019, and dropping either of two of the 28 distributors flips H3.

**Fix.**
- In the H3 verdict block and in "In plain terms", say that H3 is Supported by the preregistered rule but only just.
  Give the margin (5.19 against 5.00), the two leave-one-distributor-out flips, and the fact that the interval
  reaches down to 3 points.
- Delete or correct "the narrowest call in the study".
- "One effect also passed its bar" should become "only just passed its bar".

### 2. Powerco's 12c forecasts for plan years 2017, 2018 and 2024 were silently dropped, including from the S8 freeze (major; re-run)

**Evidence** (`variants.py`, `recompute_network.py`). `build_pairs.py` keeps only the description
`= 'Maximum coincident system demand'`. Powerco's 12c(ii) rows for 2017 are stored as "Maximum coincident system
demand [MW]", and for 2018 and 2024 as "Sch 12c Maximum coincident system demand [MW]": 18 rows in all, with no
standard-description row for those vintages.
- **The lead and plan misread this.** Both record "Powerco 11 vintages" as missing data. The vintages are present.
- **G2 is hollow on this point.** H1 "attempted" is 259, not 29 × 9 = 261, and the shortfall appears as no drop
  reason anywhere. The G3 range "230-261 … less Powerco's missing vintages" built the loss into the expectation.

Effects:
- **H1.** Adding Powerco 2017→2022 (r = −0.044) and 2018→2023 (r = −0.037) gives n = 258, median 0.0254, CI 0.0104 to
  0.0397 (my bootstrap). This is still 2.6% and still Refuted.
- **E4.** With Powerco 2024 added, h = 1 is 4.2% (report 4.1%) and h = 2 is 7.8% (report 7.4%).
- **E7.** The 2024 plan's cells become 6.6% (report 6.7%) for 2025 and 9.2% (report 9.5%) for 2026.
- **S2 and S8 descriptives** also lack 12 and 6 rows respectively.
- **The S8 freeze.** `prospective_frozen.csv` has Powerco network rows for 2022, 2023, 2025 and 2026, but **not 2024**.
  The second-largest distributor's 2024 plan (targets 2025-2029) is missing from the hashed, committed prospective
  test.

**Fix.**
- Accept the two variant descriptions, re-run `build_pairs.py` and the downstream scripts, re-seal the freeze, and keep
  the first-version outputs.
- Record all of this as a post-result D-entry. Re-freezing is harmless: targets from 2027 are not yet realised, and the
  forecasts are already public.
- Correct the plan's "Powerco 11" note in the report, and in the lead if it repeats it.
- Make coverage count 261 attempted H1 pairs.

### 3. The "utilisation > 3 means percent" rule turns real proportions into "entry errors"; S1 is contaminated (major; disclosure plus a sensitivity)

**Evidence** (`util_rule.py`). Of the 114 values converted, I judged percent against proportion using only the
vintage's own current peak (no realised value).
- **62 are real proportions** (Powerco 60, Vector 2): utilisation of 3.1 to 11.9 times a small firm capacity (for
  example Kerepehi 2016, 3.50 × 3.0 MVA = 10.5 against a current peak near 10). Dividing by 100 gives r ≈ −4.5, so the
  rule drops them as "entry errors".
- **49 are real percentages** (Marlborough Lines 43, MainPower 6).

Consequences:
- About 60 of the 103 "entry errors" are artefacts of the rule, not distributor errors.
- 56 of the 62 are constrained substations.
- Re-read as proportions: H2 is 0.0606 (n 4,382) and H3 is 0.0528. Neither verdict changes.
- **S1 ("including entry errors", H2 5.9%) mixes in about 60 artificial values near −4.5,** so it is not the
  sensitivity it claims to be. For H3 the same inclusion gives 0.0417.
- The plan promised each unfixed rule "with and without, where feasible". For the > 3 rule only a count was reported.
- G3's "entry errors 2.3%, within range" is true only as a count.

**Fix.**
- State in the report that most "entry errors" come from the conversion rule.
- Add the re-read sensitivity: H2 0.0606, H3 0.0528.
- Relabel S1, or recompute it with the misread rows re-read.
- The confirmatory statistic stays as preregistered.

### 4. Fuzzy matching: 33 of 335 matched rows are wrong and 9 doubtful (moderate; G4 audit result)

**Evidence** (`fuzzy_judge.py`). I judged all 335 fuzzy rows (162 distinct name pairs). 33 rows (18 distinct pairs,
9.9%) are wrong:
- **Mostly whole↔part after a split or merge.** Rapidfuzz `token_set_ratio` scores a subset name 100 against every
  superset, so the tie is broken by reverse-alphabetical order.
  - Powerco Waharoa→Waharoa T2/Sth and back (7 rows);
  - Wellington Mana-Plimmerton→Plimmerton and Mana-Plmtn→Mana (5);
  - Powerco Thames→Thames T1 & T2 and Thames T3→Thames (5);
  - WEL "Pukete - WEL's 11kV"→PUKETE (3);
  - Northpower Mangawhai→Mangawhai North (2);
  - Firstlight Wairoa/Kiwi→Wairoa (2);
  - Orion Bishopdale/Papanui→Papanui (2);
  - Aurora Maungawera/Camphill→Camphill (1).
- **Different assets:**
  - WEL Ruakura→"HAM 11 kV GXP" (3; values agree, so this could be argued either way);
  - OtagoNet Ranfurly→Ranfurly 66/33 when Ranfurly 33/11 was the zone substation (2);
  - Top Energy Kaitaia 110kV→Kaitaia 11kV (1).
- **Doubtful (9 rows):**
  - Electra Paraparaumu→Paraparaumu East (4);
  - Firstlight Waihi↔Kiwi (Waihi) (2);
  - The Power Company Awarua Chip Mill→Awarua (2);
  - Counties Ramarama 33kV→Ramarama (1).

23 of the wrong rows are in the H2 set, for example Mana-Plimmerton, flagged constrained, with r ≈ 0.92. Without them,
H2 stays at 0.0600 and H3 falls to 0.0512.
- Fuzzy pairs in H2 have |r| > ln 2 in 5.4% of cases (12 of 224), against 2.1% for exact pairs (84 of 4,097).
- Exact matches on short names (Port, City, Quay, Wiri and so on) are genuine place names, and there are no collisions
  after normalisation. I found no exact-match problem beyond the split cases that S7 is meant to catch.
- The 1,832 firm-capacity exclusions (1,742 zero, 90 missing; 23 distributors) restrict H2 and H3 to substations with
  N-1 firm capacity. The report says so, and no forecast can be formed for those substations, so nothing more can be
  tested.

**Fix.**
- Report the audit under G4: 33 of 335 wrong (9.9%), 9 doubtful, and the effect on H2 and H3 (H3 0.0512).
- For future use, treat a name scoring 100 against two or more candidates as ambiguous.
- The report's G4 line currently says only that the list is "for review".

### 5. Exploratory recent-plan finding: correct arithmetic, overstated framing (moderate; wording)

**Evidence.** My E4 and E7 recompute matches the stored values, apart from the Powerco 2024 cells (finding 2).

Problems:
- **"Holding the target year fixed (E7) rules out a single cold or warm year as the explanation" is overstated.** It
  rules out weather in the *target* year. It does not rule out later plans extrapolating from high *base-year* peaks.
  The sum of 9e peaks over the 28 distributors present in every year (Nelson Electricity has no 2026 plan) is:

  | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
  |---|---|---|---|---|---|
  | 6,700 | 6,971 | 6,775 | 7,035 | 6,869 | 6,898 |

  So plans of 2022-2024 were written off the highest peaks in the series. Seasonal HDD shows those winters were
  mild, so this is a base-level effect, not seasonal cold, but the sentence should not claim more than the target year.
- **The E7 table omits the 2024 target row.** It was computed and is plotted in Figure 4. In it, plans of 2022-2023
  overshot by 3.4% and 4.6%, against −0.5% for plans of 2020-2021, which is a weaker pattern than the 7-10% shown.
  Add the row.
- **Few target years.** The new-era pairs cover target years 2023-2026 only. h = 4 is the 2022 plan alone (29 pairs),
  and h = 3 is two plans.
- **Inconsistency.** The title says "plans written in 2022-2024", but the verdict-block heading and Table 3 say
  "2022-2025".
- **Title weight.** A post-hoc result (E4 prompted by S8, E7 added after E4), resting essentially on two target years,
  should not share the title with the confirmatory result. Drop it from the title and keep it in the standfirst bullets
  and the plain summary. If it stays, at least make the year range consistent.

### 6. Figure 3 caption contradicts the D4 softening (minor; wording)

`fig3_util5_band.txt` still says the flag's position "is why the H3 gap … is expected even if every forecast were
equally noisy (regression to the mean)". D4 and the verdict block now say only that *some* gap is expected and that its
size was not estimated. Below 100% utilisation the gap is still 4.7 points (1.7 to 8.0), which argues against a purely
threshold-driven gap.

**Fix.** Align the caption, and check the other captions. G5 does not appear to cover them.

The scope heading "cannot be told apart from mechanics" is acceptable. "Partly, possibly largely, mechanical; the parts
were not separated" would be more exact given E3.

### 7. S7 would leave H2 Inconclusive; say so (minor)

S7 (no new substation in the window) is 5.7% with interval 3.8% to **8.1%**. The upper end crosses the 8% bar, so on
the subset that best addresses load transfers H2 is not refuted. E1 (CI 4.1% to 7.3%), S1 and S6 all refute. One
sentence in the S7 note is needed.

### 8. Realised-value quality: stale repeats and a definitional break in 2025 (minor; limitation)

`tidr_peak.py` finds two things:
- **Stale repeats.** 574 of the 4,321 H2 realised values (13%) exactly repeat the same substation's value from the
  previous vintage. Among values that are not multiples of 0.1 MVA, the year-on-year exact-repeat share is 2-20%, so
  this is not just rounding.
  - Without these pairs, H2 is 0.0585 and H3 0.0531.
- **The first TIDR year.** The 2024→2025 change has an IQR of 0.116, against 0.065-0.096 in other years, and its
  exact-repeat share falls to 0.088. Both point to a definitional break in that year.
  - E1 handles it, and including 2025-26 was preregistered. That is acceptable, because the current-year winter has
    passed when a plan is prepared (per the "Current peak load period" field, 478 of 747 substations peak in winter in
    2025). It need not be excluded.

**Fix.** Add one limitations bullet giving both numbers.

### 9. Utilisation +5 denominator: the data answer the question the report leaves open (minor; strengthen)

**Evidence** (`denominator.py`). For substations whose firm capacity +5 exceeds current capacity by more than 20%
(450 pairs), I compared the implied five-year growth (forecast ÷ the vintage's current peak) under each reading:

| Reading | Implied growth |
|---|---|
| firm capacity +5 as denominator | +0.080 |
| current firm capacity as denominator | −0.397 |
| unchanged-capacity substations (reference) | +0.051 |

The +5 reading fits 18 of 21 distributors. Alpine, EA Networks and Horizon (13 upgraded pairs) look like current
capacity. With the current-capacity reading everywhere, H2 would be 0.035. The study's reading is the right one, and
S6 covers the rest.

**Fix.** Replace "the definition does not say" with this evidence. H2 doesn't change.

### 10. G1: the H3 selection mechanism was not anticipated (minor)

H3's grouping variable is largely a function of the forecast itself: 545 of 793 flagged pairs have utilisation +5 ≥ 1.
That is selection on the forecast's error, a label-correlated field. The leakage audit did not flag it, and no
mechanical baseline (simulated unbiased noisy forecasts) was preregistered. The report now concedes this, but G1 should
record the miss in a lessons line.

### 11. Nits

- **Pairs per plan year.** "About 480 usable forecast-outcome pairs per plan year" counts substation pairs only. With
  network pairs it is about 508; say "about 480 substation pairs".
- **Normaliser.** `norm_name` also drops "zs", which plan.md does not list. It is harmless, but it is an undocumented
  rule.
- **D2.1 timing.** D2 starts at 14:35, before the code commit 57b2e323 (14:36:14), which lacks the `AS` fix. The
  outputs are stamped 14:36:41. Say whether the crashing run came before or after the commit. Nothing was printed, so
  this is not a leakage issue.

## Checks that passed

1. **Year alignment** (`recompute_network.py`).
   - The plan's current-year (h = 0) value against 9e:

     | Compared with | Exact matches | Median r | Median abs(r) |
     |---|---|---|---|
     | 9e(v) | 62 of 404 | 0.0000 | 0.0097 |
     | 9e(v−1) | 8 | 0.0115 | 0.0297 |
     | 9e(v+1) | 4 | −0.0057 | 0.038 |

     An off-by-one alignment would not give a median of exactly 0.
   - **The determination.** The 2026 consolidation's "Current year" (b) is the disclosure year in which the report is
     prepared. The 12c header asks for a forecast "for the disclosure year and a 5 year planning period" (CY to CY+5),
     and 9e is "for the disclosure year". AMPs are disclosed before the start of the next disclosure year (clause
     2.6.1), and the dataset labels them so that CY = `disc_yr`.
   - **For 12b,** "Current Peak Load" (measured "in the disclosure year") and the "+5 years" fields ("5 years after the
     disclosure year") rest on the same disclosure year. So utilisation +5 in vintage v targets the peak reported as
     current in vintage v+5.
2. **Independent recomputation** (my own pyarrow/pandas code, not lib.py or build_pairs.py).
   - **H1:** n 256, median 0.025555, CI 0.0105 to 0.0397. Exact.
   - **H2:** 6,317 matched (5,981 exact, 336 fuzzy), 4,323 eligible, median 0.0592, CI 0.0449 to 0.0722.
   - **H3:** 0.0518.
   - The differences come from fuzzy tie-breaks (finding 4) and from my stricter macron handling. The H2 median is
     sensitive to a few pairs because of a gap in the distribution (0.0594 to 0.0600).
   - **Duplicates.** 9e has exactly one `network = 'All'` row per EDB-year (406 = 29 × 14). 12b's selected fields have
     no duplicates; the one duplicate, Vector Woodford 2025, is in an unused TIDR field. All 12b rows are network
     'All'.
   - **Coverage.** The counts reconcile: 6,317 = 4,321 + 1,832 + 103 + 61.
3. **Numbers.** Every figure I checked in the verdict block, Tables 1-3, S2-S7, E1-E3 and S9 matches
   `report_numbers.json`, `analysis.json` or `explore_checks.json` after rounding. The sign test p = 0.061 is right.
4. **Buller.** 9e is 9.7-11.5 MW for 2013-2025 and 7.66 MW for 2026; the 2026 AMP's current-year value is 11.0 MW. It
   enters H1 once (2021→2026, r = 0.362). It also enters each E7 2026 cell and the E4 h = 1-4 sets once each (r 0.27 to
   0.36), so it moves each by at most one rank. The report's statement is correct.
5. **G6.** `attribution.py check` passes (10 claims). I read A2-A8 against my own pdftotext of both PDFs, and the quotes,
   roles and conditions are accurate. There is no P50, probability-of-exceedance or "prudent" wording in the 2026
   consolidation, apart from one unrelated hit on the Insurance (Prudential Supervision) Act.
6. **Hashes and order of work.**
   - The raw SHA-256 values match `results/raw_sha256.txt`, and the freeze file matches `prospective_seal.json`.
   - The plan (643e4e2c) precedes the code (57b2e323), which precedes all outputs.
   - After 57b2e323, `build_pairs.py` differs only by the two `AS` aliases (D2.1). lib.py, analyse.py,
     synthetic_checks.py and weather.py are unchanged.
7. **Gate tools.** The G2 tool and G5 `--verify` (96 rows) pass. G3's six hand traces reproduce in my rebuild (Dalefield
   0.6378, Sandringham −0.1302, Henderson Valley −0.0107). G7 does not apply.
8. **"In plain terms"** is accurate apart from H3's "passed its bar" (finding 1) and the Powerco-affected 7-10% range,
   which stays about 7-10%. It has 296 words.
