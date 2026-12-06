# Scoping and lead check: open screen for near-duplicate peer-review reports

Written 2026-12-06 23:40 NZDT, before `plan.md` and before any report text was compared across manuscripts.

## Why this lead

AGENTS.md section 8 ranks Signature Research Area leads by value minus cost. This lead is tied at +1 with several
others and wins the tie on value (6). It is `advancing-trust-in-knowledge`.

## Novelty (re-checked 2026-12-06)

- **OpenAlex searches**, 2024-2026 works: duplicate, recycled or copied review reports, and review-report
  similarity. No open screen across publishers' public review corpora turned up, and no study that tests the flag
  against later outcomes.
- **Web search** (extended), duplicate peer reviews in 2026:
  - IOP Publishing's internal Duplicate Review Checker, announced May 2026, screens its own private reports. It flags
    reports with more than 60% overlap.
  - A Nature news item on that tool carries a correction saying PLOS flagged 55 articles with editorial notes or
    expressions of concern.
  - No public dataset or outcome validation from either.
- **The lead's own record** (Day 2022, Piniewski et al. 2024, Oviedo-García, Aquarius & Bishop 2026) is unchanged.
  The gap holds: there is no open, reproducible screen with outcome validation.

## Feasibility

| Source | Probe (2026-12-06 23:3x, single requests, UA "research-lab (open-data study)") | Status |
|---|---|---|
| allofplos (PLOS XML with review sub-articles) | Already on disk from `trust-plos-reviewer-verdicts-predict-amendments` (snapshot dated 2026-01-21, SHA-256 431fb8d5...) | in reach |
| PLOS notice harvest and Retraction Watch | Same run: notices to the 2026-12-05 cutoff; Crossref's Retraction Watch CSV fetched 2026-12-05 | in reach |
| F1000-platform version XML | `f1000research.com/articles/6-588/v2/xml` returned 200 | in reach |
| eLife reviewed preprints (EPP API) | `prod--epp.elifesciences.org/api/preprints/108748v2` returned 200 | in reach |
| Crossref REST (enumeration) | 200 | in reach |
| **MDPI review_report pages** | `www.mdpi.com/robots.txt`, the homepage and one `review_report` page all returned **403 Access Denied** from MDPI's CDN | **out of reach from this machine** |

**MDPI.** The CDN denies this machine for every path, including robots.txt. The lab does not disguise its client to
get past a refusal, so the MDPI arm is dropped from this study. Its requirement is recorded here: a network that
MDPI's CDN admits for a declared research client, and a polite crawl of about 0.5 to 1 million pages (1 to 2
weeks). The lead's hypothesis named PLOS and MDPI. The screen stays cross-publisher with PLOS, the five F1000-platform
venues and eLife, and the outcome test rests on PLOS, which is where the retraction data are complete.

## What is already known (from the PLOS study, before this lead)

These counts were seen while running `trust-plos-reviewer-verdicts-predict-amendments`, or computed for power
tonight. None involves report similarity.
- 46,895 PLOS research articles (e-published 2019-05-01 to 2025-12-31) have a published peer-review history.
- 198 of them were retracted by the 2026-12-05 cutoff. 181 are in Retraction Watch, and 90 of those carry a reason
  naming peer review. Once these are excluded, the primary outcome has roughly 100 events.
- **Power.** If 1% of articles are flagged, about 1 qualifying event is expected among them under no effect. The test
  can reach Supported only if the effect is large. Refuted (upper bound below 3) is also unlikely, so Inconclusive is
  the most likely verdict for H1. The prevalence and network results are informative regardless.

## Ethics

Signed reports carry reviewers' names, and a flag amounts to an accusation that the screen cannot prove. Therefore:
- no reviewer name, and no article-level or pair-level list of flagged DOIs, is committed or published (this
  departs from the lead's plan to release a pair-level DOI dataset);
- the outputs are aggregates;
- report text stays in `data/` (git-ignored);
- the lab contacts no one;
- findings are framed as a question about review workflows, not about individuals.
