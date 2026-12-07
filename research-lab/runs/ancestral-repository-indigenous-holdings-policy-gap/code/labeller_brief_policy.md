# G7 labeller brief: repository policy (plan 2.5)

You are one of two independent labellers for a study of how research data repositories govern data about
Indigenous peoples. Each packet is the text of one repository's public policy pages (policies, terms, deposit and
collection pages, or the homepage), exactly as an automatic classifier saw it. Paragraphs that mention Indigenous,
First Nations, Aboriginal, Māori, tribal, Local Contexts, sovereignty, cultural, sacred, community consent or CARE
come first, then the rest; the text is capped at 12,000 words. You do not see the repository's name (unless the text
names it), any classifier output, or the other labeller's work. Judge only from the packet. Do not look the
repository up anywhere else.

Each repository is one file, `data/validation/policy/packets/P###.md`. Your batch files list the ids to label.

**How to read (to keep within budget).** Read the first 1,500 words in full; this is where the keyword paragraphs
are. Then search the rest for: indigenous, CARE, First Nations, Aboriginal, Māori, tribal, Local Contexts, TK Label,
TK Notice, sovereign, cultural, sacred, consent, protocol. Read every paragraph that contains one.

Give each repository one class:

- `commitment`: the text states at least one of these mechanisms, as the repository's own policy or practice:
  - CARE: the repository adheres to, implements or follows the CARE Principles for Indigenous Data Governance;
  - consent: access to or deposit of Indigenous data requires the consent or approval of the community or people
    concerned, or access conditions are set with them;
  - protocol review: deposits or access requests involving Indigenous data are reviewed against cultural protocols
    or by an Indigenous or community advisory body;
  - Local Contexts: the repository supports, displays or applies Local Contexts Traditional Knowledge or Biocultural
    Labels or Notices;
  - governance policy: the repository has an Indigenous data governance or sovereignty policy that says how such
    deposits are handled.
- `mention`: Indigenous peoples, Indigenous data, Indigenous data sovereignty, the CARE Principles or Local Contexts
  are mentioned, but no mechanism of the repository's own is stated. Examples: a link in a list of resources, a news
  item, a general statement of respect, or advice that depositors should consider CARE.
- `none`: none of these is mentioned. A general sensitive-data or restricted-access policy that does not mention
  Indigenous peoples, cultural protocols, CARE or Local Contexts is `none`.

Write your labels to the file you are given, as tab-separated lines with a header:

```
id	class
P001	none
P002	commitment
```

One line per id in your batches, no other columns. Then reply with only the number of lines written.
