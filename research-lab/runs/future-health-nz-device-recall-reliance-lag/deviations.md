# Deviations

## D1 — implementation choices while building the matcher on the pilot (2026-12-05 12:40 NZDT; before any primary candidate pair, link or lag)

All of these were made on pilot NZ actions (2012-07-01 to 2015-12-31) and are frozen in `code/matcher_config.json`,
`code/firm_aliases.tsv`, `code/subgroups.py` and the TF-IDF model (hash in the config).

1. **Parsing.**
   - Each TGA export ends with ten footer rows (report timestamp, disclaimer). Those rows are dropped.
   - TGA dates are ISO strings and are parsed as such.
   - Each TGA row is one action: no action ID occurs twice.
2. **TGA extraction log.**
   - The extractor's log reported 86 of 173 months as failed. All 173 files exist and were written in sequence.
   - A second extractor session ran at the same time (probably my first launch, not fully stopped); see SCOPING.md.
   - Every file was checked by content: all 8,729 rows are dated inside their file's month. G2 counts TGA months
     from that check.
3. **Firm cores.**
   - NZ organisation strings include street addresses. The name is cut at the first standalone street number or at
     "Level", "Unit", "PO Box", "C/O" or "T/A".
   - A name made only of generic words (for example, "American Medical Systems Inc") gets its first two non-legal
     words joined, on both sides alike.
   - The alias table has 33 entries (parents, subsidiaries, acquired firms), from general corporate knowledge and
     pilot names. It merges blocking keys only.
4. **Identifier tokens.** Number-plus-unit tokens (500ml, 12fr, and so on) are excluded, as well as years and ID
   patterns.
5. **TF-IDF.** Word unigrams and bigrams, English stop words, `min_df=2`, sublinear tf. It is fitted on pilot NZ
   issues plus the reasons of overseas actions in pilot candidate pairs.
6. **Decision rule.** This changes the form in plan.md section 0.
   - **Outright link if P ≥ 50 and T ≥ 0.4.** The planned identifier arm (I ≥ 1 and P ≥ p1) is disabled (p1 = 101).
     In my 50 pilot dev pairs, large devices carried several different recalls on the same model numbers (of the 4 dev pairs
     with shared identifiers, P > 84 and T < 0.15, 3 were different problems).
     On the pilot, the LLM said SAME in both orders for 97.9% of the 1,291 outright pairs.
   - **LLM band if P ≥ 70 or T ≥ 0.1 or I ≥ 1.** The plan's "P ≥ p0 or T ≥ t0" gains an identifier arm. The band
     itself is the evidence floor: a pair with P below 70, T below 0.1 and no shared identifier is never linked.
     This removes the largest pilot cell (P 50-70, T < 0.1, I = 0: 1% SAME, and the one false LLM link among my dev
     pairs).
   - **Pilot outcome.** Band SAME in both orders: 18.9% of 5,209 pairs; order disagreement 10.3%. Below the band,
     0 of 400 random pairs were SAME in both orders (1 disagreement).
7. **Dev labels (tuning, not validation).**
   - I labelled 50 pilot band pairs myself, blind to dates.
   - Against those labels, the frozen rule gives 16 correct links, 0 false links and 1 miss (an order disagreement).
   - These labels are not G7. The validation sample is drawn from primary pairs and labelled by two blind
     subagents.
8. **What I saw on the pilot.**
   - Under the tuned rule, 1,049 of 1,217 pilot NZ actions have at least one link.
   - This is a pilot linkage count. It bears on H2's expectation and was seen before H2 was run. No pilot lag was
     computed.
9. **Subgroup keyword lists** (H3) were extended on pilot brand names: analyser and assay platforms for IVD;
   orthopaedic and cardiac terms for implants. In the pilot: IVD 180, software 160, implant 75, overlap 0.
10. **LLM settings.** 12 parallel requests, `max_tokens` 4, temperature 0, thinking off. An answer that does not
    start with SAME or DIFF is retried (3 tries), then recorded as ERROR and treated as no link.
