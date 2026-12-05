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
