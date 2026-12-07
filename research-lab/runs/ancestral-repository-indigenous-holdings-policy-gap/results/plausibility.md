# Plausibility gate (G3)

Written 2026-12-08, after the results. **No expected ranges were written before the run** (the plan has none), so
section 1 gives the reference points the lab had, labelled as such, rather than ranges set in advance.

## 1. Headline numbers against reference points

| quantity | value | reference point (known before the run unless marked) | plausible? | notes |
|---|---|---|---|---|
| Lexicon-matched dataset DOIs | 48,355 harvested (meta.total 48,349 at start) | scouting probe: 28,586 hits for the core lexicon (lead, 2026-12-02); the full lexicon adds tribal, named nations and Pacific groups | yes | 6 records were registered during the harvest |
| Version-merged datasets | 39,760 (4,860 with more than one DOI) | ICPSR versions and figshare/Zenodo version chains were expected to merge | yes | |
| Focus share of datasets | 10,369 of 39,760 (26%) | scouting note: the first 1,000 core-lexicon hits were 62% ICPSR, mostly survey race categories (variable-only or not) | yes | the variable-only class is small (1,080) because the v3 prompt asks for a named people first (D5) |
| Repositories in the harvest | 363 | | yes | |
| Repositories with a commitment (classifier) | 9 of 196 classified | the sibling study found Local Contexts elements in few repositories' records | yes | validation keeps 5 of the 9 (E1) |
| H1 share | 1.1% (0.1% to 5.6%) | the lead expected under 25% | yes | dominated by one library (E2) |
| Missing (fetch failed) share of focus datasets | 7.1% | rule (a) threshold 15% | yes | 114 repositories failed to fetch, but they are small holders |
| Focus precision | 0.66 (Wilson 0.55 to 0.76) | analyst's reading of the v3 pilot: about 0.75 | lower than the pilot reading | most false positives are records about named African or Malagasy peoples that the labelling brief excludes; 22 of the 26 are held by the USC library, where precision is 19 of 41 against 34 of 39 elsewhere (E3) |
| Policy kappa (commitment against not) | 0.66 | rule (c) threshold 0.50 | yes | 4 of 9 predicted commitments were judged mention |

## 2. Units traced end to end (`code/hand_traces.py`, seed 20261208)

Re-derived from the raw files (repos.jsonl, datasets.jsonl, the per-dataset focus labels, repo_fetch_state.tsv,
policy_labels.tsv) with code that shares nothing with `analyse.py`. Three repositories drawn at random from those
holding a focus dataset and not missing, plus one drawn from the commitment repositories so that path is traced too.

| unit | focus / variable-only / not | fetch state | policy class | status in H1 | matches repositories.tsv? |
|---|---|---|---|---|---|
| r3d100012407 | 4 / 0 / 0 | classified | none | not commitment | yes |
| client:nihnhlbi.bdc | 1 / 5 / 2 | no policy found | | not commitment | yes |
| client:ardcx.une | 14 / 0 / 19 | no policy found | | not commitment | yes |
| r3d100000005 (UNC Dataverse) | 5 / 6 / 12 | classified | commitment | commitment | yes |

**H1 re-derived:** 110 focus datasets in commitment repositories over 9,633 in repositories that are not missing =
0.011419; 736 missing (7.1%). Identical to `analysis.json`.

## 3. Invariants

| invariant | where | holds? |
|---|---|---|
| every version-merged dataset has exactly one focus label (39,760 = 39,760; none unlabelled) | hand_traces.json invariants | yes |
| every dataset's client maps to a repository (0 unmapped) | hand_traces.json invariants | yes |
| coverage reconciles at every stage | results/tables/coverage.json (G2 tool passes) | yes |
| focus datasets = H1 denominator + missing (10,369 = 9,633 + 736) | coverage.json focus_to_h1 | yes |
| the frozen prompt is the one D5 names (sha e97ed1a2…) on every main-run label | data/focus/*.json prompt_sha | yes (checked in the run log) |
| focus and policy labels were frozen before the join | commits 56dbc342 and afe4a235 precede analyse.py's run; policy labels from the 02:59-03:15 GPU window | yes |
