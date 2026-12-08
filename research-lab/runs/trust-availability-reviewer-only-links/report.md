# Do the private review links in published papers still lead to the data? A census of five data repositories, 2015-2026

*A preregistered census of 14,268 reviewer-only data links in the availability statements of 13,133 open-access articles: 9.4% no longer lead to the data, 1.86 times the rate for DOIs to the same repositories (1.42 to 2.51), short of the threefold bar. A blind validation found the checker overcounted figshare failures; an exploratory re-check gives 7.6% and 1.51 times. 2,930 OSF links depend on private projects.*

**Verdict: H1 Refuted, fragile by the plan's validation rule; H2 Supported; H3 Pending.**
- **H1.** Reviewer-only links (private links meant for peer review) printed in published articles fail, meaning the
  data cannot be obtained today and no public successor linked to the article was found, **1.86 times** as often as
  DOIs to the same repositories, standardised by repository and publication year (95% interval 1.42 to 2.51). The
  preregistered bar was three times: the upper bound is below it, so H1 is Refuted. The lower bound shows an excess
  over DOIs (S1b).
- **H2.** **9.4%** of reviewer-only links fail (8.9% to 10.0%), above the 5% bar: Supported.
- **Validation (G7).** In a blind sample, the checker's failing calls on reviewer-only links were confirmed for 53 of
  73 (0.73, below the plan's 0.85 line). By the plan's rule and the correction committed before any label, H1 is
  therefore called fragile: corrected R is 1.32, with a range of 0.52 to 3.07 that crosses the bar. H2 holds (11.1%,
  7.5% to 18.0%).
- **Exploratory re-check (E1, decided after the results, D11).** Most of the errors are one checker fault that
  overcounts failures: figshare private links called empty although files were listed. Re-checking all 532 such links
  found files behind 365. With those states R is **1.51** (1.15 to 2.03) and H2 **7.6%** (7.1% to 8.2%), so both
  verdicts point the same way once that fault is corrected.
- Neither confirmatory verdict changes if links rated unverifiable count as failures or passes (S7), or under either
  bound for the successor searches the deadline left undone (S9). H3, whether 2,930 private OSF projects reached by
  view-only links still serve files after OSF goes read-only, is tested after 2027-03-01.

Review: pending (reviewer Claude Opus 5.5, `claude-opus-5-5`).

## In plain terms

When researchers submit a paper, they often give peer reviewers a private link to their data, because the data are
not public yet. The link is meant to be swapped for a permanent public one, such as a DOI, when the paper is
published. This study counted how often the private link is still what readers get, and whether it still works.

We searched open-access articles from 2015 to 2026 for private links to five data repositories (OSF, figshare,
Dryad, Zenodo and Mendeley Data) and found 14,268 in the data sections of 13,133 published articles. A program
visited each one on 6-8 December 2026, and for links that failed it looked for a public copy linked to the article.

The program found that 9.4% of the private links lead nowhere useful: the record is gone, empty or behind a login,
and no public copy was found. A blind check of a sample showed that it had wrongly called some figshare links empty;
re-checking those gives about 7.6%. Either way that is more than the study's 5% bar. Allowing for repository and
year, private links fail about 1.5 to 1.9 times as often as ordinary DOIs to the same repositories. The bar was three
times, so that part of the hypothesis is refuted, though the sample check makes this call less certain. Dryad's private links failed most often (35%).

Roughly another 40% still work, but only through the private link: no public copy was found. On OSF,
2,930 links open private projects with no public copy. OSF becomes read-only in February 2027, and its operator expects to remove private
projects later, with a year's notice. A follow-up check after March 2027 is planned.

No article or author is named. The findings concern a gap in publishing checks, not individual researchers.

## Abstract

Reviewer-only links give peer reviewers access to unpublished data; publication should replace them with a public
record. We preregistered H1: in published articles, reviewer-only pointers fail at least three times as often as DOI
pointers to the same repositories; H2: at least 5% fail; H3 (prospective): OSF private projects reached by view-only
links still serve files after OSF becomes read-only. Europe PMC queries for five repositories' private-link patterns
gave 21,988 open-access articles from 2015-2026; a seeded sample of 9,988 articles citing the same repositories by DOI
formed the comparison. A regex extractor found 14,286 in-scope reviewer-only and 6,814 in-scope DOI pointers (data-
or code-availability sections). One resolve-and-inspect checker per repository assigned each pointer a state on
2026-12-06 to 12-08; a successor search (DataCite, Zenodo, figshare, Dryad) looked for public deposits linked to the
article, and stopped at its deadline with 76% of articles searched (D7, D8). F1 (data not obtainable today, no
successor) was 9.4% for reviewer-only pointers and 4.9% for DOIs; the standardised ratio is R = 1.86 (1.42 to 2.51;
article-cluster bootstrap), so H1 is Refuted and H2 Supported. A blind validation of 300 pointers (two labeller roles,
kappa 0.97) confirmed only 73% of failing calls on reviewer-only links, so by the plan's rule H1 is fragile (corrected
R 1.32, range 0.52 to 3.07); most errors were figshare private links wrongly called empty, and an exploratory re-check
of all 532 of them (365 had files) gives R = 1.51 (1.15 to 2.03) and 7.6%. Dryad share links failed most (35%), OSF
view-only links least (2.5%). Most DOI failures (267 of 380 before the successor search) are DOIs reserved but never
registered. Of 6,738 OSF reviewer-only pointers, 2,930 open private projects with no public successor: the frozen H3
set.

