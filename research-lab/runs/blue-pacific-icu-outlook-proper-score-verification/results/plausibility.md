# Plausibility gate (G3)

Filled in after scoring and before `report.md`. All numbers below are read from `results/tables/scores_gpcp.json`,
`scores_cmap.json`, `coverage.json`, `synthetic_check.json` and `results/hand_traces/`.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | if not: what was found |
|---|---|---|---|---|
| RPSS of the issued outlooks (H3) | 0.120 (0.076 to 0.166); CMAP 0.126 | Small and positive. Seasonal rainfall in the tropical Pacific is predictable mainly through ENSO, and the hindcast studies in `lit_against` (PICASO 2022; SCOPIC/POAMA 2013-14) report useful but modest skill, highest near the equator. The D2 "signal" synthetic run gave 0.26 for a strongly skilful forecast | yes | Per group (S4) the highest values are at equatorial groups (Nauru 0.55, Kiribati Gilbert Islands 0.53, Phoenix 0.50, Line 0.42). Values near zero or negative are in the subtropics (Austral −0.07, Southern Cook −0.00, Pitcairn 0.00). This is the pattern ENSO teleconnections predict |
| RPSS of the ENSO baseline (S1) | 0.037 (−0.010 to 0.084) | Small. It is a two-slope logit on one lagged index, refitted for each row on all earlier seasons since 1979 (78 to 126 in the traced rows), with an L2 penalty. On noise it scores about −0.025 (D2 null run) | yes | It is negative where ENSO has little grip: neutral years −0.044, JJA −0.025, subtropical groups. It is highest in La Niña (0.132) and in Micronesia (0.127) |
| ΔRPSS (H1) | 0.083 (0.045 to 0.121) | D2 expected a half-width of about 0.09 and called Inconclusive likely | partly | The half-width is 0.038, not 0.09. D2's figure came from its null scenario: with no skill, confident forecasts are penalised at random and the variance is large. The synthetic check, with skilful forecasts, gave 0.007 to 0.020. The real case lies between the two. The pre-result precision forecast was too pessimistic, and the report says so |
| Observed category frequencies, 2001-2022 | GPCP 1,718 / 1,773 / 1,754 (below / normal / above); CMAP 1,891 / 1,708 / 1,646 | About a third each. The terciles come from 1991-2020, which overlaps most scored years | yes | CMAP is drier against its own terciles, so its near-normal excess is larger (0.016 against 0.003) |
| Mean issued near-normal probability (H2) | 0.341 | The bulletin's own convention is 33/33/33 for climatology, so a small excess is expected | yes | The excess is small overall. Strong near-normal calls (p_normal > 0.5, n = 295) verify only 37% of the time (S2): over-confidence in a few rows, not over-use on average |
| Era strata (S3) | text-triple era ΔRPSS 0.016; column era 0.144; before issue 107: 0.030; from 107: 0.110 | The `lit_against` note says the tables became model-averaged around 2009-2013, so added value should grow over time | yes | The pattern matches the bulletin's stated move to averaged model guidance. The PDF wording changed at issue 95 (August 2008), not 107 (D5); split at 95 (exploratory) the pattern is the same: 0.022 before, 0.108 after |
| S9 NMME, 2019-2022 | raw NMME RPSS 0.305 against ICU 0.236; adjusted NMME 0.233 | NMME is objective multi-model guidance. The ICU averages several such models, so it should be close to adjusted NMME | yes | Half of the 42 issues (21) came during the 2020-22 La Niña, when every forecast scores well, so the period is not typical of the whole record |

## 2. Units traced end to end

Seed 20261207, `random.sample` over `data/scored_rows_gpcp.csv`: three rows (all early-era). A fourth row was added
from the 2016-2022 column tables. Each trace is recomputed from the raw GPCP files and the frozen table by
`code/hand_trace.py`, an independent re-implementation: plain-arithmetic cell lookup, its own season totals and
terciles, and a Newton-method logit where `score.py` uses BFGS. Full output is in
`results/hand_traces/trace_*.txt`.

| unit | raw input | intermediate values | output used in the analysis | matches the pipeline? |
|---|---|---|---|---|
| Issue 80 (May 2007), Southern Cook Islands, HTML | ICU 20:30:50 | Terciles 263.0 / 343.5 mm; season below. Baseline from 84 seasons; Niño 3.4 (Mar 2007) −0.18; baseline 0.269 / 0.353 / 0.378 | RPS ICU 0.8900, ENSO 0.6771, climatology 0.5556 | yes (category, RPS to 1e-6) |
| Issue 57 (Jun 2005), Wallis & Futuna, PDF triple | ICU 20:45:35 | Terciles 289.4 / 360.8 mm; season above. Baseline from 78 seasons; Niño 3.4 (Apr 2005) 0.26; baseline 0.410 / 0.343 / 0.247 | RPS ICU 0.4625, ENSO 0.7346 | yes |
| Issue 75 (Dec 2006), Society Islands, HTML | ICU 25:45:30 | Terciles 493.4 / 718.7 mm; season above. Baseline from 81 seasons; Niño 3.4 (Oct 2006) 0.70; baseline 0.245 / 0.478 / 0.277 | RPS ICU 0.5525, ENSO 0.5831 | yes |
| Issue 250 (Jul 2021), Nauru, PDF column (extra) | ICU 86:11:3 | Season total 90.6 mm (57.7 + 14.2 + 18.7); terciles 193.2 / 461.9 mm; below. Baseline from 126 seasons; Niño 3.4 (May 2021) −0.46 | RPS ICU 0.0205, ENSO 0.3421 | yes |

## 3. Invariants asserted in code

`code/invariants.py` exits non-zero on any failure. All pass.

| invariant | where asserted (file:line) | holds? |
|---|---|---|
| Counts reconcile between stages (n in = n out + dropped) | `code/coverage_build.py` (via `tools/coverage.py`, which raises on unresolved units); `code/row_count_check.py` (printed rows = kept + excluded, 147 PDF issues) | yes |
| The frozen table is the one plan section 9 names | `code/invariants.py:20` (SHA-256 86c5dbc4...) | yes |
| No NaN reaches a primary statistic; RPS within [0, 2] | `code/invariants.py:36` | yes. The only NaN are `rps_enso_exp` on the 518 rows S7 drops and NMME columns outside 2019-22 |
| Joins neither duplicate nor drop units | `code/invariants.py:24, 32` (scored keys = frozen keys, both truths) | yes |
| Probabilities sum to 1 after rescaling | `code/invariants.py:27` | yes |
| Each climatology has 30 seasons and a 10/10/10 split | `code/invariants.py:52` | yes. 396 group-by-start-month climatologies; one CMAP split is uneven because of a tie |
| Grid cell found within half a step | `code/truth.py:101` | yes |
| Every GPCP year has 12 monthly files | `code/truth.py:143` | yes |
