# G3 plausibility

## 1. Expected ranges (written before analyse.py ran on the real extract)

| Quantity | Expected | Basis |
|---|---|---|
| FSA rows with "<5" in U or T | 5-25% | Many small specialty × district cells |
| Cells (district × specialty present) | 600-740 | 20 × 37 at most; not every district offers every specialty |
| Cells eligible (≥ 36 baseline months) | 350-650 | Small cells are masked often |
| National FSA total waiting, Jun 2024 | 80,000-250,000 | Press coverage of the FSA list in 2024 |
| National share waiting under 4 months (U/T), Jun 2026 | 45-80% | The health target, about 60% in 2024/25 |
| National fall F, Jun 2024 to Jun 2026 | −20,000 to +60,000 | Health NZ reports improvement over 2024/25 |
| Leave-one-year-out baseline flag rate | 0.3-2% | About 1/85 is expected for a 99th percentile out of sample, less where 15% is rarely reached |
| Window flag rate | 0.5-6% | — |
| Flags in window | 50-600 | — |
| H3 testable flagged drops | over 40% of window flags | 23 of 37 specialties are mapped; the last 3 window months are excluded |


## 2. Observed (after the run)

| Quantity | Expected | Observed | Within? |
|---|---|---|---|
| FSA rows with "<5" | 5-25% | 1,417 of 61,903 (2.3%) | **No, lower.** Most cells are large |
| Cells | 600-740 | 475 | **No, lower.** Only about 450 district × specialty combinations report in a month |
| Cells eligible | 350-650 | 446 | Yes |
| National FSA total waiting, Jun 2024 | 80,000-250,000 | 194,277 | Yes |
| National share under 4 months, Jun 2026 | 45-80% | 66.12% (published 66.1%) | Yes |
| National fall F, Jun 2024 to Jun 2026 | −20,000 to +60,000 | 8,192 | Yes |
| Leave-one-year-out baseline flag rate | 0.3-2% | 3.2% | **No, higher.** Driven by 2015-2018, when the stock was near zero (D3) |
| Window flag rate | 0.5-6% | 1.0% | Yes |
| Flags in window | 50-600 | 50 | Yes, at the floor |
| H3 testable flags | over 40% of window flags | 19 of 50 (38%) | **No, slightly lower.** 13 are in unmapped specialties, 10 are too late in the window, and 8 have no elective series |

**National check against Health NZ's published health-target results** (Q4 2025/26 results PDF):

| | Share under 4 months | Total waiting |
|---|---|---|
| June 2024 | 61.47% (published 61.5%) | — |
| June 2025 | 61.4% (published 62.0%) | 193,117 (published 192,537) |
| June 2026 | 66.12% (published 66.1%) | 196,672 (published 196,677; the difference comes from counting "<5" as 2) |

The June 2025 gap reflects later revisions in this September 2026 vintage. S5 finds revisions of up to 3,128
people in February 2025 between vintages.

## 3. Hand traces (`code/gates.py` → `results/tables/hand_traces.json`)

The traces re-read the raw xlsx with openpyxl (the pipeline uses pandas) and recompute L, r, the ±6-month local
median and e by hand. All three D values match the pipeline exactly.

- **Auckland, Haematology, 2025-05 (flagged).** U and T go from [142, 167] to [141, 152], so L goes from 25 to 11. r = -0.773, the local median is 0.188 (over 12 neighbouring months), and e = -0.961. That is below ln 0.85 = −0.163, and below the cell's 1st percentile.
- **Waitemata, Gastroenterology, 2025-06 (flagged).** U and T go from [643, 865] to [518, 584], so L goes from 222 to 66. r = -1.202, the local median is -0.217 (over 12 neighbouring months), and e = -0.985. That is below ln 0.85 = −0.163, and below the cell's 1st percentile.
- **Counties Manukau, Plastics, 2024-07 (not flagged).** U and T go from [1104, 1330] to [1284, 1426], so L goes from 226 to 142. r = -0.462, the local median is -0.121 (over 12 neighbouring months), and e = -0.341. That is a 29% fall beyond trend, but it is not flagged, because this cell's baseline 1st percentile is more extreme. This shows the insensitivity described in D3.

## 4. Invariants

- Within each of the 426 cells that are complete after imputation, the window D values sum to
  the June 2024 to June 2026 change: True. (D6: this is a telescoping identity and cannot fail, so it checks the
  bookkeeping only; 384 cells have no masked month, June 2024 included.)
- L = T − U ≥ 0 in every unmasked row: True (0 negative
  rows).
- G2 coverage counts add up at every stage (`results/tables/coverage.json`).