11. **Secondary details fixed now.**
    - S4 uses FDA events from 2016-01-01 to 2024-12-31 (a full year of NZ follow-up inside the linked windows), with
      links from the primary run plus a frozen-matcher run on the pilot window.
    - S5 uses Class I actions from 2016-01-01 to 2025-06-30 (180 days of follow-up).
    - The G7 strata are as in `code/make_g7_sample.py`: s3 is band pairs that were not linked (LLM DIFFERENT or
      disagreement).
12. **Synthetic checks** (`code/synthetic_checks.py`): the G7 weighting recovers known precision and recall; the
    cluster bootstrap's coverage is 0.95 (median) and 0.94 (share over 90 days) on clustered synthetic lags.

## D2 — how the G7 labellers were run (2026-12-05 13:46 NZDT; after the primary matcher run, before any G7 label or lag)

- **Primary run.** 2,994 NZ actions, 221,836 candidate pairs, 2,967 outright links. The band held 15,236 pairs
  (none capped), and the LLM linked 2,697 of them. That gives 5,664 links, and 2,591 NZ actions have at least one.
  The order-swap probe disagreed on 1,466 band pairs (9.6%). This linkage count was seen before G7, as plan section 4
  allows. No lag has been computed.
- **G7 sample.** 400 pairs, 80 per stratum. Strata populations: rule 2,967; LLM link 2,697; band not linked 12,539;
  below the band with P ≥ 30 103,298; other blocked 100,335.
- **Labeller set-up.**
  - 400 items, about 590,000 characters, are too long for one agent's context. Each labeller therefore ran as two
    fresh agents of 200 items. Both agents had the same brief and that labeller's own shuffled order and sides.
  - The plan's wording ("fresh subagents, same brief") allows this. A and B never shared an agent.
  - The items were copied to a workspace outside the study folder, so labellers had no path to scores, decisions or
    the key.

## D3 — G7 matcher validation results (2026-12-05 13:51 NZDT; logged before any lag is computed, as plan section 4 requires)

