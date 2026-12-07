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
