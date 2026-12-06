# Deviations from plan.md (commit 127cf680)

## D1 (2026-12-07 09:07 NZDT, before any truth data; before the synthetic check's real run)

The synthetic check (plan section 4) was changed in two ways after a 10-dataset timing run on the parsed structure.
No precipitation file has been downloaded.

1. **Bug fix.** The "ICU-like" forecast added ρ times the *realised* residual to its mean. That leaks the whole
   residual, which can be recovered exactly by dividing by ρ, so even ρ = 0.1 gave ΔRPSS of about 0.10. The
   forecast now sees a noisy signal correlated ρ with the residual. The noise is built like the residual (regional
   and group AR(1) parts, three-month sums), so the signal has the same overlap between consecutive issues.
   - Check on 15 datasets: pooled ΔRPSS is 0.000, 0.005, 0.019, 0.044, 0.078 and 0.125 at ρ = 0, 0.1, 0.2, 0.3,
     0.4 and 0.5.
2. **Scenarios.** Scenario A, the (ρ ≥ 0.2, shrink) pair with pooled ΔRPSS nearest 0, cannot be built.
   - Blending toward 1/3 does not lower ΔRPSS here: at ρ = 0.2 it is 0.019 with no shrink and 0.022 with shrink 0.2.
   - It is replaced by three scenarios (no shrink): the ρ whose pooled ΔRPSS is nearest 0.005, 0.02 (the H1 decision
     boundary) and 0.04.
   - The widening rule is unchanged, but it now applies if coverage is below 0.90 in *any* of the three.

## D2 (2026-12-07 09:19 NZDT, before any truth data): dry run of score.py on synthetic truth; expected precision

This is not a change to any rule. It records what the pipeline does on synthetic truth with a known answer, as
METHODS asks, before the real truth is downloaded.
- **Input.** The structure from the parsed rows only (4,347 rows, 199 issues; the frozen table will differ
  slightly). Synthetic three-month totals for every group, start month and year from 1979 to 2025. The script is in
  the job's scratch space and its outputs were deleted afterwards; it is described here in full.
- **"Signal" truth:** 1.5 × (a per-group loading drawn from N(0, 0.8²)) × Niño 3.4 at M−2, plus 4 × (the ICU row's
  p_above − p_below) where a row exists, plus N(0, 1) noise. Result: RPSS_ICU 0.26 and RPSS_ENSO 0.105. Both are
  clearly positive, so the season, year and predictor alignment in score.py is right: a misalignment would remove
  the skill.
- **"Null" truth:** N(0, 1) noise only.
  - RPSS_ENSO is −0.025, the expected small penalty for fitting noise.
  - RPSS_ICU is −0.136: confident forecasts are penalised when there is no skill.
  - Observed near-normal frequency is 0.331, as expected (about 1/3).
  - The H1 interval is −0.20 to −0.03, a half-width of about 0.09.
- **Expected precision (plan section 4).** The half-width is above 0.05 even with group outcomes independent within
  an issue; real rainfall anomalies correlate across groups, which widens it.
  - H1 can be Supported only if ΔRPSS is below about −0.07, and Refuted only if it is above about 0.11.
  - **An Inconclusive H1 is therefore the likely outcome, and the report will say so.** This was written before any
    precipitation data were read.

## D3 (2026-12-07 09:30 NZDT, before any truth data): S9 implemented; truth years; hand-trace script

- **S9 (NMME comparator) is now implemented.** The plan listed it, but no code existed.
  - `code/nmme.py` downloads CPC's real-time NMME seasonal tercile probabilities (forecasts, not truth). They start
    at initial condition January 2019.
  - ICU issue M is paired with initial condition M−1 and the season starting in M (lead 1). That run is released
    around the 8th-11th of M−1, so it was available before the bulletin was written.
  - The raw probabilities are primary and CPC's adjusted ones a sensitivity check. Group values are cell means,
    as for truth.
  - `code/score.py` scores both kinds on the same rows: ICU against NMME and NMME against the ENSO baseline, with
    block-bootstrap intervals. The structure was checked on one probe file: seven seasonal targets, the target coded
    as the season's first month, and probabilities as fractions that sum to 1.
- **`code/truth.py` fetches GPCP for 1979-2023 only.** The last scored season ends in November 2022. An incomplete
  year listing is now an error, so a missing month is never read as an empty one.
- **`code/hand_trace.py` (G3).** It recomputes one row from the raw GPCP files with separately written code: cell
  lookup, season totals, terciles, the training set, a Newton-method logit (score.py uses BFGS) and the RPS terms.
  It then compares the result with score.py's output.
