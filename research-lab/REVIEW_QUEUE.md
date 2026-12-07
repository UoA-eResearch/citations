# Studies awaiting independent review

Each of these is complete through a pre-review draft: preregistration, code, results, figures, report and a
reviewer brief in `runs/<id>/review/prompt.md`. None may be published to `leads.json`, `index.html`, the README or
the Golden Quadrant artifact until it has been through an independent adversarial review and a confirmation pass.

**Reviewer (owner, 2026-12-07 ~17:00 NZDT):** the owner moved to a Pro plan and Fable is no longer available. From
2026-12-07 the reviewer is **Claude Opus 5.5** (`claude-opus-5-5`), the same model as the lab agent, run as a fresh
agent. Every row records the reviewer model, and so do the review files and the report.

**Pacing (owner, 2026-10-21 18:30 NZDT; kept for the Opus reviewer): at most one review run per 5-hour period.** A run is a review or a
confirmation pass; never two at once. The next run may start only 5 hours after the previous run started (see the
log below). A reviewer cut off by a limit is resumed, not relaunched, and the resume counts as a run.

### Review run log (start times, NZDT; Fable until 2026-12-06, Opus 5.5 from 2026-12-07)

**Re-planned slots after the usage-limit pause (2026-12-06 20:54; one run per 5 h from 20:45):** PLOS confirmation
12-07 01:45 · device review 06:45, confirmation 11:45 · Methanex 16:45, 21:45 · EDB 12-08 02:45, 07:45 · waitlist
12:45, 17:45 · XRD 22:45, 12-09 03:45 · review-mill 12-09 08:45 (and its confirmation at 13:45 if the VM is still up) · then CRW,
place-name, solar, ICU outlooks (inputs in LFS or re-downloadable; new machine). The review-mill study goes ahead of CRW
(decided 2026-12-07): its corpora would take about 18 h to re-fetch, the allofplos snapshot of 2026-01-21 may no
longer be served, and its exposure table (flagged DOIs) can never go to git or LFS.
The slip is about 6 h against the plan in AGENTS.md section 7, so the XRD confirmation now lands on the VM's last day.

