# Preregistration: do authors make the changes their amendment notes claim? (F1000-platform journals)

Lead: `trust-rebuttal-claim-fidelity` (research-lab/leads.json). Written 2026-12-08, before any claim was extracted
from the main set and before any version diff was computed. Times are NZDT.

## 0. What has already been seen

- **The corpus.** The XML of every F1000-platform article version listed in Crossref (prefix 10.12688) was fetched on
  2026-12-06 and 12-07 by another study (`trust-review-mill-open-screen`, `code/fetch_f1000.py`; HRB Open Research
  refused with 403 and was not circumvented). That study read only the reviewer-report sub-articles. This study
  reuses the same files through hard links (`data/f1000/`, git-ignored); `data/f1000/versions.tsv` lists 25,244
  versions, 23,920 with XML.
- **Structure census (no text read).** Of 7,920 versions numbered 2 or later with XML, 7,876 carry an "Amendments
  from Version N" section (`<sec sec-type="version-changes">`) and 6,936 carry an author-response sub-article
  (F1000Research 5,577 with amendments, Wellcome Open Research 1,282, Open Research Europe 702, Gates Open Research
  315).
- **Pilot reading.** The agent read 30 amendment texts drawn from the pilot set (section 2.2), one structure dump of a
  pilot article, and one amendment text of a non-pilot article (`10.12688/f1000research.2-243`), which is excluded
  from the main set.
- **Nothing else.** No claim has been extracted and no version has been compared with its predecessor in the main
  set.

## 1. Hypothesis and decision rules

**H1.** Among the objectively checkable change claims in F1000-platform amendment notes ("Amendments from Version
N"), more than 5% describe a change that the next public version does not contain.

- **Claim unit:** one (version, claim type) pair. A version's amendment note that claims, say, added references in
  three sentences gives one REF_ADD claim. Types (section 2.3): TITLE, AUTHOR_ADD, AUTHOR_REMOVE, FIG_ADD,
  FIG_REMOVE, TABLE_ADD, TABLE_REMOVE, REF_ADD, REF_REMOVE, LINK_ADD.
- **Fulfilled:** the new version differs from the previous one in the claimed way (section 2.4). The verifier is
  deliberately lenient: one changed item of the claimed type is enough.
- **Primary statistic θ:** the share of genuine checkable claims that are not fulfilled, corrected with the blind
  validation (section 2.5):
  θ = Σ_k N_k · P̂(genuine and not fulfilled | k) / Σ_k N_k · P̂(genuine | k), where k ∈ {U, F} is the verifier's
  call, N_k the number of claims with that call, and the probabilities come from the validation sample of that
  stratum. "Unclear" labels count as fulfilled in θ (S5 counts them as not fulfilled).
- **Interval:** 2,000 bootstrap draws (seed 20261208) that resample articles in the claim population and,
  independently, articles within each validation stratum. One-sided 95% bounds are the 5th and 95th percentiles.

Rules:
- **Supported** if the one-sided 95% lower bound of θ is above 5%.
- **Refuted** if the one-sided 95% upper bound of θ is below 5%.
- **Inconclusive** otherwise, and in any case if a guard holds:
  - (a) fewer than 200 claims in the main set;
  - (b) Cohen's kappa between the two blind labellers on the fulfilment question is below 0.60;
  - (c) fewer than 40 validated genuine claims in either verifier stratum.

There is one confirmatory hypothesis. Everything in section 3 is secondary and carries no verdict.

## 2. Data and rules (frozen)

### 2.1 Units

- Versions numbered 2 or later, outside the pilot set, with an amendments section, whose previous version's XML is
  also present. Version N is compared with version N−1 only.
- Article content is the XML before the first `<sub-article>` (reviewer reports and responses are not content).
- Venues: F1000Research, Wellcome Open Research, Gates Open Research, Open Research Europe. HRB Open Research is
  absent (refused, section 0).

### 2.2 Pilot set (separate data)

Articles whose base DOI (the version DOI without its version suffix) has sha256 ≡ 0 mod 10 form the pilot set:
857 versions numbered 2 or later. The extraction rules are tuned on the pilot set only; no analysis uses it. The
frozen extractor and verifier are committed with their SHA-256 before the main run.

### 2.3 Claim extraction (rules; `code/extract_claims.py`)

- The amendment text is split into sentences (and list items). Sentences that start with "Reviewer", "Comment",
  "Q:" or "Point" (quoted reviewer requests) are skipped.
- A claim is a sentence in which a change verb (added, included, inserted, incorporated, provided, new, deleted,
  removed, dropped, replaced, changed, modified, revised, updated, amended, corrected) occurs within a fixed window of
  a type noun: title; author, co-author; figure, fig.; table; reference, citation, cited, refs; link, URL, repository,
  GitHub, GitLab, Zenodo, figshare, OSF, Dryad, Dataverse, Bitbucket, Code Ocean, DOI (for links). Direction: add
  verbs give _ADD, remove verbs _REMOVE; TITLE takes change verbs; "replaced" gives both _ADD and _REMOVE.
- Negated sentences (no, not, nor, neither, without, none within the window before the verb) are skipped. Sentences
  with a modal (will, would, could, should, may, might) before the verb are kept and flagged (S6).
- The exact patterns and windows are set on the pilot set and frozen in code (section 2.2). Wording the pilot shows
  to be ambiguous (for example "table" in "timetable", "reference" in "reference group", "figure" as a verb) is
  excluded by pattern.

### 2.4 Verifier (rules; `code/verify.py`)

For each version pair, structured lists are built from the article content of both versions: the title; the author
contributors (surname and first initial); figures and tables (label and the first 200 characters of the caption);
references (DOI if present, else the normalised article title, else the normalised citation text); and external
links (URLs and DOIs in `ext-link`, `uri` and `pub-id` elements and in the text, excluding the platform's own
hosting, licence links and mailto). Then:
- TITLE fulfilled if the normalised titles differ.
- AUTHOR_ADD if an author of the new version has no match in the old; AUTHOR_REMOVE the reverse.
- FIG_ADD if the new version has more figures, or a figure whose caption matches no old caption (character
  similarity ≥ 0.8 on the first 200 characters); FIG_REMOVE if it has fewer, or an old caption matches no new one.
  TABLE_ADD and TABLE_REMOVE the same way.
- REF_ADD if a new reference matches no old one (DOI equality, else title similarity ≥ 0.9), or the count rose;
  REF_REMOVE the reverse.
- LINK_ADD if the new version has an external link or DOI not present in the old one.
- Otherwise the claim is not fulfilled (U). The verifier is lenient by design (edited captions count as new figures),
  so its U calls are conservative.

### 2.5 Validation (G7)

After the main extraction and verification, and before θ is computed: a stratified random sample (seed 20261208) of
160 claims called U and 160 called F (all of a stratum if it has fewer), one claim per article per stratum. Two blind
labeller roles (Claude Sonnet 5.5, parallel agents per role) see, for each claim, only the amendment sentence(s), the
claim type and direction, and the type's lists for the old and new versions (as in 2.4, with full captions up to 300
characters and reference strings up to 150). They never see the verifier's call. They answer two questions:
(q1) does the sentence claim that an item of this type was added, removed or changed in this version (Y/N); (q2) if
Y, does the new version contain the claimed change (FULFILLED / NOT / UNCLEAR). The roles see the q2 options in
opposite orders. A Claude Opus 5.5 adjudicator, blind to which labeller said what and to the verifier's call, settles
disagreements. Reported: kappa for q1 and q2, extraction precision (share q1 = Y) by type, the verifier's precision
for U and for F, and the confusion matrix.

