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