- **Agreement.** The two blind labellers agreed on 397 of 400 pairs (99.25%, Cohen's kappa 0.98). A fresh blind
  adjudicator labelled the 3 disagreements, all SAME.
- **Validated precision of links:** 0.838 (95% CI 0.783 to 0.889), weighted by stratum. Recall within blocked pairs:
  0.938 (0.855 to 1.000).
- **By stratum.** SAME share: rule links 96.3%, LLM links 70.0%, band not linked 2.5%, below-band strata 0%.
- **Each labeller alone (S8).** Precision 0.838 (A) and 0.818 (B); recall 0.938 and 0.937.
- **Matcher gate (plan section 1).** It passes: precision 0.838 ≥ 0.80 and 2,591 ≥ 300 linked NZ actions. The gate
  uses the point estimate, as written, but the CI's lower bound (0.783) is below 0.80. The report says so, and S6's
  rule-only sensitivity (96% precise) carries weight.
- **Error audit (G4)** of 20 false links (seeded sample of the 27) and both misses
  (`results/tables/g7_error_audit.json`):
  - 13 false links are sibling recalls: the same firm and the same kind of fault, but another product line or
    software version.
  - 7 are repeat recalls: the same device with a different fault.
  - Both misses are pairs the LLM rejected in at least one order.
- **What this means for lags (stated before any lag).** A false link comes from the same firm within ±365 days. The
  lag uses the earliest linked overseas action, so a false link can only move that date earlier and the lag longer
  (or leave it unchanged). The full-matcher median is therefore expected to be biased upward, if at all. S6
  rule-only is the check.
- **Labeller independence.** Both labellers are the same model with the same brief, so their agreement overstates
  independent confirmation.

## D4 — exploratory checks added after the results (2026-12-05 13:55 NZDT; AFTER the H1-H3 results; none changes a verdict)

1. **Link precision by date gap** (`results/tables/g7_precision_by_gap.json`).
   - In the 160 G7-sampled links, links whose own NZ and overseas dates are more than 90 days apart were correct 18
     times in 35 (51%). Links within 90 days were correct 115 times in 125 (92%).
   - LLM links where NZ came first were correct 14 times in 30.
   - The H1 share over 90 days (17.1%) therefore includes many false links. Rule links alone (S6) give 8.2%, and the
     ±180-day block gives 8.1%.
   - This was not planned. It is reported as exploratory, and the preregistered H1 statistics are unchanged.
2. **Hand traces** (`code/hand_trace.py`): three seeded linked actions were re-derived from the raw HTML, Excel and
   JSON without the parser. All three lags match. In one trace, a second link (a sister software product) looks
   like a sibling recall, but it does not set the earliest date.
3. **A rough precision-adjusted H2 share** (exploratory, post-result).
   - 1,974 linked NZ actions have at least one rule link, and 617 have only LLM links.
   - Weighting them by the G7 precision of their stratum (0.9625 and 0.70) gives about 2,332 actions (77.9%) with a
     true link. This assumes per-action precision equals per-pair precision, which understates actions with
     several LLM links.
   - Rule links alone give 65.9%. H2's preregistered rule counts every link as true, so H2 "Supported" leans on
     the LLM links. The report says so.
4. **Descriptive shares against TGA alone**, computed while checking a report sentence (G5). Of 2,393 TGA-linked
   actions, 15.0% start on the same day, 33.1% within ±1 day, 40.6% within ±2 days and 65.0% within ±7 days. A draft
   sentence saying "usually within a day or two" was rewritten to "two in three within a week".

## D5 — changes after the independent review (2026-12-07 07:05 NZDT; AFTER all results; no verdict changes)

The review (`review/review.md`, 2026-12-07 06:45) returned "publish with edits" with nine findings. Each number
below was checked against the reviewer's script outputs (`review/reviewer_checks/rc1`-`rc6`) or recomputed
independently from `data/primary/links.jsonl` and the action files. The lag split, the rule-only comparison and
the 574 / 316 counts all reproduce exactly.

1. **Lag split by regulator** (exploratory, post-result). Medians: both TGA and FDA linked (1,567) 14 days (10 to
   18); TGA only (826) 1; FDA only (198) 11.5. Both regulators with language-model links over 90 days apart dropped:
   10 (8 to 13). The bias paragraph now says that errors push both ways, and the plain-terms sentence "does not,
   typically, hear about device recalls weeks late" is replaced. H1 stays Refuted under its rule; `verdict_note`
   carries the split.
2. **Rule-only reading corrected.** On the same 1,974 rule-linked actions the median is 3 with rule links only and 7
   with all links. An LLM link sets the earliest date in 574 of them, and in 316 of the 443 lags over 90 days. The
   report now says that the true value for these actions lies between 3 and 7, and that excluding the 617 LLM-only
   actions leaves the median at 7.
3. **Recall conditional.** The two below-band strata (203,633 pairs, 0 of 160 sampled SAME) add no variance. Recall
   0.938 (0.855 to 1.000) is now stated as conditional on their holding no true matches, with the 1-in-160 (0.83) and
   3.7% (0.37) sensitivities. The recall-adjusted H2 of 92.3% is called an upper figure.
4. **S4 and S5 as ranges, not upper bounds.**
   - S4: 66.5% with all links, 33.7% with rule links only. 38 of the 638 are counted on a Medsafe action more than
     180 days before the FDA event, and ±180 days gives 625 (65.2%).
   - S5: 49.2% with no NZ action (all links), 69.5% (rule links only).
5. **S5 brand match and an H4 sensitivity (logged now, before any H4 data exist).** Pharmac's brand field often holds
   the supplier's name, and the shortest matching brand is one word for 340 of 423 S5 recalls. H4's preregistered
   rule is unchanged. A secondary H4 sensitivity is added:
   - it repeats H4, excluding recalls whose only matching Pharmac brands are single-word strings that are also
     supplier names on the 1 February 2027 schedule, or firm cores in the matcher's alias table;
   - it is reported beside H4 with the same Wilson rule, and does not decide H4.
6. **G1 reworded.** Notice text was not stripped of years or reference numbers. 297 of 15,236 band prompts carry a
   TGA RC reference, as do 71 of 2,697 LLM links and 10 of 400 labeller items, and the item layout reveals each
   side's country. This touches under 3% of LLM links.
7. **H3 sensitivity.**
   - 150 of 249 implants are classed from linked overseas text. With NZ text alone (99) the difference is 2 days
     (−1 to 8), which would be Inconclusive.
   - Adding the NZ issue text to the IVD rule gives 1 day (−3 to 4).
   - The verdict is kept, with the sensitivity stated.
8. **D1's pilot figures** (1,291 outright pairs, 5,209 band pairs, 1,049 linked actions) come from the tuning build.
   The frozen pilot run gives 1,288, 5,268 and 1,053 (`data/pilot_frozen`; S7's 1,053).
9. **Disclosures.**
   - About 8% of the reviewer's precision resamples fall below 0.80, and labeller B alone gives 0.818; both now sit
     beside the CI.
   - The labelling pace (each instance 200 pairs in about three minutes; two instances of one model) is stated.
   - The unsourced "two-day embargo" clause is removed from `results/plausibility.md`, with a note.
   - G5 is extended to "How good was the matching?" and "What this does and does not show", and re-run.
10. **Wording fixed during the extended G5 pass** (same session, before the confirmation pass).
    - The verdict block now carries the H3 sensitivity.
    - "False links lengthen lags" now reads "False links added to a true one lengthen lags".
    - "The 90-day tail is overstated" now reads "probably overstated".
    - "False links among them do not pull the median down" now refers to the LLM-only group as a whole.
    - The both-regulator median of 14 is marked exploratory wherever it appears.
    - The labeller blinding sentence now notes that 10 of the 400 items carry a TGA reference with a year.
    - The labelling pace was checked against the subagent transcripts: 2.3 to 3.0 minutes per 200-item instance.

## D6 (2026-12-07 11:48 NZDT, after the confirmation pass): four edits from the reviewer's confirmation

The confirmation (`review/confirmation.md`, verdict "publish with edits") found all nine findings fixed or
re-scoped and raised four small points. I re-ran its `rc7_confirm.py`, which uses the run's own
`analyse.cluster_boot`, and got the same intervals. No verdict changes.

1. **N1: the H4 sensitivity is now mechanical** (logged before any H4 data exist). D5 item 5 said "single-word
   strings that are also supplier names ... or firm cores in the alias table". That missed alias keys such as "bd"
   and two-word firm names. The rule is now `code/h4_firm_name.py`: a matching brand counts as a firm name if
   its `firm_core` is non-empty and equals the `firm_core` of a supplier on the 1 February 2027 schedule, or is a
   key or value of `code/firm_aliases.tsv`. There is no word-count test. The sensitivity excludes recalls all of
   whose matching brands are firm names. A self-test on fixed examples (bd, GE Healthcare, Boston Scientific,
   Medtronic against Accu-Chek Guide and Freestyle Libre) passes. A product brand that starts with its maker's
   name (e.g. "Medtronic MiniMed") also counts as a firm name under this rule; that is intended, since such a
   brand does not identify a product line.
2. **N2:** the S4 sentence "The true share lies in that range" and the matching "range" phrase under "It does not
   show" are reworded. The all-links and rule-links figures show how much rests on language-model links; neither
   bounds the true share, because missed links are not counted.
3. **N3:** the split table's intervals now come from the run's own bootstrap. One changes: both regulators with
   long-gap language-model links dropped, 10 (7 to 13) rather than (8 to 13), which came from the reviewer's rc5
   bootstrap. A note under the table gives the source.
4. **N4:** "In plain terms" is cut from 319 to 300 words without changing its content.
