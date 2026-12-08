# Confirmation pass: blue-pacific-crw-bleaching-outlook-vs-persistence

You reviewed this study (started 2026-12-08 19:23 NZDT, paused by the usage limit, finished after 22:51; Claude Opus
5.5) and returned **publish with edits** with 10 findings (`review/review.md`). The lab applied the edits as **D7**
(`deviations.md`). This is the confirmation pass. State your model on the first line of `review/confirmation.md`.
Owner exemption: reviews run back to back tonight; the VM may be deleted at any time, so write a first version early.

What changed (check each against the files, not this summary):
- **Finding 4 (reference frame).** "Against these regional station records" added to the verdict bullet, plain terms
  and "It shows". The verdict bullet gives the centroid-cell figure (90% forecasts verified 75%). A new "does not
  show" bullet covers the baseline being trained on the verifying series and the dependence on the mapping. Lab
  check from `pairs.csv` (Hawai'i rows excluded): 0.670 / 0.746 / 0.597 for the 90th percentile / centroid / maximum.
- **Finding 5 (subsets).** Lead months 3 and 4 and Hawai'i carry their widened bounds (`summary.json` `hi_w` 0.314,
  0.320, 0.482). El Niño and 2023-25 are point estimates in the verdict bullets; plain terms say neither difference
  is clear from chance and that the deficits further ahead and at Hawai'i are not clear given the small samples.
- **Finding 6.** Plain terms: "We will also score this summer's forecasts, exactly as issued, once the results are
  in (about July 2027)."
- **Findings 2, 3, 7, 8, 9.** Limits now cover block length (your `rc2_out.json`), what CRW's probability means (the
  lower-bound argument, attributed to your check), cells on polygon edges (your `rc1_out.json`, `rc4_out.json`) and
  Nauru's fallback. The S9 bullet says it alone would just meet "Supported" but not after widening. RONI revisions
  are in the baseline-revision bullet.
- **Finding 10.** E2 labelled exploratory, post hoc; "in every probability bin up to 0.9; about right above it" in the
  Baseline-training limit (D7 item 6 corrects D6's list); the climatology mean 0.117 against 0.252 in the verdict;
  Nauru's fallback stated in Limits and `results/plausibility.md` (`coverage.json`, written by frozen code, is left
  as generated; D7 item 5).
- G5 regenerated over the same sections (101 rows; the rows you re-labelled were rewritten and newly labelled;
  `--verify` passes). G6 passes (15 claims). report.html rebuilt. A "## Review" section and D6/D7 bullets are added.
- Your `review/reviewer_checks/` files are force-added to git, so every number you quoted is kept.

Please answer, for each finding: resolved / partly / not, with a line of evidence; then any new problem the edits
introduced (check every new number against `summary.json`, `pairs.csv`, `exploratory.json`, the secondary summary
and your own outputs); then an overall call: **publish**, **publish with edits** (list them) or **fix first**. Write
your answer to `review/confirmation.md`. Do not edit any other file. Do not read `~/.config` or `~/gurobi.lic`; do
not write to /tmp.
