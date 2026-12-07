# Do the repositories that hold Indigenous research data say how they govern it? About 1% of Indigenous-focused datasets sit in repositories with a public governance commitment, but the verdict is Inconclusive because the dataset classifier missed its precision bar

*This study harvested every DataCite dataset record matching a lexicon of Indigenous terms (48,355 DOIs, merged into
39,760 datasets held by 363 repositories). A local language model sorted the datasets into those mainly about
Indigenous peoples, lands or knowledge, and read each repository's public policy pages for a stated Indigenous
data-governance mechanism. Two blind labellers and an adjudicator checked samples of both. The plan and the code were
committed before any record was read; both label sets were frozen before they were joined.*

**Verdict: H1 Inconclusive, H2 Supported (weakly).**

**H1 Inconclusive.**

- **The hypothesis.** Fewer than 25% of Indigenous-focus datasets are held by repositories whose public pages state a
  governance commitment: CARE adherence, community consent for access or deposit, cultural-protocol review, Local
  Contexts labels or notices, or an Indigenous data governance policy.
- **The result.** **1.1%** (95% interval 0.1% to 5.6%): 110 of the 9,633 Indigenous-focus datasets whose repository's
  pages could be read sit in the 7 commitment repositories, out of 148 repositories holding such datasets.
- **Why Inconclusive.** The plan makes H1 Inconclusive whatever the share if the dataset classifier's precision for
  "Indigenous-focus" is below 0.70 against the validation labels. It is **0.66** (53 of 80; Wilson interval 0.55 to
  0.76). Without that guard the interval lies wholly below 25%, which the plan would call Supported.
- **Every estimate is far below the bar.** Correcting for the classifier's error rates gives 0.9% (0.1% to 3.8%; S8).
  Counting repositories instead of datasets gives 4.7% (S1), leaving out the three largest holders gives 4.0% (S2),
  and counting a mere mention as a commitment gives 2.9% (S4). With the validated policy labels in place of the
  classifier's, the share is 0.4% (exploratory, D6).
- **Most classifier errors sit on a definitional boundary, in one library.** By the analyst's reading, about 19 of
  the 26 false positives describe named African or Malagasy peoples, mostly colonial-era photographs and mission
  publications. The labelling brief excluded these: large ethnic groups and colonial-archive headings alone did not
  count. 22 of the 26 come from the University of Southern California Digital Library, where precision is 19 of 41;
  elsewhere it is 34 of 39 (0.87; exploratory, D6).

**H2 Supported, weakly.**

- **The hypothesis.** Record-level governance signals (a non-open access right, a rights statement naming community,
  cultural, Indigenous, CARE or Local Contexts terms, or a Local Contexts element) are about equally common in
  commitment and non-commitment repositories, within ±5 percentage points.
- **The result.** None of the 110 datasets in commitment repositories carries a signal, against 1.5% of the 9,523 in
  the others: a difference of −1.5 points (90% interval −4.8 to −0.5). The interval lies inside ±5, so the plan says
  Supported.
- **Why weakly.** Signals are rare everywhere, so the ±5-point margin is wide next to them. And validation judged 4
  of the 7 commitment repositories holding focus datasets to be "mention" (ArcticNet, the Canadian Cryospheric
  Information Network and the Canadian Polar Data Network, which share one set of policy pages, and DataStream).
  With the validated labels only 3 commitment repositories remain, fewer than the 5 the plan requires, so H2 would be
  Inconclusive (exploratory, D6).

## In plain terms

Research data about Indigenous peoples is held in hundreds of online archives. Indigenous groups have set out
principles for how such data should be governed, known as the CARE Principles: the data should benefit the
communities, and the communities should have a say in its use [A1]. We asked how much of this data sits in archives
that publicly say how they put such principles into practice. Examples are asking a community's consent before
granting access, or attaching labels a community has chosen.

