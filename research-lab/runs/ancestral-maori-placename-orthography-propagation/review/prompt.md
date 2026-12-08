You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/ancestral-maori-placename-orthography-propagation/ (read-only except your
output in review/).

**The question.** Do Māori place names newly made official (with macrons) by the NZ Geographic Board reach
OpenStreetMap in their exact official form within 180 days of the Gazette notice?
- **Cohorts.** Official Gazetteer names with a macron that cite a 2025-26 Gazette notice; undersea names excluded.
  - R (retrospective): notices to 2026-06-07; 376 names, 329 from notice 2025-ln5442 (Hawke's Bay, 2025-10-23).
  - P (prospective): notices 2026-06-08 to 2026-12-06; 619 names, 602 from 2026-ln6468 (Far North, 2026-11-17).
- **Matching** to elements of Geofabrik's NZ extract of 2026-12-04 (`code/match.py`):
  1. `ref:linz:place_id` equal to the name_id (D3) or a `wikidata` tag carrying the name_id in P5104; identifier
     matches beyond 50 km are rejected (D4);
  2. otherwise a folded-name match within 5 km with a compatible class (plan Appendix A);
  3. nearest name wins a contested element.
- **Fidelity.** Classify each element's `name` tag on a day (`code/names.py`): exact / double-vowel / unmacronised
  / other / absent. A name is exact if at least half of its matched elements existing that day are exact.
- **Statistic.** P180 = share of R names exact at day 180, among names with an existing matched element then.
  - Percentile bootstrap over 25 km NZTM cells, 2,000 replicates.
  - Supported if the upper bound is below 0.5; Refuted if the lower bound is at or above 0.5.

**Reported.** H1 Refuted: P180 0.603 (196 of 325; 95% CI 0.549 to 0.655; 54 cells). H2 Pending (after 2027-05-16).
- S2: day −1 5.4%, day 30 56.1%, day 90 57.4%, extract 98.4%; Kaplan-Meier adoption by day 180 57.3%.
- S3: streams 10 of 133 exact at day 180; other groups 186 of 192.
- S6: 172 names adopted by day 180, in 13 changesets by 5 mappers; the largest changeset (2025-11-16) made 151.
- Exploratory E1-E4 (post-result, `code/exploratory.py`), including "45 of 325 exact without the largest
  changeset".
- S1 at one date: Wikidata English 68.3% exact (all 3,031 macronised names), GeoNames 0.7%, Overture 51.9% of 360.
- G7: pilot precision 0.98 (kappa 0.98); cohort audit 150 of 150.

**What to read:**
- SCOPING.md; plan.md (committed 6c6ea29a before any platform name of a cohort feature was read; check in git).
- deviations.md: D1-D6 are claimed to come before the deciding run, D7 is a crash fix, and D8 is after the result. D9 is a
  pre-review wording pass (G5 extended to 73 rows; three sentences corrected, including an unsourced claim about
  iwi orthography). Check it too.
  - Commit order: plan 6c6ea29a → code and D1 f65561cf → expected ranges 7a339656 → pilot and D2 bb81e1bb →
    G7 pilot and D3 1b0aae30 → D4 2a06b716 → D5 6f1bdc81 → cohort audit 4ece6aae → D6 0a5eb6d1.
  - The results are uncommitted at review time (check file mtimes against 0a5eb6d1).
  - Check that the D3 and D4 rule changes were driven by pilot data (D3) or by distances alone (D4), and not by any
    fidelity result.
- report.md and report.html, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/summary.json, results/tables/ (name_states.csv, cohort*.csv, pilot*.csv, g7_*.json,
  exploratory_concentration.json, coverage.json), review/g7/ (labels).
- code/: names.py (with test_names.py), cohort.py, osm_extract.py, match.py, history.py, analyse.py, exploratory.py.
- Data (git-ignored) in data/:
  - raw/history/<type><id>.json, the full OSM version histories;
  - raw/gazetteer/gaz_20261206.csv and raw/gazette/*.html;
  - osm_candidates.jsonl, wikidata_p5104.json, raw/geonames/NZ.zip, raw/overture/*.parquet;
  - name_states_full.csv, which holds mapper user names and changeset ids. Use it for counts only, and never copy
    a user name into anything you write.

**Environment.** `venv/bin/python -I` (osmium, pyproj, numpy, duckdb, matplotlib, markdown) and system `python3 -I`.
- Do not install anything. Do not read ~/.config.
- Do not re-download data, and do not query the OSM API except at most a few single requests to check a fact.
- Make no edits on OSM, Wikidata or anywhere else, and contact no one.
- Name no individual mapper in your review.

Check at least:
1. **Day-180 states from raw histories.**
   - Re-implement the state at end of day d (the code uses 11:00 UTC as the NZ day boundary) and the name-level
     rule yourself, without importing analyse.py.
   - Recompute P180 and the S2 shares from data/raw/history and cohort_matches.csv.
   - Check at least five names by hand, including a multi-element stream.
2. **Matching.**
   - Is the D3 diagnosis right? Does `ref:linz:place_id` carry name_id?
   - Are the 50 km cap (D4) and the 5 km name rule sensible, and is the matched set biased toward exact names? For
     example, could a folded-name match find only elements whose name already matches, while unnamed stream ways
     are missed?
   - Does the "absent" class (an existing element with no name) belong in the denominator, as plan section 0 says?
     How would excluding it change P180?
3. **Inference.**
   - The cluster bootstrap over 25 km cells treats one bulk changeset touching names in many cells as independent
     draws. Is the CI meaningful?
   - Is "Refuted" a fair reading under the preregistered rule?
   - Is the report's emphasis on concentration (one changeset, five mappers) adequate, too strong or too weak?
   - Is E2's "45 of 325" correctly computed and correctly worded (it is not a counterfactual)?
4. **S1.** Spot-check the Wikidata, GeoNames and Overture classifications for a few names.
   - Is 5 km a fair rule for GeoNames and Overture?
   - Is "GeoNames reflects coverage more than lag" supported?
5. **Report.**
   - Check every number against summary.json and the tables.
   - Check the title, verdict bullets and "In plain terms" for overstatement.
   - Check the framing toward the iwi and hapū whose names these are: no deficit language, and no claim about
     communities.
   - Check that no mapper is identifiable from any committed file.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding. G4 applies to the matcher-precision audit (G7 labels):
> check that its denominators are judgeable.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