| start | study | run | outcome |
|---|---|---|---|
| 2026-10-21 ~17:52 | `frontier-eaa-accessibility-natural-experiment` | confirmation pass |
| 2026-10-21 ~18:01 | `movement-nz-ev-policy-discount-vs-ruc` | confirmation pass |
| 2026-10-21 23:06 | `energy-nz-embedded-solar-edb-demand` | review |
| 2026-10-22 04:07 | `energy-nz-embedded-solar-edb-demand` | confirmation pass |
| 2026-10-22 09:08 | `energy-nz-intermittent-curtailment-ledger` | review |
| 2026-10-22 14:13 | `energy-nz-intermittent-curtailment-ledger` | confirmation pass |
| 2026-10-22 19:13 | `legal-phantom-citations-judicial-opinions` | review |
| 2026-10-23 00:13 | `legal-phantom-citations-judicial-opinions` | confirmation pass (fresh agent; the original could not be resumed after the restart) |
| 2026-10-23 09:21 | `trust-corrected-record-machine-readable` | review |
| 2026-10-23 12:28 | `trust-corrected-record-machine-readable` | confirmation pass (owner relaxed the 5 h limit until the 16:00 quota reset) |
| 2026-10-23 12:28 | six reviews started in parallel (DSI, retraction risk, reef, estuary, kauri, ASR) | five stopped within ~2 min on the owner's advice to run sequentially; DSI ran on |
| 2026-10-23 ~12:50–14:15 | `trust-retraction-risk-frozen-forecast` | review, resumed after DSI finished |
| 2026-10-23 14:15 | `blue-pacific-reef-island-area-tide-corrected` | review, resumed |
| 2026-10-23 14:54 | `auckland-nz-2023-storms-estuary-mud-natural-experiment` | review, resumed |
| 2026-10-23 15:21 | `auckland-nz-kauri-dieback-multitemporal-lidar` | review, resumed |
| 2026-10-23 15:39 | `frontier-edge-asr-quantization-accent-parity` | review (H4 pending), resumed; last run under the exception |
| 2026-10-23 20:39 | `ancestral-dsi-origin-recoverability` | confirmation pass (original reviewer resumed) | publish -> PUBLISHED |
| 2026-10-24 01:39 | `blue-pacific-reef-island-area-tide-corrected` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-24 06:39 | `auckland-nz-2023-storms-estuary-mud-natural-experiment` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-24 11:39 | `auckland-nz-kauri-dieback-multitemporal-lidar` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-24 16:39 | `trust-retraction-risk-frozen-forecast` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-24 21:39 | `frontier-edge-asr-quantization-accent-parity` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-25 02:39 | `energy-nz-edb-quality-standard-ratchet` | review (fresh agent) | fix first |
| 2026-10-25 07:39 | `energy-nz-edb-quality-standard-ratchet` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-25 12:39 | `legal-digital-humanities-public-domain-day-renewal-did` | review (fresh agent) | fix first |
| 2026-10-25 17:39 | `legal-digital-humanities-public-domain-day-renewal-did` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-25 22:40 | `auckland-nz-avf-dvv-hydrological-baseline` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-10-26 03:41 | `auckland-nz-avf-dvv-hydrological-baseline` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-26 08:41 | `legal-digital-humanities-precedent-erosion-before-overruling` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-10-26 13:41 | `legal-digital-humanities-precedent-erosion-before-overruling` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-26 18:41 | `ecology-biodiversity-globi-temporal-link-holdout` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-10-26 23:41 | `ecology-biodiversity-globi-temporal-link-holdout` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-27 04:41 | `health-econ-procyclical-mortality-multiverse` | review (fresh agent; pre-review gate G5+G6 done) | publish with edits |
| 2026-10-27 09:41 | `health-econ-procyclical-mortality-multiverse` | confirmation pass (original reviewer resumed) | publish -> PUBLISHED |
| 2026-10-27 14:41 | `software-security-ai-code-supply-chain-exposure` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-10-27 19:41 | `software-security-ai-code-supply-chain-exposure` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-28 00:41 | `llm-ml-science-scaling-fit-seed-uncertainty` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-10-28 12:45 | `metascience-retraction-citer-contagion` | review (fresh agent; pre-review gate G5+G6 done) | publish with edits |
| 2026-10-28 17:45 | `metascience-retraction-citer-contagion` | confirmation pass (original reviewer resumed) | publish -> PUBLISHED |
| 2026-10-28 22:45 | `llm-ml-science-scaling-fit-seed-uncertainty` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-10-29 03:45 | `auckland-nz-hirds-out-of-sample-exceedance-audit` | review (fresh agent; pre-review gate G5+G6 done) | publish with edits |
| 2026-10-29 08:45 | `auckland-nz-hirds-out-of-sample-exceedance-audit` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-11-03 12:34 | `auckland-nz-fenz-impact-rainfall-thresholds` | review (fresh agent; pre-review gate G5+G6 done; D3 rebuild first) | fix first |
| 2026-11-03 17:35 | `auckland-nz-fenz-impact-rainfall-thresholds` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-11-03 22:37 | `bioinformatics-amr-gene-species-emergence-forecast` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-11-04 07:56 | `bioinformatics-amr-gene-species-emergence-forecast` | confirmation pass (original reviewer resumed) | fix first (C1: the log-space null still saturated; one-line fix) |
| 2026-11-05 06:13 | `astronomy-gaia-sb1-tess-synchronization-boundary` | review (fresh agent; pre-review gate G5+G6 done) | fix first |
| 2026-11-05 11:14 | `astronomy-gaia-sb1-tess-synchronization-boundary` | confirmation pass (original reviewer resumed) | publish with edits -> PUBLISHED |
| 2026-11-05 16:16 | `bioinformatics-amr-gene-species-emergence-forecast` | second confirmation pass (original reviewer resumed) | NO VERDICT: the reviewer was stopped by Fable safeguards ([bio] flag, req_011Cgj48hHxtV8ZNFm36Thoc); awaiting the user's decision on how to confirm |
| 2026-11-05 21:54 | `experimental-math-oeis-conjecture-audit` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `health-econ-hub-vintage-rescore` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `computational-reproducibility-notebook-noise-aware-verdicts` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `formal-math-mathlib-proof-rot-flexible-linter` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `quantum-simulation-convergence-false-assurance` | review (fresh agent, the user's own Fable 5.1 reviewer session) | publish with edits |
| 2026-11-05 21:54 | `ecology-biodiversity-sdm-provenance-leakage` | review (fresh agent, the user's own Fable 5.1 reviewer session) | do not publish (re-run with corrected provenance flags) |
| 2026-11-05 21:54 | `ecology-biodiversity-herbarium-velocity-effort-null` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `seismology-geophysics-dynamic-triggering-strain-test` | review (fresh agent, the user's own Fable 5.1 reviewer session) | fix first |
| 2026-11-05 21:54 | `cheminformatics-drug-discovery-split-calibration` | review (fresh agent, the user's own Fable 5.1 reviewer session) | publish with edits |
| 2026-11-05 21:54 | `bioinformatics-sc-disease-de-negative-control` | review (fresh agent, the user's own Fable 5.1 reviewer session) | publish with edits |
| 2026-11-05 21:54 | `cheminformatics-drug-discovery-pcba-2026` | review (fresh agent, the user's own Fable 5.1 reviewer session) | publish with edits |
| 2026-11-05 23:37 | `quantum-simulation-convergence-false-assurance` | confirmation pass (the user's Fable 5.1 reviewer session) | publish -> PUBLISHED |
| 2026-11-05 23:37 | `bioinformatics-sc-disease-de-negative-control` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> PUBLISHED |
| 2026-11-06 | `cheminformatics-drug-discovery-split-calibration` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> PUBLISHED |
| 2026-11-06 | `cheminformatics-drug-discovery-pcba-2026` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> PUBLISHED |
| 2026-11-09 11:33 | `health-econ-hub-vintage-rescore` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D3 -> PUBLISHED |
| 2026-11-09 11:33 | `ecology-biodiversity-herbarium-velocity-effort-null` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D4 -> PUBLISHED |
| 2026-11-09 11:33 | `computational-reproducibility-notebook-noise-aware-verdicts` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D5 -> PUBLISHED |
| 2026-11-09 11:33 | `seismology-geophysics-dynamic-triggering-strain-test` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D3 -> PUBLISHED |
| 2026-11-09 11:33 | `experimental-math-oeis-conjecture-audit` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D3 -> PUBLISHED |
| 2026-11-09 11:35 | `astronomy-ztf-wd-debris-transit-occurrence` | review (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D2; confirmation brief |
| 2026-11-09 11:33 | `formal-math-mathlib-proof-rot-flexible-linter` | confirmation pass (the user's Fable 5.1 reviewer session) | fix first (N1 induction' confound) -> fixes in D4; second confirmation brief |
| 2026-11-09 11:35 | `bioinformatics-amr-gene-species-emergence-forecast` | second confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D3c -> PUBLISHED |
| 2026-11-09 11:33 | `ecology-biodiversity-sdm-provenance-leakage` | confirmation pass (the user's Fable 5.1 reviewer session) | fix first (stale cached fits; Denmark missing) -> fixes in D5; second confirmation brief |
| 2026-11-10 10:30 | `formal-math-mathlib-proof-rot-flexible-linter` | second confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D5 -> PUBLISHED |
| 2026-11-10 10:50 | `ecology-biodiversity-sdm-provenance-leakage` | second confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D6 -> PUBLISHED |
| 2026-11-10 11:20 | `astronomy-ztf-wd-debris-transit-occurrence` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D3 -> PUBLISHED |
| 2026-11-09 (returned 2026-11-10) | `software-security-advisory-range-overapproximation` | review (fresh agent, the user's Fable 5.1 reviewer session) | fix first (strict reading mixed two conventions and used hand-added numbers; audit packets hid files and encoded the class) -> fixes in D4, incl. a rebuilt two-labeller audit (19/30 confirmed, kappa 0.97) -> confirmation brief |
| 2026-11-09 (returned 2026-11-10) | `ai-evaluation-science-attribution-graph-seed-replication` | review (fresh agent, the user's Fable 5.1 reviewer session) | fix first (all 59 arithmetic prompts targeted the space token; H1 Refuted without them) -> fixes in D4 (arithmetic rebuilt with digit targets; graphs, effects and matching rebuilt on the guest A100; H1 now Inconclusive 0.583) -> confirmation brief |
| 2026-11-10 13:30 | `software-security-advisory-range-overapproximation` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D5 -> PUBLISHED |
| 2026-11-10 (returned by the hourly reviewer) | `ai-evaluation-science-attribution-graph-seed-replication` | confirmation pass (the user's Fable 5.1 reviewer session) | publish with edits -> edits in D5 -> PUBLISHED |
| 2026-11-25 01:08 | `extra-open-neuroimaging-reanalysis-openneuro-multiverse-robustness-atlas` | review (Fable 5.2, launched by me) | fix first -> D11 |
| 2026-11-26 05:19 | `extra-open-neuroimaging-reanalysis-openneuro-multiverse-robustness-atlas` | confirmation pass (Fable 5.2, launched by me) | publish with edits -> edits in D11 addendum -> PUBLISHED |
| 2026-12-02 11:12 | `trials-registries-nih-termination-results-reporting` | review (Fable 5.2, launched by me) | publish with edits -> D1 |
| 2026-12-02 11:44 | `trials-registries-nih-termination-results-reporting` | confirmation pass (Fable 5.2, launched by me; one-off exemption from the 5 h rule granted by the owner) | publish with edits -> D1 addendum -> PUBLISHED |
| 2026-12-05 06:51 | `extra-open-energy-system-modeling-specification-curve-pypsa-conclusions` | review (Fable 5.2, launched by me; draft 45efdd9) | publish with edits -> D6 (792f34a) |
| 2026-12-05 11:51 | `extra-open-energy-system-modeling-specification-curve-pypsa-conclusions` | confirmation pass (Fable 5.2, same reviewer resumed; 5 h after the 06:51 review) | confirmed: publish (two minor edits -> D7) -> PUBLISHED |
| 2026-12-05 16:51 | `future-health-bowel-screening-colonoscopy-crowd-out` | review (Fable 5.2, launched by me; draft 507274d; 5 h after the 11:51 PyPSA confirmation) | publish with edits (verdicts stand; completeness, power, step changes, S3 half) -> D3 |
| 2026-12-05 21:51 | `energy-movement-hydro-inflow-stationarity-backtest` | review (Fable 5.2, launched by me; draft 37b911e; 5 h after the 16:51 bowel review) | publish with edits (verdicts stand; 'fragile' reasons, H2 as two steps, per-lake metric, win count) -> D4 |
| 2026-12-06 02:51 | `future-health-bowel-screening-colonoscopy-crowd-out` | confirmation (Fable 5.2, same reviewer resumed; D3 commit 07a461d3; 5 h after the 21:51 hydro review) | publish: all 11 findings fixed; three optional wording touches -> D4 |
| 2026-12-06 07:51 | `energy-movement-hydro-inflow-stationarity-backtest` | confirmation (Fable 5.2, same reviewer resumed; D4 commit 14063d91; 5 h after the 02:51 bowel confirmation) | publish: all 8 fixed; optional N1 wording touch -> D5 -> PUBLISHED 2026-12-06 |
| 2026-12-06 12:51 | `trust-plos-reviewer-verdicts-predict-amendments` | review (Fable 5.2, fresh; draft a204126a; 5 h after the 07:51 hydro confirmation) | cut off by the 5-hour usage limit at about 13:20, after partial checks (review/reviewer_checks/rc1-rc4); no review.md |
| 2026-12-06 20:45 | `trust-plos-reviewer-verdicts-predict-amendments` | review, same reviewer resumed (counts as a run; the lab was paused by the usage limit until 20:44) | publish with edits (8 findings; H1 Inconclusive stands; exposure mostly read before an editor-accepted revision, post hoc split, retraction claims) -> D4 5f121197 |
| 2026-12-07 01:45 | `trust-plos-reviewer-verdicts-predict-amendments` | confirmation (Fable 5.2, same reviewer resumed; D4 commit 5f121197; 5 h after the 20:45 resumed review) | publish: all 8 fixed; four minor wording points (N1-N4) -> D5 -> PUBLISHED 2026-12-07 |
| 2026-12-07 06:45 | `future-health-nz-device-recall-reliance-lag` | review (Fable 5.2, fresh; draft 2b54211c; 5 h after the 01:45 PLOS confirmation) | publish with edits: 9 findings, no verdict change (H1 median mixes both-regulator 14 d and TGA-only 1 d; rule-only reading; recall conditional; S4/S5 as ranges; S5 brand = firm name, new H4 sensitivity; G1 wording; H3 sensitivity; D1 pilot figures; disclosures) -> D5; G5 extended to 90 rows |
| 2026-12-07 11:45 | `future-health-nz-device-recall-reliance-lag` | confirmation (Fable 5.2, same reviewer resumed; D5 0c2c616e + 5f6cf0d5; 5 h after the 06:45 review) | publish with edits: all 9 findings fixed or re-scoped; 4 small edits (N1 mechanical H4 firm-name rule, N2 S4 wording, N3 one bound 7 to 13 from the run's own bootstrap, N4 plain terms 319 words) applied as D6; published 2026-12-07 |
| 2026-12-07 16:45 | `energy-movement-methanex-gas-circuit-breaker` | review (Fable 5.2, fresh; draft 89794f1e + pre-review D4 3d3f3556; 5 h after the 11:45 device confirmation) | failed at launch: "Fable 5.2 requires usage credits" (HTTP 429); no review produced, not counted as a run; owner alerted |
| 2026-12-07 16:58 | `energy-movement-methanex-gas-circuit-breaker` | review (**reviewer model: Claude Opus 5.5**, `claude-opus-5-5`, fresh agent; draft 89794f1e + pre-review D4 3d3f3556; 5 h after the 11:45 device confirmation) | publish with edits: 10 findings, no verdict change (headline framing: 72% of 6.61 PJ after storage recovered; Table 2 seasonal confounding; H3 fragile to dropping 2021; baseline candour) -> D5 |
| 2026-12-07 21:58 | `energy-movement-methanex-gas-circuit-breaker` | confirmation (**reviewer model: Claude Opus 5.5**, `claude-opus-5-5`, same reviewer resumed; D5 7fd0271a; 5 h after the 16:58 review) | publish with edits: all 10 findings resolved, new numbers match; one should-fix (H3 fragility also covers the 2020 episode) plus two optional edits applied as D6 -> PUBLISHED 2026-12-07 |
| 2026-12-08 02:58 | `energy-movement-edb-peak-forecast-calibration` | review (**reviewer model: Claude Opus 5.5**, `claude-opus-5-5`, fresh agent; draft 32435675 + pre-review D4 55ff25c5; 5 h after the 21:58 Methanex confirmation) | fix first (verdicts hold): H3 margin 0.0019 unstated; 18 Powerco rows dropped by a text filter (re-run, re-seal); utilisation >3 rule turns real ratios into "entry errors"; 9.9% wrong fuzzy matches; exploratory title claim overstated; 6 minor -> D5 |
| 2026-12-08 07:58 | `energy-movement-edb-peak-forecast-calibration` | confirmation (**reviewer model: Claude Opus 5.5**, `claude-opus-5-5`, same reviewer resumed; D5 2b1f02aa; 5 h after the 02:58 review) | publish: all 11 findings resolved, numbers and the re-sealed freeze check out; two wording points (review line, plausibility slips) applied as D6 -> PUBLISHED 2026-12-08 |

**Pre-review gate (from 2026-10-25, METHODS.md):** before launching a draft's Fable review, run G5 (`tools/overclaim_check.py RUN --verify`) and G6 (`tools/attribution.py check RUN`) on it, fix what they find as a D-entry, and add the standard gate-check block to its `review/prompt.md`. New leads apply all of G1–G7.

**The owner's exception ended at 16:00 on 2026-10-23; the 1-per-5 h rule applies again. Scaling-fit review started 2026-10-28 00:41 (fix first; refit running). Citer-contagion confirmation 17:45: publish -> PUBLISHED 17:55. FENZ review 12:34: fix first; D4 fixes made; FENZ confirmation 2026-11-03 17:35: publish with edits -> PUBLISHED; AMR review 22:37: fix first; D3 fixes made; AMR confirmation 2026-11-04 07:56: fix first (C1-C8); Gaia SB1 review 2026-11-05 06:13: fix first; D2 fixes made; Gaia confirmation 2026-11-05 11:14: publish with edits -> PUBLISHED; AMR second confirmation started 2026-11-05 16:16; next Fable run not before 2026-11-05 21:16.** Order (from 2026-10-26): reviews in table order - precedent erosion, GloBI, mortality, supply chain, scaling-fit, citer contagion, OEIS, hub vintage, notebook noise, mathlib, quantum, SDM provenance, herbarium velocity, dynamic triggering - with each confirmation pass taking the next slot after its review's fixes.

| study | draft commit | verdicts in the draft | review status |
|---|---|---|---|
| `energy-outage-major-event-day-ratchet` | 2b5cb6b | H1 Inconclusive, H2 Refuted, H3 Refuted | **published** 2026-10-21 (Refuted on H3; H2 only with the 2015 baseline; H1 Inconclusive) |
| `ancestral-pacific-rainfall-gauge-circularity` | 0a73d80 | H1 Supported, H2 Refuted | **published** 2026-10-21 (verdicts unchanged after removing no-estimate stations and implausible gauge years) |
| `frontier-eaa-accessibility-natural-experiment` | 0c44d7a | H1 Supported, H2 Inconclusive, H3 not testable | **published** 2026-10-21 (Inconclusive on size; direction supported) |
| `energy-nz-gas-production-forecast-calibration` | b53e197 | H1 Supported, H2 Inconclusive, H3 Supported | **published** 2026-10-21 (Inconclusive: H1 passes only within Monte Carlo error; re-run on all editions) |
| `movement-nz-ev-policy-discount-vs-ruc` | 60012cc | H1 Inconclusive, H2 Inconclusive | **published** 2026-10-21 (Inconclusive) |
| `auckland-nz-jade-water-value-calibration` | 96c8a7c | H1 Supported, H2 Refuted | **published** 2026-10-21 (H1 Supported; H2 Refuted but unreachable; reinterpreted) |
| `energy-nz-embedded-solar-edb-demand` | 8f12116 | H1-H3 Inconclusive, H4 Supported by rule | **published** 2026-10-22 (Inconclusive: H4 passes its rule but is carried by two solar-farm networks) |
| `energy-nz-intermittent-curtailment-ledger` | f83332e | gate fails; H1 Refuted, H2 Supported by rule (noise-dominated; price-driven core 2.2%) | **published** 2026-10-22 (Inconclusive: gate fails; dispatched-down core is two wind farms) |
| `legal-phantom-citations-judicial-opinions` | 09c9990 | H1 Refuted by rule (0 of 300 sampled; upper bound 40; recall 0/4 judge incidents) - not robust; H2 not scorable; 45 court-flagged opinions | **published** 2026-10-23 (Inconclusive; review fix first, confirmation fix first on one item repaired in D10: 38 of 43 flags in the database, five unrecorded) |
| `trust-corrected-record-machine-readable` | 72af844 | H1 Refuted (2.4% unmarked in PMC XML), H2 Supported (sidecar 95.6%), H3 Refuted; peS2o 11.9% marked | **published** 2026-10-23 (Refuted at the source; peS2o downstream loss on the PMC overlap; review fix first, confirmation publish with edits) |
| `ancestral-dsi-origin-recoverability` | 87273a8 | H1 Inconclusive; H2 Refuted (19/300 test records determinable after D10; all arms 0% at 90% precision; 61% lab material) | **published** 2026-10-23 (Refuted on recovery; review publish with edits -> D10 b0149e2; confirmation publish, wording edits applied) |
| `trust-retraction-risk-frozen-forecast` | b314e0f | H1 Inconclusive; H2 Supported; H3 sealed | **published** 2026-10-24 (review fix first -> D3 6d4c885; confirmation publish with edits -> D4) |
| `blue-pacific-reef-island-area-tide-corrected` | ed14c61 | H1 not testable (guard -0.58, -1.17 to +0.14); H2 Supported (tide bias 0.88%/yr after the Theil-Sen fix) | **published** 2026-10-24 (Supported on H2; review fix first -> D7 d7c2ace incl. Theil-Sen bug; confirmation publish with edits -> D8) |
| `auckland-nz-2023-storms-estuary-mud-natural-experiment` | fb30a30 | H1/H2 Inconclusive; post hoc region-wide 2023 pulse | **published** 2026-10-24 (Inconclusive; review publish with edits -> D5 3dd86a7; confirmation publish with edits -> D6) |
| `auckland-nz-kauri-dieback-multitemporal-lidar` | e8a1bff | H1 Refuted, H2 Refuted after D1 | **published** 2026-10-24 (Refuted; review fix first -> D1 920bde5; confirmation publish with edits -> D2) |
| `energy-nz-edb-quality-standard-ratchet` | fb7efde | H1/H2 Inconclusive, H3 Supported | **published** 2026-10-25 (Inconclusive; review fix first -> D3; confirmation publish with edits -> D4) |
| `legal-digital-humanities-public-domain-day-renewal-did` | 26ff608 -> fixes, edits | Inconclusive (count RR 1.86 rests on 2024 cohort); exploratory any-edition RR 3.53 robust | PUBLISHED 2026-10-25 (review fix first; confirmation publish with edits) |
| `auckland-nz-avf-dvv-hydrological-baseline` | 35e9d7a -> fixes, edits | H1 Refuted (median -0.08, -0.19 to -0.01; 33 pairs); month-scale wander 0.077% | PUBLISHED 2026-10-26 (review fix first; confirmation publish with edits: 90-day gap rule) |
| `legal-digital-humanities-precedent-erosion-before-overruling` | e09bf03 -> D2 4770314, edits | H1 not testable; post hoc no clear pre-overruling decline (1960-89 cited more; 1990-2013 narrowly Refuted) | PUBLISHED 2026-10-26 (review fix first; confirmation publish with edits) |
| `frontier-edge-asr-quantization-accent-parity` | (draft 2f02159 review) | H1 Inconclusive; H2 Supported by rule, not robust, not replicated; H3 Refuted; H4 not testable | **published** 2026-10-24 (Inconclusive; review fix first -> D4/D5 f8a6d4d; confirmation publish with edits -> D6) |
| `ecology-biodiversity-globi-temporal-link-holdout` | bfe2f58 -> D2 303167a, edits | H1 Refuted (rho 1.68; without trophiCH 1.46, 1.05-2.08) | PUBLISHED 2026-10-27 (review fix first; confirmation publish with edits) |
| `health-econ-procyclical-mortality-multiverse` | ed2f4fc -> D3 74f9df5, edits | H1 Inconclusive (47.4% of 2,304 specs negative-significant; joint test p<0.002; window and measure decide it); H2 Refuted (1.6% of 576 post-2010 drug specs) | PUBLISHED 2026-10-27 (review publish with edits; confirmation publish) |
| `software-security-ai-code-supply-chain-exposure` | 3cfbf04 -> D2 32fc3f7, edits | H1 Refuted (npm R 1.03, P_w 22.3% < 30%; PyPI R 1.91); H2 Refuted (latency ratio 1.01); a third of releases flagged by Sep 2026 | PUBLISHED 2026-10-27 (review fix first; confirmation publish with edits) |
| `llm-ml-science-scaling-fit-seed-uncertainty` |  0e3b0ab | H1 Inconclusive (W1 0.103 nats, 0.041-0.119, corrected N); H2 Inconclusive (shrinkage 0.10); 410M outlier seeds explain 77% of variance; overshoot depends on N convention | PUBLISHED 2026-10-28 22:50 (review fix first; confirmation publish with edits) |
| `metascience-retraction-citer-contagion` |  9f0cad0 | Inconclusive as prereg; post hoc not-yet-treated: no penalty (+0.003, -0.015 to +0.021); naive designs' gain is regression to the mean | PUBLISHED 2026-10-28 17:55 (review publish with edits; confirmation publish) |
| `experimental-math-oeis-conjecture-audit` |  a0127a5 | H1 Refuted (2 confirmed falsifications; 15 of 14,671 screened disagree with LODA) | PUBLISHED 2026-11-09 (review fix first; confirmation publish with edits, edits in D3) |
| `health-econ-hub-vintage-rescore` |  53d30c6 | H1 Refuted (6.2% pairwise reversals); H2 Supported under the name rule only, not distinguishable from leader instability | PUBLISHED 2026-11-09 (review fix first; confirmation publish with edits, edits in D3) |
| `computational-reproducibility-notebook-noise-aware-verdicts` |  b67028b | H1 Inconclusive (20.6%, 10-37%); H2 Inconclusive (1.26, 1.09-1.58); D3 re-run after backend bug | PUBLISHED 2026-11-09 (review fix first; confirmation publish with edits, edits in D5) |
| `formal-math-mathlib-proof-rot-flexible-linter` |  b62e129 | H1 Inconclusive (OR 1.48, 0.92-2.39); 6-month 1.67 (1.01-2.77); second pair 0.99 | PUBLISHED 2026-11-10 (review fix first; confirmation fix first; second confirmation publish with edits, edits in D5) |
| `quantum-simulation-convergence-false-assurance` |  b7b7321 | H1 Supported (PP 31%, 23-39%; BP 1.9%); H2 Supported pooled; random-patch-only PP 9.5% | PUBLISHED 2026-11-07 (review publish with edits; confirmation publish) |
| `ecology-biodiversity-sdm-provenance-leakage` |  7f6441f | H1 Refuted (DiD +0.006, +0.005 to +0.008; 1,745 species), H2 Refuted (8.3%); TAVA West Africa DiD +0.164 with its test plots republished in the training data (post hoc) | PUBLISHED 2026-11-10 (review do not publish as is; confirmation fix first; second confirmation publish with edits, edits in D6) |
| `ecology-biodiversity-herbarium-velocity-effort-null` |  19950a0 | H1 Supported (fixed-range noise+effort null reproduces 67% of the observed median centroid velocity: 4.6 vs 6.9 km/yr; 36% of species exceed their null p95) | PUBLISHED 2026-11-09 (review fix first; confirmation publish with edits, edits in D4) |
| `seismology-geophysics-dynamic-triggering-strain-test` |  bee3bcc | H2 Refuted (no excess of significant local-event rises after 350 distant M7+: 15,042 vs 15,742 expected), H1 Inconclusive (no rise with strain); D1 post hoc exposure correction | PUBLISHED 2026-11-09 (review fix first; confirmation publish with edits, edits in D3) |
| `cheminformatics-drug-discovery-split-calibration` |  edac660 | H1 Supported (random/scaffold splits understate prospective RMSE: -0.37/-0.27); H2 Refuted (document/author abs bias 0.17/0.22 though signed ~0); H3 Refuted (tau ~0.4 for all splitters); corrector 0.17 vs 0.10 bar | PUBLISHED 2026-11-07 (review publish with edits; confirmation publish with edits) |
| `bioinformatics-sc-disease-de-negative-control` |  ba40c40 | H1 Supported (74% of 799 Census disease contrasts indistinguishable from matched healthy-vs-healthy nulls on the power-selected DE-gene count; 82% on preregistered pi1); H2 Inconclusive | PUBLISHED 2026-11-07 (review publish with edits; confirmation publish with edits) |
| `cheminformatics-drug-discovery-pcba-2026` |  7e21a93 | H1 Inconclusive (Q 0.43, CI spans the bar) but memorization EF1 falls 11.4->2.4 (new) and 27.8->3.5 (LIT) when only the split changes; H2 Supported (0 of 56 embedding-target pairs beat ECFP4+RF); H3 Supported (tau 0.20 vs a 0.29 split-half ceiling) | PUBLISHED 2026-11-07 (review publish with edits; confirmation publish with edits) |
| `auckland-nz-hirds-out-of-sample-exceedance-audit` |  31ccb9d | H1 Inconclusive (6-h 10% AEP O/E 1.49; preregistered CI 0.78-2.35, studentized 0.68-2.80; 200 gauges; in-sample control 0.89, ratio 1.68) | PUBLISHED 2026-10-29 09:09 (review publish with edits; confirmation publish with edits) |
| `auckland-nz-fenz-impact-rainfall-thresholds` |  61a872d | H1 Supported (S 1.072, D_LL 4.0e-5, 0.9-7.8e-5, 7/9 regions; depth + log M matches rarity, post hoc) | PUBLISHED 2026-11-03 19:33 (review fix first; confirmation publish with edits) |
| `bioinformatics-amr-gene-species-emergence-forecast` |  62a9a35 | H1 Refuted (model precision@100 0.00 vs a sampling-effort null's 0.08 over 472,779 candidate gene x species pairs); H2 Refuted (ESM-2 embeddings subtract AP; removing them lifts precision@100 to 0.18, but under the first-appearance variant both models score 0.00 vs the null's 0.10) | PUBLISHED 2026-11-09 (review fix first; confirmation fix first; second confirmation publish with edits, edits in D3c) |
| `astronomy-ztf-wd-debris-transit-occurrence` |  (this commit) | H1 Inconclusive (lower rate 2.1e-4 from 15 of 18 known systems recovered; upper 1.2e-2 with 878 unvetted candidates) | PUBLISHED 2026-11-10 (review publish with edits, edits in D2; confirmation publish with edits, edits in D3) |
| `software-security-advisory-range-overapproximation` |  (this commit) | H1 and H2 Inconclusive (pipeline 75% and 2.18, but the G4 blind audit confirms only 10/30 over-approximations; audit-calibrated 25-55%, strict 58% and 1.35) | PUBLISHED 2026-11-10 (review fix first, fixes in D4; confirmation publish with edits, edits in D5) |
| `ai-evaluation-science-attribution-graph-seed-replication` |  (this commit) | H1 Supported narrowly (median node replication 0.567, 0.567-0.584); H2 Supported (subspace 0.903 vs node 0.591) | PUBLISHED 2026-11-10 (review fix first, fixes in D4 incl. the A100 rebuild; confirmation publish with edits, edits in D5) |
| `astronomy-gaia-sb1-tess-synchronization-boundary` |  9023e07 | H1 Refuted (f_cool 0.205, f_hot 0.093; credible 0.42/0.37, no clear Kraft step); H2 Inconclusive | PUBLISHED 2026-11-05 11:19 (review fix first; confirmation publish with edits) |
| `extra-open-energy-system-modeling-specification-curve-pypsa-conclusions` | 45efdd9 -> D6 792f34a | H1 Refuted (2 of 5 claims Robust over 30 weather x cost cells at 40 nodes) | review publish with edits (D6); confirmation 2026-12-05 11:51: confirmed, two minor edits (D7) -> PUBLISHED 2026-12-05 |
| `future-health-bowel-screening-colonoscopy-crowd-out` | 507274d | H1, H2, H3 Inconclusive (go-live -2.1 points, -12.1 to +8.0); H4 Pending (2027) | review publish with edits (D3); confirmation 2026-12-06 02:51: publish, three wording touches (D4) -> PUBLISHED 2026-12-06 |
| `energy-movement-hydro-inflow-stationarity-backtest` | 37b911e | H1 Refuted (fragile: R -0.041, -0.151 to +0.046; Inconclusive under the D2 x1.38 widening), H3 Refuted (fragile), H2 Supported (+3.4 points) | review publish with edits (D4); confirmation 2026-12-06 07:51: publish, one wording touch (D5) -> PUBLISHED 2026-12-06 |
| `trust-plos-reviewer-verdicts-predict-amendments` | a204126a | H1 Inconclusive (HR 1.22, 0.97 to 1.52; S2 substantive corrections 1.50, S1 retraction/EoC 1.01); D3 post-result harvest fix (v1 1.23, same verdict) | review 2026-12-06 12:51 + 20:45 (resumed): publish with edits -> D4 5f121197; confirmation 2026-12-07 01:45: publish, four wording touches (D5) -> PUBLISHED 2026-12-07 |
| `future-health-nz-device-recall-reliance-lag` | 2b54211c | H1 Refuted (median lag 7 days, 6 to 11; 17.1% over 90 days, inflated by false links); H2 Supported (86.5% linked; rough precision-adjusted ~78%); H3 Refuted (1 day, -3.5 to 5); H4 Pending (2028); G7 precision 0.838 (0.783-0.889) | review 2026-12-07 06:45: publish with edits (9 findings) -> D5 0c2c616e; confirmation 11:45: publish with edits, four small edits (D6) -> PUBLISHED 2026-12-07 |
| `energy-movement-methanex-gas-circuit-breaker` | 89794f1e | H1 Refuted (6.61 PJ released Jul-Oct 2024 vs 7 PJ bar; other baselines 3.8/11.1/12.8 PJ; pass-through 0.67, -0.79 to 1.15); H2 Supported (max other episode 2.83 PJ); H3 Refuted (pooled pass-through 0.26, 0.09 to 0.46) | review 2026-12-07 16:58 (Claude Opus 5.5): publish with edits (10 findings) -> D5 7fd0271a; confirmation 21:58 (same reviewer): publish with edits, one should-fix plus two optional edits (D6) -> PUBLISHED 2026-12-07 |
| `energy-movement-edb-peak-forecast-calibration` | 32435675 | H1 Refuted (network 5-year median +2.6%, 1.0 to 4.0, vs 5% bar); H2 Refuted (substation +6.2%, 4.4 to 7.5, vs 8%); H3 Supported (constrained minus unconstrained 5.2 points, 3.0 to 7.0; tracks forecast utilisation, E3); exploratory: 2022-24 plans over-forecast 2025-26 peaks by 7-10% | review 2026-12-08 02:58 (Claude Opus 5.5): fix first -> D5 2b1f02aa; confirmation 07:58 (same reviewer): publish, wording as D6 -> PUBLISHED 2026-12-08 |
| `future-health-waitlist-validation-sweeps` | 2644d3c3 | H1 Refuted (abrupt-drop rate ratio 0.31, 0.19 to 0.49; netted share 0.00); H2 Refuted (0 of 4 named South Island districts; counts rose Nov->Jan); H3 Inconclusive (W 0.43, 0.21 to 1.00, 19 drops); caution: confirmatory detector recall <= 7.8% in real cells, post-result 15% rule agrees (ratio 0.84, 0.74 to 0.95) | awaiting review, not before 2026-12-08 04:51 (after the EDB confirmation); confirmation ~09:51 2026-12-08; publish before the VM ends 2026-12-09 |
| `blue-pacific-crw-bleaching-outlook-vs-persistence` | (this commit) | H1 Inconclusive (BSS -0.181, -0.639 to +0.169; widened x1.75 -0.982 to +0.432, not fragile); outlook overforecasts (0.9 verified 67%), baseline underforecasts; AUC 0.90 vs 0.91; S9 reprocessed 2011-19 -0.230; exploratory E1 recalibrated +0.029; H2 Pending (~July 2027) | awaiting review after the XRD confirmation (~2026-12-09 00:51 or later). Inputs are open and re-downloadable, so it does not depend on the VM; it can be reviewed on a new machine |
| `ancestral-maori-placename-orthography-propagation` | 412181ce | H1 Refuted (P180 0.603, 196/325, 0.549 to 0.655, 54 cells); one changeset (2025-11-16) made 151 of 172 adoptions by day 180, 5 mappers; streams 10/133 at day 180 vs 186/192 other; S1 Wikidata 68.3%, GeoNames 0.7%, Overture 51.9% of 360; G7 pilot 0.98, cohort 150/150; H2 Pending (after 2027-05-16) | awaiting review after CRW. Irreplaceable inputs are in LFS (`archive/inputs_20261206.tar.zst`, histories pseudonymised), so it can be reviewed on a new machine |
| `energy-movement-rooftop-solar-equity-cost-shift` | (this commit) | H1 Supported, not fragile (RR(Q1/Q5) 2.41, TA cluster bootstrap 2.08 to 3.02, 1,880 harmonised units; lower 2.88, calibrated 2.53, upper 2.19); H2 Refuted (12 of 29 EDBs under $10 at s = 0.40, 19 at 0.25; national C $10.10, AR $19.8m); S4 RR 1.34 with tenure and housing; S7 DY2022/DY2025 0.90; S8 net -$9.62 (Q1) to +$1.60 (Q5); D6 Westpower 40.5 kW per residential ICP (post-result check, verdict unchanged) | awaiting review after place-name. Irreplaceable inputs (EA snapshot, SA2 layers, PVGIS yields) are in LFS; ComCom, census and NZDep files are re-downloadable, so it can be reviewed on a new machine |
| `blue-pacific-icu-outlook-proper-score-verification` | (this commit) | H1 Refuted (dRPSS 0.083, 0.045 to 0.121, 5,245 rows, 231 issues; CMAP 0.088; not robust to S7 expanding terciles: 0.046, 0.0197 to 0.071); H2 Inconclusive (near-normal excess 0.003, -0.024 to 0.032); H3 Supported (RPSS 0.120, 0.076 to 0.166); S9 2019-22 below raw NMME (-0.069), level with adjusted (0.002); D5 post-result: model-averaging wording starts at issue 95, not 107 (exploratory split added). Frozen forecast table committed; bulletins and GPCP/CMAP re-downloadable, so it can be reviewed on a new machine |
| `frontier-xrd-domain-randomised-sim2real` | fe63e316 | H1 Supported (RRUFF-325 Top-5 85.2% vs bundled prior 43.7%: 0.415, 0.354 to 0.474; mineral-clustered 0.328 to 0.500); H2 Supported (vs ideal simulation 0.409, 0.351 to 0.468); H3: background 0.089 and Poisson noise 0.071 matter (both versions), preferred orientation 0.049 at 95% only; RRUFF-473 0.829 vs 0.514, opXRD-98 0.551 vs 0.296; caveat: RRUFF compounds can be in MP training (D5 traces) | review 2026-12-08 22:45, confirmation 2026-12-09 03:45. Per-seed probabilities in LFS (`archive/eval_probs_main.tar.zst`, D4), so a reviewer on a new machine can finish it without the weights |
| `trust-review-mill-open-screen` | (this commit) | H1 Supported (HR 3.79, 1.82 to 7.90; 7 of 105 qualifying events among 501 exposed PLOS articles; exact RR 5.36, 2.34 to 10.59); flag noisy (precision 0.653, 0.574 to 0.725, below 0.70; S2 at 0.60: 3.06, 1.22 to 7.67, 4 events); D10 exploratory: all 12 event pairs reused text; S7 23 of 36 known-mill PLOS articles exposed | review 12-09 08:45 (on this VM: corpora and flagged-DOI table cannot be archived) |
| `blue-pacific-tsunami-network-as-operated-detection` | (this commit) | H1 Refuted (R 1.080, 1.058 to 1.141; medians 75.1 vs 69.5 min over 215,527 source-days; S3-S6 all Refuted; synthetic coverage 0.89, widened 1.053 to 1.154); H2 Supported (17.6% blind, 13,689 of 77,826; Wilson 17.3 to 17.9; month-block 14.2 to 21.3); mean loss 14.8 min, 2016 80.5; exploratory E5 from 2020 R 1.311 (1.108 to 1.471) but 5.7 min; validation: blind visual picks 3.95% (n 9), v2 code picks 14.5% (n 4, glitches); D4 post-result pick rule | awaiting review after the ICU outlook. Inputs in LFS (`archive/inputs_20261207.tar.zst`) and travel times committed, so it can be reviewed on a new machine. At publish: mark the NRC 30% claim unverified in the lead's gap and lit_for (ledger A3) |
| `blue-pacific-connectivity-disruption-ledger` | 5817c918 | H1 Inconclusive (11 single-cable blackouts: 5 code 8 = 45% > 40%, and only 6 coded 1-5 < 10; 5 of 6 on land, 0.83, Wilson 0.44 to 0.97; cluster bootstrap 0 to 1); H2 Inconclusive (RR 1.59, 0.16 to inf; all 8 multi-cable events are Guam typhoons); 22 events, 0 artefacts, recall 0.95; coders Sonnet 5.5 (kappa 0.79), adjudicator Opus 5.5; D4 exploratory: Manatua (Aug 2026) and PNG (Sep 2026) faults never reached the two-signal rule (blackouts, not slowdowns) | awaiting review after the tsunami study. Raw IODA files are not committed (copyright): a new machine re-fetches them with `code/fetch_ioda.py` (IODA serves current data, so compare events.csv's SHA in D3). Coding packets, keys and codes are committed in `results/coding/` |
| `ancestral-plos-inclusivity-indigenous-reporting` | 12d5aada | H1 Inconclusive (DiD +3.2 pp, widened 90% CI −3.0 to +9.3, factor 1.388; 1,906 eligible articles; low power known in advance: 96.9% Inconclusive at beta 0); H2 Supported (12.1% of 355 eligible PLOS 2022-25 articles carry the questionnaire, 9.1-15.9%); G7 kappa 0.90/0.97 (Sonnet 5.5 labellers, Opus 5.5 adjudicator); approval recall PLOS 0.53 vs comparators 0.83 (plan 2.5 flag); S10 +1.6 (−10.0 to +14.2), implemented post-result (D6) | awaiting review after the connectivity study. Article texts, classifier quotes and labeller files live only in data/ on the VM; a new machine re-fetches from Europe PMC / PMC S3 and needs the GPU to re-classify, so a reviewer after 12-09 checks from the committed labels.tsv, validation.json and analysis.json |
| `ancestral-repository-indigenous-holdings-policy-gap` | (this commit) | H1 Inconclusive by guard (b): 1.1% (0.1-5.6%) of 9,633 Indigenous-focus datasets sit in the 7 commitment repositories, but focus precision is 0.66 (53/80) < 0.70; S8 corrected 0.9%; H2 Supported weakly (0% vs 1.5%, -1.5 pp, 90% -4.8 to -0.5); E1 (D6): validation keeps 3 of the 7 commitment repositories, so H1 0.4% and H2 would be Inconclusive (<5 repos); one library (USC) is 48% of the denominator and 22 of the 26 focus false positives | awaiting review after PLOS inclusivity. DataCite records, policy page texts and per-dataset labels live only in data/ on the VM and the per-dataset focus labels are never committed (plan section 8); a reviewer after 12-09 checks from repositories.tsv, policy_labels.tsv, validation.json and analysis.json, and can re-fetch policy pages from policy_pages.tsv |

## Order to run them in

1. `energy-outage-major-event-day-ratchet` — resume the existing agent, since its finished checks are reusable and
   they already flagged snapshot gaps and 2015 zero days.
2. `energy-nz-gas-production-forecast-calibration` — a Supported headline, so it carries the most risk if wrong.
3. `ancestral-pacific-rainfall-gauge-circularity` — also Supported.
4. `frontier-eaa-accessibility-natural-experiment` — Supported, but the effect is modest and well hedged.
5. `auckland-nz-jade-water-value-calibration` — a Supported headline about a *named public agency's published
   model*, so it carries the most reputational risk of any draft here and the reviewer brief leads with the
   question the whole study stands on: whether JADE's HAY price and the HAY2201 settled price are comparable
   quantities at all. Run it early if the queue is reordered.
6. `movement-nz-ev-policy-discount-vs-ruc` — both verdicts Inconclusive, so the least exposed.

## After each review

Follow the lab's usual loop: apply the fixes, send the same agent a confirmation pass, then publish — update
`leads.json` (status, report_url, verdict_tag, verdict_note, headline, plain_summary), the embedded JSON in
`index.html`, a README row, rebuild the artifact with `build_artifact.py` and republish it, then update memory.

## Collecting in the background (not awaiting review)

- `movement-akl-crl-full-timetable-reliability` — the Auckland Transport GTFS-Realtime archive has been recording
  since 2026-10-20 via cron. It is deliberately **collection only**: preregistration follows once Auckland
  Transport announces the full-timetable date (committed to within six months of the 13 September 2026 opening).
  See that run's `COLLECTION.md`.

## Blocked on an account the lab cannot create

- `blue-pacific-tsunami-network-as-operated-detection` (2026-12-07): the coastal-gauge arm needs an API-user
  registration with the IOC Sea Level Station Monitoring Facility (its services page requires one for the direct
  data-access web service). The study goes ahead DART-only. With a key, the gauges could be added as a follow-up;
  the full 2016-2026 record would take about 25 days over one stream, so it would need sampled days.

- *(Resolved 2026-10-28:* the owner supplied a DataHub account and a HIRDS API key, and agreed to Environment
  Auckland's terms. `auckland-nz-hirds-out-of-sample-exceedance-audit` was run and is queued above.)
