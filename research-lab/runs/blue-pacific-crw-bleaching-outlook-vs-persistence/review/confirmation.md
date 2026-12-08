Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: `blue-pacific-crw-bleaching-outlook-vs-persistence`

Written 2026-12-08, 23:02-23:10 NZDT, by the reviewer of `review/review.md`. I checked the edits against commit
8affbb79 (D7), against `report.md` and `report.html`, and against the tables. Every number I checked is in
`review/reviewer_checks/rc10_confirmation_checks.txt`, recomputed from `pairs.csv`, `summary.json`, `exploratory.json`
and the secondary summary, or it is in my earlier `rc*_out.json` files.

## Overall call: **publish with edits** (one sentence; no further review needed)

All 10 findings are resolved except finding 5, which is mostly resolved; it needs one plain-terms sentence corrected
(below). Every new number checks. H1 stays Inconclusive, and no verdict tag changes. G5 `--verify` passes (101 rows),
and G6 passes (15 claims).

**Edit to make before publishing:**
- **Plain terms, G5 row 57.** It says the outlook "averaged worse further ahead and around Hawai'i, but not clearly
  so, given how small those samples are." The lead-month comparisons are not small samples: they use all 380 issues
  (378 for lead month 4) and 12,389 pairs (12,259 for lead month 4). They are unclear because the widened intervals
  cross zero (+0.31, +0.32; Hawai'i +0.48).
  - Suggested wording: "...but not clearly so once the known uncertainty in these estimates is allowed for."
  - Re-label row 57 as Partially supported until it is changed. Its backing (the widened bounds) does not support the
    stated reason.

**Optional:**
- **`results/plausibility.md`.** The D7 note about Nauru and `coverage.json` was written into section 1. That section
  is stamped "written ... before the primary run", so editing it blurs the line between before and after the run.
  The note is labelled "D7", so this is cosmetic. Moving it to section 2 or a footnote keeps the pre-run table as
  committed.
- **Limits, "What CRW's probability means".** "The one met by that share of ensemble members" would be more exact as
  "met or exceeded by at least that share", which is Liu et al.'s wording.

## Finding by finding

| # | Status | Evidence |
|---|---|---|
| 1 (reproduction) | Resolved (recorded) | The new "## Review" section states the reproduction (12,009 of 12,009; 396 of 396; BSS −0.1812) and the freeze check. |
| 2 (block length) | Resolved | Limits, "Interval coverage", gives blocks of 13: −0.530 to +0.081, plus 26, 104 and the year bootstrap. These match `rc2_out.json` `boot`. |
| 3 (meaning of CRW's probability) | Resolved | New Limits bullet: the composite is the highest weekly layer (my check, 396 issues), floored, so P_O is a lower bound. It sits in Limits, not in Data and method; that is acceptable. One wording nit is listed as optional above. |
| 4 (reference frame) | Resolved | "Against these regional station records" now appears in the verdict bullet, plain terms and "It shows". The new "does not show" bullet covers the home-ground advantage and the centroid mapping (75% against 67%). Recomputed 90%-bin verification: 0.670, 0.746 and 0.597 for the 90th percentile, centroid and maximum mappings. The rewritten G5 rows 20, 22, 52, 62 and 80 are now fairly labelled Supported. |
| 5 (subsets and lead time) | Mostly resolved | The verdict bullets now carry the widened bounds: lead months 3 and 4 have upper bounds −0.023 and −0.018, widened 0.314 and 0.320; Hawai'i is widened to 0.482, all as in `summary.json`. El Niño is now "its point estimate was better". Plain-terms row 56 ("neither difference is clear from chance") is fine. Row 57 gives the wrong reason; see the edit above. |
| 6 ("frozen now") | Resolved | Plain terms now read "We will also score this summer's forecasts, exactly as issued, ...". "Frozen now" no longer appears before the Deviations section. The 14-day `date_issued` rule backs "as issued". |
| 7 (cells on polygon edges) | Resolved | New Limits bullet: 24 of 35 stations, about 5% of P_O values, BSS −0.181 to −0.182 (`rc1_out.json`, `rc4_out.json`; 668 of 12,009 values is 5.6%). |
| 8 (S9 near the "Supported" rule) | Resolved | The S9 bullet gives the upper bound +0.041 and the widened +0.244; the secondary `summary.json` has 0.041 and 0.244. |
| 9 (RONI revisions) | Resolved | The "does not show ... operationally" bullet now names RONI. |
| 10 (small items) | Resolved | E2 is labelled "exploratory, post hoc" (−0.073, as in `exploratory.json`). The baseline-bins statement is right: in 11 bins the 0.9 bin has mean 0.904 and verified 0.922, the 1.0 bin 0.974 and 0.966; in decile bins the top bin has mean 0.951 and verified 0.962, matching D7 item 6. The climatology mean is 0.1167 against an event rate of 0.2522 ("0.117 against 0.252"). Nauru falls back to the nearest cell in all 380 kept pairs (`fallback` = 1, 1 cell), now stated in Limits and plausibility.md. `coverage.json` is left as the frozen code wrote it, with the error explained (D7 item 5); that is acceptable. |

## New problems introduced by the edits
- The row-57 reason, and the plausibility.md placement, both above. I found nothing else.
- Every other new number matches its source:
  - centroid 75% (0.746);
  - widened bounds +0.31, +0.32 and +0.48;
  - lead upper bounds −0.02;
  - S9 +0.041 and +0.244;
  - blocks of 13: −0.530 to +0.081;
  - BSS −0.181 to −0.182;
  - climatology 0.117;
  - E2 −0.073.
- `report.html` was rebuilt from the new text: it contains "exactly as issued", "regional station records", "Cells on
  polygon edges" and "Confirmation pass". Its meta description is this study's own.
- "In plain terms" has 298 words, inside the 150-300 limit but at its edge. The correction to row 57 should not
  lengthen it.
- The "## Review" section says "Confirmation pass ...: pending". Update it to this pass's outcome at publication.
