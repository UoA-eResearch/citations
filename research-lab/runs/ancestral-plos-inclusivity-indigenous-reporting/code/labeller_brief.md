# G7 labeller brief (plan 2.5)

You are one of two independent labellers for a study of how published research reports approval from Indigenous
communities. You will read batches of articles. Each article has two texts, both prepared for an automatic
classifier:

- **Eligibility text:** title, abstract, keywords and the start of the methods.
- **Outcome text:** ethics-type sections, back matter (declarations, acknowledgements), paragraphs with
  approval-type words, the rest of the methods, then other paragraphs that mention Indigenous peoples or "community".
  It is capped at 6,000 words.

Some words are replaced by `[MASKED]` (journal and publisher names, DOIs, URLs, dates). Ignore them, and do not try
to work out which journal an article is from. Judge only from the text given. You do not see any classifier output
or the other labeller's work, and you must not look for the articles anywhere else.

**How to read (to keep within budget).** Each article is one file, `data/validation/packets/<PMCID>.md`. For each:
read the eligibility text in full; read the first 2,000 words of the outcome text in full (ethics-type sections and
back matter come first); then search the rest of the outcome text for approval-type words (approv, permission,
permit, licen, endors, support, consent, council, resolution, agreement, review, tribal, Nation, iwi, elder,
community controlled) and read every paragraph that contains one. Use only the packet file.

For every article, code two things.

## 1. focus (from the eligibility text; use the outcome text only if the eligibility text is unclear)

- `indigenous_focus`: Indigenous people are the study population, a community partner, or a main comparison group;
  or the research is conducted on Indigenous lands or territories; or it uses Indigenous knowledge or Indigenous data
  as a main subject. Indigenous peoples include, for example, Aboriginal and Torres Strait Islander peoples, Māori,
  First Nations, Inuit, Métis, American Indian and Alaska Native peoples, Native Hawaiians, Sámi, Adivasi, Orang
  Asli, and Indigenous peoples of Latin America, Africa and Asia.
- `variable_only`: Indigenous status appears only as one demographic variable or one subgroup among others, in a
  study that is not about Indigenous peoples.
- `not_indigenous`: "indigenous" (or a similar word) does not refer to Indigenous peoples (indigenous species,
  plants, microbes, breeds, "local" populations in a non-ethnic sense), or Indigenous peoples are only mentioned in
  passing (background, citations).

## 2. community_approval (from the outcome text): yes or no

**Yes** if the article states that an Indigenous community, organisation or governance body approved, permitted,
licensed, endorsed or formally supported this research or its publication. Examples of Indigenous bodies:

- tribal councils, tribal IRBs and research review boards, tribal health organisations and their boards or research
  committees, Nations and band councils, chief and council, elders' councils, a named Indigenous community or its
  leadership;
- Aboriginal Community Controlled Health Organisations, and Aboriginal or Torres Strait Islander human research
  ethics committees (such as AH&MRC);
- iwi, hapū, and Māori ethics or governance bodies;
- Inuit, First Nations or Métis governments and organisations;
- ethics committees for Sámi or other Indigenous health research.

**No** when:
- the only approval is from universities, hospitals, national or regional ethics committees, government departments,
  or territorial research-licensing bodies (such as the Nunavut Research Institute or the Aurora Research Institute);
- the text describes only consultation, engagement, partnership, co-design, advisory groups or oversight, Indigenous
  co-authors or staff, without saying that an Indigenous body approved, permitted, endorsed or formally supported the
  research;
- it only thanks or acknowledges people or organisations for help or "support" in the sense of assistance;
- it only states adherence to ethical guidelines or principles;
- it only mentions informed consent from individual participants.

Code `community_approval` for every article, whatever its focus.

For a "yes", copy one supporting passage from the outcome text exactly (at most 60 words) into `quote`; for a "no",
leave `quote` empty. Add a short `note` only when the case is borderline.

## Output

Write one JSON object per article, one per line, to the file named in your task, in this form:

```
{"pmcid": "PMC123", "focus": "indigenous_focus", "community_approval": "yes", "quote": "...", "note": ""}
```

Do every article in every batch you are given. Never skip one; if a text is empty or unreadable, code it
`not_indigenous` / `no` and say so in `note`.
