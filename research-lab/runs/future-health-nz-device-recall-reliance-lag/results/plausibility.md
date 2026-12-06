# G3 plausibility

## 1. Expected ranges (written 2026-12-05 12:41 NZDT, before any primary candidate pair, link or lag)

Sources for the expectations: the lead's own reasoning (trans-Tasman sponsors often issue the same notice on the
same day in Australia and New Zealand; FDA's start date is the firm's own initiation date, usually the earliest);
Medsafe's weekly database updates (which do not touch the commencement date); and
the pilot linkage count seen while tuning (1,049 of 1,217, D1 item 8). [D5, 2026-12-07: a clause citing a Medsafe
"two-day publication embargo" was removed here; it had no source in the attribution ledger and no expectation
depended on it.] No lag has been computed on any window.

| Quantity | Expected range | Why |
|---|---|---|
| H2 linkage rate, primary | 60% to 92% | Pilot count 86% under the same rule; primary years have more FDA events but also more local NZ-only firms |
| H1 median lag (NZ minus earliest of TGA and FDA) | +7 to +45 days | FDA initiation usually precedes other regulators by weeks; TGA often same day as NZ |
| H1 share of lags over 90 days | 8% to 35% | Long tails expected from staged global field actions |
| Share of linked NZ actions where NZ is first (lag < 0) | 5% to 30% | Some NZ actions precede FDA posting of related products, or link to a later overseas follow-up |
| Same-day share against TGA alone (S1) | 10% to 45% | Trans-Tasman sponsors |
| Matcher precision (G7, adjudicated) | 0.85 to 0.98 | Pilot dev pairs: 16 of 16 links correct (small sample) |
| FDA recall events per year (2016-2025) | 800 to 1,300 | Already parsed (format check): 840 to 1,232 a year |
| TGA device actions per year | 500 to 800 | Already parsed: 526 to 775 a year in 2013-2025 |

Anything outside its range is investigated before the report is written.

## 2. Observed against expected (filled in after the primary analysis)

| Quantity | Expected | Observed | In range? |
|---|---|---|---|
| H2 linkage rate | 60% to 92% | 86.5% (2,591 of 2,994) | yes |
| H1 median lag | +7 to +45 days | 7 days | yes, at the lower edge |
| H1 share over 90 days | 8% to 35% | 17.1% | yes (but see D4: inflated by false links) |
| NZ first (lag < 0) | 5% to 30% | 17.2% | yes |
| Same day against TGA alone | 10% to 45% | 15.0% | yes |
| Matcher precision (G7) | 0.85 to 0.98 | 0.838 | **no, slightly below** |
| FDA events per year 2016-2025 | 800 to 1,300 | 840 to 1,232 | yes |
| TGA actions per year | 500 to 800 | 526 to 775 | yes |

**Investigated: precision below its range.** The expectation came from 16 of 16 correct links among my pilot dev
pairs, which was a small sample. G7 locates the errors: rule links are 96% correct and LLM links 70%. The error audit
(D3) finds sibling and repeat recalls by the same firm. Nothing points to a pipeline fault. The labels were read
against the records for all 20 sampled false links.

## 3. Hand traces (`code/hand_trace.py`, `results/tables/hand_traces.json`)

Three linked primary actions, chosen by seeded shuffle (20261205), were re-derived from the raw sources without the
parser: the MORD HTML page, the TGA monthly Excel exports and the openFDA zip.

| NZ action | NZ start (raw) | Linked overseas (kind, raw start) | Earliest | Lag (raw) | Lag (pipeline) | Link judged |
|---|---|---|---|---|---|---|
| 29561 | 2022-06-17 | TGA RC-2022-RN-00814-1 (rule, 2022-06-16); FDA 90530 (rule, 2022-06-17) | 2022-06-16 | 1 | 1 | both correct (Merlin PCS software) |
| 27477 | 2021-03-22 | TGA RC-2021-RN-00788-1 (rule, 2021-03-24); FDA 87619 (LLM, 2021-03-23) | 2021-03-23 | -1 | -1 | both correct (VenaSeal trigger) |
| 20555 | 2016-08-23 | TGA RC-2016-RN-01087-1 (LLM, 2016-08-18); TGA RC-2016-RN-01088-1 (LLM, 2016-08-23) | 2016-08-18 | 5 | 5 | first plausible (same product's bundled update); second looks like a sibling recall (sister product), not the earliest |

## 4. Invariants (all hold)

- Decisions sum to candidate pairs (221,836), and LLM answers sum to band pairs (15,236).
- Links = rule links + LLM SAME/SAME = 5,664 = rows in `data/primary/links.jsonl`.
- Lag rows = linked NZ actions = 2,591. No lag is missing, and every lag lies in -365..+365 (observed -343..+365).
- H2 rate = 2,591 / 2,994. The median and the share over 90 days were recomputed from `lags_primary.csv` and match.
- Coverage: every MORD page (4,515), every parse unit (36,053), every TGA month (173) and every LLM call (15,236
  primary, 5,268 pilot) succeeded (`results/tables/coverage.json`).
