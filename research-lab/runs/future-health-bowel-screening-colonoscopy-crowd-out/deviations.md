# Deviations from plan.md

## D1 — 2026-12-05 07:50 NZDT — anticipation-consistency rule for H1 and H2 (before any outcome was looked at)

**What the pilot showed.** The synthetic check (`code/synthetic_check.R`) uses the real cohort structure and
missingness pattern but no real outcome values. In it, the primary specification recovers a known effect without
material bias: −5.02 for a true −5, and −0.17 for a true 0 (`results/tables/synthetic_check.csv`).

A change in the outcome during the six months before go-live breaks this:
- a −3-point dip in those months biased the estimate of a true −5 to −1.14, because the base month g−1 sits inside
  the dip;
- the preregistered pre-trend guard flagged this in only 8% of replicates;
- by symmetry, a readiness improvement before go-live (raised in the lead's `lit_against`) would push the estimate
  towards a spuriously large drop.

**Change.** H1's verdict, as the decision rules give it for the primary specification, stands only if the same rules
applied to secondary S3 give the same verdict. S3 is the same estimator with `anticipation = 6`, so its base month is
g−7. If the two differ, H1 is Inconclusive. The same applies to H2. The pre-trend guard still applies to both. No
threshold, window, indicator or other rule changed.

The check that S3 recovers the effect under a dip, and the coverage of the clustered bootstrap, are in
`code/synthetic_bootstrap.R`. Both run on synthetic data only.

**Timing.** Made after the synthetic pilot and before any analysis code ran on the snapshot. `code/build_panel.py` had
run; it prints counts only.

## D2 — 2026-12-05 08:11 NZDT — t critical values for all intervals (before any outcome was looked at)

**What the pilot showed.** The clustered multiplier bootstrap was checked on synthetic panels with the real cohort
structure and missingness, but no real outcome values (`code/synthetic_bootstrap.R`, `code/synthetic_bootstrap_t.R`,
200 replicates per setting). With normal critical values its 95% intervals covered 88.5-91%: its standard error runs
5-10% below the true spread, as usual with 16-19 clusters. Point estimates were unbiased (−5.05 for −5, +0.01 for 0).

Coverage of 95% intervals with t critical values, by setting:

| setting | t, 18 df | t, 15 df |
|---|---|---|
| true −5, noise sd 3 | 94.0% | 94.5% |
| true 0, noise sd 8 | 93.0% | 93.0% |
| true −5, noise sd 8 | 90.5% | 91.5% |

**Change.** Every 95% and 90% interval in `code/did_lib.R` uses t critical values with (the number of treated
districts in the overall estimate − 1) degrees of freedom: 15 for H1 and H2 (16 districts), and 6 for the pre-COVID
secondary (7 districts). This affects the decision rules of H1 and H2, the pre-trend guard and every secondary
interval. The report states that intervals may still be slightly narrow (about 93% actual coverage at nominal 95% in
the pilot). No threshold or estimand changed.

**Timing.** Made before any analysis code ran on the snapshot.

*Addendum to D2 (same session, still before any outcome).* A smoke test of the full pipeline ran on a randomised
fake panel. Its standard error looked small, so a further synthetic check followed (`code/synthetic_se_modes.R`,
100 replicates per setting, true effect −5, noise sd 8). It asked whether the standard error tracks the true spread
in each case:
- with independent and with strongly autocorrelated (AR(1), ρ = 0.9) noise;
- with a complete panel and with the real missingness pattern.

Bootstrap SE divided by the true spread was 0.92 and 0.82 in the complete panel, and 0.92 and 0.92 with the real
missingness (the mode the real outcomes run in, since surveillance, urgent and non-urgent all have masked cells).
Coverage of t(15) 95% intervals was 92-95%, except 88% for a complete panel with ρ = 0.9.

On uniform noise over the real panel's structure the ratio was 0.93. In unbalanced mode, `did` gives one
influence-function row per district (19 rows), so clustering is by district as intended. Nothing was changed.
