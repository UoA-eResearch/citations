# Independent review: NZ device recall reliance lag

Reviewer: fresh Fable 5.2 agent, 2026-12-07 (NZDT). Scripts: `review/reviewer_checks/rc1_lags.py` to `rc6_s5.py`
(own code; the run's functions were not reused except the frozen H3 regex constants and `firm_core` for S5, both
marked in the scripts). Nothing was installed, downloaded or unpickled, and the local LLM was not called.

## Verdict: publish with edits

The preregistered statistics reproduce exactly, the order of work is as claimed, and each verdict follows its
preregistered rule. The edits are to interpretation. The report's reading of the bias ("nothing suggests the 7-day
median is understated", "rule links are a different subset") is wrong in two places, the headline hides a split that
a reader needs (finding 1), and S4, S5 and the recall interval are stated more firmly than the data allow. No
finding changes H1, H2 or H3 under its written rule.

## What was verified (no action needed)

- **Order of work.** plan 9e6c3278 (12:09) → freeze bc12be13 (12:40) → G3 ranges cd951f90 (12:41) → primary run
  and sample 5c0a0f9c (13:46; `candidates.jsonl` 13:45:45) → G7 81edb50e (13:51:18) → `analysis.json` 13:52:20.
  After the freeze, `analyse.py` changed once (5c0a0f9c, one added output field `km_cumulative_full`, before any
  lag). `hand_trace.py`, `tiles.py`, `figures.py`, `build_report_html.py` are post-freeze helpers; none computes a
  confirmatory statistic. The working tree matches HEAD.
- **Parsing.** All 4,515 NZ dates re-derived from the detail HTML with my own regex (0 mismatches), and all equal
  the date on the separate list page. All 8,729 TGA rows re-read from the 173 Excel files: 0 mismatches, exactly
  10 non-ID footer rows per file, most rows in a month 84 (no sign of an export cap), every row "Medical Device".
  FDA: 59,937 records, 22,809 events, 0 date mismatches; no event has more than one `event_date_initiated`.
- **Matcher.** Over all 221,836 candidates: 0 duplicate pairs, 0 outside ±365 days, 0 outside the primary window,
  0 decisions differing from the D1 rule recomputed from stored P/I/T, 0 link flags differing from "rule, or band
  and SAME in both orders". Band 15,236, order disagreement 1,466, no LLM errors, cap not hit. P recomputed with
  rapidfuzz for 3,000 random pairs: 0 mismatches. T cannot be re-derived without the pickle (not checked).
- **H1, H2, lags.** From `links.jsonl` and parsed dates: n 2,591, median 7, 17.10% over 90 days, NZ first 17.2%,
  same day 7.1%, IQR 1 to 36, range −343 to 365; 0 of 2,591 rows differ from `lags_primary.csv`. H2 2,591/2,994 =
  86.5%. My cluster bootstrap (cruder first-token clusters, other seed): median 6 to 10, share 14.0% to 19.5%, H2
  82.9% to 89.1%. S1, S6 rule-only reproduce.
- **G7 arithmetic.** Strata populations recounted from `candidates.jsonl`; key strata and link flags match (0
  mismatches); SAME counts 77/80, 56/80, 2/80, 0/80, 0/80; precision 0.8375, recall 0.9380; my stratified
  bootstrap gives precision 0.783 to 0.891.
- **G7 labellers are real.** Session logs show four labeller agents and one adjudicator, each reading its chunk
  files and writing labels by hand (no scoring script, no access to the key); items carry only `id`, `record_a`,
  `record_b`; A and B orders differ and sides differ on 213 of 400 items. I read 17 items against their labels
  (both misses, 5 false LLM links, 6 true LLM links, 4 below-band, 3 adjudicated): none looked mislabelled, though
  one adjudicated SAME (two different reprocessor models, same warning) is generous.
- **Gates.** `attribution.py check` passes (8 claims); A2, A3, A4 checked against the saved source excerpts and
  match, including A3's stated inference. `overclaim_check.py --verify` passes (35 rows). `coverage.py` passes with
  no fallback. Three hand traces present. Report meta description is this study's own. "In plain terms" is 281
  words.

## Findings

### 1. Major — the 7-day median is a mixture of two very different groups, and the report's "not understated" reading does not hold

