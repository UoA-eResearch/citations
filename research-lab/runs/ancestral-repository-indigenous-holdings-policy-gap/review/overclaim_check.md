# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do the repositories that hold Indigenous research data say how they govern it? About 1% of Indigenous-focused datasets sit in repositories with a public governance commitment, but the verdict is Inconclusive because the dataset classifier missed its precision bar | analysis.json H1 share 0.0114, verdict Inconclusive; guard b true | Supported |  |
| 2 | standfirst | This study harvested every DataCite dataset record matching a lexicon of Indigenous terms (48,355 DOIs, merged into 39,760 datasets held by 363 repositories). | coverage.json datacite_records 48,355; merge_summary 39,760; counts.repositories 363 | Supported |  |
| 3 | standfirst | A local language model sorted the datasets into those mainly about Indigenous peoples, lands or knowledge, and read each repository's public policy pages for a stated Indigenous data-governance mechanism. | plan 2.3, 2.5; classify_focus.py, classify_policy.py | Supported |  |
| 4 | standfirst | Two blind labellers and an adjudicator checked samples of both. | validation.json focus n 240, policy n 40; D1 item 6, D6 item 1 | Supported |  |
| 5 | standfirst | The plan and the code were committed before any record was read; both label sets were frozen before they were joined. | git cd952dbc (plan), 6a31ebf8 (code) precede harvest; labels frozen in 56dbc342/afe4a235 and the 03:15 policy window before analyse.py | Supported |  |
| 6 | verdict | **Verdict: H1 Inconclusive, H2 Supported (weakly).** | analysis.json verdicts; 'weakly' per E1 and S9 | Supported |  |
| 7 | verdict | **H1 Inconclusive.** | analysis.json H1 verdict | Supported |  |
| 8 | verdict | **The hypothesis.** Fewer than 25% of Indigenous-focus datasets are held by repositories whose public pages state a governance commitment: CARE adherence, community consent for access or deposit, cultural-protocol review, Local Contexts labels or notices, or an Indigenous data governance policy. | plan section 1 H1 | Supported |  |
| 9 | verdict | **The result.** **1.1%** (95% interval 0.1% to 5.6%): 110 of the 9,633 Indigenous-focus datasets whose repository's pages could be read sit in the 7 commitment repositories, out of 148 repositories holding such datasets. | analysis.json H1 0.01142 [0.00145, 0.0556]; 110/9,633; 7 of 148 | Supported |  |
| 10 | verdict | **Why Inconclusive.** The plan makes H1 Inconclusive whatever the share if the dataset classifier's precision for "Indigenous-focus" is below 0.70 against the validation labels. | plan section 1 rule (b) | Supported |  |
| 11 | verdict | It is **0.66** (53 of 80; Wilson interval 0.55 to 0.76). | validation.json precision_focus 0.6625, Wilson [0.554, 0.757] | Supported |  |
| 12 | verdict | Without that guard the interval lies wholly below 25%, which the plan would call Supported. | H1 ci95 upper 0.0556 < 0.25; analyse.py verdict logic | Supported |  |
| 13 | verdict | **Every estimate is far below the bar.** Correcting for the classifier's error rates gives 0.9% (0.1% to 3.8%; S8). | analysis.json S8 0.00896 [0.00104, 0.0383] | Supported |  |
| 14 | verdict | Counting repositories instead of datasets gives 4.7% (S1), leaving out the three largest holders gives 4.0% (S2), and counting a mere mention as a commitment gives 2.9% (S4). | S1 0.0473; S2 0.0403; S4 0.0292 | Supported |  |
| 15 | verdict | With the validated policy labels in place of the classifier's, the share is 0.4% (exploratory, D6). | explore_checks.json E1 H1 0.00405 | Exploratory-labelled |  |
| 16 | verdict | **Most classifier errors sit on a definitional boundary, in one library.** By the analyst's reading, about 19 of the 26 false positives describe named African or Malagasy peoples, mostly colonial-era photographs and mission publications. | analyst's reading of the 26 false positives (D6 item 4); stated as such | Supported |  |
| 17 | verdict | The labelling brief excluded these: large ethnic groups and colonial-archive headings alone did not count. 22 of the 26 come from the University of Southern California Digital Library, where precision is 19 of 41; elsewhere it is 34 of 39 (0.87; exploratory, D6). | code/labeller_brief_focus.md v3 rules (D5) | Supported |  |
| 18 | verdict | **H2 Supported, weakly.** | analysis.json H2 verdict; E1 | Supported |  |
| 19 | verdict | **The hypothesis.** Record-level governance signals (a non-open access right, a rights statement naming community, cultural, Indigenous, CARE or Local Contexts terms, or a Local Contexts element) are about equally common in commitment and non-commitment repositories, within ±5 percentage points. | plan section 1 H2 | Supported |  |
| 20 | verdict | **The result.** None of the 110 datasets in commitment repositories carries a signal, against 1.5% of the 9,523 in the others: a difference of −1.5 points (90% interval −4.8 to −0.5). | analysis.json H2 share_commit 0, share_not 0.0148, diff -1.48, ci90 [-4.85, -0.53] | Supported |  |
| 21 | verdict | The interval lies inside ±5, so the plan says Supported. | plan section 1 H2 rule | Supported |  |
| 22 | verdict | **Why weakly.** Signals are rare everywhere, so the ±5-point margin is wide next to them. | H2 share_not 1.5%; S9 | Supported |  |
| 23 | verdict | And validation judged 4 of the 7 commitment repositories holding focus datasets to be "mention" (ArcticNet, the Canadian Cryospheric Information Network and the Canadian Polar Data Network, which share one set of policy pages, and DataStream). | explore_checks.json E1 relabelled; policy_pages.tsv: the three pdc clients fetched the same polardata.ca URLs | Supported |  |
| 24 | verdict | With the validated labels only 3 commitment repositories remain, fewer than the 5 the plan requires, so H2 would be Inconclusive (exploratory, D6). | explore_checks.json E1 H2 n_commit_repos 3; plan rule <5 -> Inconclusive | Exploratory-labelled |  |
| 25 | plain terms | Research data about Indigenous peoples is held in hundreds of online archives. | 215 repositories hold focus datasets (coverage repos_with_focus) | Supported |  |
| 26 | plain terms | Indigenous groups have set out principles for how such data should be governed, known as the CARE Principles: the data should benefit the communities, and the communities should have a say in its use [A1]. | [A1] | Supported |  |
| 27 | plain terms | We asked how much of this data sits in archives that publicly say how they put such principles into practice. | plan section 1 | Supported |  |
| 28 | plain terms | Examples are asking a community's consent before granting access, or attaching labels a community has chosen. | plan 2.5 mechanisms; [A2], [A3] | Supported |  |
| 29 | plain terms | We found about 40,000 datasets in the global DataCite registry that use Indigenous terms. | 39,760 datasets | Supported |  |
| 30 | plain terms | About 10,000 are mainly about Indigenous peoples, lands or knowledge. | focus 10,369 (classifier) | Supported |  |
| 31 | plain terms | We then read the public policy pages of the archives that hold them. | plan 2.4; crawl | Supported |  |
| 32 | plain terms | Only about 1 in 100 of those datasets sits in an archive whose pages describe such a practice. | H1 1.1% | Supported |  |
| 33 | plain terms | A few archives do, for example the University of Auckland's data repository and the University of North Carolina's Dataverse. | repositories.tsv commitment rows; validated commitments (E1) | Supported |  |
| 34 | plain terms | We set out to show that the share was below 1 in 4. | plan H1 | Supported |  |
| 35 | plain terms | It is far below, but we cannot formally say so. | H1 CI upper 5.6%; guard b | Supported |  |
| 36 | plain terms | The computer model that sorted the datasets was wrong about a third of the time when it called a dataset Indigenous-focused, mostly on records about African peoples that our rules left out, and the plan set a minimum accuracy in advance. | 27 of 80 predicted focus not focus (0.34); analyst's reading 19 of 26 African/Malagasy | Supported |  |
| 37 | plain terms | Two cautions. | - | Supported |  |
| 38 | plain terms | An archive may govern data well without saying so on its website, so this measures public commitments, not practice. | plan section 6 limits | Supported |  |
| 39 | plain terms | And one university library, much of it digitised historical photographs, holds almost half of the datasets. | E2: 4,638 of 9,633 (48%); 2,083 with image words | Supported |  |
| 40 | plain terms | We publish counts by archive only, not a list of the datasets, so the study cannot serve as a finding aid. | plan section 8; .gitignore focus_*.tsv | Supported |  |
| 41 | Key results | ![Figure 1](results/figures/fig1_status.png) *Figure 1. | figure | Supported |  |
| 42 | Key results | Where the 10,369 Indigenous-focus datasets sit, by what the holding repository's public pages say about Indigenous data governance (classifier labels). | fig1_status.txt; repositories.tsv | Supported |  |
| 43 | Key results | One library holds 4,638 of the datasets in the third bar.* | repositories.tsv client:usc.dl focus 4638, classified/none | Supported |  |
| 44 | Key results | **Table 1. | table caption | Supported |  |
| 45 | Key results | Confirmatory results.** | table caption | Supported |  |
| 46 | Key results | **Table 2. | table caption | Supported |  |
| 47 | Key results | Secondary analyses (preregistered; no verdicts).** Notes on the secondaries: | table caption; plan section 3 | Supported |  |
| 48 | Key results | **S2.** The three largest holders are the University of Southern California Digital Library (4,638 focus datasets), figshare (1,351) and Harvard Dataverse (915), none with a commitment. | analysis.json S2 top3 | Supported |  |
| 49 | Key results | Without them the share of datasets whose repository could not be fetched rises to 21%, above guard (a)'s 15%. | S2 missing_share 0.212 | Supported |  |
| 50 | Key results | **S3.** Repositories that failed to fetch hold 17.6% of variable-only datasets. | S3 missing_share 0.176 | Supported |  |
| 51 | Key results | **S8.** It counts every dataset by its chance of being truly focus given its predicted class (0.66 for predicted focus, 0.11 for variable only and 0.10 for not), so it also counts the focus datasets the classifier missed. | S8 p_true_focus 0.6625/0.1125/0.10 | Supported |  |
| 52 | Key results | **S9, by signal.** Non-open access rights: 0% against 1.1% (difference −1.1 points, 90% interval −3.6 to −0.4). | S9 nonopen 0 vs 0.0110, diff -1.10, ci90 [-3.64, -0.37] | Supported |  |
| 53 | Key results | Rights statements with community or cultural terms: 0% against 0.02%. | S9 rights_terms 0 vs 0.00021 | Supported |  |
| 54 | Key results | Local Contexts elements: 0% against 0.4%. | S9 local_contexts 0 vs 0.0037 | Supported |  |
| 55 | Key results | **What the commitments say.** Among the 7 commitment repositories holding focus datasets, the classifier recorded an Indigenous data governance policy at 6, CARE at 4, community consent at 4 and protocol review at 3. | analysis.json mechanisms_among_commitment_repos_with_focus | Supported |  |
| 56 | Key results | **Validation (G7).** All 9 predicted commitments were in the policy sample, plus 31 others drawn at random. | validation.json policy confusion: 9 commitment rows; n 40 | Supported |  |
| 57 | Key results | The predicted "not" stratum held 8 true focus datasets in 80, so about 2,800 focus datasets may sit among the 28,311 "not" labels. | validation.json per_predicted_class not: 8 of 80; 0.1 x 28,311 = 2,831 | Supported |  |
| 58 | Key results | S8 counts them. | S8 method | Supported |  |
| 59 | Key results | **Exploratory checks (D6, after the results; no verdict depends on them).** | labelled | Exploratory-labelled |  |
| 60 | Key results | **E1, validated policy labels.** Using the adjudicated labels for the 40 validated repositories, 3 commitment repositories hold focus datasets (UNC Dataverse, the University of Auckland Data Repository and the University of Southern Queensland's research data collection). | explore_checks.json E1 commitment_repositories | Exploratory-labelled |  |
| 61 | Key results | H1 becomes 0.4% (0.0% to 2.4%; 39 of 9,633), and H2's difference is unchanged (−1.5 points) but rests on 3 repositories. | E1 H1 0.00405 [0, 0.0238]; H2 diff -1.47, 3 repos | Exploratory-labelled |  |
| 62 | Key results | **E2, concentration.** The University of Southern California Digital Library holds 48% of the H1 denominator. 2,083 of its 4,638 focus records mention photographs, images, negatives, prints or postcards in their title or description. | E2 share_of_h1_denominator 0.481; with_image_words 2,083 | Exploratory-labelled |  |
| 63 | Key results | **E3, precision by holder.** In the validation sample, 19 of the 41 predicted-focus datasets from the USC library are focus on the final labels, against 34 of the 39 from all other repositories. | E3 19/41 vs 34/39 | Exploratory-labelled |  |
| 64 | What this does and does not show | **It measures public, machine-findable commitments, not practice.** A repository may govern Indigenous data through deposit agreements, curators' judgement or community partnerships it does not describe on its website. | plan section 6 | Supported |  |
| 65 | What this does and does not show | "No commitment" means only that none was found on the pages a careful crawler could read in December 2026. | plan section 6; crawl dates | Supported |  |
| 66 | What this does and does not show | It is not evidence that any data are mishandled. | plan section 8 framing | Supported |  |
| 67 | What this does and does not show | **The precision failure is mostly about where the line is drawn.** Records about named African or Malagasy peoples were excluded by the labelling brief, and the classifier often included them. | D6 item 4 (analyst's reading) | Supported |  |
| 68 | What this does and does not show | Whether such records count as Indigenous data is itself contested. | plan section 6 ('contestable boundary') | Supported |  |
| 69 | What this does and does not show | Most of these errors sit in the USC library, which has no commitment, so they inflate the denominator, not the commitment count. | E3; S8 0.9% | Supported |  |
| 70 | What this does and does not show | Correcting for the classifier's errors in both directions gives 0.9% (S8), still far from 25%. | analysis.json S8 0.00896 [0.00104, 0.0383] | Supported |  |
| 71 | What this does and does not show | **One library shapes the headline.** Almost half of the H1 denominator is one university library's digitised collections, many of them historical photographs registered as datasets. | E2 48%; 2,083 of 4,638 with image words ('many') | Supported |  |
| 72 | What this does and does not show | The repository-weighted share (S1, 4.7%) and the share without the three largest holders (S2, 4.0%) say the same thing at a different scale: commitments are rare wherever one looks. | S1, S2 | Supported |  |
| 73 | What this does and does not show | **The commitment label is noisy at the margin.** Four of the classifier's nine commitments were judged mentions on validation. | E1; policy confusion commitment->mention 4 | Supported |  |
| 74 | What this does and does not show | By the adjudicator's account, the shared Polar Data Catalogue pages name Inuit partners and protect traditional knowledge, and DataStream's governance policy says it is informed by CARE and similar principles, but neither states a mechanism of the repository's own as the brief defines one. | adjudicator's reasons for P008 (polardata.ca pages) and P022 (DataStream), data/validation/policy; stated as the adjudicator's account | Supported |  |
| 75 | What this does and does not show | The H1 share falls further with the validated labels (E1). | E1 0.4% < 1.1% | Exploratory-labelled |  |
| 76 | What this does and does not show | **H2 says little.** Record-level signals are almost absent in every repository. | S9 shares near 0 | Supported |  |
| 77 | What this does and does not show | The equivalence it finds is between two near-zero rates, and with validated labels the commitment group is too small for the plan's test. | H2 0 vs 1.5%; E1 3 repos | Supported |  |
| 78 | What this does and does not show | **Coverage.** 114 repositories could not be fetched: 44 returned empty pages (often pages built by scripts), 23 were disallowed by robots.txt, 20 refused with HTTP 403, and 27 failed for other reasons. | repo_fetch_state.tsv reasons: empty 44, robots 23, http_403 20, other 27 | Supported |  |
| 79 | What this does and does not show | They hold 7.1% of focus datasets. | H1 missing_share 0.071 | Supported |  |
| 80 | What this does and does not show | The lexicon misses datasets that name only a nation not on the list. | plan section 6 | Supported |  |
| 81 | What this does and does not show | **Care.** Results are published by repository only. | plan section 8 | Supported |  |
| 82 | What this does and does not show | No list of individual Indigenous datasets is committed, because an index of holdings could serve as a finding aid. | plan section 8; .gitignore | Supported |  |
| 83 | What this does and does not show | Indigenous data governance bodies such as the Global Indigenous Data Alliance, Te Mana Raraunga and the Maiam nayri Wingara collective may find the repository counts useful. | plan section 8 | Supported |  |
| 84 | What this does and does not show | The lab contacted no one. | AGENTS.md conduct; plan section 8 | Supported |  |