## What was asked

Data availability statements are meant to tell readers where the data are. Links that work only for reviewers break
that promise if they reach the published record, because the deposit was never made public, or because the private
link stops working. Earlier automated work on PLOS ONE statements from 2014-2016 retrieved 80% of resources
automatically, with DOIs doing best (Federer 2022; ledger A4); a 2026 working paper on MRC-funded articles found
nearly 10% of DOIs did not resolve (ledger A5). Neither separated reviewer-only links. The question became time
sensitive when the Center for Open Science announced that OSF projects become read-only after 19 February 2027 and
that it anticipates removing private projects later, with 12 months' notice (ledger A1, A2).

## Data and method

- **Articles.** Europe PMC open-access articles with full text (`OPEN_ACCESS:y AND IN_EPMC:y`), first published
  2015-2026, harvested 2026-12-06 (ledger A6).
  - **RO group:** every article returned by five queries for reviewer-only link patterns (OSF `view_only`, figshare
    `/s/`, Dryad share or review links, Zenodo token or preview links, Mendeley Data drafts), minus 29 probe articles:
    21,988 articles.
  - **DOI group:** per repository, a seeded sample of 2,000 articles from that repository's DOI-prefix query,
    excluding RO-group and probe articles: 9,988 articles (12 were sampled for two repositories).
  - Full-text XML came from PMC's open-access S3 bucket, with Europe PMC as a fallback (D4); 9 articles had none.
- **Pointers.** A pointer is a unique (article, normalised target) pair found by regex in the XML. The primary scope
  is pointers inside a data- or code-availability section; S6 widens it to anywhere outside the reference list.
