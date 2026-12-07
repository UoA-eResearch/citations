# Deviations from plan.md

## D1 (2026-12-05 14:13 NZDT; before any analysis output, and before any Methanex or power-station value was read)

1. **The plan assumed a baseline it had no evidence for.** "What had been seen" says the 90-day pre-July 2024
   baseline is "near 50 TJ/day", so the release would be about 4 PJ and the volume arm would fail. On re-reading,
   the Electricity Authority's review (sections 4.7 and 9.8) says only that Methanex used about 150 TJ/day in early
   2024 and about 50 TJ/day just before 13 August, after moving to one train. It does not say when that move
   happened. The April-June 2024 baseline could be anywhere from about 50 to 150 TJ/day, so the expected H1 release
   is somewhere from about 3 to 17 PJ. The prediction that the volume arm fails is withdrawn as unfounded. The
   decision rule is unchanged. `results/plausibility.md` gives the wider range.
2. **Synthetic check (`code/synthetic_checks.py`, before real data).**
   - The estimator recovers β with negligible bias (true 0.8: mean 0.795 and 0.787; true 0.4: 0.408 and 0.403).
   - The 95% week-block CI covers the true value in 90-93% of 200 replicates. That is slightly below nominal, as
     expected with about 17 blocks.
   - Read the CI as slightly narrow. Neither threshold changes.
   - The release accounting check returns exactly 4.0 PJ on a series that steps from 50 to 0 TJ/day for 80 days.
3. **Environment.** The venv was built with `uv` because the system lacks `python3-venv`. Versions are pinned in
   `code/requirements.txt`.
4. **Episode rule, implementation note.** The first draft of `code/storage.py` merged runs before applying the
   21-day filter. It was corrected before any run to the plan's order: keep runs of at least 21 days, then merge
   runs separated by fewer than 7 days.

## D2 (2026-12-05 14:14 NZDT; after `build_panel.py` and `storage.py` ran, before `analyse.py` ran, so no release, pass-through or verdict had been computed)

1. **Episodes found.** `storage.py` found five dry episodes in 2018-2025:
   - 2018-01-01 to 02-01;
   - 2018-10-16 to 11-09;
   - 2020-08-19 to 09-22;
   - 2021-02-23 to 06-06;
   - 2024-07-09 to 08-30.

   Storage is defined on 100% of days.
2. **The first episode has no baseline.** It starts on the first day of the GIC panel, so its 90-day pre-episode
   baseline has no data. Its release would be NaN, and the H2 test "every release ≤ 7 PJ" would then count it as a
   failure.
   - **Rule added:** an episode's release counts toward H2 only if at least 81 of its 90 baseline days (90%) have M.
     Otherwise it is listed as "not computable" and kept out of H2.
   - The episode is still reported, and it stays in H3's pooled pass-through, which needs no baseline.
   - The episode is also left-censored: storage may have been below its 10th percentile before 2018.
3. **Panel checks** (`results/tables/panel_checks.json`).
   - The workbook has no blank cells. A missing value is therefore indistinguishable from a recorded zero.
   - Long zero runs match known facts: Junction Road before 2020; Waitara Valley closed from 2021; Motunui idle
     for 60 days in 2024.
   - Field production F averaged 408 TJ/day in 2018, below the expected 450-600. The range was set from gross
     production, while F is net metered injection at welded points. See `results/plausibility.md`.

## D3 (2026-12-05 14:22 NZDT; after the results; no verdict changes)

1. **Cosmetic fix.** `analysis.json` serialised `passthrough_arm` as 0.0, because a numpy boolean fell through
   `default=float`. `analyse.py` now casts both arms with `bool()`. The first output is kept as
   `results/tables/analysis_v1.json`, and every other value is identical.
2. **Exploratory checks, labelled as such** (`code/explore_checks.py` -> `results/tables/explore_checks.json`):
   - In the H1 window, four days carry 92.7% of the sum of squared day-to-day changes in Methanex's offtake. They
     are 14-15 August, as Methanex shut down, and 30-31 October, as it restarted. This explains the width of the
     H1 pass-through interval.
   - An independent least-squares re-fit reproduces all six pass-through estimates to 6 decimal places.
3. **Descriptive facts read after the results, reported in "What this does and does not show"** and not used in any
   test:
   - the dates of Methanex's idle spells in 2025 and 2026;
   - storage in May-June 2025, which stayed above its 10th percentile.

## D4 (2026-12-07 07:11 NZDT; after the results, before the independent review; wording only, no verdict changes)

G5 was extended to "Key results" and "What this does and does not show" (107 rows), because both earlier reviews
in this lab found disputed sentences outside the default sections. Checking every number against
`results/tables/analysis.json`, `data/panel.csv` and `data/storage_daily.csv` found two errors:
1. **S7, 2024.** The first dip was described as "a five-day dip in late June". Methanex's offtake was below 80% of
   its baseline (78.6 TJ/day) on two days, 21 and 22 June (53.6 and 44.9 TJ/day), and back at its baseline by 25
   June. Reworded.
