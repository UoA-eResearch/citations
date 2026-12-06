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
