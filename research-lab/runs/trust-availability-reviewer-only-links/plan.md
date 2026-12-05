# Plan (preregistration): do reviewer-only links in published availability statements still lead to the data?

Lead: `trust-availability-reviewer-only-links` (Advancing Trust in Knowledge). Written 2026-12-06 from 10:40 NZDT,
after the scoping probes in `SCOPING.md` and before any pointer of the confirmatory set was checked.

## What had been seen before this plan

- **The lead.** Its text and the scout's Europe PMC counts (2026-12-02).
- **Population counts.** Today's Europe PMC counts per pattern (`SCOPING.md`).
- **The probe.** 52 reviewer-only links from 29 articles (the first 8 hits per pattern, mostly 2026), with their HTTP
  and API states (`SCOPING.md` table). The probe articles are excluded from the confirmatory set and used in the
  pilot.
- **DOI pointers.** None from the comparison group has been checked. Only one probe-article Zenodo DOI and two
  made-up DOIs were sent to the handle API.

## 0. Design

**Articles.**
- Europe PMC articles with open-access full text in Europe PMC (`OPEN_ACCESS:y AND IN_EPMC:y`).
- First publication year 2015 to 2026, harvested on 2026-12-06 or 07.
- Full-text XML comes from the Europe PMC REST `fullTextXML` endpoint.

**Pointers.** A pointer is a unique (article, normalised target) pair found by regex in the full-text XML (see
"Scope" below). Two families of target count:

1. **Reviewer-only (RO), by form:**
   - OSF: `osf.io/<id>...?view_only=<key>`.
   - figshare: `<host>.figshare.com/s/<hash>`, including institutional portals.
   - Dryad: `datadryad.org/(stash/)?share/<token>`, or `datadryad.org/(stash/)?review...`.
   - Zenodo: `zenodo.org/...(token|preview)=...`, or `zenodo.org/deposit/<id>`.
   - Mendeley Data: `data.mendeley.com/drafts/<id>`.
2. **Public forms, the comparison:**
   - **DOI pointers:** DOIs with prefix 10.5281/zenodo, 10.6084/m9.figshare, 10.5061/dryad, 10.17605/OSF.IO or
     10.17632 (Mendeley Data), whether written as `doi.org/...` URLs, `doi:` strings or bare DOIs.
   - **Landing URLs:** a repository URL that is neither RO nor DOI, e.g. `zenodo.org/records/<n>` without a token,
     `osf.io/<id>` without a key, or `figshare.com/articles/...`.

**Scope (primary).** Only pointers inside a data- or code-availability part of the article count:
- a `sec`, `notes` or `fn` element whose `sec-type`, `notes-type` or `fn-type` contains "data-availability",
  "availability" or "data-access", or whose `title` matches
  `/(data|code|software|materials?)\s+(and\s+\w+\s+)?(availability|access|sharing)|availability of data/i`;
- PLOS `custom-meta` "Data Availability";
- the JATS 1.3 `data-availability` element.

Pointers anywhere outside `ref-list` form the scope sensitivity (S6).

**Samples.**
- **RO group.** Every RO pointer in every article returned by the five RO queries (`SCOPING.md`), minus the 29
  probe articles.
- **DOI group.** Per repository, a seeded random sample (seed 20261206, shuffle of PMCIDs) of 2,000 articles from that
  repository's DOI-prefix query, excluding RO-group and probe articles. Their in-scope DOI pointers to that
  repository form the group.
- **Landing-URL group.** In-scope landing URLs in the same DOI-sample articles (secondary).

**Check (resolve and inspect).** One code path per repository, applied identically to every form; the only
form-specific part is presenting the key or token the pointer carries. Each pointer gets one state:

