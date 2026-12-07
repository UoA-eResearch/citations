Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent, launched 2026-12-07 16:58 NZDT.

# Review: energy-movement-methanex-gas-circuit-breaker

## Verdict: publish with edits

The numbers are right. I rebuilt the panel, storage, episodes, releases, pass-throughs and bootstrap CIs with my own
code, and every reported value reproduces. The three verdicts follow the preregistered rules as written: H1 Refuted,
H2 Supported, H3 Refuted. The order of work holds in git and in file mtimes. What needs fixing is interpretation. The
headline ties the 6.6 PJ to "the 2024 dry winter", but 72% of it came after storage had recovered. Table 2's "where
the gas went" reading is confounded by season and misstates what the workbook contains. H3's "Refuted" depends on one
episode and on the ΔF control. None of these changes a verdict tag. All need wording fixes before publication.

Reviewer scripts and outputs are in `review/reviewer_checks/` (`r1_panel`, `r2_storage`, `r3_estimates`, `r4_extra`,
`r5_realstructure_sim`, each `.py` and `.out`).

## Findings

### 1. Moderate (headline framing): most of the "dry-winter" release came after the dry spell ended
- **Evidence.** I split the H1 release by the study's own storage flag (`r4_extra.out`):
  - 1.87 PJ came on days with S below its 10th percentile;
  - 4.74 PJ (72%) came on days above it, all in September and October 2024;
  - 4.67 PJ came from 1 September to 31 October alone.
- The storage-defined 2024 episode ends on 30 August. EA 1.8–1.9 says heavy rain raised hydro storage in late
  August and thermal generation fell in September.
- So these sentences present a volume that was mostly released after the storage shortage, under a contract running
  to the end of October, as a dry-winter quantity:
  - the title's "Methanex released 6.6 PJ in the 2024 dry winter";
  - the standfirst;
  - the closing line of "In plain terms": "the 2024 release was about the size of the modelled import need, but most
    of it did not turn straight into electricity".
- The H1 test itself is fine: W was preregistered as the contract period.
- **Fix.**
  - Say "over July–October 2024 (the contract period)" in the title and the verdict.
  - Add one sentence to the verdict and to "In plain terms": 1.9 PJ was released while storage was below its 10th
    percentile, and about 4.7 PJ in September–October, after it had recovered.
  - Qualify the closing line to match.
  - Re-label G5 rows 1 and 37 as Partially supported.

### 2. Moderate: Table 2 and "the rest went to other users, gas storage or pipeline stock, which these data do not separate"
- **The workbook does separate major users.** It has a `Rep Major Users` sheet (Ballance, Glenbrook, Kinleith,
  Marsden Point, Fonterra). EA 4.2 uses the same split.
  - Over Jul–Oct 2024 against the prior 90 days, these users rose by +5.7 TJ/day, mostly Fonterra at +7.3 TJ/day
    (`r1_panel.out`).
  - So "which the workbook does not separate" (report.md line 87; G5 row 50, labelled Supported with the backing
    "no storage or other-user columns") is wrong.
- **The comparison is confounded by season.** I made the same comparison (Jul–Oct against the 90 days before 1 July)
  for every year, 2018–2025 (`r3_estimates.out`, `seasonal_Jul_Oct_vs_prior90`):
  - the residual change ranges from −3.3 to +43.4 TJ/day (+12.4 in 2021, +43.4 in 2022), and G's change from −34.6
    to +41.7 TJ/day;
  - in 2023, with no deal, Methanex fell by 64.4 TJ/day and G rose by 41.7.
  - Winter heating demand, the dairy season and the hydro recovery from late August all move these flows. Neither
    "power stations only 5 TJ a day more" nor the +29.5 residual measures where the released gas went.
- **Pipeline stock is immaterial at this scale.** The residual totals about 3.6 PJ over 123 days. Linepack cannot
  absorb a sustained 29.5 TJ/day for four months.
- **Fix.**
  - Retitle Table 2 "Change in mean daily flows", not "Where the gas went".
  - Report the major-users change (+5.7 TJ/day).
  - Add a sentence or a reference row showing the same comparison in other years.
  - Drop "pipeline stock", or call it negligible.
  - Rewrite report.md line 52 and the Table 2 caption.
  - Re-label G5 rows 36 and 50.

