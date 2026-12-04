# G3 plausibility: PLOS reviewer verdicts and later amendments

## 1. Expected ranges, written before any notice was linked to an article (2026-12-05 10:55 NZDT)

Base for the expectations: the harvest totals across the whole corpus (387,836 XML files, all journals, 2003–2026),
before any linkage: 15,844 corrections, 1,468 retractions and 585 EoCs. As crude shares of all files that is about
4.1%, 0.38% and 0.15%. Window articles (2019-05 to 2025-12) have had less time to be corrected or retracted.
PLOS ONE's 2022–2024 mass retractions for compromised peer review fall partly in the window.

| Quantity (cohort, to the 2026-12-05 cutoff) | Expected range | Fails the check if | Observed (v2) |
|---|---|---|---|
| Articles with any correction | 2%–6% | below 1% or above 10% | 1,176 (3.16%): pass |
| Articles retracted | 0.1%–0.8% | 0 or above 2% | 198 (0.53%): pass |
| Articles with an EoC | 0.02%–0.4% | above 1% | 85 (0.23%): pass |
| Primary events (retraction, EoC or substantive correction) | 0.8%–4% | below 0.3% or above 8% | 480 (1.29%): pass |
| Notices whose related DOI is a window research article | a large minority of all notices (window is 7 of 23 years, but busiest) | under 10% | 4,942 of 18,302 (27.0%): pass |
| Retraction Watch additions not found in PLOS notices | a few percent of retractions | more than 25% (would mean the notice harvest is missing much) | v1: 19 of 198 (9.6%), above the expected range; traced to the snapshot gap (D3). v2: 0 retractions, 1 EoC: pass |
| Corrections dated before publication | 0 (or a handful of version artefacts) | more than 0.5% | 0 of 1,476 events: pass |

**What the check caught.** The Retraction Watch row was out of range in v1. Tracing those 19 additions showed the
snapshot lags its date (D3). v2 closes the gap, and Retraction Watch then adds no retraction.

**Cross-source agreement (v2, window research articles).** PLOS notices name 728 retracted window articles and
Retraction Watch 680. Both sources share 680; 48 are in PLOS notices only and none in Retraction Watch only. For
EoCs, Retraction Watch is far from complete: 28 against 245 in PLOS notices, so EoCs come from PLOS's notices.

**Correction and retraction rates by publication year** (window, `results/tables/g3_outcome_check.json`). The
retracted share peaks for 2021–2022 articles at about 0.7% and is lowest for 2019 at 0.15%. The corrected share
falls for 2025 articles, which have had the least time. Both patterns are as expected.

**Review-history diagnostic.** Among window research articles later retracted, 28.7% (209 of 728) have a published
review history, against 36.7% of all window articles. Retracted articles are less likely to carry a history. Either
authors of weaker work opt out, or retraction removes histories. Either way, the cohort under-represents articles
that end up retracted. This is stated in the report as a selection limit on S1.

## 2. Hand traces (`code/g3_traces.py`, `results/g3_traces.txt`)

Three cohort articles were chosen at random (seed 20261205): exposed with a primary event, unexposed with a primary
event, and exposed with only a minor correction. Each was traced from the raw XML through:
- publication date: raw XML equals the cohort value in all three;
- final round and answers: match the parser;
- linked notices, correction class and event date;
- event time: recomputed by hand, equal to the analysis file in all three.

I read both traced correction notices. One corrects reported scoring rates in the results, and the LLM called it
substantive, correctly. The other corrects a funding statement, and the LLM called it minor, also correctly. The
parser itself was re-derived independently on 50 random articles, with 50 of 50 matching
(`results/g3_parser_check.txt`).

## 3. Invariants (v2)

- Events dated before publication: 0 of 1,476.
- Events after the cutoff: 0.
- Articles with a primary-kind event in `events.csv` (480) equal the primary event indicator's sum (480).
- No non-positive times. Maximum follow-up: 2,699.5 days.
- Five articles have more than one primary-kind event; only the first counts.
- The primary model was re-fitted with a hand-written stratified Breslow Newton–Raphson, with exposure and design
  rebuilt from the raw columns. It matches statsmodels to 15 significant figures
  (`results/tables/cox_independent_check.json`).
- Synthetic check before linkage, on the real covariates: a true HR of 1.0 was estimated at 0.985 to 0.990, and 1.5
  at 1.535 to 1.539 (`results/tables/synthetic_cox.csv`).
