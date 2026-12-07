# Preregistration: who holds Indigenous research data, and do they say how they govern it?

Lead: `ancestral-repository-indigenous-holdings-policy-gap` (Ancestral Futures). Committed before any dataset record
beyond the probe counts in `SCOPING.md` is harvested, before any repository policy is read, and before any
classifier exists.

## 0. Question and definitions

Research data about Indigenous peoples, lands and knowledge sit in many repositories. CARE (Collective benefit,
Authority to control, Responsibility, Ethics) asks those who hold such data to govern them with the peoples
concerned. This study asks what share of Indigenous-focused datasets sits in repositories that publicly commit to a
governance mechanism.

- **Dataset.** A DataCite DOI of resource type Dataset that matches the frozen lexicon (section 2.1). Versions are
  merged into one dataset (section 2.2).
- **Indigenous-focus.** The dataset's main subject is Indigenous peoples, their lands, languages, knowledge, health
  or communities (classifier, section 2.3). **Indigenous-variable-only** datasets carry an Indigenous category
  (e.g. a race or ethnicity variable in a survey) but are not mainly about Indigenous peoples. **Not Indigenous**
  covers everything else (taxonomic tribes, the SAMI galaxy survey, personal names).
- **Repository.** The re3data repository linked to the dataset's DataCite client. Where a client has no re3data
  link, the repository is the DataCite client itself.
- **Commitment.** A repository's public policy documents state at least one mechanism for governing Indigenous data:
  - adherence to the CARE Principles;
  - access conditions requiring community consent or approval;
  - cultural-protocol or community review of deposits or access;
  - support for Local Contexts Labels or Notices;
  - an Indigenous data governance or sovereignty policy that sets out how deposits are handled.

  **Mention-only** means Indigenous data or CARE is mentioned without any mechanism. **None** means neither.
  **No policy found** means the repository's pages were reached but contained no policy document. It counts as no
  public commitment, which is what the hypothesis is about. **Fetch failed** means the pages could not be reached;
  that is missing data (section 1, rule a).

## 1. Hypotheses and decision rules

**H1 (primary).** Fewer than 25% of Indigenous-focus datasets are held by repositories with a commitment.
- Statistic: the dataset-weighted share. Its 95% interval comes from a repository-cluster bootstrap (B = 2,000,
  seed 20261207).
- **Supported:** the upper bound is below 25%. **Refuted:** the lower bound is at or above 25%. **Inconclusive:**
  otherwise.
- **Inconclusive in any case if:**
  - (a) repositories whose policy pages failed to fetch hold more than 15% of Indigenous-focus datasets; or
  - (b) the focus classifier's precision for Indigenous-focus, against the adjudicated validation labels (G7), is
    below 0.70; or
  - (c) the policy classifier's agreement with the adjudicated validation labels on commitment against not
    commitment has Cohen's kappa below 0.50.

**H2 (secondary, "talk and walk").** Record-level governance signals are about equally common in commitment and
non-commitment repositories.
- **Signal:** a non-open access right in `rightsList` (closed, restricted, embargoed or metadata-only); a rights
  statement naming community, cultural, Indigenous, CARE or Local Contexts terms; or a Local Contexts element
  anywhere in the record.
- Statistic: the difference in the share of Indigenous-focus datasets with a signal, commitment minus
  non-commitment. Repository-cluster bootstrap, B = 2,000.
- **Supported** (equivalent within ±5 percentage points) if the 90% interval lies inside (−5, +5). **Refuted** if
  the 95% interval lies wholly above +5 or wholly below −5. **Inconclusive** otherwise, and in any case if fewer than
  5 commitment repositories hold Indigenous-focus datasets.
- The contributor signal in the lead (an Indigenous organisation as contributor, via ROR) is dropped for time. It is
  listed in section 6.

## 2. Data and rules (frozen)

### 2.1 Harvest

- DataCite REST API, `GET /dois?query=<lexicon>&resource-type-id=dataset&page[size]=1000&page[cursor]=1`, following
  `links.next`. Every page's record count is checked against `meta.total`. A failed page is retried 5 times and then
  logged as an error, never as an empty result. User-Agent "research-lab (open-data study)", one request at a time.
