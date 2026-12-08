Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: `ancestral-maori-placename-orthography-propagation` (D10, commit 2167f3b7)

The same reviewer as `review/review.md`, run as a fresh agent on 2026-12-08 from 23:22 NZDT. I checked the files
themselves, not the prompt's summary. I compared every new number with `results/tables/d10_sensitivity.json`,
`summary.json` and my own outputs in `review/reviewer_checks/`. One new check is in
`review/reviewer_checks/confirm_checks.txt` (counts only).

## Overall call: publish with edits

The D10 fixes are faithful, and every new number agrees with `d10_sensitivity.json` and with my outputs. Bootstrap
bounds differ only in the third decimal, because the draws differ: theirs 0.474 to 0.579 against my 0.472 to 0.583.
Two things remain before publication:

1. **The verdict tag should be Inconclusive** (section 3).
2. **One factual slip:** the 3 "stream names" in the big changeset are waterfalls (section 2, item A).

## 1. Status of each finding

| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | 46 late-mapped names outside the denominator | **Resolved** | See note (a) below |
| 2 | Kaplan-Meier risk set narrower than planned | **Resolved** | See note (b) below |
| 3 | What the interval means; stream share | **Resolved** | See note (c) below |
| 4 | E2 "45 of 325" | **Resolved** | Now "Among the other 174 names, 45 (26%) were exact at day 180, 17 of them already before their notice", which matches checks3.json |
| 5 | "name and place only" | **Resolved** | Now "at least one element matched by name and place: 14 of 134 ... (only 5 names were matched by name and place alone)" |
| 6 | Stream-adoption wording | **Resolved, except item B below** | 163 of 171 after day 180 and 172 of 276 unmacronised against 34 unnamed, attributed to the reviewer; "102 changesets" is gone. The water-flow label is item B |
| 7 | Karamū false match | **Resolved** | It is in Limits, with "no statistic changes" |
| 8 | S4 and S5 missing; D8 misstated | **Resolved** | "What was asked" lists both as not done (D10); D10 item 4 corrects D8 |
| 9 | Gates | **Mostly resolved** | See note (d) below |
| 10 | GeoNames "coverage" | **Resolved** | Now "not a lag (for example 3 of 316 names gazetted in 2019 are exact; reviewer's count)" |
| 11 | Housekeeping | **Resolved** | The D1 row is corrected and D9 and D10 are added. A "## Review" section has been added; its confirmation line still reads "pending" and needs updating at publication. G6 passes (9 claims). The `report.html` title and description are this study's own |

**(a) Finding 1, the 46 late-mapped names.**
- **Text.** The fix appears in:
  - the title ("Of names already on the map ... a fragile result");
  - the verdict line ("Refuted by the preregistered rule, but fragile");
  - the "Fragile (D10)" bullet, which gives 52.8% (196 of 371; 47.4% to 57.9%) and matches `d10_sensitivity.json` A (0.5283, 0.4742 to 0.5794);
  - "In plain terms" ("about 53%, too close to half to call");
  - a new S2 sentence explaining the denominator;
  - "It shows" and Limits.
- **Coverage.** `coverage.json` now has `h1_denominator_R` (325 of 371; 46 dropped), and `tools/coverage.py` reads it.

**(b) Finding 2, the Kaplan-Meier risk set.**
- "Agrees" is gone.
- "What was asked" and the S2 bullets now give 50.6% (179 of 354; 45.0% to 56.0%), which matches KM_plan (0.5056, 0.4497 to 0.5599). I get the same 179 of 354 independently in `km_ci.json`.
- The 57.3% is labelled "the risk set the code used".
- `d10_sensitivity.py` counts adoption as exact at day 180, and I counted it as first exact by day 180. Both give 179 of 354, so no adopted name had lost the exact form by day 180.

**(c) Finding 3, the interval.** The new sentence under the verdict states what the interval does not capture: one changeset, and the water-flow share (7.5% against 96.9%). Both figures match `d10_sensitivity.json` water_flow_split (10 of 133 against 186 of 192).

**(d) Finding 9, the gates.**
- G1: the bound "P180 at least 186 of 325, 0.572" is now in Limits.
- G2: two new stages, element histories 1,795 of 1,795 and the denominator stage.
- G7: the rule-compliance caveat, bounded by 365 of 371, is in Limits.
- G5: regenerated with the Results subsections, 128 rows; `--verify` passes.
- Remaining problem: G5 rows 45 and 115 label "3 stream names" Supported, and they are wrong (item A).