2. **Single-window pass-through.** "The single-window intervals are too wide to separate 0.2 from 1. Only the pooled
   estimate is informative." The 2020 episode (−0.23 to 0.86) and 2021 episode (−0.03 to 0.37) intervals exclude 1.
   Reworded to "most", naming those two.

Confirmed in the same pass: the idle spells (Methanex below 1 TJ/day from 14 May to 26 June 2025, 44 days, and from
5 May to 22 June 2026, 49 days), and no day below the 10th percentile in May-June 2025 (0 of 61).
3. **"Pre-arranged releases."** The scope bullet's heading called the 2025 and 2026 idle spells "pre-arranged
   releases", which no attribution-ledger entry supports. It now reads "releases made outside a dry spell".

## D5 (2026-12-07 17:15 NZDT; after the independent review; no verdict changes)

The review (`review/review.md`; reviewer **Claude Opus 5.5**, `claude-opus-5-5`, fresh agent, started 2026-12-07
16:58) recommended publishing with edits. Its numbers were checked against its own outputs and then recomputed in
the study's code (`code/review_checks.py`, `results/tables/review_checks.json`; exploratory, after the results).

1. **Headline framing.** 1.87 PJ of the 6.61 PJ came on the 53 days when storage was below its 10th percentile (to
   30 August 2024), and 4.74 PJ on the 70 days above it, in effect all from 31 August, after it had recovered
   (1-8 July: −0.003 PJ); 4.67 PJ came in September and October. The
   title, standfirst, H1 bullets and "In plain terms" now say "July-October 2024" and give this split. The window is
   still the preregistered one; the H1 test is unchanged.
2. **Table 2.** Retitled "Change in mean daily flows". The claim that the workbook does not separate other users was
   wrong: its `Rep Major Users` sheet shows the five other large users up 5.73 TJ/day over the H1 window (Fonterra
   +7.25). New Table 3 gives the same Jul-Oct comparison for 2018-2025: the residual runs from −3.3 to +43.4 TJ/day,
   and in 2023, with no deal, Methanex fell 64.4 and power stations rose 41.7. "Pipeline stock" and the causal
   phrasing ("where the gas went", "the rest went to") are gone.
3. **H3 fragility.** Leaving out one episode gives 0.18 to 0.42. Without the 2021 episode (104 of 248 days) the
   estimate is 0.42 (0.059 to 0.725), which would be Inconclusive. Without the field-production control it is −0.08
   (−0.26 to 0.12). H3 is now labelled "Refuted (fragile: it rests on the 2021 episode)". The plain-language
   sentences say the estimate holds field production fixed.
4. **Baseline candour.** Nearby recent baselines give 6.50 to 6.74 PJ, and 7 PJ needs 81.19 TJ/day. The two
   pre-cutback baselines count a cutback that Methanex attributed to gas supply issues (EA paragraph 4.4, ledger
   A11). "Reasonable choices" now reads "preregistered ways".
5. **Figure 4 caption** now matches D4: most single-window intervals are wide; the 2020 and 2021 ones exclude 1.
6. **Causal wording.** "No causal claim" is now backed by neutral wording.
7. **H1 pass-through.** Without the four largest days the estimate is −0.37 (share of ΣΔM² 0.927). S2 is named as
   the more direct answer to the hypothesis's wording. The lag sentence now reads "leaves the estimate uninformative".
8. **G1.** The EA review's Figure 15 (daily gas use by Methanex, generators and other large users, 2018-2024) was seen
   before the plan. That exposure is now recorded (ledger A12).
9. **G4 stand-in.** `synthetic_checks.py` used assumed noise, not the real data's variance and autocorrelation as
   plan section 3 asked. The departure was not recorded until now. The reviewer's real-design simulation gave 92%
   coverage for the H1 and H3 intervals (`review/review.md`, finding 9; not reproduced here).
10. **Earlier episodes.** For the earlier episodes the measured quantity is a cut in Methanex's use, which may be a
    supply shock (October 2018: field production −81.8 and power stations −31.0 TJ/day). "Power stations" is now
    defined as the five metered gas-fired stations.

First versions are in git (`report.md` at 3d3f3556).

## D6 (2026-12-07 22:00 NZDT; after the confirmation pass; no verdict changes)

The confirmation pass (Claude Opus 5.5, same reviewer resumed, 2026-12-07 21:58; `review/confirmation.md`) found
all ten review findings resolved. Every new number matched `results/tables/review_checks.json`. It recommended
publishing with one edit. Applied:
1. **Should fix.** The H3 label "fragile: it rests on the 2021 episode" missed a second case. Leaving out the August
   2020 episode gives 0.285 (0.105 to 0.504), whose upper bound reaches 0.5, so that fit too would be Inconclusive
   (`review_checks.json`, H3_sensitivity, checked before use). The label, the leave-one-out bullet and the
   plain-terms sentence now name both episodes.
2. **Optional, applied.** The last sentence of "In plain terms" dropped its comparison with the three months before
   (Table 3 shows that comparison moves with the season every year). The G4 note now says the reviewer's simulation
   held the design fixed and had narrower intervals than the real ones.
3. **Optional, not applied.** Adding H3's fragility to the title. The title's "about a quarter" is the pooled
   estimate, and the verdict line beside it says fragile.