- **Lexicon** (case-insensitive, DataCite query syntax, all fields), the OR of these groups:
  - indigenous; "first nations"; aboriginal; maori OR māori; iwi OR hapu OR hapū; "torres strait";
  - metis OR métis OR inuit; sami OR sámi OR saami;
  - "native american" OR "american indian" OR "alaska native" OR "native hawaiian";
  - "pacific islander" OR pasifika OR "pacific peoples";
  - tribal OR tribe OR tribes;
  - navajo OR diné OR cherokee OR lakota OR ojibwe OR ojibwa OR anishinaabe OR hopi OR choctaw OR yupik OR "yup'ik"
    OR inupiat OR iñupiat OR haudenosaunee OR cree.
- Each record keeps: DOI, client id, publisher, publication year, titles, descriptions, subjects, rightsList,
  relatedIdentifiers, the version field and the matched lexicon groups (recomputed locally from the text).
- DataCite clients (`GET /clients/<id>`) for every client in the harvest, giving name, URL and re3data DOI.
  re3data API v1 records (`GET /api/v1/repository/<id>`) for every linked repository: name, URLs, policyName and
  policyURL, dataAccess and dataAccessRestriction.

### 2.2 Version merging

DOIs are joined into one dataset when:
- a `relatedIdentifiers` link of type IsVersionOf, HasVersion, IsNewVersionOf or IsPreviousVersionOf connects two
  harvested DOIs, or both point to the same concept DOI; or
- the DOIs are ICPSR study versions (`10.3886/ICPSR<n>.v<k>` and `10.3886/ICPSR<n>` share n).

Connected components are datasets. A dataset's repository is its DOIs' repository. If its DOIs sit in different
repositories, the dataset takes the repository of the most recent DOI. The DOI-level analysis is S6.

### 2.3 Focus classifier

