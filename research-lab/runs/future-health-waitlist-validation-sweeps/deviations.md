# Deviations from plan.md

## D1 (2026-12-05 15:20 NZDT; before any FSA or elective count was tabulated; prompted by the synthetic check)

`code/synthetic_checks.py` (results/tables/synthetic_checks.json) simulated 40 worlds of 20 districts × 30
specialties. Long-waiter stocks grow until mid-2024 and then decline, with sweeps injected into 15% of cells in the
window. **The detector as written in plan.md fails.**

- **Rates.** In clean cells it flags 1.9% of window months against 0.3% of out-of-sample baseline months. Falling
  stocks make ordinary noise cross a 99th percentile set while stocks were growing. H1b's rate ratio would show
  about 6× with no sweeps at all.
- **Share.** It overstates the share A by about 16 points (true share 0.09, detected 0.25), and the district
  bootstrap never covers the truth.

Changes, all made before any real count was tabulated:

1. **Trend-adjusted detector, used for H1a, H1b, H2, H3 and all secondaries unless stated.**
   - Let r(t) = ln((L(t)+1)/(L(t−1)+1)), and let m(t) be the median of r over t−6..t+6, excluding t, with at least 6
     defined values.
   - A month is flagged when e(t) = r(t) − m(t) < ln(0.85), i.e. a fall of more than 15% beyond the cell's local
     trend, **and** e(t) is below the cell's 1st percentile of baseline e (the mirror of the 99th percentile of
     falls).
   - Eligibility and the minimum stock are unchanged.
   - In the same synthetic worlds, the clean-cell window flag rate (1.5%) matches the leave-one-year-out baseline
     rate (1.3%). Recall of injected sweeps is 96%.
2. **H1a's statistic becomes the false-positive-netted share A_net = A × max(0, 1 − r_base / r_win).**
   - r_base and r_win are the leave-one-year-out baseline flag rate and the window flag rate (H1b's two rates).
   - About 1 in 85 baseline months exceeds a 99th percentile out of sample, so some flags are expected without any
     sweep.
   - In synthetic worlds, A_net − true share has median −0.014, and the district bootstrap covers the truth in 95%
     of worlds.
   - **Unchanged:** H1a's bar (0.25) and rules, and the bootstrap, which recomputes both rates in each resample.
   - **Also reported:** the raw (un-netted) share A.
3. **Two further secondaries.**
   - S9: the lead's raw detector exactly as in plan.md.
   - S2's excess attribution now uses the local trend rather than the window median: X = expected L(t) − L(t),
     where expected L(t) = (L(t−1)+1)·e^{m(t)} − 1.
4. **Electives (H3, S4).** Ethnicity rows marked "<5" count as 2 when summing to district × specialty. S4 applies
   the trend-adjusted detector to these imputed sums. Plan.md left S4's mask handling unstated.
5. **Environment.** uv venv (`code/requirements.txt`).
