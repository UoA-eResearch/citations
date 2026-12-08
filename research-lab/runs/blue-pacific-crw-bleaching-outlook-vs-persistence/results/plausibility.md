# G3 plausibility: CRW Four-Month Outlook against persistence plus ENSO

## 1. Expected ranges (written 2026-12-06 03:50 NZDT, before the primary run)

| Quantity | Expected | Basis |
|---|---|---|
| Primary issues | 382 at most (IC 2019-04-28 to 2026-08-16, whose windows end by the station cutoff 2026-12-03), fewer if issues are missing or fail the 14-day rule | `crw_window` with the cutoff |
| Pairs | about 382 × 35 = 13,370, less the pairs lost to the station gaps (2025-01-05 at 17 stations; 22 days at the Solomon Islands in October 2025): perhaps 300-600 | station gaps (D4 notes) |
| Event rate (Alert Level 1+ in the window) | 0.15-0.35. The 2000-2018 pseudo-issue rate was 0.142, and 2019-2026 includes the 2023-25 global event | synthetic panel |
| Baseline BSS against climatology (S1) | 0.10-0.40 (2000-2018 synthetic population value 0.226) | synthetic check A1 |
| Outlook BSS against baseline (H1) | No firm expectation. Anything from about −1 to +0.5 is plausible. The reprocessed 2011 pilot gave −2.1 from heavy overforecasting, so a strongly negative value would not by itself suggest a bug | pilot |
| P_O | multiples of 0.1 in [0, 1]; in the pilot 66% of pairs were 0 | definition, pilot |
| Cells per station | 1-113 (Nauru falls back to the nearest cell) | pilot |
| Monotonicity violations | 0 (none in the pilot) | pilot |

## 2. Observed against expected (after the primary run, 2026-12-06 05:30 NZDT)

| Quantity | Expected | Observed | Within? |
|---|---|---|---|
| Primary issues | at most 382 | 380 scored, of 396 listed: 15 end after the cutoff, and 1 (IC 2019-08-11) has `date_issued` 268 days after its IC, so it fails the 14-day rule | yes |
| Pairs (35 stations) | about 13,370 less 300-600 | 12,389 study pairs. Of the 14,060 pairs (37 stations), 683 were dropped for a missing station day in the window and 228 for a missing baseline feature at issue | yes, at the top of the drop range |
| Event rate | 0.15-0.35 | 0.252. By year it ran from 0.146 (2021) to 0.417 (2024). By station it ran from 0 (Marquesas) to 0.680 (Papua New Guinea) | yes |
| Baseline BSS vs climatology | 0.10-0.40 | 0.360 (0.299 to 0.410) | yes |
| Outlook BSS vs baseline | −1 to +0.5 | −0.181 (−0.639 to 0.169) | yes |
| P_O | multiples of 0.1; about 66% zeros in the pilot | all multiples of 0.1; 46.4% zeros | yes (more heat stress than in 2011) |
| Monotonicity violations | 0 | 0 in 396 issues | yes |
| Product | version 5, CFSv2 | `product_version` 5.0 and a CFSv2 `source` in all 396 issues | yes |
| Composite window | the D4 rule | all 396 issues match; start = IC + 8 days in all | yes |
| Station fallbacks (added after review, D7/D8) | Nauru only | Nauru uses the nearest cell in all 380 issues (`pairs.csv` `fallback`); `coverage.json`, written by the frozen `score.py`, wrongly counts station fallbacks as 0 | yes |

## 3. Invariants (all rows of `results/tables/primary/pairs.csv`, 13,149 rows including Hawai'i)

All of the following hold, with 0 failures:
- every probability (p_o, p_b, p_c, p_hgb, p_o2, p_b2, p_o_max, p_o_cent, p_o_nb3) lies in [0, 1];
- p_o is a multiple of 0.1;
- e2 <= e (an Alert Level 2 event implies an Alert Level 1+ event);
- p_o2 <= p_o (the Alert Level 2 probability cannot exceed the Alert Level 1+ probability);
- p_o <= p_o_max.

The coverage counts add up: 380 issues × 37 stations = 14,060 pairs attempted, of which 13,149 are ok and 911 dropped.

## 4. Hand traces

`code/hand_trace.py` recomputes each step from the raw files without the pipeline's aggregation helpers. It finds
each cell's highest probability level with Alert Level 1+, takes the 90th percentile by its own rank rule, scans the
station series and computes the features at the IC Sunday.

| Pair | Trace | Pipeline | Match |
|---|---|---|---|
| Fiji, IC 2021-11-21 | 53 cells, p_c from 0.8 to 1.0, P_O 1.0. Station first reached Alert Level 1 on 2022-03-09 (window 2021-11-29 to 2022-03-28), E 1. Features: DHW 0, BAA 0, SSTA 1.23, SST−MMM 0.04, RONI −0.76 | p_o 1.0, e 1, RONI −0.76, 53 cells | yes |
| Marshall Islands, IC 2020-03-08 | 38 cells, p_c from 0 to 1.0, 90th percentile ("higher") 0.8. Station maximum level 1 in the window, E 0 | p_o 0.8, e 0 | yes |
| Nauru, IC 2024-01-07 | no cell inside the polygon, so the nearest valid cell is used (fallback); p_c 0.8. Station reached Alert Level 1 on 2024-01-21, the first day whose 7-day composite lies inside the window, E 1. DHW 3.42, RONI 1.3 | p_o 0.8, e 1, 1 cell | yes |

Pilot trace (secondary sample): Solomon Islands, IC 2011-10-02, P_O 0.9 and E 0, both matching.

## 5. Verdict on plausibility

Every observed quantity lies inside its stated range, every invariant holds, and three hand traces match the
pipeline. Two features of the results were not anticipated, and both are checked rather than assumed:
- **The outlook's overforecasting** (fig1). It is visible in the raw levels of the hand-traced pairs. For example,
  the Marshall Islands 2020 cells reached Alert Level 1 at up to 100% probability, while the station's highest level
  was 1 (watch).
- **The baseline's underforecasting** (fig1). It follows from training on 1985 to the year before each issue, when
  the event rate was 0.11-0.13, against 0.25 in 2019-2026.
