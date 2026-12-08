# Confirmation pass: trust-review-mill-open-screen

You reviewed this study at 2026-12-08 18:55 NZDT (Claude Opus 5.5) and returned **publish with edits (required)**
with 9 findings (`review/review.md`). The lab applied fixes as **D12** (`deviations.md`). This is the confirmation
pass. State your model on the first line of `review/confirmation.md`. Owner exemption: reviews run back to back
tonight; the VM may be deleted as early as midnight NZDT, so write a first version early.

What changed (check each against the files, not this summary):
- **Finding 1 (event composition).** The lab wrote `code/d12_reclassify.py` (uses h1.py's `cox()` and `exact_rr()`;
  text rules applied to the first-retraction notice of all 198 retracted cohort articles) ->
  `results/tables/d12_reclassify.json`. Its counts: exposed events 1 names peer review, 4 process manipulation only,
  2 neither; 72 of 198 notices cite process manipulation; A 3.45 (1.56 to 7.63), 6 exposed, Supported; B 2.26 (0.56
  to 9.08), 2 exposed, Inconclusive; exact RR A 4.87, B 2.68. These match your figures. New text: title, standfirst,
  verdict block (three cautions), plain terms, the key-numbers bullets, two H1-table rows (D12-A, D12-B) and a new
  first bullet under "does not show". "Nothing to do with peer review (for example, unreliable results)" is gone.
  The PLOS policy is ledger A15 (fetched 2026-12-08; quote in `data/attribution_quotes/A15.txt`). Lab check: all 7
  events have a flagging partner published before the retraction.
- **Finding 3.** Leave-one-out (Supported 7 of 7, HR 3.22 to 3.28) and leave-two-out (Inconclusive 21 of 21, 2.68
  to 2.75) are in the verdict block and key numbers; the nested-threshold sentence is added.
- **Finding 4.** Weighted precision 0.766 (normal CI 0.694 to 0.837) from validation.json band precisions and lab
  counts of flagged pairs per band (924, 264, 187); 0.653 kept as the sample share. Plain terms: "about three in
  four" (standfirst) and "about a quarter" (plain terms, does-not-show).
- **Finding 5.** The 19 no-overlap pairs and 2 heading-only pairs are now described as journal-side template on full
  texts, attributed to your check; one sentence on the 0.90-1.00 band.
- **Finding 6.** Wellcome: 136 of 148 flagged pairs are same-signed-reviewer reuse (lab count from `pairs.tsv` and
  `clean_meta.tsv`); in the report and `plausibility.md`.
- **Findings 7-8.** Recall check called nearly trivial; "stricter" removed in the report and `plausibility.md`
  (measures not ordered: all rounds against round 1); "clusters link more than one article"; A1 marked as read from
  the abstract; the SHA guard described as checking the command-line hash (report G1 and `plausibility.md`).
- **Finding 9 (G5).** Regenerated with the two extra sections: 58 rows, `--verify` passes; your relabelled rows were
  rewritten, so check the new wording's labels. G6 passes (15 claims). report.html rebuilt. A "## Review" section is
  added.
- **Verdict tag** stays Supported (per your recommendation), with this verdict_note planned for leads.json:
  "Supported by the preregistered rule on 7 events, but fragile: 5 of the 7 retractions cite publication-process
  manipulation or peer-review integrity; without those, Inconclusive."

Please answer, for each finding: resolved / partly / not, with a line of evidence; then any new problem the edits
introduced (check every new number against `d12_reclassify.json`, `h1.json`, `validation.json` and your own
outputs); then an overall call: **publish**, **publish with edits** (list them) or **fix first**. Write your answer
to `review/confirmation.md`. Do not edit any other file. Never write a DOI, reviewer name or report text into any
committed file. Do not read `~/.config` or `~/gurobi.lic`; do not write to /tmp.
