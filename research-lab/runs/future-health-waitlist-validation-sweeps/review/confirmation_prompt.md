# Confirmation pass: future-health-waitlist-validation-sweeps

You reviewed this study at 2026-12-08 15:01 NZDT (Claude Opus 5.5) and returned **fix first** with 12 findings
(`review/review.md`). The lab applied fixes as **D6** (`deviations.md`, 2026-12-08 15:21), commit 1ade142e. This is
the confirmation pass. State your model on the first line of `review/confirmation.md`.

What changed (check each against the files, not this summary):
- **Findings 1-2.** H1a is reported as uninformative; the computed "Refuted" stays visible as the mechanical outcome.
  H1 stays Refuted by the preregistered rule through H1b only, described as narrow. The lead's verdict tag will be
  **Inconclusive**. Title, verdict block, "In plain terms" (now 298 words) and "What this does and does not show"
  are rewritten. Your injection numbers are cited from `review/reviewer_checks/power_checks.json` and
  `v3_power.json`, which are now committed.
- **Finding 3.** The synthetic-noise mismatch (SD 0.07 against 0.37; 1.6% against 24.1%; the D1 un-netted share's
  bias +0.12 and coverage 0%) is stated in "Why D1 replaced the plan's detector", in the limits and in G4. A README
  lesson is added (`research-lab/README.md`, after "Compute a positive control on the same sample...").
- **Finding 4.** A three-row "Verdicts under each statistic" table; H1b's robustness now rests on S9 (citing your
  `raw_recall.json`).
- **Finding 5.** V3 standardised by stock size, recomputed by the lab in `code/d6_checks.py`
  (`results/tables/d6_checks.json`): 0.913 (0.825 to 1.011); "no more common".
- **Finding 6.** "FSA" in the title, the H2 block and the bullets; an exploratory elective line. The lab's elective
  totals leave "<5" rows out, so they differ slightly from yours (Canterbury 3,703 to 3,160, not 3,715 to 3,184);
  the direction is the same. H2 is stated to be uninformative about the detector's sensitivity.
- **Finding 7.** The national pattern is reworded ("In each of 2022-2026 the national long-waiter count fell into
  June", 10.8%, 8.6%, 4.0% from a March or April peak against 13.5% and 17.1%), with the vintage and Hawke's Bay
  caveats; D6 item 7 corrects D5. One correction to your note: the December-to-January rise was 629 to 8,206 over
  2016-2026 (1,827 in 2020, 629 in 2018); your 2,863 minimum holds only for 2022-2026.
- **Finding 8.** S5 with names normalised (68%, 76%, 91%, 99%), recomputed in `code/d6_checks.py` with an assertion
  that the as-is values equal `analysis.json`'s.
- **Findings 9-12.** D3's start time annotated (about 15:23, reconstructed); South Canterbury persistence caveat and
  the V2 district flags (Auckland, Hawke's Bay, South Canterbury, Tairawhiti); G3 invariant and the 56 zero-threshold
  cells relabelled in the report and `results/plausibility.md`; D5 and D6 in the deviations table; A interval
  conditional on F > 0.
- G5 re-run over the title, standfirst, verdict, plain terms, "Key results" and "What this does and does not show":
  101 rows, `--verify` passes. Please re-check the rows you relabelled (old rows 1, 56, 58, 63, 65, 82 and the "It
  shows" South Island bullet), whose sentences are now replaced.

Please answer, for each finding: resolved / partly / not, with a line of evidence; then any new problem the edits
introduced (check the new sentences' numbers against `d6_checks.json`, `analysis.json`, `explore_checks.json` and
your own outputs); then an overall call: **publish**, **publish with edits** (list them) or **fix first**. Write
your answer to `review/confirmation.md`. Do not edit any other file. Do not read `~/.config` or `~/gurobi.lic`.