Evidence (`rc5_bounds.py`; CIs are from my own cluster bootstrap with cruder first-token firm clusters, which gives
6 to 10 for H1 where the run's gives 6 to 11):

| Subset of linked NZ actions | n | Median lag (95% CI) |
|---|---|---|
| All (H1) | 2,591 | 7 (6 to 10) |
| Linked to both TGA and FDA | 1,567 | **14 (10 to 18)** |
| Linked to TGA only | 826 | 1 (0 to 1) |
| Linked to FDA only | 198 | 11.5 (8 to 14) |
| Both regulators, LLM links more than 90 days from the NZ date dropped | 1,435 | 10 (8 to 13) |
| Rule links to both regulators, rule links only | 649 | 10 (7 to 13) |

- Where both overseas counterparts were found (60% of linked actions) the as-run median is 14 days, exactly H1's
  threshold; FDA was the earlier of the two in 1,191 of 1,567. The headline 7 comes from mixing these with 826
  actions matched to Australia alone (median 1).
- Whether those 826 truly have no US recall, or have one the matcher missed, is unknown. Any missed earlier FDA link
  understates the lag. So "nothing here suggests the 7-day median is understated" is not supportable; the report's
  own S1 (FDA alone: 11, CI 8 to 15) already points the same way.
- The verdict still follows the rule (the preregistered statistic is the pooled median, CI upper bound 11 < 14), and
  after removing the doubtful long-gap LLM links the both-regulator median is 10 (8 to 13), still under 14. But the
  margin is thin in that group, and the plain-language claim "New Zealand does not, typically, hear about device
  recalls weeks late" is too broad.

Fix:
- Add the split (both / TGA only / FDA only) to Key results as a post-result exploratory row set (new D-entry).
- Rewrite the fourth "What that means" bullet: false links bias the median up; missed FDA links and the ±365-day
  truncation bias it down; the net direction is not known.
- In "In plain terms" and the verdict bullet, say that when a US recall is also matched, the NZ action starts a
  median of about two weeks after the first overseas one (about 10 days once doubtful long-gap matches are removed).
- State in `verdict_note` that H1 is Refuted on the pooled median and is sensitive to which regulators are linked.

### 2. Major — "rule links are a different subset, not a corrected estimate" is wrong

Evidence (`rc1_lags.py`): on the *same* 1,974 actions that have a rule link, the median is 3 with rule links only
and 7 with all links. In 574 of those actions an LLM link sets the earliest date. Of the 443 lags over 90 days, 316
are set by an LLM link, and D4 found such long-gap links right only about half the time. So the 3-versus-7 gap is
produced by LLM links on the same actions, not by subset selection.

Related checks the brief asked for:
- LLM-only false links do not pull the median down: excluding the 617 LLM-only actions leaves the median at 7 (CI 6
  to 10); the LLM-only median is 8 and 23.2% of them are negative.
- Extreme bounds: all 617 LLM-only lags set to +365 gives 17, to −365 gives 3, so extremes do not protect the
  verdict; the realistic corrections do (dropping LLM links beyond ±90 days: 6, CI 5 to 7; dropping all links
  beyond ±90 days: 5, CI 4 to 6).

Fix: replace the bullet. Say that on the same actions rule links alone give 3 and all links give 7; the true
"earliest linked" median for these actions lies between, because rule-only drops true earlier LLM links and
all-links includes false ones.

### 3. Medium — the recall interval is not a valid interval, and the recall-adjusted H2 leans on it

Evidence: recall 0.938 (0.855 to 1.000) comes from a bootstrap in which the two below-band strata (203,633 pairs,
0 SAME in 160 sampled) contribute zero variance. One SAME in the 80 sampled from s4 would have meant about 1,290
missed pairs; at a true rate of 1 in 160 in s4 alone, recall is 0.83; at the 95% upper bound for 0 of 80 (3.7%)
across both strata it is 0.37 (`rc1_lags.py`). The pilot's "0 of 400 below-band pairs SAME by the LLM" is supporting
evidence, but it is not a label.

Fix: report recall as "0.938 if the below-band strata hold no true matches; the sample cannot exclude recall well
below 0.85", drop the upper-tail-only interval or replace it with a one-sided bound, and caveat the 92.3%
recall-adjusted H2 the same way. This also strengthens finding 1 (missed links are less well bounded than stated).

### 4. Medium — S4 and S5 are not "upper bounds", and both halve under rule links

Evidence (`rc4_h3_s4_s5.py`, `rc6_s5.py`):
- S4: 638 of 959 (66.5%) with all links, but 323 of 959 (33.7%) with rule links only. 38 of the 638 are counted on
  an NZ action more than 180 days *before* the FDA event (625 if the NZ date must lie within ±180 days).
- S5: 208 of 423 (49.2%) without an NZ action with all links, 294 of 423 (69.5%) counting rule links only.
- False links push both gaps *down*; misses and loose denominators push them *up*. Neither figure bounds anything
  from one side. The report names misses but not false links.

Fix: give both figures for each (all links and rule links only) as a range, remove "upper bound" from S4/S5 and
from "What this does not show", and say the S4 share counts NZ actions that started up to a year before the FDA
event.

### 5. Medium — S5's "brand" match is mostly a firm-name match, and H4 inherits it

Evidence (`rc6_s5.py`): Pharmac's `BrandName` column often holds the supplier's own name. The shortest matching
brand is a single word for 340 of the 423 matched recalls, and the commonest are firm names: medtronic 56, baxter
24, olympus 21, ge healthcare 18, bd 18, drager 14, abbott 10, stryker 9, boston scientific 8. `token_set_ratio`
returns 100 whenever the brand's words all occur in the product text, so for these the test reduces to "a Pharmac
supplier's recall that mentions the firm's name". "Brand-name matching is loose" understates this.

Fix: say so in S5. For H4 (frozen, unscored), log a D-entry now, before any 2027 data exist, adding a declared
sensitivity that excludes brands equal to the supplier's firm core or a generic single word; the preregistered H4
statistic stays primary.

### 6. Low — G1 claims in the plan and report are stronger than the implementation

Evidence (`rc3_matcher.py` and an item scan):
- Plan section 4 says IDs and years are removed from LLM and labeller inputs. Nothing strips them from the text
  fields. 297 of 15,236 band prompts contain a TGA "RC-YYYY-RN" reference inside notice text (71 of 2,697 LLM
  links), and 140 band pairs carry an explicit date on both sides. Of the 400 labeller items, 10 contain an RC
  reference and 102 a four-digit year.
- The labeller brief says the country of each record is not available, but the layout shows it ("Codes:" is FDA,
  "affected:" is NZ, "ARTG" is TGA).
- The effect on results is small (under 3% of LLM links), and a date inside a notice is legitimate identity
  evidence. The dedicated ID and date fields were kept out, as claimed.

Fix: change the report's G1 line to "no date or ID fields; notice text was passed unedited and sometimes mentions
dates or TGA reference numbers (about 2% of band pairs)". Note the unimplemented stripping as a deviation.

### 7. Low — H3 is Refuted as planned but not robust to how implants are identified

Evidence (`rc4_h3_s4_s5.py`): as coded, difference 1 (−3 to 5), reproduced. `ivd()` searches NZ brand and model
only, while the plan says "NZ text" (`nz_text()` is defined and unused); adding the issue text changes nothing (996
actions, difference 1, −3 to 4). But the implant group takes 150 of its 249 members from the text of linked
overseas records, including false links; with NZ brand and model only (99 implants) the difference is 2 (−1 to 8),
which would be Inconclusive. Software-related actions alone have a median of 11 against 7 for implants.

Fix: keep the verdict (the coded rule matches the plan for implants) and add one sentence with the NZ-text-only
sensitivity and the software-only median; note the `ivd()` scope in deviations.

### 8. Low — D1's pilot numbers are not those of the frozen pilot run

Evidence: D1 quotes 1,291 outright pairs, 5,209 band pairs and 1,049 linked pilot actions; the frozen run
(`matcher_run_pilot.json`, 12:51, after the freeze commit) has 1,288, 5,268 and 1,053. The tuning figures come from
a slightly earlier build. It does not touch a primary statistic.

Fix: one line in deviations saying which build D1's figures come from.

### 9. Low — precision gate and G7 pace, both already half-disclosed

- The gate passes on the point estimate (0.838); my bootstrap puts about 8% of resamples below 0.80, and labeller B
  alone gives 0.818. The report says the CI reaches below 0.80; add the labeller-B figure beside it.
- Each labeller agent judged 200 pairs in about 2.5 to 3 minutes, and the 22-item error audit was written within
  about a minute of the metrics. The labels I read were sound, but 99.25% agreement between two instances of one
  model at that pace is weak evidence of independent confirmation. D3 says this; the report's G7 section should too.
- `results/plausibility.md` cites a Medsafe "two-day publication embargo and weekly database updates" with no
  ledger row. Add a row or delete the clause.

## Gate summary

| Gate | Result |
|---|---|
| G1 | Real; dates and IDs kept out as fields. Claim about stripping years and IDs from text not implemented (finding 6) |
| G2 | Present, passes, no fallback entered a statistic |
| G3 | Three traces present; invariants re-derived and hold |
| G4 | Error audit present with a judgeable denominator (20 of 27 false links, both misses) |
| G5 | Passes mechanically but covers only title, standfirst, verdict and plain terms; the sentences I dispute (findings 1, 2, 4) sit outside it. Re-label row 30 ("does not, typically, hear about device recalls weeks late") as Partially supported |
| G6 | Passes; 3 claims checked against saved excerpts, 2 against parsed counts |
| G7 | Two blind labellers plus adjudicator, agreement reported; recall interval invalid (finding 3) |