## 2. New problems introduced or exposed by the edits

**A. The largest changeset changed no stream names (minor, but a factual error).**
- `confirm_checks.txt` shows that the 3 water-flow names adopted in the 2025-11-16 changeset are all **waterfalls**.
- The report still says "It included only 3 stream names" ("In plain terms") and "It changed 3 stream names" (E2).
- My first review repeated this under "checks that passed": I grouped by water-flow, so the error is partly mine.
- **Fix:** "It changed no stream names (3 waterfalls)", in both places. Re-label G5 rows 45 and 115.

**B. "Stream names" still means water-flow names in several places (minor).** D10 discloses that the water-flow group is 130 streams and 3 waterfalls, and the "Streams lagged" bullet says so. Elsewhere the counts are still called streams:

| Where | Report says | Streams only |
|---|---|---|
| "In plain terms" | "about 1 in 13 stream names was right at 180 days" | 7 of 130, about 1 in 19 |
| Verdict bullet | "173 of 178 matched stream names were exact" | 170 of 175 |
| E3 | 2 of 132, 6, 10 and 173 of 178 | 2 of 129, 3, 7 and 170 of 175 |

The Figure 2 legend also says "streams". No conclusion changes. **Fix:** say "stream and waterfall names" in these places, or use the stream-only counts. All counts are in `confirm_checks.txt`.

**C. "Most were first drawn in May to August 2026" goes slightly beyond the evidence (optional).**
- The data show when the elements were created: 232 of 236 in May to August, with the official name.
- That a stream was *first* drawn then was shown for one changeset only.
- **Fix:** "most of their map elements were created in May to August 2026, already with the official name".

None of the edits introduced a wrong number. Every other new figure matches `d10_sensitivity.json`, `summary.json` or my outputs:
- 196/371, 196/376 and 179/354, with the plan's KM bounds;
- 46 names, of which 45 are Stream and 1 a Scientific Reserve;
- 172/300;
- 45 of 174;
- 5 names matched by name and place alone;
- 163 of 171;
- 172 of 276 and 34;
- 3 of 316;
- 0.572.

## 3. The verdict tag: I disagree with Refuted; it should be **Inconclusive**

AGENTS.md (section 3, item 3) judges `verdict_tag` against the lead's own hypothesis. The lead's hypothesis says:

> "fewer than 50% of the matched OpenStreetMap features carry the exact official macronised form in their name tag
> 180 days after gazettal (Kaplan-Meier estimate of adoption by day 180, hypothesis rejected if the lower 95% bound
> is at or above 50%)"

Both readings that follow this wording fail to reject:

| Reading of the lead's wording | Result | Verdict |
|---|---|---|
| The lead's estimator, with the plan's own risk set | 50.6% (45.0 to 56.0%) | Inconclusive |
| "Matched features" as the lead matches them (on the current extract, so the 46 late names are included) | 52.8% (47.4 to 57.9%) | Inconclusive |

Two choices give Refuted:
- the plan's conditional denominator, which counts only names already on the map at day 180;
- the code's narrower risk set, which departs from the plan.

The lab has a precedent. The waitlist study was published "Inconclusive for the lead" while its H1 was Refuted by the rule through a narrow route (AGENTS.md section 7).

**Recommended values:**
- `verdict_tag`: **Inconclusive**.
- `verdict_note`: "Refuted by the preregistered rule among names already on the map at day 180 (60.3%, 54.9 to 65.5%), but Inconclusive on the lead's wording: counting 46 names not yet drawn, 52.8% (47.4 to 57.9%); Kaplan-Meier as planned, 50.6% (45.0 to 56.0%)."
- Verdict line: add "(Inconclusive on the lead's own wording)". The title can stay as it is.

## 4. Edits required before publication

1. Set `verdict_tag` to Inconclusive, with the verdict note above, and add the matching phrase to the verdict line.
2. Make the waterfall correction (item A) in "In plain terms" and E2, and re-label G5 rows 45 and 115.
3. Label the water-flow counts as "streams and waterfalls", or use the stream-only counts (item B).
4. Optional: the wording change in item C.
5. Update the report's "Confirmation pass" line, then rebuild `report.html`.