| State | Meaning |
|---|---|
| `OK_PUBLIC` | A public record with at least one downloadable file |
| `OK_KEY_ONLY` | Files reachable through the pointer, but the record is not public (OSF private node via `view_only`, figshare private item via `/s/`, Zenodo restricted record via token, Dryad unpublished dataset via share link) |
| `FAIL_GONE` | 404, 410, deleted, withdrawn, tombstone; a DOI the handle system doesn't know (responseCode 100: reserved, never published); a Mendeley draft with no published dataset |
| `FAIL_EMPTY` | The record resolves but offers no downloadable file: metadata only, all files embargoed or restricted, or a project with no files at root, in folders to depth 3 or in direct components |
| `FAIL_AUTH` | The pointer leads only to a login (e.g. OSF private node without a key; Mendeley draft) |
| `UNVERIFIABLE` | The check could not finish after 3 retries over at least 30 minutes (timeouts, 5xx, WAF block, rate limit). Never counted as a pass or a fail; reported per repository and group (G2) |

Repository checks:

| Repository | How it is checked |
|---|---|
| OSF | API v2 `nodes/<id>/` (with `?view_only=<key>` when the pointer carries one); `public` flag; files from `files/` providers, recursively to depth 3, then children to depth 1 |
| Zenodo | doi.org handle check for DOIs; `api/records/<n>` without the token: public with files gives `OK_PUBLIC`. If that is not public, the token page loads with a file list (`OK_KEY_ONLY`) or not |
| figshare | DOIs and landing URLs via public API `v2/articles/<id>`. `/s/` links via headless Chromium (Playwright, no credentials, 3 pages at a time): 404 page gives `FAIL_GONE`; the item is `OK_PUBLIC` if it is also public (its item id on the page or in a request returns 200 on the public API), otherwise `OK_KEY_ONLY` when the page lists at least one `ndownloader/files/<id>`, otherwise `FAIL_EMPTY` |
| Dryad | API v2 `datasets/<doi>` and the latest version's files; share links followed with redirects. A redirect to a published landing page gives the published DOI, checked as such |
| Mendeley Data | `public-api/datasets/<id>`; published only if `publish_date` is set, with at least one file. The status code is ignored, because made-up IDs return 200 |

**Successor search.** For every pointer in a `FAIL_*` or `OK_KEY_ONLY` state, in both groups:
- DataCite `relatedIdentifiers.relatedIdentifier:"<article DOI>"` restricted to the five repositories' DataCite
  clients or prefixes;
- the Zenodo search API on the article DOI;
- the figshare search API (`resource_doi`);
- the Dryad search on the article DOI.

A public record with at least one file found this way is a successor.

**Failure measures.**
- **F1 (primary): the data cannot be obtained today.** State in {`FAIL_GONE`, `FAIL_EMPTY`, `FAIL_AUTH`} and no
  successor.
- **F2 (secondary): not in the permanent public record.** F1, or `OK_KEY_ONLY` with no successor.

**Strata.** Repository × publication-year band: 2015-19, 2020-21, 2022-23, 2024, 2025-26.

## 1. Hypotheses and decision rules

**H1 (primary).** Reviewer-only pointers fail (F1) at least 3 times as often as DOI pointers to the same
repositories.
- **Statistic.** Standardised ratio R = observed F1 failures among RO pointers / expected F1 failures, where the
  expected count applies the DOI group's F1 rate in each stratum to the RO pointers in that stratum. RO pointers in a
  stratum where the DOI group has fewer than 30 checked pointers use the DOI rate of their repository pooled over
  years.
- **CI.** Percentile bootstrap, resampling articles (clusters) within each group independently, B = 2,000.
- **Rules:**
  - **Supported** if the lower 95% bound ≥ 3.
  - **Refuted** if the upper bound < 3.
  - **Inconclusive** otherwise. Also Inconclusive if the DOI group has zero expected failures overall, or if coverage
    fails (section 6).
- **Note.** The lead text paired "at least 3 times" with "lower bound above 1". This plan uses the lab's usual rule
  (the interval must clear the stated bar). "Any excess" (lower bound > 1) is reported as S1b.

