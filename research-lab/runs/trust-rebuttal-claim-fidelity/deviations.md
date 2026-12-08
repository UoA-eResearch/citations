# Deviations from plan.md

## D1 (2026-12-08 08:47 NZDT; after the pilot, before any main-set claim was extracted or any main-set version pair compared)

1. **Extraction rules set on the pilot** (plan 2.3 allows the patterns and windows to be set there). Pilot: 805
   versions with amendments and a previous XML; after tuning, 286 claims of the primary types (raw U 7.3%). Changes
   from the plan's description, all made on pilot text only:
   - verb before noun at most 4 tokens apart, with no preposition (in, to, of, for, with ...) between and no comma,
     semicolon or colon; noun before verb only in the passive (been, was, were, is, are between), with only
     auxiliaries, adverbs, labels and "and" between. This drops "added p-values to Table 1"-type content additions;
   - adjectives "new", "additional", "extra", "further", "another" count as add words only directly before the noun
     (within 2 tokens);
   - "including" and "omitted" are not change words (mostly a preposition and an adjective in the pilot);
   - negation is checked over the 8 tokens before the verb, not 5 ("No data, analyses, or figures have been added");
   - author claims need the author list as the object ("added X as a co-author", "a new author", "authors were
     added"); "the authors have added ..." and "ORCID identifiers to all authors" are not claims;
   - "replaced by/with a table" adds the noun; "Figure 2 was replaced" or "replaced Figure 2" removes it;
   - "title of Table 1" and similar are not TITLE claims; "in-text citations", "citation style" and "reference
     format" are not reference claims.
2. **Supplementary and extended-data figures and tables are excluded** (types SUPP_FIG, SUPP_TABLE, counted in
   coverage but not verified): on these platforms they sit in external repositories, not in the article XML, so the
   verifier cannot check them. The plan's limits (section 6) anticipated this; excluding them here is a scope rule,
   not a result-driven choice.
3. **Analysis code written before the main run:** `code/validation.py` (sample, packets, score), `code/analyse.py`
   (theta, bootstrap, guards, S1-S9), `code/synthetic_check.py` (known-answer test of theta and its bootstrap), and
   `code/labeller_brief.md`. The frozen files: extract_claims.py sha256 326c846659cd24ee..., verify.py 8097048cb7165c86...,
   parse.py 57de3165ee63f2b8....

## D2 (2026-12-08 09:09 NZDT; after the main run and after the labels were collected, before any label was scored, before kappa, and before theta or any per-stratum label share was computed)

What had been seen when these decisions were made: the verifier's calls; the G3 independent check below; the
synthetic coverage results; and the pooled per-chunk q1/q2 counts that the labellers and the adjudicator gave in
their completion notes (each chunk mixes both strata in shuffled order; no count was broken down by verifier call).

1. **Verifier bug found by the G3 independent re-implementation** (`code/hand_traces.py`: plain regex on the raw
   XML, exact matching, no parse.py structure code). Over the 2,379 primary claims, no U call had a count change in
   the claimed direction, but 6 F calls showed no difference at all. Three were figure or table captions that changed
   only after the first 80 characters (lenient by design). The other three were LINK_ADD claims whose only "new" link
   was the article's own new-version DOI (`doi:10.12688/...`) or a figure image file. The plan (section 2.4) excludes
   the platform's own DOIs (`doi.org/10.12688/`), but `_norm_link` rewrites doi.org URLs to `doi:...` before that
   filter runs, so it never matched; image files of `<graphic>` elements were read as links. Fix in `code/parse.py`
   (sha256 108b826807576308...): the filter also matches `^doi:10.12688/`, and `graphic`/`inline-graphic` hrefs are skipped.
   Re-running `verify.py main` changed exactly 15 calls, all LINK_ADD F to U (LINK_ADD is now 65 F, 15 U); no other
   call changed. First-version outputs are kept: `data/claims_verified_v1.jsonl`, `claims_v1.tsv` (sha256
   bbcf664349e6895c...), `claims_seal_v1.json`; new claims.tsv sha256 ea3fc2d21d669689....
2. **Validation of the changed claims.** The 15 claims form a third stratum, UL, labelled in full (a census) by the
   same two blind roles and adjudicator. The 10 LINK_ADD items in the F validation sample were built from the faulty
   link lists: the one that is among the 15 moves to UL, and the other 9 are relabelled from corrected packets
   (`validation.py sample_d2`, 24 items). Their first labels stay in the role files but are not used. Guard (b) and
   the headline kappa use the original 320-item sample, as planned; the 24-item batch's kappa is reported beside it.
   Guard (c) applies to the U and F strata (UL is a census of 15).
3. **Interval.** `code/synthetic_coverage.py` (results/tables/synthetic_coverage.json) simulates 24 worlds at the
   main set's structure (1,847 articles, 2,379 claims, U share 0.113, 160 validation items per stratum) with a known
   theta between 0.031 and 0.101, 400 runs each. The plan's percentile bootstrap undercovers on the upper side
   (one-sided 95% upper bound covers 0.830-0.927, mean 0.892), which would make Refuted too easy; a Jeffreys draw
   (Dirichlet(counts + 0.5)) for the validation shares undercovers on the lower side (0.902-0.955). **The primary
   interval is their union**: lower bound the smaller of the two, upper bound the larger (lower coverage 0.948-0.988,
   mean 0.971; upper 0.917-0.995, mean 0.959). The verdict under each of the three intervals is reported. An earlier
   test at a smaller structure (`code/synthetic_check.py`, two-sided 0.895) first showed the problem.
4. **Labelling process notes.** (a) Several labellers wrote list-difference helpers in the shared `/tmp`, and one
   overwrote another's mid-run, so one labeller briefly read another chunk's packet. Packet contents are identical
   across roles apart from order and carry no labels, stratum or verifier call, and every label file holds exactly
   its own chunk's item ids, so no label information crossed. Later agents were given private scratch directories.
   (b) One labeller's completion note named a duplicated item id that its file does not contain; the file is in
   chunk order with 80 distinct ids, so the note, not the labels, was wrong. (c) Disagreements: 54 of 320 in the main
   sample and 2 of 24 in the D2 batch, settled by the Opus 5.5 adjudicator, who saw the two answers unattributed.
5. **Code at this point:** analyse.py sha256 7e860f7d0e9dce8a... (three strata, union interval, verdict under each
   interval, and a D2 sensitivity that reproduces the first-run calls), validation.py sha256 d7df28f754796609...
   (sample_d2, merged scoring), plus synthetic_coverage.py, hand_traces.py and coverage_build.py.

## D3 (2026-12-08 09:11 NZDT; after the results, secondary only)

1. The D2 sensitivity in the first analysis run pooled the 15-claim UL census into the F validation sample, so the
   census carried the F stratum's weight (it printed theta 0.111; kept in `results/tables/analysis_v1.json`). It now
   reproduces the first run as it would have been: the v1 strata (F 2,110 including the 15, U 269) with the original
   320 adjudicated labels (`data/validation/final_first_run.tsv`, written by `validation.py score`): theta 0.043.
   H1 is unchanged (identical output).
2. S6 (excluding modal claims) removes nothing: only one sentence-level claim in the main set is modal, and its
   version has a non-modal claim of the same type, so no claim is modal in all its sentences. Recorded as
   `S6_note` in analysis.json.
