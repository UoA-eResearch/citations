# Plausibility gate (G3)

Filled in after H1 and the secondaries, before `report.md`. Numbers are read from `results/tables/` (`h1.json`,
`prevalence.json`, `validation.json`, `positive_control.json`, `explore_event_pairs.json`, `linkage.json`,
`detect.json`, `synthetic_h1.json`, `hand_trace_summary.json`). No DOI, report text or reviewer name appears here.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | if not: what was found |
|---|---|---|---|---|
| Flagged reports at 0.50, PLOS | 550 of 108,145 (0.51%) | Labbé, Hubert, Swart & Cabanac (2025) found 0.5-1.3% of reports "highly similar" to another (cosine > 0.75) across MDPI, BMJ, PeerJ and NLPeer datasets; Day (2022) found duplicated comments between different referees very rare | yes | At the low end of Labbé's range; the measures are not ordered (one-sided containment of 5-word shingles against any earlier report, all rounds, with an author rule and template list, against cosine on round-one reports; D12) |
| Exposed PLOS articles at 0.50 | 501 of 44,823 with a report of 100+ words (1.12%) | Labbé et al.: 0.8-3% of articles have at least one highly similar report | yes | |
| eLife flagged share | 5 of 18,705 (0.03%) | No prior figure for eLife's public reviews | not judged | Reported descriptively; the report gives no reason for the low rate |
| Wellcome Open Research flagged share | 92 of 7,144 (1.29%), the highest venue | No prior figure. F1000-platform pairs were all A in validation (15 of 15), so this is not template residue; 136 of the venue's 148 flagged pairs are the same signed reviewer reusing their own text (D12) | not judged | Reported descriptively (S6) with no claim about the venue |
| Retracted share of C1 | 198 of 46,895 (0.42%) | The companion PLOS study (`trust-plos-reviewer-verdicts-predict-amendments`) used the same notices and Retraction Watch snapshot; PLOS ONE's retraction rate is of this order | yes | Same 198 retractions as that study, by construction |
| Qualifying events among exposed | 7 of 501 exposed; expected 1.31 from stratum rates among the unexposed | The synthetic check (`synthetic_h1.json`) gave a mean of 1.48 exposed events under a true HR of 1 and 4.73 under HR 3 | yes, high | 7 is above the HR-3 mean. With 7 events the interval is wide (1.82 to 7.90), and the verdict rests on few events |
| H1 hazard ratio | 3.79 (1.82 to 7.90) | Lead hypothesis HR at least 3, from the review-mill literature linking boilerplate reviews to paper-mill articles. Exact conditional RR 5.36 (2.34 to 10.59); unadjusted stratified 5.33 | yes | The adjusted estimate is below the unadjusted one, as expected if country and subject explain part of it |
| Precision of the flag | 0.653 (0.574 to 0.725) | The plan set 0.70 as the line below which the flag is called noisy | below the line | The error audit (D9) traces the false flags to PLOS template text the cleaning missed, concentrated at containment 0.90-1.00 (precision 0.42) |
| Pairs behind the 7 events | 12 of 12 labelled A (2 in the sample, 10 in the exploratory D10 pass, both labellers agreeing) | If the HR were template-driven, these pairs would be mostly B or C, like 52 of the 150 sampled | yes | The signal does not come from template residue (exploratory, post hoc) |
| Positive control (S7) | PLOS articles in the published review-mill set: 23 of 36 exposed at 0.50, against a base rate of 1.12% | A detector that works should flag most of a known mill's articles | yes | F1000: 0 of 4. At 0.60 the PLOS share falls (14 of 40 overall), as expected when mill reports are rewritten |
| S4 expressions of concern | HR 8.01 (3.79 to 16.90) | Partly circular (PLOS's duplicate-review actions carry expressions of concern), so expected higher than H1 | yes | Reported, never decisive |

## 2. Units traced end to end

Seed 20261207 (`code/hand_trace.py`). One unit from each of: exposed with a qualifying event; exposed with no event;
unexposed with a qualifying event. Independent parts: containment from plain 5-word string shingles against every
cleaned report in all three corpora (a full scan, not the candidate index); follow-up and qualification from the raw
`events.csv` and Retraction Watch reasons. Shared with the pipeline: the cleaning function. Traces with identifiers
are in `data/hand_traces/` (not committed).

| unit | raw input | intermediate values | output used in the analysis | matches the pipeline? |
|---|---|---|---|---|
| 1. PLOS ONE, e-published Dec 2022, exposed, qualifying event | 3 reports of 284, 279 and 212 words after cleaning | Best partners by full scan: 0.041, 0.920 (no shared author), 0.039. Pipeline pair value 0.9200 | Exposed at 0.50; first retraction 622 days after e-publication, Retraction Watch reasons without "Peer Review", so qualifying | yes (exposure, time, event) |
| 2. PLOS ONE, e-published Jan 2025, exposed, no event | 1 report of 314 words | Containment 1.000 in three other reports on other articles, no shared author; pipeline 1.0000 | Exposed; censored at 697 days | yes. Total containment in three reports looks like template text (not labelled; consistent with D9) |
| 3. PLOS ONE, e-published Sep 2020, unexposed, qualifying event | 1 report of 303 words | Best full-scan partner 0.024 (below 0.30, so absent from `pairs.tsv`, as it should be) | Unexposed; retraction at 119 days, reasons about data, qualifying | yes |

## 3. Invariants asserted in code

| invariant | where asserted (file:line) | holds? |
|---|---|---|
| Outcomes are linked only to the frozen exposure table | `code/link_outcomes.py:43` (refuses unless the table matches the SHA-256 given on the command line; D7's value was passed, D12) | yes (`linkage.json` records it) |
| Cohort, articles and outcomes join one to one | `code/h1.py:38` | yes |
| Stage counts reconcile (in = kept + dropped, by reason) | `code/coverage_build.py` via `tools/coverage.py` | yes (`coverage.json`) |
| Every validation item labelled by both labellers and every disagreement adjudicated | `code/validation.py score` (`unadjudicated` empty); `code/adjudication_packet.py:59` | yes |
| Exploratory labels cover every event pair | `code/explore_event_pairs.py:76` | yes |
| Cleaned text exists for every report in the recall check | `code/recall_check.py:106` | yes |
| Agreement recomputed by the lab tool | `tools/agreement.py` (0.935, kappa 0.868) equals `validation.json` | yes |
