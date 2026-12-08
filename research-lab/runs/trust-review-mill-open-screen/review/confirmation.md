Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Confirmation pass: trust-review-mill-open-screen

2026-12-08, started 19:19 NZDT. Same reviewer (a fresh context; the first review is in `review/review.md`). Checked
against commit 59f4e29a: `report.md`, `deviations.md` D12, `code/d12_reclassify.py`,
`results/tables/d12_reclassify.json`, `results/plausibility.md`, `review/overclaim_check.md`, the ledger, and my own
outputs in `review/reviewer_checks/`.

## Overall call: publish with edits

Four small text fixes are listed at the end. None touches a number or the verdict, so no further review is needed;
the lab can check them itself.

## Findings from the review

1. **Event composition: resolved.**
   - `d12_reclassify.json` matches my figures to the reported precision:
     - composition 1 / 4 / 2;
     - 72 process-manipulation notices;
     - A: 3.45 (1.56 to 7.63), 6 of 99 events, exact RR 4.87 (1.97 to 10.13);
     - B: 2.26 (0.56 to 9.08), 2 of 66 events, exact RR 2.68 (0.45 to 8.85).
   - The text rule `PM` in `code/d12_reclassify.py` is applied to all 198 first retractions, not chosen by exposure.
   - The title, standfirst, verdict block, plain terms, key numbers, the D12-A/B table rows and the first
     "does not show" bullet now describe the events correctly.
   - "Nothing to do with peer review (for example, unreliable results)" is gone.
   - Ledger A15 states the right condition: a notice under that heading need not involve peer review in a given case.
2. **Reproduction: no change needed.** h1.json is unchanged (HR 3.787, 1.82 to 7.90).
3. **Fragility: resolved.** Leave-one-out 3.22 to 3.28 (Supported in 7 of 7) and leave-two-out 2.68 to 2.75
   (Inconclusive in 21 of 21) match `leave_two_out.py` and `cox_refit.json`. The nested-threshold sentence is
   correct: at 0.60 the exposed set is a subset of the 0.50 set, and at 0.40 a superset.
4. **Weighted precision: resolved.** 0.766 (0.694 to 0.837), from band counts 924 / 264 / 187, equals
   `weighted_precision.json`. 0.653 is kept and labelled as the sample share. The plain-terms fractions are fixed.
5. **The 21 template pairs: resolved.** They are described as journal-side template on full texts, attributed to
   the reviewer's check. The 0.90-1.00 sentence has been added.
6. **Wellcome Open Research: resolved.** "136 of its 148 flagged pairs" matches my count of 136 same-signer pairs
   and 12 others within that venue. The report and `plausibility.md` give the self-reuse explanation and make no
   venue claim.
7. **Minor checks: partly resolved.**
   - The SHA-guard wording is corrected in G1 and `plausibility.md`. But "Order of work" (report line 103) still
     says "the linkage script refuses to run on any other table". Edit 1 below.
   - The new recall-check sentence says the check "tests exact copies only". That is wrong: the planted copies have
     0-40% of 20-word chunks deleted, reordered or replaced (`code/recall_check.py`). Edit 2 below.
8. **Comparatives and wording: resolved.** "Stricter" is gone from the report and `plausibility.md`; the Labbé
   comparison now names how the measures differ. The text says "clusters link more than one article". A1 is marked
   as read from the abstract.
9. **Gates: partly resolved.**
   - `attribution.py check` passes with 15 claims, and `overclaim_check.py --verify` passes with 58 rows. The
     relabelled sentences were rewritten, and their new labels are fair, with one exception: G5 row 23 marks the
     plain-terms sentence "The flags behind the 7 retractions were all genuine reuse" as Exploratory-labelled, but
     the sentence no longer says so. The draft had "In a check added after the result". Edit 3 below.
   - The report's Gates section still says "G6 ... 14 claims" (line 258), but the ledger now has 15. Edit 4 below.

## New problems introduced by the edits

Every new number was checked against `d12_reclassify.json`, `h1.json`, `validation.json` and my outputs. All
match. The text problems are edits 2 to 4 below.

- **Deviations section (minor; optional).** The opening sentence (report line 227) still says "D10 and D11 came after
  the H1 result". D12 should be added.
- **Title (optional).** The title still says "retracted 3.8 times as often" without the outcome's qualifier. The
  standfirst carries it, so this is acceptable. "Retracted for reasons not recorded as peer review 3.8 times as
  often" would be exact.
- **Confidentiality.**
  - The commit adds no DOI.
  - No file under `data/` or `data/review_notes/` is tracked.
  - The `review/reviewer_checks/` files that were committed (that folder is git-ignored, so they were force-added)
    hold aggregates and validation row tokens only.

## Edits before publishing

1. Report line 103: replace "the linkage script refuses to run on any other table" with "the linkage script checks
   the table against the hash given on its command line (D7's value; `linkage.json`)".
2. Detection paragraph: replace "it tests exact copies only, not paraphrase or reuse families larger than the cap"
   with "it plants copies with up to 40% of chunks deleted, reordered or replaced; it does not test paraphrase or
   reuse families larger than the cap".
3. Plain terms: restore the exploratory label, for example "In a check added after the result, the flags behind the
   7 retractions were all genuine reuse".
4. Gates G6: change "14 claims" to "15 claims"; optionally add D12 to the Deviations opening sentence.

The verdict_note planned for `leads.json` is accurate as written.