We found about 40,000 datasets in the global DataCite registry that use Indigenous terms. About 10,000 are mainly
about Indigenous peoples, lands or knowledge. We then read the public policy pages of the archives that hold them.
Only about 1 in 100 of those datasets sits in an archive whose pages describe such a practice. A few archives do, for
example the University of Auckland's data repository and the University of North Carolina's Dataverse.

We set out to show that the share was below 1 in 4. It is far below, but we cannot formally say so. The computer
model that sorted the datasets was wrong about a third of the time when it called a dataset Indigenous-focused,
mostly on records about African peoples that our rules left out, and the plan set a minimum accuracy in advance.

Two cautions. An archive may govern data well without saying so on its website, so this measures public commitments,
not practice. And one university library, much of it digitised historical photographs, holds almost half of the
datasets. We publish counts by archive only, not a list of the datasets, so the study cannot serve as a finding aid.

## Data and definitions

**Harvest.** DataCite's REST API, queried on 2026-12-07 with the plan's lexicon (indigenous, First Nations,
Aboriginal, Māori, iwi and hapū, Torres Strait, Métis and Inuit, Sámi, Native American terms, Pacific peoples,
tribal, and ten named North American nations), resource type dataset. DataCite reported 48,349 hits when the harvest began, and
48,355 records were harvested [A4]. Each dataset's client was linked to its re3data record where the client gives one
(117 repositories) [A5].

**Datasets.** DOIs linked as versions of one another, and ICPSR study versions, were merged: 39,760 datasets, 4,860 of
them with more than one DOI. A dataset's repository is its DOIs' client, grouped by re3data identity.

**Focus classifier.** Qwen3-32B-AWQ, run locally (temperature 0), saw each dataset's titles, up to 400 words of
description and its subjects, but not its publisher or repository. It first named the Indigenous people concerned,
then chose "focus" (mainly about Indigenous peoples, lands or knowledge), "variable only" (Indigenous identity as one
variable among many, as in a census) or "not". The prompt was revised twice on a 100-record pilot, the limit the plan
allowed (D4, D5). Result: 10,369 focus, 1,080 variable only, 28,311 not.

