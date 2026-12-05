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

## D3 — 2026-12-05 17:05 NZDT — edits after the independent review (post-result, descriptive; no verdict changes)

The Fable 5.2 review (`review/review.md`, verdict "publish with edits") was checked by rerunning its scripts
(`review/reviewer_checks/`). Every number used below comes from those outputs or from `code/postreview_checks.R`
(`results/tables/postreview_checks.json`). No preregistered statistic was re-estimated, and all four verdicts stand.

1. **Completeness corrections (finding 1).**
   - The primary does not average "16 districts with all twelve months". MidCentral's surveillance cells for event
     months 5-7 are masked, and `aggte(na.rm = TRUE)` renormalises over 15 districts at those months. Without
     MidCentral the primary is −1.36.
   - For H2:
     - West Coast contributes no cell, because its base month is masked;
     - only 9 of 16 districts have the base month and all twelve months;
     - using only districts observed in both months of each comparison gives −7.77, against −6.17;
     - dropping the seven incomplete districts gives −6.52.
   - Missing ATT(g, t) cells in the window: 3 of 168 for surveillance and 15 of 168 for urgent. They are added to
     `coverage.json`. The plan's wording ("only cohorts with all twelve months identified") was not followed to the
     letter; this is disclosed, not changed.
2. **Power (finding 2).** "About 14 points" is a floor from the bootstrap SE. On the randomisation spread (7.88) the
   same calculation gives about 24.
3. **Step changes (finding 3).** A table of one-month steps of 30-50 points was added to plausibility.md section 4,
   with a limit in the report. Removing Canterbury's step gives a primary of −1.64 and a pre-trend average of +8.82.
   Leave-one-out moves the primary between −5.50 and −0.27. The steps are described as possible recording changes,
   not as failures of the named districts.
4. **The missing half of secondary S3 (finding 4).** The average over e = −6 to −1 in the anticipation-6
   specification is −5.91 (SE 4.22, t(15) 95% CI −14.92 to +3.09). The wording "not alarming" is replaced, and the
   g−7 rows' pre-period column is footnoted.
5. **Bootstrap against randomisation spread (finding 5).** The regional-shock explanation is withdrawn as untested.
   - Weight concentration is reported instead: Kish effective number of treated districts 7.97 of 16, Canterbury
     27.1% of the treated weight. Unweighted, the randomisation sd is 4.54 against a bootstrap SE of 3.8, with
     unweighted randomisation p 0.236.
   - The weight is now described as the mean number of people waiting plus scoped.
6. **Masking by numerator (finding 6).** Setting MidCentral's masked numerators to 0, 2 or 4 gives −2.53, −2.38 or
   −2.23, so the primary moves by at most 0.44.
7. **H3 (finding 7).**
   - The wording is corrected: the early districts changed by −1.1, the others by +8.1.
   - The region-level p is 2/6 = 0.33: of the six ways to pick two of four regions, the observed split is the most
     negative.
   - The birthday phase-in is added to ledger B3 and to the limits.
8. **Blindness claims (finding 8), corrected here.**
   - `code/snapshot.py` prints the first ten distinct values of each measure, as bare counts with no district or
     month, under a "non-numeric tokens" line. Its docstring's "prints no outcome value" is not exact.
   - The per-district masked-cell counts quoted in plan.md came from a `build_panel.py` run before the plan commit;
     that script was committed only in 3ac6ed9. They are counts only.
   - The D2 smoke test on a randomised fake panel left no script or output, so it cannot be verified.
9. **D1 as coded (finding 9).** `verdicts.py` applies the pre-trend guard to the main specification only, not to both
   as D1 says. No verdict depends on it here. The text is corrected rather than the code, which is post-result.
10. **Gates (finding 10).**
    - G3's "16 districts" invariant is marked as partly true.
    - G6 roles are filled in for B1-B5.
    - G5 re-labels from the review are applied to the overclaim check, which was re-run.

## D4 — 2026-12-06 02:52 NZDT — wording touches from the confirmation pass (post-result; no number or verdict changes)

The confirmation pass (`review/confirmation.md`, verdict "publish"; all eleven findings fixed) suggested three
optional touches, all applied:
1. The ‡ footnote (West Coast's masked base month) now also marks the S3b and S8 rows, which use urgent data.
2. "Most of that is a steady slide" became "Much of that", given the interval widths.
3. "In plain terms": the four-region remark now says it applies to a test by region, not to the preregistered
   district-level test.
