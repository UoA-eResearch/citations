# G3 plausibility: rebuttal claim fidelity

## 1. Expected ranges (written 2026-12-08 09:01 NZDT, before theta or any per-stratum label share was computed)

What had been seen: the verifier's raw calls (2,379 primary claims; 284 U after D2, 11.9%), the labellers'
pooled per-chunk q1/q2 counts as reported in their completion notes (mixed across strata, never broken down by
verifier call), and the adjudicator's pooled counts.

| Quantity | Expected | Why |
|---|---|---|
| Raw verifier U share | 5-15% | Pilot 7.3% (286 claims) after rule tuning; the main set has more figure/table removals |
| Extraction precision (q1 = Y) in the F stratum | 0.75-0.95 | Rules tuned on the pilot; F calls need a structural change, which rule false positives rarely coincide with |
| Extraction precision in the U stratum | 0.40-0.80 | Pilot U calls were mostly extraction false positives before tuning |
| Share of U-stratum items labelled genuine and NOT | 0.10-0.50 | Many U calls are claims about in-place edits or same-caption replacements (UNCLEAR) |
| Share of F-stratum items labelled genuine and NOT | 0-0.05 | A lenient F call means the claimed kind of change exists |
| theta | 0.01-0.10 | Product of the above; the lead's prior was "more than 5%" |
| Kappa on q2 | 0.55-0.85 | Three-way judgement with an UNCLEAR option |

A value outside these ranges is traced by hand before it is reported.

## 2. Results against the expected ranges

| Quantity | Expected | Observed | |
|---|---|---|---|
| Raw verifier U share | 5-15% | 11.9% (284 of 2,379) | in range |
| Extraction precision, F stratum | 0.75-0.95 | 0.975 (155 of 159) | slightly above; F calls need a structural change of the claimed kind, which rule false positives seldom coincide with |
| Extraction precision, U stratum | 0.40-0.80 | 0.469 (75 of 160) | in range |
| Genuine and NOT, U stratum | 0.10-0.50 | 0.300 (48 of 160) | in range |
| Genuine and NOT, F stratum | 0-0.05 | 0.006 (1 of 159) | in range |
| theta | 0.01-0.10 | 0.0486 | in range |
| Kappa q2 (main sample) | 0.55-0.85 | 0.733 | in range |

## 3. Hand traces

- **T1, theta by hand.** Numerator 2,095 x 1/159 + 269 x 48/160 + 15 x 12/15 = 13.18 + 80.70 + 12.00 = 105.88;
  denominator 2,095 x 155/159 + 269 x 75/160 + 15 x 12/15 = 2,042.30 + 126.09 + 12.00 = 2,180.39; theta = 0.04856,
  equal to analysis.json (0.048558).
- **T2, a U-stratum TITLE claim labelled NOT** (DOI sha256 prefix 3ec3d26171). The note says the title was modified;
  the article title in the raw XML of both versions, read with the independent regex of `code/hand_traces.py`, is the
  same string. Verifier U, labels Y/NOT: consistent.
- **T3, an F-stratum REF_ADD claim labelled FULFILLED** (929d471524). The note says more citations were added; the
  raw reference list grows from 93 to 132 entries, and 44 new entries match no old one (verifier) against 43 new
  exact strings (independent check). Consistent.
- **T4, a U-stratum TABLE_ADD claim labelled NOT** (594d256a8c). Four table-wraps in each version with the same
  caption starts; no new table. Consistent.
- **T5, the six F calls with no exact difference** (section 4): three are caption changes after the first 80
  characters (lenient by design); three were LINK_ADD claims carried only by the platform's own DOI or an image file,
  which led to the D2 fix. After D2, all LINK_ADD F calls rest on an external link (hosts: Zenodo and figshare DOIs,
  GitHub, NCBI, institutional sites; a few funder-registry DOIs remain, as the lenient rule allows).

## 4. Invariants

- Independent re-implementation over all 2,379 primary claims (`results/tables/hand_traces.json`, first run, before
  D2): no U call had a count change in the claimed direction; 2,104 of 2,110 F calls showed an exact difference.
- Re-running the verifier after the D2 link fix changed exactly 15 calls, all LINK_ADD F to U.
- Stratum sizes add up: 2,095 + 269 + 15 = 2,379 primary claims; validation 159 + 160 + 15 = 334 = 320 + 24 - 10.
- Coverage (G2) reconciles every stage: 8,416 versions numbered 2 or later -> 6,987 comparable -> 2,234 with a
  rule-matched claim -> 2,815 claims -> 2,379 primary (357 SECTION_ADD to S8, 79 supplementary excluded).
- theta is identical whether computed from per-stratum shares (analysis.json) or by hand (T1).