**Policy pages.** For each repository: its re3data policy URLs, otherwise its homepage (from the client record or,
where that was empty, its DOIs' landing-page host; D3), plus up to 15 same-site links one hop away whose address or text
suggested policy, terms, deposit, governance or access. robots.txt was honoured, and blocks were not worked around.
Of 363 repositories, 196 had policy-like pages, 53 had pages with no policy content ("no policy found", counted as no
public commitment), and 114 could not be fetched.

**Policy classifier.** The same model read each repository's pages, with paragraphs naming Indigenous, CARE, First
Nations, Māori, Local Contexts, sovereignty, cultural or consent terms placed first (capped at 12,000 words). It chose
"commitment" (a mechanism stated as the repository's own policy [A2]), "mention" (Indigenous data or CARE mentioned,
no mechanism) or "none", and had to quote its evidence; a commitment whose quotes could not be found in the pages was
downgraded (1 case). Result: 9 commitment, 8 mention, 179 none.

**Statistic.** H1 is the dataset-weighted share of focus datasets in commitment repositories, among datasets whose
repository's pages could be read. Intervals come from a bootstrap that resamples repositories with all their datasets
(2,000 resamples, seed 20261207). Repositories whose pages failed to fetch hold 736 focus datasets (7.1%), under the
15% the plan allowed (guard a).

## Key results

![Figure 1](results/figures/fig1_status.png)

*Figure 1. Where the 10,369 Indigenous-focus datasets sit, by what the holding repository's public pages say about
Indigenous data governance (classifier labels). One library holds 4,638 of the datasets in the third bar.*

**Table 1. Confirmatory results.**

| | Estimate | Interval | Units | Rule | Verdict |
|---|---|---|---|---|---|
| H1 share of focus datasets in commitment repositories | 1.1% | 0.1% to 5.6% (95%) | 110 of 9,633 datasets; 7 of 148 repositories | < 25%, if guards pass | Inconclusive (guard b) |
| Guard (a): focus datasets in repositories whose pages failed to fetch | 7.1% | | 736 datasets | ≤ 15% | passes |
| Guard (b): focus precision against validation labels | 0.66 | 0.55 to 0.76 (Wilson) | 53 of 80 | ≥ 0.70 | **fails** |
| Guard (c): policy classifier kappa, commitment against not | 0.66 | | 40 repositories | ≥ 0.50 | passes |
| H2 difference in signal share, commitment minus other (points) | −1.5 | −4.8 to −0.5 (90%) | 7 against 141 repositories | inside ±5 | Supported |

**Table 2. Secondary analyses (preregistered; no verdicts).**

| | Share in commitment repositories | 95% interval | Datasets |
|---|---|---|---|
| S1 repositories instead of datasets | 4.7% (7 of 148) | 2.3% to 9.4% (Wilson) | |
| S2 leaving out the three largest holders | 4.0% | 0.5% to 10.8% | 2,729 |
| S3 variable-only datasets | 1.6% | 0.0% to 6.5% | 890 |
| S4 counting "mention" as commitment | 2.9% | 0.4% to 13.6% | 9,633 |
| S5 leaving out "no policy found" repositories | 1.2% | 0.1% to 6.0% | 9,349 |
| S6 DOIs instead of version-merged datasets | 1.0% | 0.1% to 4.7% | 11,178 DOIs |
| S7 without records matched only by tribal, tribe or tribes | 1.4% | 0.1% to 6.1% | 7,521 |
| S8 focus class replaced by the validation error rates | 0.9% | 0.1% to 3.8% | 9,157 (expected) |

Notes on the secondaries:
- **S2.** The three largest holders are the University of Southern California Digital Library (4,638 focus
  datasets), figshare (1,351) and Harvard Dataverse (915), none with a commitment. Without them the share of datasets
  whose repository could not be fetched rises to 21%, above guard (a)'s 15%.
- **S3.** Repositories that failed to fetch hold 17.6% of variable-only datasets.
- **S8.** It counts every dataset by its chance of being truly focus given its predicted class (0.66 for predicted
  focus, 0.11 for variable only and 0.10 for not), so it also counts the focus datasets the classifier missed.
- **S9, by signal.** Non-open access rights: 0% against 1.1% (difference −1.1 points, 90% interval −3.6 to −0.4).
  Rights statements with community or cultural terms: 0% against 0.02%. Local Contexts elements: 0% against 0.4%.

**What the commitments say.** Among the 7 commitment repositories holding focus datasets, the classifier recorded an
Indigenous data governance policy at 6, CARE at 4, community consent at 4 and protocol review at 3.

**Validation (G7).**

| | Focus classifier (240 datasets, 80 per predicted class) | Policy classifier (40 repositories) |
|---|---|---|
| Labeller agreement (kappa) | 0.88 (18 disagreements) | 0.78 (4 disagreements) |
| Classifier against final labels (kappa) | 0.65 | 0.66 (commitment against not); 0.62 (three classes) |
| Precision of the key class | focus 0.66 (53 of 80) | commitment 5 of 9 |
| Recall of the key class | focus 0.70 (weighted by stratum size) | 5 of 5 final commitments found |
| Main confusion | predicted focus, final "not": 26 of 80 | predicted commitment, final "mention": 4 of 9 |

All 9 predicted commitments were in the policy sample, plus 31 others drawn at random. The predicted "not" stratum
held 8 true focus datasets in 80, so about 2,800 focus datasets may sit among the 28,311 "not" labels. S8 counts them.

**Exploratory checks (D6, after the results; no verdict depends on them).**
- **E1, validated policy labels.** Using the adjudicated labels for the 40 validated repositories, 3 commitment
  repositories hold focus datasets (UNC Dataverse, the University of Auckland Data Repository and the University of
  Southern Queensland's research data collection). H1 becomes 0.4% (0.0% to 2.4%; 39 of 9,633), and H2's difference
  is unchanged (−1.5 points) but rests on 3 repositories.
- **E2, concentration.** The University of Southern California Digital Library holds 48% of the H1 denominator.
  2,083 of its 4,638 focus records mention photographs, images, negatives, prints or postcards in their title or
  description.
- **E3, precision by holder.** In the validation sample, 19 of the 41 predicted-focus datasets from the USC library
  are focus on the final labels, against 34 of the 39 from all other repositories.

## What this does and does not show

- **It measures public, machine-findable commitments, not practice.** A repository may govern Indigenous data through
  deposit agreements, curators' judgement or community partnerships it does not describe on its website. "No
  commitment" means only that none was found on the pages a careful crawler could read in December 2026. It is not
  evidence that any data are mishandled.
- **The precision failure is mostly about where the line is drawn.** Records about named African or Malagasy peoples
  were excluded by the labelling brief, and the classifier often included them. Whether such records count as
  Indigenous data is itself contested. Most of these errors sit in the USC library, which has no commitment, so they
  inflate the denominator, not the commitment count. Correcting for the classifier's errors in both directions gives
  0.9% (S8), still far from 25%.
- **One library shapes the headline.** Almost half of the H1 denominator is one university library's digitised
  collections, many of them historical photographs registered as datasets. The repository-weighted share (S1, 4.7%) and the
  share without the three largest holders (S2, 4.0%) say the same thing at a different scale: commitments are rare
  wherever one looks.
- **The commitment label is noisy at the margin.** Four of the classifier's nine commitments were judged mentions on
  validation. By the adjudicator's account, the shared Polar Data Catalogue pages name Inuit partners and protect
  traditional knowledge, and DataStream's governance policy says it is informed by CARE and similar principles, but
  neither states a mechanism of the repository's own as the brief defines one. The H1 share falls further with the validated labels (E1).
- **H2 says little.** Record-level signals are almost absent in every repository. The equivalence it finds is
  between two near-zero rates, and with validated labels the commitment group is too small for the plan's test.
- **Coverage.** 114 repositories could not be fetched: 44 returned empty pages (often pages built by scripts), 23
  were disallowed by robots.txt, 20 refused with HTTP 403, and 27 failed for other reasons. They hold 7.1% of focus
  datasets. The lexicon misses datasets that name only a nation not on the list.
- **Care.** Results are published by repository only. No list of individual Indigenous datasets is committed, because
  an index of holdings could serve as a finding aid. Indigenous data governance bodies such as the Global Indigenous
  Data Alliance, Te Mana Raraunga and the Maiam nayri Wingara collective may find the repository counts useful. The
  lab contacted no one.

## Deviations (full list in [deviations.md](deviations.md))

- **D1, before any record was read.** Harvest cap replaced by a watchdog; a sparse-fields fix; crawler details (robots.txt
  honoured, Indigenous-named links first, size caps); the downgrade rule for unverified "mention" quotes; the Local
  Contexts terms; the labellers' models.
- **D2, before any record was read.** The first watchdog failed, so the harvest ran without a cap for about 3.5 hours;
  slow DataCite pages.
- **D3, before any policy page was fetched.** 169 repositories had no homepage in their client record; their DOIs'
  landing-page host was used instead. Without it, guard (a) would have made H1 Inconclusive by construction.
- **D4 and D5, on the pilot only, before any main-run label.** The two prompt revisions the plan allowed: colonial
  subject headings alone no longer make a record Indigenous-focus, and the model names the people before choosing a
  class. Per-dataset label tables stay on the machine (plan section 8).
- **D6, after the results.** The validation procedure, the hand traces, the exploratory checks E1 and E2, and the
  analyst's reading of the focus false positives.

## Gates

- **G1, preregistration.** `plan.md` was committed at cd952dbc before any harvest, and the code at 6a31ebf8 before any
  record was read; `analyse.py`, `classify_policy.py` and `validation.py` are unchanged since. The focus classifier
  never saw the repository, and the policy classifier never saw holdings. The two label sets were joined only in
  `analyse.py`, after both were final: the focus labels were written by 00:02 on 2026-12-08 (`focus_labels.tsv`,
  sha256 9c3b72fe…), the policy labels at 03:15 (`policy_labels.tsv`, sha256 b85db831…), the validation scores at
  03:19:38 and `analysis.json` at 03:19:49. These are file times, not commits: the per-dataset focus labels are never
  committed (plan section 8).
- **G2, coverage.** `results/tables/coverage.json` accounts for every stage: 48,355 records harvested, 39,760 datasets
  labelled, 215 repositories with focus datasets (116 classified, 32 no policy found, 67 fetch failed), and 10,369 focus
  datasets (9,633 in H1, 736 held by repositories that failed to fetch).
- **G3, plausibility.** `results/plausibility.md`: reference points (no ranges were set in advance), four repositories
  and the H1 share re-derived with independent code, all exact, and invariants.
- **G4, error audit.** The validation in G7 is the audit of both classifiers.
- **G5, overclaim check.** `review/overclaim_check.md`.
- **G6, attributions.** `results/attribution_ledger.csv`: 5 claims; quotes in the git-ignored `data/attribution_quotes/`.
- **G7, blind labelling.** Two blind Claude Sonnet 5.5 labellers and a Claude Opus 5.5 adjudicator for both samples
  (table above).

## How to reproduce

```
cd research-lab/runs/ancestral-repository-indigenous-holdings-policy-gap
python3 -I code/harvest.py datacite && python3 -I code/harvest.py clients && python3 -I code/harvest.py re3data   # about 4 h, one request at a time
python3 -I code/merge.py                   # version merging -> data/datasets.jsonl
python3 -I code/crawl.py repos && python3 -I code/crawl.py crawl   # policy pages (12 h cap)
code/gpu_window.sh "python3 -I code/classify_focus.py main" 600     # needs a GPU and the Qwen3-32B-AWQ weights
python3 -I code/classify_policy.py packets
code/gpu_window.sh "python3 -I code/classify_policy.py run" 90
python3 -I code/validation.py focus_sample && python3 -I code/validation.py policy_sample   # then labellers
python3 -I code/validation.py score
python3 -I code/analyse.py && python3 -I code/coverage_build.py
python3 -I code/hand_traces.py && python3 -I code/explore_checks.py
```

The committed tables are `repositories.tsv` (one row per repository: counts by focus class, fetch state, policy class,
mechanisms), `policy_labels.tsv`, `policy_pages.tsv` (URLs and SHA-256 hashes, no page text), `repo_fetch_state.tsv`,
`validation.json`, `analysis.json`, `explore_checks.json` and `hand_traces.json`. The per-dataset focus labels are not
committed (plan section 8); a later machine regenerates them from the frozen prompt (sha256 e97ed1a2…) and can check
the result against the label table's sha256, 9c3b72fe04d1e8f7cda054fa1779caf825f527f961eeff152546ea0c589854a3.

## References

- [A1] Carroll SR, Garba I, Figueroa-Rodríguez OL, et al. 2020. The CARE Principles for Indigenous Data Governance.
  Data Science Journal 19:43. https://doi.org/10.5334/dsj-2020-043
- [A2], [A3] O'Brien M, Duerr R, Taitingfong R, et al. 2024. Earth Science Data Repositories: Implementing the CARE
  Principles. Data Science Journal 23:37. https://doi.org/10.5334/dsj-2024-037
- [A4] DataCite REST API. https://api.datacite.org/dois
- [A5] re3data.org API v1. https://www.re3data.org/api/v1/repositories
