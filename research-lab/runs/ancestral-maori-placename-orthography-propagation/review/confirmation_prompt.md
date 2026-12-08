# Confirmation pass: ancestral-maori-placename-orthography-propagation

You reviewed this study at 2026-12-08 23:05 NZDT (Claude Opus 5.5) and returned **publish with edits (required)**
with 11 findings (`review/review.md`). The lab applied fixes as **D10** (`deviations.md`). This is the confirmation
pass. State your model on the first line of `review/confirmation.md`. Owner exemption: reviews run back to back
tonight; the VM may be deleted at any time, so write a first version early.

What changed (check each against the files, not this summary):
- **Findings 1-2 (denominator, KM).** The lab wrote `code/d10_sensitivity.py` (analyse.py's cell bootstrap, same
  seed; reads `name_states.csv`) -> `results/tables/d10_sensitivity.json`: primary 196/325 = 0.603 (0.549 to 0.655);
  A (late names as not exact) 196/371 = 0.528 (0.474 to 0.579), Inconclusive; every R name 0.521 (0.467 to 0.575);
  KM as planned 179/354 = 0.506 (0.450 to 0.560); KM as coded 172/300 = 0.573. Your intervals differ in the third
  decimal (separate bootstrap draws). New text: title ("of names already on the map", "a fragile result"), verdict
  line and a "Fragile (D10)" bullet group, plain terms, "What was asked", the S2 bullets and a table-denominator
  sentence, "It shows", Limits. "Agrees" is gone.
- **Finding 3.** A sentence under the verdict on what the interval does not capture (water-flow 10/133 vs 186/192;
  the water-flow group is 130 streams and 3 waterfalls, which is what the report's "stream names" count).
- **Findings 4-7, 10.** E2 "45 of 174 (26%)"; name-and-place "at least one element" (5 alone); stream adoptions
  163 of 171 after day 180 and 172 of 276 unmacronised / 34 unnamed (your counts, attributed); GeoNames "not a lag";
  Karamū in Limits.
- **Finding 8.** S4 and S5 listed as not done; D10 item 4 corrects D8.
- **Finding 9.** G1 bound (P180 at least 0.572) and the G7 rule-compliance caveat in Limits; `coverage.json` gains
  two stages written by `d10_sensitivity.py` (element histories 1,795 of 1,795; R denominator 325 of 371, 46
  dropped; `tools/coverage.py` reads it); G5 regenerated including the Results subsections (128 rows, `--verify`
  passes; your re-labelled rows were rewritten and newly labelled).
- **Finding 11.** Deviations table: D1 corrected, D9 and D10 added. G6 passes. report.html rebuilt. "## Review" added.
- **Verdict tag.** The lab plans `verdict_tag` **Refuted** (the preregistered H1 rule), with a verdict_note carrying
  the fragility: "Refuted by the preregistered rule, but fragile: of names already on the map at day 180, 60.3% were
  exact (54.9 to 65.5%); counting 46 names not yet drawn, 52.8% (47.4 to 57.9%), and on the lead's Kaplan-Meier
  wording 50.6% (45.0 to 56.0%), both Inconclusive." AGENTS.md judges the tag against the lead's own hypothesis,
  which names the Kaplan-Meier estimator. Say whether you agree, or whether the tag should be Inconclusive.

Please answer, for each finding: resolved / partly / not, with a line of evidence; then any new problem the edits
introduced (check every new number against `d10_sensitivity.json`, `summary.json` and your own outputs); then an
overall call: **publish**, **publish with edits** (list them) or **fix first**. Write your answer to
`review/confirmation.md`. Do not edit any other file. Keep mapper names and changeset ids out of it. Do not read
`~/.config` or `~/gurobi.lic`; do not write to /tmp.
