Reviewer: Claude Opus 5.5 (claude-opus-5-5), same reviewer resumed for the confirmation pass, 2026-12-08 07:59 NZDT.

# Confirmation pass: energy-movement-edb-peak-forecast-calibration

## Recommendation: publish

All 11 findings are resolved. Every number I checked in the revised report matches the stored tables. The re-sealed
freeze differs from the first version only by Powerco's 2024 plan. The edits add no new overclaim that I could find.
Three trivial items are left (end of file); none blocks publication.

The checks are in `review/reviewer_checks/confirm_checks.py`, and I re-ran the G2, G5 and G6 tools.

## Findings from review.md

1. **H3 margin: resolved.**
   - The verdict block now has an "Only just" bullet: "Supported, but by 0.19 points (5.19 against 5.00) … Leaving
     out Orion NZ or WEL Networks … puts the point estimate just below the bar (4.99 and 4.96)".
   - Table 1 says "Supported (only just)".
   - "In plain terms" says "One effect only just passed its bar … Dropping either of two companies would tip it
     under."
   - "the narrowest call in the study" is gone.
   - The leave-one-out values in `review_checks.json` agree with mine (Orion 0.04990, WEL 0.04962).
2. **Powerco 12c rows: resolved.**
   - The filter accepts both variant descriptions in `build_pairs.py`, and the gates.py hand-trace reader does too.
   - Coverage now reads 258/261.
   - H1: n 258, 0.0254 (0.0104 to 0.0391), the same as my own rebuild.
   - The plan's misreading ("Powerco 11 vintages") is acknowledged in D5, plausibility.md and the report.
3. **The percent rule: resolved.**
   - There is a new "The percent rule" bullet in Data and definitions, and a "Most 'entry errors' were made by the
     analysis" scope bullet.
   - S1 is relabelled "as preregistered (most made by the percent rule; see Table 2b)".
   - Table 2b gives the re-read: H2 0.0606, H3 0.0528, the same as mine.
   - The confirmatory statistics follow the rule as preregistered, which is correct.
4. **Fuzzy matches: resolved.**
   - G4 now reports my audit, attributed: 33 of 335 wrong, 9 doubtful, and H3 0.0512.
   - It also adds the study's own tie flag (25 rows; Table 2b: H2 6.1%, H3 5.1).
   - The tie flag catches 21 of my 33 wrong rows and flags 4 rows I did not judge wrong. It is a fair mechanical
     proxy, and it is labelled as distinct from my judgement.
5. **Exploratory recent-plan finding: resolved.**
   - It is out of the title.
   - E7 now has the 2024 row (3.6, −0.5, −0.5, 3.4, 4.6).
   - The text reads "rules out weather in the target year", followed by "It does not rule out plans building on a high
     base year", with the base-year sums.
   - The scope bullet adds "essentially on 2025 and 2026 … For the 2024 peak the pattern is weaker".
   - The verdict-block heading says 2022-2025 for E4 and the bullets say 2022-2024 for E7. Both are correct for their
     analyses.
6. **Figure 3 caption: resolved.** It now reads "some of the H3 gap … is expected even if forecasts were merely noisy …
   the size of that part was not estimated, and below 100% utilisation the gap is still 4.7 points (1.7 to 8.0)". The
   Figure 4 caption was aligned too.
7. **S7: resolved.** The H2 verdict bullet and the S7 note both say the interval reaches 8.1%, so on that subset H2
   would not be refuted.
8. **Stale realised values: resolved.** The new scope bullet and the Table 2b row give 591 of 4,321 (13.7%), and
   without them H2 5.9% and H3 5.3.
9. **Denominator: resolved.** The S6 note now gives the evidence (443 pairs, +0.080 against −0.395 and +0.053, 18 of 23
   distributors, and H2 3.7% under the current-capacity reading).
10. **G1: resolved.** A "Missed in the leakage audit" item and a lesson were added under G1.
11. **Nits: resolved.**
    - "about 480 usable substation pairs and up to 29 network pairs per plan year";
    - "zs" is documented in D5;
    - the D2.1 order is stated (the crash came before commit 57b2e323 and printed nothing).

**Where my counts differ from the study's.**
- **Repeated realised values:** 591 against my 574. The study requires a prior value for 4,243 pairs, and my name
  lookup was cruder.
- **Upgraded-capacity pairs:** 443 against my 450, from different filters.
- **Base-year sums:** the study's are higher by about 33 MW a year because it includes Nelson Electricity. I had
  dropped Nelson, which has no 2026 plan.
- **Tie flag against my audit:** 25 tied rows against 33 judged wrong. These measure different things, and both are
  attributed correctly.

None of these differences matters to any verdict or sentence.

## Numbers

Recomputed from `analysis.json`, `explore_checks.json`, `review_checks.json` and `report_numbers.json`, all of these
match the report after rounding:
- **H1:** 258, 2.6% (1.0 to 4.0), 64% over, typical miss 5.1%, 30% beyond 10%.
- **S2:** 375, 345, 316 and 287 pairs; 1.4, 2.7, 2.3 and 2.0%.
- **S3:** the range is −1.4% (2017) to 3.6% (2019); without target years 2020-2021, 2.7% (1.3 to 4.4) on 200 pairs.
- **S4:** 20 against 9, p = 0.061; Counties Energy +15.9%, Scanpower −14.6%.
- **S5:** 2.9% (1.5 to 5.2) on 240 pairs; slope 1.4 (−0.9 to 4.8).
- **E5:** H1 upper bound 0.0446.
- **Table 2b:** all rows match, including the leave-one-out ranges 5.5% to 6.5% for H2 and 4.96 to 5.37 for H3.
- **Table 3 (E4):** 4.2/7.8/8.8/8.1 for 2022-2025 plans on 116/87/58/29 pairs, against 0.7/1.9/1.6/1.5 for 2013-2021
  plans.
- **E7:** all three rows match.
- **Base-year sums:** match.
- **E1:** 5.9% and 5.7.

"In plain terms" has 297 words. G5 passes (117 rows), G6 passes (10 claims), and the G2 tool reports H1 258/261. The
meta description in report.html is this study's own, and the HTML carries the revised text.

## The re-sealed freeze

- `prospective_frozen.csv` has 3,102 rows, and its SHA-256 matches `prospective_seal.json` (f8528236…).
- The first version (3,096 rows) still matches its own seal in `results/v1_before_D5/`.
- An outer join on (level, distributor, plan year, horizon, target year, name) gives 3,096 common rows with no forecast
  changed. The only additions are 6 rows: Powerco's 2024 plan, h = 0-5 (967.0, 983.3, 999.3, 1017.5, 1038.9, 1064.1
  MW). These are the values I read from the raw file in the review.

## Reviewer model

The report's Gates section records "Claude Opus 5.5 (`claude-opus-5-5`), a fresh agent … independent in context only".
That is correct.

## Left (trivial; none blocks publication)

1. At publication, update the report's "Independent review" line with the confirmation outcome. It currently says a
   confirmation "follows".
2. `results/plausibility.md` has two small wording slips:
   - "cannot move a median of 258 pairs by more than one rank (258 after D5)" repeats the 258;
   - "network 0 of 261" entry errors should read "0 of 258", because 3 pairs cannot be computed.
3. In `leads.json` at publication, keep H3 described as "Supported, only just", and keep the 2022-2024 overshoot
   labelled exploratory in `headline` and `verdict_note`. The lead currently has no headline.
