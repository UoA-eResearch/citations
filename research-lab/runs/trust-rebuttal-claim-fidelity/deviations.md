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
