# Deviations

Each entry has its NZ time (from `date`) and whether it came before or after the results it touches.

## D1. Outcome-text order and quote normalisation (2026-12-07 14:46 NZDT; pilot stage, before any analysis-journal article was extracted or classified)

Changes made on the pilot only (plan 2.4 allows prompt and text changes on the pilot):

1. **Order of the outcome text** (plan 2.3). The plan put methods paragraphs first. On the pilot, 33 of 229
   research articles reached the 6,000-word cap, and in that order the cap cut the back-matter declarations, where
   BMC-style journals print ethics approval. The order is now:
   1. sections whose title matches the ethics-type list (in the body, including inside methods);
   2. back matter (except references);
   3. any body paragraph with an approval-type word (ethic, approv, consent, permission, endorse, council, elder,
      governance, partner, consult, IRB, committee, protocol, sovereignty, CARE, OCAP, iwi, hapū, tribal);
   4. the remaining methods paragraphs;
   5. other paragraphs with an Indigenous-name or "community" keyword.

   The cap is unchanged at 6,000 words, so truncation now drops methods detail, not declarations.
2. **Quote normalisation** (plan 2.4 says "whitespace and case"). It also applies NFKC normalisation and maps
   typographic quotes and dashes to ASCII. A quote shorter than 15 characters does not count, to stop a one-word
   "quote" from matching anywhere. A trailing full stop is ignored.
3. **Pilot journals.** Rural and Remote Health returned no Europe PMC hits under the full-text filter (it is not in
   PMC's open-access set). The pilot uses the other two journals: 264 candidates, 229 research articles.

## D2. Pilot revisions and frozen prompts (2026-12-07 15:43 NZDT; pilot stage, before any analysis-journal article was classified)

The pilot ran three times on all 229 pilot research articles, not about 60 as planned: more pilot data, from the same
three journals' 2019-2024 articles, at no cost to the analysis data. Labels for each version are kept
(`results/tables/labels_pilot_v1.tsv`, `_v2`, `_v3`; ids and labels only).

**Development reference.** To compare versions I read the approval passages of 48 pilot articles whose labels were
contested between versions and marked each yes or no (`results/tables/pilot_reference.tsv`: 19 yes, 29 no;
ambiguous cases were left out). Two of my first marks were wrong (PMC11188950 and PMC9103522 state Indigenous
approval outside the passage v1 quoted) and were corrected after v3. This set was chosen from contested cases, so
its rates are not accuracy estimates; G7 (plan 2.5) is the validation.

| version | approvals found (of 19) | false positives (of 29) | all approval yes (pilot) |
|---|---|---|---|
| v1 (as preregistered) | 17 | 23 | 92 |
| v2 (exclusion lists) | 14 | 4 | 64 |
| v3 (list approving bodies first) | 18 | 16 | 95 |
| v3 + approval-word rule (frozen) | 18 | 1 | 55 |

**What changed.**
1. **Prompt 2** now asks the model first to list every body the text says approved, permitted, licensed, endorsed
   or formally supported the research or its publication. For each, it says whether the body is Indigenous, with
   examples of both kinds; community_approval is yes if any listed body is Indigenous. The construct is the
   plan's. The examples spell out that university, hospital, national or regional ethics committees, government
   departments and territorial licensing bodies (for example the Nunavut Research Institute) are not Indigenous
   bodies, and that consultation, partnership, advice, acknowledgements and guideline adherence are not approval.
   The quote must be one continuous span with no ellipses.
2. **Approval-word rule** (new; mechanical). A community_approval yes also needs its verified quote to contain an
   approval-type word (`APPROVAL_RE` in `code/classify.py`: approv, permission, permit, licence/license,
   endorse, letter of support, resolution, authorise, sanction, reviewed, review board/committee, agreed,
   agreement, memorandum of understanding, or support from/by a council, Nation, government, band, tribe,
   parliament, iwi or hapū). Otherwise the label is no, with fallback reason "no approval word in quote", counted in
   G2 beside "quote not found". Without it, v3 counted partnership and acknowledgement passages as approval.
3. **Prompt 1** region guidance: the country where the Indigenous people live (Inuit in Canada -> Canada; Alaska
   Native -> United States; Sámi and Greenlandic Inuit -> Nordic and Arctic Europe).
4. **Quote normalisation** (extends D1 item 2): quotation marks and parentheses are removed, bracketed citation
   numbers are removed, spaces before punctuation are closed up, and a quote split by an ellipsis passes only if
   every fragment of 4 or more characters is found.
5. **Server settings** (`code/gpu_window.sh`): context length 32,768 tokens (16,384 dropped two pilot articles
   whose outcome text plus prompt was too long) and 8,192 batched tokens per step. Temperature 0, thinking off and
   JSON-schema output are unchanged.

**Frozen.** Prompt SHA-256 (system prompt, prompts 1 and 2, both schemas) 633dd4a2f000c56632b7f64fdf129d786f07f203700048d7bbac1a43aa797bdf; `code/classify.py`
SHA-256 591ba7ae86f116acff7e37e74a10c5a626a9ae6efb1d02a421042b2153493354. These run unchanged on the analysis journals. The G7 labellers get `code/labeller_brief.md`,
which states the same definitions without any classifier output.

## D3. What was seen before classification (2026-12-07 15:44 NZDT; before any analysis-journal label existed)

1. **Extraction outcome.** Of 8,097 candidates (all full texts retrieved; no fallbacks), 7,095 are research articles
   (status ok). The rest are protocols (532), reviews, brief reports, corrections and other types, excluded under
   plan 2.2. Research articles: PLOS 971 (2018-20) and 1,507 (2022-25); comparators 958 and 2,256; Scientific
   Reports 301 and 954; PLOS Global Public Health 148 (2022-25). The 6,000-word outcome-text cap was reached by
   361 comparator, 64 PLOS, 24 Scientific Reports and 7 PLOS GPH articles. These are reported by group as planned.
   Since D1, the cap drops methods detail and other keyword paragraphs, not ethics sections, declarations or
   approval-word paragraphs.
2. **Questionnaire counts seen early.** The extraction summary printed the deterministic questionnaire flag (H2's
   numerator) by group and year, across all research articles, before focus was classified: PLOS 12, 17, 15 and 19
   articles in 2022-2025, none before 2022; PLOS GPH 26 in 2022-2025. H2's denominator is the indigenous_focus PLOS
   articles of 2022-25, which no one has seen. H2's rule (plan section 1) was fixed before this and is unchanged.
3. **Order of runs.** The synthetic check (plan section 4) uses only the design structure (`articles.tsv`). It runs
   at the same time as the main classification and is committed before any label is read.

## D4. Synthetic check on the eligible panel (2026-12-07 16:11 NZDT; before any analysis-journal label was read)

The plan (section 4) has the synthetic check simulate on "the real eligible panel (journals, years, regions)" and
run "before any outcome is classified". Before classification the eligible panel is unknown, so
`synthetic_check.py` ran first on a stand-in: all 5,692 PLOS and comparator research articles of 2018-20 and
2022-25, thinned at random to 60% in each replicate, without region effects. Over 1,000 replicates per β
(`results/tables/synthetic_check.json`):

| β | primary 95% CI coverage | primary 90% | wild cluster bootstrap by journal, 95% (200 replicates) |
|---|---|---|---|
| 0 | 0.832 | 0.755 | 0.74 |
| 0.05 | 0.809 | 0.731 | 0.805 |
| 0.10 | 0.844 | 0.761 | 0.825 |

The primary interval under-covers. There are only four treated journals, two of them (PLOS Biology, PLOS Medicine)
with very few articles, so the journal-year clusters are few and unbalanced. Under the pre-committed rule the stand-in
gives a widening factor of 1.499: z(0.975) divided by the normal quantile at the lowest 95% coverage.

**Decision, made now, before any label is read:** the factor applied to H1 comes from the plan's panel. The check
is re-run with `--eligible` once classification ends. That run reads only the pmcid, status, focus and region
columns of `labels.tsv`, never an outcome column, and uses the indigenous_focus articles without thinning, with
region fixed effects in the fit (`results/tables/synthetic_check_eligible.json`). It runs before
`analyse.py`, which takes its factor. The stand-in result is kept and reported as the first version. The
wild-bootstrap coverage is also below 0.95, so S7 is reported with that caveat and is not used for a verdict.

## D5. G7 labelling logistics (2026-12-07 17:18 NZDT; before any analysis-journal label was read and before the sample is drawn)

1. **Reading protocol.** Plan 2.5 has each labeller read the full masked eligibility and outcome texts. Twenty
   outcome texts of up to 6,000 words each would not fit one labeller's context, and the owner's plan (Pro, from
   2026-12-07) has tighter usage limits. Each article is therefore one packet file. Labellers read:
   - the eligibility text in full;
   - the first 2,000 words of the outcome text in full (ethics-type sections and back matter come first, D1);
   - every other outcome-text paragraph containing an approval-type word, found by search.

   The word list is in `code/labeller_brief.md`. It is broader than the classifier's `APPROVAL_RE` (it adds
   support, consent, council, tribal, Nation, iwi, elder and community controlled), so the labellers are not
   steered by the classifier's rule.