- Qwen3-32B-AWQ, served by vLLM in Docker (the lab's PLOS inclusivity set-up), temperature 0, thinking off,
  JSON-schema output: `{"class": "focus" | "variable_only" | "not", "reason": "<= 25 words"}`.
- Input: title(s), up to 400 words of description, and subjects. The publisher, client and repository are **not**
  shown, so the label cannot depend on where the data sit.
- **Pilot.** 100 records drawn at random (seed 20261207) from the harvest, read by the analyst. The prompt may be
  revised at most twice on the pilot, each version logged in a D-entry. The pilot's 100 records are left out of the
  validation sample.
- **Validation (G7).** A stratified sample of 240 version-merged datasets (80 per predicted class, seed 20261207),
  shown with the same fields:
  - two fresh agents label it blind to each other and to the classifier;
  - a third agent adjudicates disagreements;
  - precision, recall and kappa are reported, with the dataset-weighted precision and recall of the focus class.

  Labels are frozen before any linkage to policies.

### 2.4 Policy documents

- **In scope:** repositories holding at least one lexicon-matched dataset. Pages are fetched for all of them; the
  analysis uses those holding at least one Indigenous-focus dataset.
- **Pages:**
  - re3data policyURLs;
  - for repositories with no re3data link or no policyURL, the client or repository homepage;
  - from each of those, same-site links one hop away whose URL or link text matches
    `polic|terms|deposit|collection|governance|indigenous|care|cultur|access|licen|preserv|guideline|faq`, at most 15
    per repository;
  - PDFs, as text (`pdftotext`).
- **Politeness:** one request at a time per host, at least 1 s apart, 8 hosts in parallel, User-Agent
  "research-lab (open-data study)". No Wayback fallback; the lab keeps to single Wayback requests. A blocked or dead
  page is recorded with its status. Blocks are not worked around.
- Each page's text, URL, fetch time and SHA-256 are stored under `data/policy/`. They are not committed, as they are
  third-party text. The URL list and hashes are committed.
- **Repository state:**
  - **fetch failed** if no page fetched;
  - **no policy found** if pages fetched but none contains policy-like content (no page matched the URL rule, and
    the homepage text has none of the words policy, terms, deposit or licence);
  - otherwise **classified**.

### 2.5 Policy classifier

- Same model and settings. Input: the repository's page texts, ordered so that paragraphs containing any of
  indigenous, CARE, First Nations, Aboriginal, Māori, tribal, Local Contexts, sovereignty, cultural, sacred or
  community consent come first. Capped at 12,000 words.
- Output (JSON schema):
  - `class`: commitment, mention or none;
  - `mechanisms`: a list drawn from CARE, consent, protocol review, Local Contexts and governance policy;
  - `evidence`: up to 3 verbatim quotes of at most 60 words each.
- **Verification.** The PLOS study's quote check: NFKC normalisation, lower case, whitespace and quote marks; every
  fragment of 4 or more characters must be found, with at least 15 characters in total. A commitment whose quotes
  all fail becomes mention if a mention quote verifies, otherwise none; each such downgrade is a recorded fallback.
- **Validation (G7).** All repositories predicted as commitment, plus a random sample of the others (seed 20261207),
  to make 20% of classified repositories and at least 40. Two blind agents and an adjudicator, as in 2.3; kappa on
  commitment against not commitment.
- Labels are frozen before linkage to holdings. The classifier never sees holdings counts.

## 3. Secondary analyses (no verdicts)

| | Analysis |
|---|---|
| S1 | Repository-weighted share: commitment repositories among repositories holding Indigenous-focus datasets |
| S2 | H1 share leaving out the three repositories with the most Indigenous-focus datasets |
| S3 | The same share for Indigenous-variable-only datasets |
| S4 | H1 counting mention-only as commitment |
| S5 | H1 leaving out datasets in "no policy found" repositories |
| S6 | H1 at DOI level, without version merging |
| S7 | H1 without the tribal lexicon group (records matched only by tribal/tribe/tribes dropped) |
| S8 | H1 with the focus class replaced by the adjudicated labels' error rates (precision-corrected count) |
| S9 | H2 by signal type |

## 4. Inference

Repository-cluster bootstrap: resample repositories with replacement, keeping all their datasets, and recompute each
statistic. Percentile intervals. Wilson intervals for classifier precision and recall.

## 5. What has been seen (G1 leakage audit)

- **Seen:** the probe counts in `SCOPING.md`; the lead's scouting note that the first 1,000 core-lexicon hits were
  62% ICPSR, mostly survey race categories; the client record for Dryad (re3data link only).
- **Known in general:** the lab knows that CARE-related policies exist at some repositories, e.g. Local Contexts
  integrations at some institutional repositories, from the sibling study. That study counted elements in records,
  not repository policies. No policy page of any repository has been read for this study.
- **Not seen:** no dataset text, no repository list for the harvest, no policy, no classifier output.
- **Outcome-correlated fields:** the focus classifier sees no repository field. The policy classifier sees no
  holdings. The commitment label and the holdings are joined only in `analyse.py`, after both label sets are frozen.

## 6. Limits stated in advance

- Public policy text is a weak proxy for practice. "No commitment" means no public, machine-findable commitment.
  Deposit agreements and curation practice that are not published are invisible.
- The lexicon misses datasets that name only a specific nation not on the list. It over-matches, which the classifier
  handles.
- "Indigenous-focus" is a contestable boundary. CARE treats any data about Indigenous peoples as Indigenous data;
  S3 reports the variable-only set.
- Policy pages change. Each page's fetch date is recorded, and the pages are as of December 2026, not the deposit
  date.
- Dropped for time against the lead's plan: the ROR contributor signal; the Wayback fallback; the CoreTrustSeal
  self-assessments; the 20k random control sample; and the 600-record double-coding (240 here).
- Hosts that block scripted clients count as fetch failed (rule a guards the verdict).

## 7. Stopping rule and compute

- Harvest: hours. Crawl: hard cap 12 hours. Each GPU window has a cap, and the owner's vLLM container is restarted
  afterwards.
- Everything must finish before the VM ends (2026-12-09). If the policy stage is incomplete, the draft says so, and
  the committed code, URL list and labels let a later machine finish it.

## 8. Engagement and care

The unit is repositories and their public policies, not people. Results are published by repository only, with no
list of individual Indigenous datasets: an index of holdings could serve as a finding aid, and the ANU restricted
its own catalogue for that reason. The absence of a public commitment is framed as a gap in machine-findable
governance, not as evidence that data are mistreated. There is no repository league table beyond the counts needed
for S2. Indigenous data governance bodies (GIDA, Te Mana Raraunga, the Maiam nayri Wingara collective) would value
the result. The lab contacts no one.