## 3. Secondary analyses (no verdicts)

- S1: the raw verifier share of U calls (uncorrected).
- S2: θ and the raw share by claim type.
- S3: by venue.
- S4: count fidelity: claims stating a number ("three references", "two new figures"): the share where the observed
  net change reaches the stated number.
- S5: θ with UNCLEAR counted as not fulfilled.
- S6: excluding modal-flagged claims.
- S7: by period of version publication (to 2019, 2020-2022, 2023 on).
- S8: SECTION_ADD claims ("added a section on ...") against new headings, reported apart because a "section" is
  often a paragraph.
- S9: a strict verifier for labelled claims ("Figure 3 has been added"): the new version has that label with a new
  caption.

## 4. Analysis details

- One claim per (version, type); a version with several types contributes several claims; articles are the
  bootstrap clusters.
- θ is computed in `code/analyse.py` from `claims.tsv` (verifier calls) and the adjudicated validation labels.
- Coverage (G2): versions listed, with XML, with amendments, with the previous XML, pilot excluded, seen excluded,
  with at least one claim.

## 5. G1 leakage audit

- **Tuning:** extractor patterns are set on the pilot set only (2.2), which no analysis uses.
- **Labels:** labellers never see the verifier's call or the stratum; the packets are shuffled per role.
- **Verifier and outcome:** the verifier's rules are fixed before the main run; they do not depend on the amendment
  text beyond the claim type and direction.
- **Possible correlated fields:** packets show only the type's lists, not the version dates, venue or reviewer
  reports, which could hint at the outcome.

## 6. Limits stated in advance

- Only objectively checkable claims are studied; claims about new analyses or reworded conclusions are out of scope,
  so θ says nothing about them.
- Changes may sit in files outside the XML (extended data in external repositories); the lenient LINK and figure
  rules reduce, but do not remove, false U calls, and the validation measures what remains.
- The lead's eLife arm and author-response claims are not part of this study: eLife was fetched only at version 1,
  and response letters mix past and future tense. They are left for later work.
- One platform family with a mandated amendment note; the result need not carry to journals with closed review.

## 7. Stopping rule and compute

CPU only, from files on disk; extraction and verification in minutes. The study stops when H1 and the secondaries
are computed; nothing is re-run with other thresholds except as labelled D-entries. Hard cap: 2 hours for the main
run. The VM ends on 2026-12-09; the XML is public and re-fetchable from the URLs in `versions.tsv` (except HRB Open
Research). The per-claim table (`data/claims.tsv`), the amendment sentences and the validation packets and labels
stay in the git-ignored `data/` folder: a table of article DOIs with "not fulfilled" calls would single out authors
(section 8). Committed are aggregates by type, venue, period and verifier call, the validation confusion counts, the
frozen code and its SHA-256, and the SHA-256 of `data/claims.tsv`, so a later run can check it regenerates the same
table.

## 8. Care

Only platform-level aggregates are reported. No article, author or reviewer is named or singled out; examples in the
report are paraphrased, never quoted, and identify no article. The lab contacts no one.
