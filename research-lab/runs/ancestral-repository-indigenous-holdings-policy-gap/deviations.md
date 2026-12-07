# Deviations

## D1 (2026-12-07 17:51 NZDT; before any harvested record was read and before any policy page was fetched)

1. **Harvest cap.** DataCite returns a 1,000-record page about every 2.2 minutes for the lexicon query, so the
   48,349 records take about 110 minutes. The harvest was launched under `timeout 7200` for all three stages
   (DataCite, clients, re3data), which would have cut it off. A cursor cannot be resumed, so the `timeout` wrapper
   (recorded PID) was killed. A watchdog (`code/watchdog.sh`, PID in `logs/watchdog_harvest.pid`) now stops the
   same process group at 21:15 NZDT. The query, page size and one-request-at-a-time rate are unchanged.
2. **Sparse fields.** DataCite drops the client relationship when `fields[dois]` is given unless "client" is in
   the list. It was added before the run (commit db1fce93). This was found on a 2-record test page.
3. **Crawler details not in the plan** (`code/crawl.py`, committed before it runs):
   - robots.txt is honoured, and a disallowed page is recorded as "robots". This is stricter than the plan, never
     looser.
   - When more than 15 one-hop links qualify, links whose URL or text names Indigenous, CARE, cultural, governance,
     sovereignty, First Nations, Māori, Aboriginal, tribal or Local Contexts terms are taken first.
   - Pages are capped at 10 MB, PDFs at 60 pages, with a 30 s timeout.
4. **Policy classifier fallback for "mention"** (`code/classify_policy.py`). The plan gives the downgrade rule for
   "commitment" only. A "mention" with no verified quote becomes "none". This affects S4 only, never H1.
5. **Local Contexts signal (H2).** "A Local Contexts element anywhere in the record" means any of these in any of
   the dataset's DOI records: "localcontexts", "local contexts", "TK Label", "TK Notice", "BC Label", "BC Notice",
   "Traditional Knowledge Label/Notice", "Biocultural Label/Notice" (case-insensitive).
   Rights signals are read from the dataset's representative (most recent) DOI.
6. **Labellers (G7).** The two blind labellers are fresh Claude Sonnet 5.5 agents and the adjudicator is a fresh
   Claude Opus 5.5 agent, as in the lab's connectivity study. They see the same fields as the classifier and
   nothing about holdings or the classifier's output.

## D2 (2026-12-07 21:24 NZDT; before any harvested record was read)

1. **The first watchdog exited at once** (17:50, "group gone"). dash's `kill` rejects `kill -0 -- -PGID`, so its
   liveness test failed. The harvest therefore ran with no hard cap from 17:50 to 21:22. The script now runs under
   bash; the relaunched watchdog (PID 198137, `logs/watchdog_harvest.pid`) stops the harvest's process group at
   23:45 NZDT.
2. **Slow pages.** After about 19,000 records, DataCite pages slowed to about 8 minutes each. Records average about
   14 KB, because some carry very long related-identifier lists, and 42,000 records came to 578 MB by 21:20. The
   harvest is still progressing (the file was last written at 21:21) and is left to finish. Nothing about the query
   changes.

## D3 (2026-12-07 22:02 NZDT; before any policy page is fetched and before any focus label exists)

**Seed pages for repositories without a homepage.** Plan 2.4 seeds a repository with no re3data policyURL from "the
client or repository homepage". The DataCite client records leave `url` empty for most clients, so 169 of the 363
in-scope repositories had no seed. They hold 18,559 of the 39,760 version-merged datasets (46.7%; mostly the University
of Southern California Digital Library, 15,031). Left unseeded, they would all be "fetch failed", and guard (a) (missing
share over 15%) would make H1 Inconclusive by construction.

Change (in `code/crawl.py repos`): when neither re3data nor the client gives a homepage, the repository's homepage is
the scheme and host of its DOIs' most common landing-page URL (the DOI record's `url`). Resolver hosts are excluded
(doi.org, hdl.handle.net, n2t.net, purl.org, identifiers.org, w3id.org). This seeds 168 repositories. One (ardcx.unisa)
still has none. Spot checks: Australian Data Archive gives dataverse.ada.edu.au, British Museum drs.britishmuseum.org,
UC Santa Barbara arcticdata.io (the Arctic Data Center it runs), USC digitallibrary.usc.edu.

