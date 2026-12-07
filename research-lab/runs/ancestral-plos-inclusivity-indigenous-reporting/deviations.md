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
