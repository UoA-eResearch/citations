# Deviations from plan.md

Each entry has an NZ timestamp taken from `date` and says whether it came before or after the results it touches.

## D1 (2026-12-06 08:36 NZDT, before any platform name of a cohort feature is read)

plan.md says the 2017-2024 Gazetteer references are page references. Only those before 2014 are ("2013 (150)
p.4163"). From 2014 they are Gazette notice IDs ("2019-ln1234"), like the 2025-26 ones. Two consequences:
- The pilot set (section 5) is drawn from official names without macrons whose `nzgb_ref` year is 2017-2024, in
  either format. The first filter matched page references only and found fewer than 300 names.
- S5 still uses the year in `nzgb_ref`, which needs no notice date. Nothing else changes.
- Gazette notice 2026-ln6418 ("Notice of a Final Determination to Alter an Undersea Feature Name", 17 November 2026)
  is an undersea notice that plan.md did not list. Its one cohort name (a basin) carries no GEBCO or SCUFN code in the
  Gazetteer, so the plan's rule missed it. It is added to the excluded undersea notices, following the rule's intent.

## D2 (2026-12-06 09:14 NZDT, before any G7 label exists and before any cohort match)

The G7 precision gate (plan section 5) needed a rule for combining two labellers. Fixed now:
- 200 pilot pairs, shuffled: 150 element-level matches drawn at random from the 367 pilot matches and 50 near misses
  (same folded name, rejected for class within 5 km or for distance 5-20 km) from the 75 available (seed 20261206).
  The labellers are not told which pairs the matcher accepted.
- **Precision** = among sampled matches on which both labellers give a definite answer and agree, the share both
  call `same`. Disagreements and `unsure` answers are excluded from it and reported, with Cohen's kappa on all pairs.
  The gate is precision ≥ 0.90.
- **Near misses** report the share both labellers call `same` (missed matches), descriptively.
- Overture places: the 2026-11-18 schema has no `categories` column, so the places query keeps names and position
  only. The divisions files were already fetched.

## D3 (2026-12-06 09:20 NZDT, after the G7 pilot labels, before any cohort match)

**G7 pilot result** (`results/tables/g7_pilot.json`): both labellers labelled all 200 pairs. Of the 150 sampled matches,
both called 147 `same` and 3 `different`, with no disagreements: **precision 0.98, gate (≥ 0.90) passed**. Of the 50
near misses, both called 16 `same` (33% of 49 agreed; one `unsure`), so the matcher misses some true matches.
Cohen's kappa on all 200 pairs is 0.98.

**Fix to rule 1, from the pilot (non-cohort names) only.** All three false matches were identifier matches more than
4,000 km away. OSM's `ref:linz:place_id` carries the Gazetteer **name_id**: in the pilot, 176 identifier hits on
`name_id` were all close, and all 15 hits on `feat_id` were more than 50 km away (other features whose name_id equals
this feature's feat_id). Rule 1 now matches `ref:linz:place_id` against name_id only. The re-run pilot keeps 352
element matches with no identifier match beyond 50 km; the first version is kept as `data/pilot_matches_v1.csv`.

**Missed matches.** The near-miss rate is reported as a known limit (the matcher's recall). It is not tuned: widening
the class or distance rules after seeing labels would fit the rules to the pilot. S-analyses that depend on recall
say so.

## D4 (2026-12-06 09:27 NZDT, after the cohort match, before any fidelity was computed and before the cohort audit labels)

The cohort match left two identifier matches (both via Wikidata) 104 km and 367 km from the Gazetteer point, a
locality and a bay: the same failure D3 removed for `ref:linz:place_id`. Rule 1 now rejects any identifier match
more than **50 km** from the Gazetteer point (recorded in the rejected file as "identifier beyond 50 km"). The pilot
had no identifier match beyond 50 km after D3, so its matches are unchanged. The cohort keeps 1,795 element matches
(first version kept as `data/cohort_matches_v1.csv`). The blind cohort audit sample (150 matches, seed 20261207) was
redrawn from the corrected file before any labeller saw it. The history pull, already running on the first file,
fetches two extra elements that the analysis ignores.

## D5 (2026-12-06 09:28 NZDT, before the deciding run)

`name_states.csv` would have carried the OSM user names and changeset ids of the edits that made a name exact. They
identify individual mappers, and the lab keeps no individual-level personal data in the repository. They now go to
`data/name_states_full.csv` (git-ignored, used only to compute S6's counts); the committed table omits both
columns. S6 reports counts only (names, changesets, distinct mappers, the largest single changeset's share).

## D6 (2026-12-06 09:53 NZDT, before the deciding run)

S1 in `analyse.py` covered only the R and P cohorts and had no Overture column, while plan S1 lists Overture
(`names.primary`) and a third group, all 3,031 official macronised names. Both are added as the plan states. An
Overture name counts if its folded form matches within 5 km (nearest wins), the same rule as GeoNames. No rule
changed. The Kaplan-Meier and cluster-bootstrap helpers were checked on synthetic cases with known answers first.
History pull: 1,797 of 1,797 elements fetched, 0 errors.