### 3. Moderate: H3 "Refuted" is fragile and conditional on the ΔF control
- **Evidence** (`r3_estimates.out`, `r4_extra.out`):
  - Dropping the 2021 episode (104 of 248 rows; β 0.15) gives a pooled β of 0.42, CI 0.04 to 0.74, which is
    Inconclusive.
  - Dropping the 2024 episode gives 0.18.
  - Per-episode β ranges from 0.15 to 1.09.
  - Without the preregistered ΔF control the pooled slope is −0.08. Field shocks make G and M fall together.
- My own bootstrap gives 0.097 to 0.477, against the study's 0.094 to 0.462. The upper bound sits close to 0.5 in
  both.
- The verdict is not a CI-calibration artefact. Under the real H3 design, with real residuals circularly shifted
  within episodes, the week-block CI covered 92% of the time, and the upper bound fell below a true 0.5 in 4.5% of
  replicates (`r5_realstructure_sim.out`).
- **Fix.**
  - Label H3 "Refuted (fragile: rests on the 2021 episode)" in the verdict and in the `verdict_note`.
  - Report the leave-one-episode-out range.
  - In "In plain terms" and verdict line 32, add "allowing for that day's change in field production". G5 rows 22
    and 33 claim this conditioning but the sentences omit it.

### 4. Moderate to minor: baseline candour cuts both ways, and only one side is shown
- **Credit.** The report is candid that "Refuted" turns on the preregistered baseline (lines 16–17 and 135–136).
- **Missing from the report.**
  - Nearby variants of the preregistered recent baseline all stay below 7 PJ: 30-, 60- and 120-day medians and the
    90-day mean give 6.50 to 6.74 PJ. The baseline would have to be 81.2 TJ/day (+3.2) to reach 7 PJ.
  - EA 4.4 (quoted in the run's own quote file): "Methanex has stated its reduction in production is due to gas
    supply issues and it would have preferred to remain in full production."
  - So the Jan–Mar 2024 baseline (12.8 PJ) and the 2023 baseline (11.1 PJ) count supply-driven curtailment as
    "release". The mass balance also shows F falling by 20.4 TJ/day.
  - Calling them "three other reasonable choices" (line 46) overstates them.
- **Fix.**
  - Add both points to "What this does and does not show".
  - Change "reasonable" to "preregistered".
  - Write a `verdict_note` such as "Refuted narrowly: holds for every recent-level baseline (6.5–6.7 PJ); a
    pre-cutback baseline gives 11–13 PJ, but the EA attributes that cutback to gas supply".

### 5. Minor: the Figure 4 caption contradicts D4
- **Evidence.** `results/figures/fig4_passthrough.txt` says "The intervals for single windows are wide because a few
  days carry most of the variation". D4 corrected the same claim in the text: the 2020 and 2021 intervals exclude 1.
- **Fix.** Write "Most single-window intervals are wide; in July–October 2024 four days carry 93%".

### 6. Minor: "No causal claim" against causal flow wording
- **Evidence.**
  - Line 161 says the study makes no causal claim.
  - Yet "Where the gas went", "the rest went to", "took up" and "freed up" describe a causal flow, and S6 is a
    before/after difference of means.
- **Fix.** Use neutral verbs ("rose", "fell") in Table 2 and in "In plain terms", or add "in the same period" where
  the causal reading slips in.

### 7. Minor: what H1's pass-through measures
- **The four-day claim is correct.**
  - The four days carry 92.7% of ΣΔM² (92.9% centred).
  - Without those days β = −0.37, so the H1 point estimate is entirely the shutdown and restart days.
- **What the first-difference slope can and cannot do.**
  - It measures co-movement on those days. It cannot see uptake during the 60 days when Methanex sat at zero.
  - The hypothesis defines the test this way, so the verdict stands.
  - But the level comparison S2 (0.25, −0.24 to 0.74) answers the hypothesis's wording ("75% of the daily reduction
    reappeared") more directly. The report should say so.
- "Lags do not change the picture" (line 106) understates a fall from 0.67 to 0.29.
- **Fix.** Write "Adding lags leaves the estimate uninformative (0.29, −0.93 to 1.15)".

### 8. Minor (G1): prior exposure to the daily series is not recorded
- **Evidence.**
  - plan.md says the plan was written "before any daily gas value ... was read".
  - But the EA review, read before the plan, has a Figure 15 plotting daily gas use by Methanex, generators and other
    large users for 2018–2024.
- **Fix.** Add a line to the G1 audit. The risk is small: W, the baseline and the episode rule were fixed in the lead.

### 9. Minor (G4 stand-in): synthetic check departs from the plan without a D-entry
- **Evidence.**
  - Plan §3 asks for "the real data's rough variance and autocorrelation". `synthetic_checks.py` used guessed noise
    (its docstring says so).
  - Its design, with frequent trips, is much more informative than the real H1 window.
- **Mitigation.** My real-design check (finding 3) gives 92% coverage for both the H3 and the H1 designs, so the
  conclusions stand.
- **Fix.** Record the departure in a D-entry and cite the real-design result.

### 10. Minor: "release" in earlier episodes includes supply-driven cuts, and G's scope should be stated
- **The 2018 episode.**
  - It coincides with F falling 81.8 TJ/day and G falling 31.0. Waitara Valley read zero from 5 October to 3 December
    2018.
  - This looks like a supply shock, not gas released to generators.
  - H2 is an upper-bound test, so the verdict is unaffected. But "Methanex released at most 2.8 PJ" in earlier spells
    reads better as "cut its use by at most 2.8 PJ".
- **G's scope.**
  - G is the five stations the workbook names.
  - The report should say "the five metered gas-fired stations" rather than imply it covers all gas generation.

## Verified (no action)

- **Panel.**
  - My openpyxl rebuild matches `panel.csv` on every day and on M, G and F (max difference 2e-13).
  - All 17 data columns are allocated to M, G or F as in plan.md: F is all 10 field columns, and no power station is
    missing from G.
  - The workbook's sha256 matches `raw_sha256.txt`.
  - Isolated zeros inside analysis windows are immaterial: replacing Huntly's 2021-03-24 zero moves H3 from 0.264 to
    0.252. The long zero runs match the facts in D2.
- **Storage and episodes.**
  - S(t), the specific energies and p10 reproduce to 1e-12, and the five episodes reproduce exactly.
  - The episodes are robust to time-varying specific energy, ±3 or ±15-day pooling and a 2000–2017 percentile base
    (that base drops the 2018-10 episode). With a 15th percentile, the largest non-2024 release is 4.09 PJ.
  - The 2018-01 episode is left-censored by 10 days (storage below p10 from 2017-12-22). D2 cannot matter: a 7 PJ
    release over 32 days would need a baseline of 443 TJ/day or more.
- **H1–H3 estimates.**
  - R, every β and S1–S5 reproduce exactly, and my own bootstrap gives CIs close to the reported ones.
  - First differences at window edges use the day before the window, correctly. H3 blocks within episodes, as planned.
  - H1 is Refuted by R < 7 as written. Its pass-through CI upper bound is 1.15 ≥ 0.75, so only the volume arm
    decides.
- **Order of work.**
  - Plan 1cddfff3 (14:07), then code 766bc85c (14:13:45), then `panel.csv` (mtime 14:14:02) and storage (14:14:20),
    then D2 56564ebc (14:14:51), then `analyse.log` (14:15:18).
  - `analyse.py` changed after 56564ebc only by the `bool()` cast.
  - `analysis_v1.json` and `analysis.json` are otherwise identical.
  - The G3 ranges are unchanged since 766bc85c.
- **D1.** EA 4.7 and 9.8 do not date the move to one train, so the withdrawal is justified.
- **Report numbers.** Every number in Tables 1–2, S2, S3, S5, S7 and the D4 facts matches the tables or the panel.
  "In plain terms" is 293 words, and the meta description is this study's own.
- **Gate tools.**
  - G2, G5 and G6 tools pass. My G5 re-labels are in findings 1–4 and 6.
  - G6 spot-checks against the PDFs (A1, A2, A3, A4, A5) are correct. A5's 7 PJ is a draft slide-pack scenario output
    that assumes Methanex has exited, and the report frames it correctly.
- **Idle-spell paragraph.**
  - 14 May – 26 June 2025 (44 days below 1 TJ/day) and 5 May – 22 June 2026 (49 days) are correct.
  - No May–June 2025 day was below p10 (minimum S/p10 = 1.19).