- **States.** Each pointer was checked once by one code path per repository, the same for both groups (plan section
  0): `OK_PUBLIC` (public record with a downloadable file), `OK_KEY_ONLY` (files only through the link's key),
  `FAIL_GONE` (deleted, 404, or a DOI the handle system does not know: responseCode 100, ledger A3), `FAIL_EMPTY` (no
  downloadable file), `FAIL_AUTH` (login only) or `UNVERIFIABLE` (excluded; S7). Keys were used but never stored in
  plain form outside the run's private data; no deposit file was downloaded.
- **Successor search.** For every pointer in a failing or key-only state: DataCite related identifiers, Zenodo,
  figshare and Dryad searches on the article DOI. The search ran in random order and stopped at its deadline with
  8,097 of 10,590 article DOIs searched. D7 fixed in advance how unreached articles count: each failing pointer
  takes the no-successor share among searched pointers in its group, form, repository and year band (implemented
  in D8, before any main statistic); S9 bounds this.
- **Measures.** F1 (primary): a `FAIL_*` state and no successor. F2: F1, or `OK_KEY_ONLY` with no successor.
- **H1 statistic.** R = observed F1 among RO pointers ÷ expected F1, the expectation applying the DOI group's F1 rate
  in each repository × year-band stratum (2015-19, 2020-21, 2022-23, 2024, 2025-26; strata with fewer than 30 DOI
  pointers use the repository's pooled rate). 95% interval: percentile bootstrap resampling articles within each
  group, B = 2,000. Supported if the lower bound ≥ 3, Refuted if the upper bound < 3. A synthetic check at the real
  structure gave coverage 0.93 to 0.96, so no widening applied (plan section 3).
- **H2.** Pooled F1 share of RO pointers with an article-cluster bootstrap; Supported if the lower bound ≥ 5%.

## Results

### Confirmatory

| | Estimate | 95% interval | Bar | Verdict |
|---|---|---|---|---|
| H1, standardised ratio R (RO ÷ expected at DOI rates) | **1.86** (1,341.4 observed, 722.1 expected) | 1.42 to 2.51 | lower ≥ 3 / upper < 3 | **Refuted** |
| S1b, any excess over DOIs | lower bound above 1 | | | yes |
| H2, F1 share of RO pointers | **9.4%** (14,268 pointers, 13,133 articles) | 8.9% to 10.0% | lower ≥ 5% / upper < 5% | **Supported** |
| H3, OSF at-risk set still serving files after 2027-03-01 | frozen: 2,930 pointers | | lower ≥ 95% / upper < 95% | **Pending** |
| G7 audit-corrected R (plan section 5) | 1.32 | 0.52 to 3.07 (Wilson bounds at their extremes) | | H1 **fragile** |
| G7 audit-corrected H2 | 11.1% | 7.5% to 18.0% | | H2 holds |
| E1 (exploratory, D11): R with figshare re-check | 1.51 (1,087.4 observed, 722.1 expected) | 1.15 to 2.03 | | Refuted |
| E1: H2 | 7.6% | 7.1% to 8.2% | | Supported |

The DOI comparison has 6,417 pointers in 5,647 articles; its F1 is 4.9%.

### By repository (S1; Figure 1, Figure 2)

| Repository | RO pointers | RO F1 | DOI pointers | DOI F1 | RO pointers still private (`OK_KEY_ONLY`) |
|---|---|---|---|---|---|
| OSF | 6,738 | 2.5% | 665 | 3.2% | 46.3% |
| figshare | 5,518 | 9.6% (E1: 5.0%) | 1,680 | 4.7% | 60.8% (E1: 66.3%) |
| Dryad | 1,597 | 35.2% | 1,601 | 7.7% | 6.4% |
| Zenodo | 283 | 24.6% | 1,357 | 3.4% | 10.2% |
| Mendeley Data | 132 | 8.2% | 1,114 | 3.9% | 0% |

Rates are crude, with failing pointers of unsearched articles at D7's imputed values; Wilson intervals are in
`results/tables/s1_rates.csv`. The figshare row is overstated by the checker fault found in validation; E1's values
are in brackets.
- **Dryad.** Of 1,409 Dryad share links, 639 (45%) now return nothing and 661 (47%) lead to a published dataset.
- **OSF.** Half of the view-only links (3,430 of 6,738) now open public projects; 3,121 open private projects with
  files, through the key only.
- **F2.** Counting links that still work only through the key, 48.7% of reviewer-only pointers are not in the
  permanent public record (F1 9.4% plus 39.3% key-only with no successor; after E1, 7.6% plus 41.1%).

### Secondary analyses

- **S2, prevalence.** Reviewer-only pointers rose from 162 in 2015 articles to 2,841 in 2025 articles; their F1 was
  6.4% (2015-19), 9.7% (2020-21), 10.4% (2022-23), 12.8% (2024) and 8.6% (2025-26).
- **S3, DOIs reserved but never registered.** 849 of 14,417 checked DOI-form pointers (5.9%) answer responseCode 100:
  Dryad 13.4%, Mendeley 6.1%, figshare 5.1%, Zenodo 1.2%, OSF 0%. They are 9.9% of DOIs printed in RO-group articles
  and 4.6% of the DOI group's own pointers, and 267 of the DOI group's 380 failures before the successor search. A
  live re-query of 20 sampled DOIs agreed in every case (results/plausibility.md section 4).
- **S4, OSF at-risk census.** 2,930 of 6,738 OSF reviewer-only pointers (43.5%) open a private project through the
  key and have no successor. They sit in 2,900 articles; for 2,763 of them these are the article's only in-scope
  data pointers. By publication year they rise to 696 (2025) and 727 (2026) (Figure 3). By publisher the largest
  counts are Nature Publishing Group (455), PLOS (385), Frontiers (380) and MDPI (356); counts track publishing
  volume and are not rates.
- **S5, landing URLs against DOIs.** R = 0.88 (0.54 to 1.29; 1,243 landing URLs): no difference.
- **S6, scope.** Counting pointers anywhere outside the reference list: R = 1.93 (1.58 to 2.44), H2 8.8% (8.4% to
  9.3%); both verdicts unchanged.
- **S7, unverifiable checks** (23 pointers in the H1 and H2 sets). As failures: R 1.88 (1.43 to 2.56), H2 9.5%; as passes: R 1.85 (1.42 to
  2.52), H2 9.4%. Not fragile.
- **S8, successor contribution.** The search moved RO F1 from 11.0% (1,575 raw failures) to 9.4%, and DOI F1 from
  5.9% (380) to 4.9%.
- **S9, bounds on the unsearched successors** (2,493 of 10,592 articles needing a search). If every unreached search
  had found a successor: R 1.64 (1.22 to 2.27), H2 7.0% (6.6% to 7.4%). If none had: R 1.90 (1.45 to 2.52), H2 9.8%
  (9.3% to 10.5%). Both verdicts hold at both bounds.

## Validation (G4, G7)

**Design.** A stratified random sample of 300 checked pointers, 75 in each of four strata (reviewer-only links the
pipeline called failing or OK; DOIs called failing or OK; seed 20261206). On 2026-12-08, one to two days after the
checks, an independent route visited each pointer as printed in a headless browser and recorded the status, final
URL, title, visible text and download links, with keys masked (D10). Two blind labeller roles (Claude Sonnet 5.5,
four agents per role, one packet each) chose one of six descriptions per item from that evidence alone, without the
pipeline's state or the stratum; 10% of items were shown twice with the options reversed. A label counts when both
roles agree on it and neither chose "cannot tell".

**Agreement between labellers.** 97.7% (kappa 0.97); order-swap repeats agreed 30 of 30 for each role (at least one
agent mapped options to fixed codes before judging, so the repeats say little about position bias). 290 of 300 items
have an agreed label; 10 do not (6 disagreements, 4 "cannot tell" by both or one).

**Agreement of the pipeline with the labels** (fail versus OK; `results/tables/g7_validation.json`):

| Stratum | Items with a label | Agree | Share (Wilson 95%) |
|---|---|---|---|
| RO, pipeline FAIL | 73 | 53 | **0.73** (0.61 to 0.82) |
| RO, pipeline OK | 71 | 67 | 0.94 (0.86 to 0.98) |
| DOI, pipeline FAIL | 75 | 74 | 0.99 (0.93 to 1.00) |
| DOI, pipeline OK | 71 | 68 | 0.96 (0.88 to 0.99) |

The exact state agreed for 250 of the 290 items.

**The plan's rule.** Precision of a failing call is below 0.85 for reviewer-only links, so the audit-corrected
values are reported (plan section 5; `code/g7_corrected.py`, committed before any label; `results/tables/
g7_corrected.json`). The correction rescales each group's raw failures by the precision of its failing calls and
adds the OK calls the labels contradict, then applies the successor search's effect (S8). Corrected R is **1.32**
(range 0.52 to 3.07, taking every Wilson bound at its least favourable value) and corrected H2 is **11.1%** (7.5% to
18.0%). The corrected range for R crosses 3, so **H1's verdict is fragile**; H2's verdict holds.

**Where the errors are** (G4 error audit, D11).
- **Figshare private links called "no files".** 18 of the 20 failing calls the labels contradict are figshare `/s/`
  links where the labellers saw files listed for download through the link. All 532 figshare `FAIL_EMPTY` records come
  from the D5 re-check run, and the first run had found files for 190 of them: the checker's file test missed listed
  files intermittently (most likely because the file list had not yet rendered), and it never counted folder
  downloads. This error inflates the
  reviewer-only failure count, so it pushes R and H2 up.
- **OSF pages without a file list.** 6 of the 7 OK calls the labels contradict are OSF projects whose files the API
  found but whose captured overview page lists none (OSF lists files on another tab). These are more likely limits of
  the capture than pipeline errors, but the committed correction counts them as errors, and because OK calls are
  numerous they widen the corrected range most.
- The rest: one Dryad DOI called empty that shows files, one Dryad and one Zenodo private link called gone that open
  a private record, and one Mendeley DOI called public that the capture found missing.

**Exploratory re-check (E1, D11, after all results).** All 532 figshare private links in `FAIL_EMPTY` were visited
again on 2026-12-08 with the longer page wait of D10, counting folder downloads as files
(`code/e1_figshare_recheck.py`). 365 now list files through the link (`OK_KEY_ONLY`), 163 still list none and 4 are
gone. Substituting these states and re-running the unchanged analysis (`code/e1_apply.py`, whose null run reproduces
the confirmatory numbers exactly; `results/tables/e1_summary.json`) gives R = 1.51 (1.15 to 2.03) and H2 = 7.6% (7.1%
to 8.2%). Figshare's reviewer-only F1 falls from 9.6% to 5.0%, against 4.7% for figshare DOIs. Both verdicts hold
under E1's S7 variants and at both S9 bounds (R 1.32, 0.97 to 1.85, if every unreached search had found a successor;
1.54, 1.16 to 2.07, if none had), though at the first bound the excess over DOIs is no longer certain. E1 corrects
only the error mode found: it does not re-check the 163 links still called empty or other repositories' failures,
and it was decided after the results.

## Figures

![Figure 1](results/figures/fig1_f1_by_repo.png)

*Figure 1.* F1 by repository, reviewer-only links against DOIs (confirmatory states; the figshare reviewer-only bar is
overstated, 5.0% after E1). Caption: `results/figures/fig1_f1_by_repo.txt`.

![Figure 2](results/figures/fig2_states_ro.png)

*Figure 2.* What the checker found behind reviewer-only links, by repository (confirmatory states; figshare's "record
with no files" share is overstated: after E1, 365 of its 532 such links list files through the key). Caption:
`results/figures/fig2_states_ro.txt`.

![Figure 3](results/figures/fig3_osf_at_risk_years.png)

*Figure 3.* The frozen H3 set by publication year. Caption: `results/figures/fig3_osf_at_risk_years.txt`.

## What it does and does not show

**It shows:**
- **Reviewer-only links fail more often than DOIs, but not three times as often.** R = 1.86 (1.42 to 2.51) as
  preregistered, 1.51 (1.15 to 2.03) after the E1 re-check; the plan's validation rule calls the verdict fragile. The
  excess is largest for Dryad and Zenodo private links; OSF view-only links fail no more often than OSF DOIs, and after
  E1 neither do figshare private links.
- **Between about one in thirteen and one in eleven fails outright.** 7.6% (E1) to 9.4% (as checked) of
  reviewer-only links lead to no obtainable data and no linked public copy.
- **Nearly half are outside the public record.** 48.7% either fail or still work only through a private key.
- **The DOI comparison mostly fails for one reason.** Most failing DOIs were reserved and never registered, so the
  comparison is with an imperfect baseline.

**It does not show:**
- **That data are lost.** A deposit not linked to the article by DOI is invisible to the successor search, which
  biases F1 upward in both groups (plan section 8); and authors may share data on request.
- **That files open or match the paper.** "Downloadable" means a file is listed and offered (plan section 8).
- **Anything about authors or journals individually.** No article or author is named; publisher counts track volume.
- **What OSF will do.** H3 tests only the read-only step; COS has announced no date for removing private projects.
- **Beyond open-access, Europe PMC-indexed articles,** which are mostly life sciences.

**Limits found during the run.**
- **The figshare private-link checker failed intermittently** (G7, D11): its file test sometimes missed files that
  were listed, most likely because the page's file list had not yet rendered, and it ignored folder downloads. The confirmatory R and H2 include this error; E1
  corrects most of it, after the results.
- **The validation capture often shows no OSF file list** (the project overview page lists files on another tab), so
  some OK calls look wrong to the labellers; the committed correction counts them as errors, which widens its range.
- The successor search stopped at its deadline with 76% of articles searched. D7's estimator relies on the random
  search order (the searched articles are a random sample of those needing a search), and S9 bounds it.
- The DOI group's failures are dominated by never-registered DOIs (S3), which the plan counts as `FAIL_GONE`. Leaving
  them aside (exploratory), the DOI group's raw failure rate would be 1.8% (113 of 6,417).

## Deviations (full list in [deviations.md](deviations.md))

| # | When | What | Before or after results |
|---|---|---|---|
| D1 | 2026-12-06 10:58 | Pilot set and the scope heading rule | Before any confirmatory check |
| D2 | 2026-12-06 11:05 | Extraction and OSF fixes from the pilot | Before |
| D3 | 2026-12-06 11:09 | Throughput and harvest robustness | Before |
| D4 | 2026-12-06 11:15 | Full text from PMC's open-access S3 bucket first | Before |
| D5 | 2026-12-06 20:48 | Two checker bugs (figshare throttling read as login; typographic dashes); affected targets re-checked, first versions kept | After checks began; before any statistic |
| D6 | 2026-12-07 17:21 | OSF checks continue past the 30 h cap to the plan's stopping time | Before any statistic |
| D7 | 2026-12-08 08:00 | First-version check files never read; successor search parallel, random order, to 15:00, with a rule for unreached articles | Before any statistic |
| D8 | 2026-12-08 15:14 | D7's estimator implemented; S9 bounds added | Before any main statistic |
| D9 | 2026-12-08 15:27 | What is committed (aggregates and the H3 frozen set; no pointer-level states) | After; no number changes |
| D10 | 2026-12-08 15:36 | Validation capture: page-load wait and three parallel shards; 13 timeout-only captures redone | After the main results; before any label |
| D11 | 2026-12-08 15:59 | G7 result (H1 fragile by the committed correction); exploratory re-check of 532 figshare links called empty (E1) | After all results; E1 exploratory |

## Gates

- **G1 (leakage).** Plan section 4: the check code path is shared by both groups, check order is randomised, the
  successor search runs after states are assigned, and labellers see evidence only.
- **G2 (coverage).** `results/tables/coverage.json` (`code/coverage_build.py`): every stage from the ID harvest to the
  analysis sets reconciles; 12 Zenodo-DOI IDs short of the API's hitCount; 9 articles without XML; 46 unverifiable
  checks (23 in the H1 and H2 sets); 2,493 unreached successor searches imputed (D7).
- **G3 (plausibility).** `results/plausibility.md`: five of seven expected ranges met, two missed and explained (OSF
  key-only 46.3% against 50-90%; never-registered DOIs 5.9% against under 2%, confirmed live); an independent plain
  Python re-implementation reproduces R, H2 and every imputed value exactly; three hand traces.
- **G4, G7 (validation).** Section "Validation": two blind labeller roles (kappa 0.97); failing calls on
  reviewer-only links confirmed for 0.73, below 0.85, so H1 is fragile by the plan's rule; error audit by repository;
  E1.
- **G5 (overclaiming).** `review/overclaim_check.md`.
- **G6 (attribution).** `results/attribution_ledger.csv`, 6 claims; `attribution.py check` passes.

## How to reproduce

```
cd research-lab/runs/trust-availability-reviewer-only-links
# The link checks were time-stamped observations (2026-12-06 to 12-08) and cannot be re-run with the same result.
# Their outputs, the pointers (with keys) and the successor search are in archive/private_checks_pointers.tar.zst.age,
# encrypted to the lab owner's age key (archive/README.md). With the key:
age -d -i <key file> archive/private_checks_pointers.tar.zst.age | zstd -dc | tar -C data -xf -
python3 -I code/analyse.py main            # H1, H2, S1-S9, H3 frozen set (numpy)
python3 -I code/coverage_build.py          # G2
python3 -I code/g3_checks.py               # G3 re-implementation, ranges, invariants, handle spot check (live)
python3 -I code/report_numbers.py
python3 -I code/figures.py                 # matplotlib
age -d -i <key file> archive/private_validation_e1.tar.zst.age | zstd -dc | tar -C data -xf -   # G7 and E1 data
python3 -I code/validation.py score        # G7 agreement (sample, capture and packets steps already run)
python3 -I code/g7_corrected.py            # plan section 5 correction
python3 -I code/e1_apply.py                # E1 (exploratory); --null reproduces the confirmatory H1 and H2
python3 -I code/build_report_html.py
# Without the key: harvest.py, extract.py and the check_* scripts rebuild a new census on the day they are run.
```

## References

- Center for Open Science. OSF changes. https://www.cos.io/osf-changes (A1, A2)
- Corporation for National Research Initiatives. Handle proxy server system: HTTP JSON REST API.
  https://www.handle.net/proxy_servlet.html (A3)
- Federer LM (2022). Long-term availability of data associated with articles in PLOS ONE. PLOS ONE 17(8): e0272845.
  https://doi.org/10.1371/journal.pone.0272845 (A4)
- UK Reproducibility Network (2026). Monitoring data availability statements and FAIR data practices in Medical
  Research Council (MRC)-funded research. Working paper 13. https://zenodo.org/records/22661030 (A5)
- Europe PMC REST API. https://www.ebi.ac.uk/europepmc/webservices/rest/search (A6)
