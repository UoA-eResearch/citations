# Labelling brief: did the revised article make the change its amendment note claims?

You are one of two independent labellers. You will not see the other labeller's answers or any automatic result.
Work only from the packet. Do not look anything up.

Each item (one JSON line) has:
- `claim_type`: the kind of change the item is about, for example "a figure was added" or "the article title was
  changed";
- `amendment_sentences`: one to four sentences from the authors' note describing what changed in this version;
- `previous_version` and `new_version`: the relevant lists from the two versions of the article: the title; the
  authors (surname and first initial); figures or tables (label and the start of the caption); references (DOI if
  any, then the start of the title or citation); or external links (URLs and DOIs).

Answer two questions per item.

**q1. Is it a claim of this kind?** Y if the sentences say that, in this version, an item of the stated kind was
added, removed or (for titles) changed, in the article itself. N otherwise, for example:
- the sentence only says content was added *to* an existing figure, table or reference list entry ("we added p-values
  to Table 1", "Figure 2 now shows ...");
- the item is supplementary or extended data held outside the article;
- the sentence says the change was *not* made, or quotes a reviewer's request without saying it was done;
- the word is used in another sense ("reference group", "the authors added ...", "figure out").
For "an author was added/removed", only a change to the author list counts (not affiliations or ORCID iDs).

**q2. If q1 = Y: does the new version contain the claimed change?** Compare the two lists.
- FULFILLED: the new version differs from the previous one in the claimed way (a new figure or table whose caption
  is not in the previous version, more items, a reference or link not in the previous list, a different title, a new
  author name; for removals, an item of the previous version missing from the new one). Renumbering alone is not a
  change, but a replaced item with a new caption is.
- NOT: the lists show no such change (same items, same captions, same references, same title).
- UNCLEAR: the lists cannot settle it (for example the claimed item could be one whose caption barely changed, or the
  lists look truncated or empty in both versions).
If q1 = N, write NA for q2.

Output: a TSV file with the header line `item<TAB>q1<TAB>q2` and one line per item, in any order, covering every
item in your packet. Nothing else in the file.