**H2.** At least 5% of reviewer-only pointers fail (F1).
- **Statistic.** The pooled F1 share of RO pointers, with an article-cluster bootstrap CI (B = 2,000).
- **Rules:** Supported if the lower bound ≥ 0.05; Refuted if the upper bound < 0.05; Inconclusive otherwise.

**H3 (prospective, OSF).** The at-risk set is every RO OSF pointer in state `OK_KEY_ONLY` with no successor (private
nodes reachable only through a view-only key). It is frozen at analysis time: PMCID, node id, SHA-256 of the key.
- **Test.** On or after 2027-03-01 (after OSF goes read-only on 2027-02-19), re-extract the keys from the same
  articles' XML and re-run the OSF check. COS states that existing view-only links keep working.
- **Statistic.** The share of the frozen set still serving at least one file through its key, or now public with
  files, with a Wilson 95% interval.
- **Rules:** Supported if the lower bound ≥ 0.95; Refuted if the upper bound < 0.95; Inconclusive otherwise.
- **Pending until then.** Also reported then (descriptive): how many became public, were deleted, or lost files. A
  second descriptive re-check falls 12 months after any COS notice that private projects will be removed.

## 2. Secondary analyses (reported, not confirmatory)

- **S1.** F1 and F2 rates by repository × form (RO / DOI / landing URL), with Wilson intervals. S1b: H1's R against 1.
- **S2.** RO prevalence among articles with any in-scope repository pointer, by year and by publisher (top 10 by
  article count). Trends are described, not tested.