No outcome was seen: no policy page had been fetched and no dataset classified. Matching to re3data stays as planned
(through the client's re3data DOI only), so repositories such as the Australian Data Archive, whose client record has no
re3data link, are crawled from their homepage, not from re3data policyURLs. Guard (a) applies as planned.

## D4 (2026-12-07 22:08 NZDT; focus prompt revision 1 of the 2 the plan allows, on the pilot only; before any main-run label)

Pilot v1 (prompt sha 4c02b11bffb4; 100 records, seed 20261207): 55 focus, 44 not, 1 variable_only. Read by the
analyst record by record. Findings:
1. **Colonial-archive subject headings.** About 20 of the 55 focus labels are mission or colonial photographs of local
   people in general (Africans in Cameroon, Gabon, Malawi, Tanzania, Nigeria and the Congo; Malagasy students; Indian
   Christians; an elderly Chinese couple; a Mexican boy). Each carries a cataloguer's heading such as "Indigenous
   populations" or "Indigenous peoples", and the model's reason rests on that heading alone. Those records are not
   about Indigenous peoples in the sense of the study, which is Indigenous data governance (CARE and related
   commitments). The USC Digital Library, which holds such an archive, has 15,031 of the 39,760 datasets, so this
   error would dominate H1.
2. **"Indigenous" meaning native or local** was labelled focus three times: indigenous river buffalo breeds,
   indigenous rice landraces, and "indigenous social sciences" (home-grown methodology).
3. Correct as intended: Curtis's *The North American Indian* volumes; Pueblo, Hopi, Navajo and Acoma photographs; Inuit
   knowledge and health; Native Hawaiian health; Pacific leaders; taxonomic "tribes"; GBIF downloads.

**Prompt v2** (in `code/classify_focus.py`, PROMPT_VERSION 2, and the same words in
`code/labeller_brief_focus.md`, so labellers and classifier share one definition):
- adds who counts as Indigenous: peoples who identify or are recognised as Indigenous, with examples from each
  region. The general population of a country or former colony, or a large ethnic group within it, is not an
  Indigenous people just because an old record calls them "natives" or "indigenous";
- a subject heading alone is not enough: "Indigenous populations" on a record of local people in general counts only
  if the record itself shows the people are Indigenous in this sense;
- adds breeds, livestock, landraces, crop varieties and the "indigenisation" of a discipline to the "not" examples.

This narrows the construct to Indigenous peoples in the sense used by Indigenous data governance. The report will say
so: colonial-era photographs of colonised peoples raise their own heritage questions, which this study does not
measure. Pilot v2 runs on the same 100 records. A third version is allowed only once more (plan 2.3).

**Labels stay on the machine (D4, same time).** Plan section 7 says committed labels let a later machine finish the
study, but section 8 rules out any list of individual Indigenous datasets. Section 8 wins: per-dataset focus tables
(`results/tables/focus_*.tsv`) are git-ignored. A later machine re-creates them by re-running the frozen prompt at
temperature 0. Only repository-level counts are committed.

## D5 (2026-12-07 22:13 NZDT; focus prompt revision 2 of 2, the last the plan allows; before any main-run label)

Pilot v2 (prompt sha 1a11cbe42dbf) gave exactly the v1 labels: 55 focus, 44 not, 1 variable_only, with the same
records in each class. The model read the new text (its reasons changed wording) but did not apply it. Even
rice landraces and buffalo breeds, named in v2's "not" list, stayed focus. Rules appended to a definition list
evidently do not change Qwen3-32B-AWQ's decision when thinking is off.

**Prompt v3** (PROMPT_VERSION 3, prompt sha recorded with each label): the same definitions, rearranged as two steps.
1. The model first writes `indigenous_people`: the specific Indigenous people, nation, tribe or community the record
   names, or a general modern term for Indigenous peoples, or "none". The rules for "none" (native or local senses;
   who counts as Indigenous; colonial-archive headings alone do not name a people) sit under this step.
2. It then chooses the class: focus or variable_only only if step 1 named a people.

**Schema change.** The JSON schema gains `indigenous_people`, placed before `class` and `reason` (plan 2.3 had
class and reason only). Guided decoding writes fields in schema order, so the model has to name a people before it
picks a class. `max_tokens` goes from 160 to 220 for the extra field. Downstream code reads `class` only.
`code/labeller_brief_focus.md` carries the same rule in v3's words. Labellers give the class only.

This is the last revision. Whatever pilot v3 shows, v3 runs on the main set. The validation sample (G7, 240
datasets excluding the pilot) measures its precision, and guard (b) makes H1 Inconclusive if focus precision is below
0.70.

**Pilot v3 reading (2026-12-07 22:17 NZDT, while the main run was already going under v3).** Prompt sha e97ed1a2daea: 24 focus, 74 not,
2 variable_only. All 21 mission and colonial photographs labelled focus only for their headings, plus the landraces
and buffalo breeds, are now "not". Read by the analyst, about 18 of the 24 focus labels are right (precision about
0.75, against about 0.55 for v1). The doubtful six are three large African ethnic groups the rule excludes (Luba,
Kikuyu, Efik), "indigenous social sciences", an African food-systems database and a military record mentioning hill
tribes. New false negatives: 5 of the 11 records for Curtis's *The North American Indian* volumes are now "not", their
whole text being the title plus a stock collection line. This is the final prompt, and these are pilot figures from one
reader. G7 measures precision and recall on 240 other datasets, and guard (b) applies.

## D6 (2026-12-08 03:29 NZDT; after the results; procedure notes, gate scripts and exploratory checks, no verdict changes)

1. **Validation procedure (before any result).** Each labeller role was split across parallel agents by batch (focus:
   4 per role over 8 batches of 30; policy: 4 per role over 7 batches of up to 6), all Claude Sonnet 5.5, each blind
   to the other role, the classifier and the holdings; the adjudicators were Claude Opus 5.5. The policy
   adjudicator wrote its file without the header line that `validation.py` skips; the header was added before
   scoring, with the labels unchanged. Focus: 18 disagreements of 240 (labeller kappa 0.88). Policy: 4 of 40 (kappa
   0.78), all adjudicated "mention".
2. **G3 hand traces** (`code/hand_traces.py`, written after the results, independent of `analyse.py`): four
   repositories and the H1 share re-derived from the raw files, all exact (`results/plausibility.md`).
3. **Exploratory checks** (`code/explore_checks.py` -> `results/tables/explore_checks.json`):
   - **E1, validated policy labels.** Every predicted commitment was in the policy validation sample. Four of the
     seven commitment repositories that hold focus datasets were judged "mention" (ArcticNet, the Canadian
     Cryospheric Information Network and the Canadian Polar Data Network, which share the Polar Data Catalogue's
     pages, and DataStream). With the validated labels in place of the classifier's for the 40 validated
     repositories, H1 is 0.4% (0.0% to 2.4%; 39 of 9,633), and H2's commitment group falls to 3 repositories, below
     the 5 the plan requires, so H2 would be Inconclusive. The confirmatory verdicts use the classifier's labels, as
     preregistered.
   - **E2, concentration.** The University of Southern California Digital Library holds 4,638 focus datasets, 48% of
     the H1 denominator; 2,083 of them mention photographs, images, negatives, prints or postcards in their title or
     description. S2 (preregistered) leaves out the top three repositories.
   - **E3, precision by holder.** In the focus validation sample, 19 of the 41 predicted-focus datasets held by the
     USC library are focus on the final labels, against 34 of the 39 held elsewhere (0.87).
4. **Focus false positives (analyst's reading, after the results).** Of the 26 validation datasets the classifier
   called focus and the final labels did not, about 19 describe named African or Malagasy peoples (colonial-era
   photographs, mission publications, a Nigerian medicinal-plant checklist), which the labelling brief excludes
   because large ethnic groups and colonial-archive headings alone do not count (D4, D5). The rest are records that
   use "Indian" or "tribe" loosely, or carry a lexicon word with no people named. 22 of the 26 are held by the USC
   library (E3). The per-dataset list is not committed (plan section 8).
