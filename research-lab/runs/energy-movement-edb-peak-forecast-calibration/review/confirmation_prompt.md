Confirmation pass for `energy-movement-edb-peak-forecast-calibration` (same reviewer, resumed if possible).

Your review (`review/review.md`) recommended "fix first", with 11 findings. The fixes are in **D5**
(`deviations.md`), in the commit that adds this file. They changed:
- `code/build_pairs.py` and `code/gates.py`: the 12c filter now accepts Powerco's two variant descriptions;
  `build_pairs.py` also flags fuzzy matches decided by a tied score (`fuzzy_tied`; matches unchanged);
- every output downstream, re-run: `results/tables/*` (analysis, coverage, explore checks, hand traces, report
  numbers, fuzzy-match list) and the figures; the prospective freeze was **re-sealed** (3,102 rows, new sha256 in
  `prospective_seal.json`). The first-version outputs are kept in `results/v1_before_D5/`;
- `code/review_checks.py` (new) -> `results/tables/review_checks.json`: H3 leave-one-out, the utilisation re-read, tied
  fuzzy matches, repeated realised peaks, the denominator, base-year peaks. These are the study's own computations;
  your figures are used only where attributed to you (the 33/335 fuzzy audit and its H3 0.0512);
- `code/figures.py` captions and `results/figures/*.txt`; `results/plausibility.md` (G3);
- `report.md`, `report.html`, `review/overclaim_check.md` (117 rows; G5 passes).

Please check, economically:
1. Is each of your 11 findings resolved, partly resolved or not resolved? Quote the new wording where it matters.
2. Does every new or changed number in `report.md` match `results/tables/analysis.json`, `report_numbers.json`,
   `explore_checks.json` or `review_checks.json`? This covers H1 (n 258), Table 2 and Table 2b, the S5 and S6 notes,
   Table 3 (E4 and the E7 rows, including the 2024 row), the base-year sums and the freeze's row count and hash.
   Where my numbers differ from yours (repeats 591 against your 574; tied-fuzzy flag 25 rows against your 33 judged
   wrong; 443 upgraded pairs against your 450), say whether the difference matters.
3. Is the re-sealed freeze sound: does `prospective_frozen.csv` now include Powerco's 2024 plan, does its hash match
   `prospective_seal.json`, and is nothing else in it changed apart from the added rows?
4. Did the edits introduce any new overclaim or error? Pay attention to the title, the H2 and H3 verdict bullets,
   "In plain terms" (297 words; it must stay at 300 or fewer), Table 2b and the new "What this does and does not show"
   bullets.
5. Is the reviewer model recorded correctly in the report's Gates section?

Write `review/confirmation.md`. Its first line must be:
Reviewer: Claude Opus 5.5 (claude-opus-5-5), same reviewer resumed for the confirmation pass, <NZ date and time>.
(If you are a fresh agent rather than the resumed reviewer, say "fresh agent for the confirmation pass" instead.)

Then give a recommendation (publish / publish with edits / fix first), followed by a short list of anything left.
The same ground rules as before apply: read-only except `review/`, no credentials, `python3 -I`, no commits.