- **S3.** Reserved-but-never-registered DOIs (handle 100) by repository and year.
- **S4.** OSF at-risk census: articles whose only in-scope data pointers are private OSF nodes reached by a key, by
  year, publisher and broad field (from Europe PMC's journal subject where available).
- **S5.** Landing URLs against DOIs (R computed the same way).
- **S6.** Scope sensitivity: H1 and H2 recomputed with pointers anywhere outside `ref-list`.
- **S7.** `UNVERIFIABLE` sensitivity: H1 and H2 with all `UNVERIFIABLE` pointers counted as F1, then as passes.
  H1's verdict is called fragile if either changes it.
- **S8.** Successor contribution: the F1 rate before and after the successor search, by group.

## 3. Synthetic check (before the deciding analysis)

Simulate 500 datasets with the real harvest's structure but synthetic outcomes:
- the real numbers of pointers per article, repositories and year bands for both groups;
- F1 drawn with a true within-stratum ratio of 3 (and of 1), at DOI rates of 2% and 5%;
- article-level random effects (logit SD 1.0) so pointers within an article are correlated.

Report the bootstrap CI's coverage of the true R and the median bias. If coverage is below 0.90, widen the interval
by the factor that restores 0.95 coverage in the synthetic runs. Log this as a D-entry before the real analysis, and
report the unwidened interval as well.

## 4. Leakage audit (G1)

- **The outcome is the check state.** Fields that could correlate with it:
  - Repository and year: used as strata, not hidden.
  - Pointer form: the exposure. It is assigned by regex from the pointer text alone, before any check runs.
  - Publisher: reported in S2, not used in H1.
  - Check order: randomised (seed 20261206) within repository across both groups, so time of check doesn't track
    the group.
  - The same check code path serves both groups.
- **Probe articles.** The 29 articles whose links were seen in scoping are excluded from the confirmatory set and
  used only in the pilot.
- **Related units.**
  - An article can hold several pointers: the bootstrap resamples articles.
  - An article in the RO set is excluded from the DOI sample, so no article sits in both groups.
  - Two articles citing the same deposit stay as separate pointers. S1 reports how many deposits are shared.
- **Successor search.** It uses the same queries for both groups and runs only after the state is assigned.
- **Agent-judged step (G7 validation, section 5).** Two blind labeller subagents see the rendered evidence for each
  validation pointer: the final URL with keys replaced by `<key>`, the HTTP status, page text, the file list, and
  API fields. They do not see the pipeline's state or group. Label options are shown in a different random order
  per item and per labeller. An order-swap probe re-presents 10% of items to the same labeller with the options
  reversed; a label is kept only if both presentations agree, and the agreement rate is reported.
- **Later leaks.** Any leak found later becomes a D-entry, with the affected numbers recomputed.

## 5. Build, pilot and frozen choices

- **Code.** `harvest.py` (IDs and XML), `extract.py` (scope and pointers), `check_*.py` (one per repository),
  `successor.py`, `analyse.py`, `synthetic_check.py`. Committed before the confirmatory checks run.
- **Pilot.** The 29 probe articles, plus 100 RO and 100 DOI articles drawn from 2014 (out of the study years), are
  used to:
  - fix the scope rules;
  - settle the figshare zero-file case;
  - measure OSF and Zenodo throughput.

  Frozen choices go in `deviations.md` before the main checks.
- **Validation (G4, G7).** A stratified random sample of 300 confirmatory pointers: RO and DOI, by OK and FAIL
  states, failures oversampled. Two blind labellers (section 4). Report per-state precision with Wilson intervals,
  weighted back to the population, plus the confusion matrix. If F1 precision in either group is below 0.85, H1 and
  H2 are reported with the audit-corrected rates alongside, and the verdict is called fragile if they disagree.

## 6. Compute, stopping rule and dated obligation

- **Rates.**
  - Europe PMC ≤ 5 requests a second.
  - OSF ≤ 2 a second, with exponential back-off on 429 (up to 10 minutes).
  - Zenodo ≤ 100 a minute.
  - figshare 3 browser pages at a time.
  - Dryad and Mendeley ≤ 1 a second.
  - doi.org and DataCite ≤ 5 a second.
- **Caps.** 6 h for the harvest; 30 h for all checks together. Each stage runs detached with a recorded PID and a
  monitor.
- **Stopping rule.**
  - Checks run in random order. The analysis runs when every stage completes, or on 2026-12-08 at 09:00 NZDT,
    whichever is first. Pointers not reached count as "not reached (random order)" and are left out of
    denominators.
  - If fewer than 80% of either group's pointers in any repository are checked, H1 is Inconclusive (coverage). H2 is
    then computed only over repositories that pass.
- **Dated obligation.** H3 re-check on or after 2027-03-01 (`AGENTS.md` section 6 on publication).

## 7. Gates

- G2: coverage stages harvest, xml, extract, check (per repository), successor, analysis.
- G3: plausibility, with expected ranges set before the run (below) and three hand traces.
- G4 and G7: section 5.
- G5: `overclaim_check.py`.
- G6: the ledger covers the COS dates, the Europe PMC and repository APIs, the handle responseCode semantics, and
  the prior-art figures (Federer 2022; MRC 2026).

**Expected ranges (G3, set now).**

| Quantity | Expected |
|---|---|
| RO pointers after scope filtering | 8,000 to 20,000 |
| OSF share of RO pointers | 40 to 60% |
| DOI-group F1 | 1 to 10% |
| RO-group F1 | 3 to 30% |
| OSF RO pointers in `OK_KEY_ONLY` | 50 to 90% |
| `UNVERIFIABLE` | below 5% per repository |
| Reserved-never-registered DOIs | below 2% of DOI pointers |

## 8. Limits stated in advance

- Only open-access articles indexed with full text in Europe PMC (mostly life sciences).
- "Downloadable" means a file is listed and offered, not that it opens or holds what the paper says.
- Successor search misses deposits that aren't linked to the article by DOI. This biases F1 upward for both groups;
  S8 and the validation bound it.
- figshare private-link checks rely on a browser and on the page's markup.
- OSF state today says nothing about COS's undated removal. H3 tests only the read-only step.
- Keys and tokens are never committed (SHA-256 only), and no deposit file is downloaded. No author, publisher or
  repository is contacted, and no author is named.
- The findings concern a workflow gap (editorial checks before publication), not individual authors.