2. **Agents.** Each labeller role (A and B) is 8 fresh subagents, one per batch of 20 shuffled articles
   (`data/validation/batches/`). Role A and role B are separate agents and never see each other's output or the
   classifier's labels. Labellers run on **Claude Sonnet 5.5** to save the shared quota. The adjudicator, which sees
   both labels and the packet but not the classifier, runs on **Claude Opus 5.5**. The models are recorded here and
   in the report.

## D6. S10 implemented after the H1 result (2026-12-07 21:39 NZDT; post-result)

`analyse.py` (committed before any label was read) computes H1, H2 and S1-S9, S11-S13, and its docstring defers
S10 to the validation step. `validation.py score` reports sensitivity and specificity but does not compute S10, so
when `analyse.py` ran (H1 Inconclusive, β 0.032) S10 had not been implemented. `code/s10.py` implements the plan's
wording exactly:
- each group's observed approval share in each period is corrected with that group's validation sensitivity and
  specificity, (observed − (1 − Sp)) / (Se + Sp − 1);
- S10 is the corrected difference-in-differences of shares.

Se and Sp are the stratum-weighted values that `validation.py score` uses. The interval is a bootstrap over the
validation sample (within strata) and over articles (within group × period cells). Choices not in the plan: no
regression adjustment, and equal Se and Sp across periods. Because S10 was written after H1 was known, the report
labels it post-result. It carries no verdict.

G7 outcome that triggers the plan's 2.5 flag: approval recall is 0.53 in PLOS and 0.83 in the comparators (below
0.70 in PLOS, and a gap of 0.30 > 0.15). The report says so beside H1.
