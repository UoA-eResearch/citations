# Do reused peer-review reports mark papers that are later retracted? In PLOS, flagged papers were retracted 3.8 times as often (95% CI 1.82 to 7.90), on 7 events

*An open screen of 157,439 review reports from PLOS, the F1000 platforms and eLife for text that reappears in reports
on other papers, and whether PLOS papers with such a report were retracted more often for reasons other than peer
review. Preregistered; H1 Supported by its rule, on 7 events, with a flag that is right about two times in three.*

**Verdict: H1 Supported** (the hazard ratio is above 3 and its lower bound above 1), with two cautions stated in the
plan's own terms: the flag is noisy (precision 0.653, below the 0.70 line), and the estimate rests on 7 retractions
among 501 exposed articles.

## In plain terms

Peer reviewers are meant to write a fresh report for each paper they assess. "Review mills" break that rule: the same
reviewer text, sometimes with requests to cite particular papers, turns up on many unrelated submissions. We built an
open screen that looks for this in three places that publish their reviews: PLOS, the F1000 publishing platforms and
eLife. It compares every report with every other report and flags one when at least half of its five-word phrases
appear in a report on a different paper by different authors.

About one PLOS paper in ninety had at least one flagged report. Papers with a flagged report were later retracted for
reasons that had nothing to do with peer review (for example, unreliable results) about 3.8 times as often as similar
papers without one. That met the bar we set in advance. But it rests on only 7 retractions, so the true ratio could be
anywhere from about 1.8 to 7.9.

The screen is imperfect. When two independent checkers (AI agents working blind, seeing only the two texts) went through a sample of flags,
about a third were not reused reviewer writing: mostly publisher template text, sometimes the same review filed
twice. In a check added after the result, the flags behind the 7 retractions were all genuine reuse. The screen also caught most PLOS papers in a review
mill that other researchers had already exposed.

A flag is a reason for an editor to look more closely. It is not proof that a reviewer, an author or a paper did
anything wrong, and this study names no one.

## Verdict and key numbers

- **H1 Supported.** Exposed PLOS articles had a hazard of retraction for reasons other than peer review 3.79 times
  that of unexposed articles (95% CI 1.82 to 7.90; Cox model stratified by journal and e-publication year, adjusted for
  country and subject, robust variance by duplicate cluster). Rule: Supported if the HR is at least 3 and the lower
  bound above 1.
- **Few events.** 7 of the 105 qualifying retractions fell among the 501 exposed articles, against 1.31 expected from
  stratum rates among the unexposed (exact conditional rate ratio 5.36, 2.34 to 10.59).
- **Noisy flag (plan section 5).** Two blind labellers agreed on 93.5% of 200 sampled pairs (kappa 0.868); after blind
  adjudication, 98 of 150 flagged pairs were reused reviewer text: precision 0.653 (0.574 to 0.725), below the 0.70
  line. As the plan requires, S2 at 0.60 is shown beside the primary result: 3.06 (1.22 to 7.67), on 4 events.
- **The events are not template artefacts** (exploratory, post hoc, D10): all 12 flagged pairs behind the 7 exposed
  events were labelled reused reviewer text by both blind labellers.
- **Positive control (S7):** 23 of the 36 PLOS articles in the review mill documented by Oviedo-García, Aquarius and
  Bishop (2026) are exposed, against a base rate of 1.12%. None of the 7 exposed events is one of those articles.
- **Prevalence (S1):** 0.51% of PLOS reports (0.47 to 0.55%), 0.43% of F1000-platform reports and 0.03% of eLife
  reports are flagged; 1.12% of PLOS articles with a report of 100 words or more are exposed.

## Question and design

**Question.** Is a near-duplicate review report, one whose text largely reappears in a report on another paper, a
marker of papers that are later retracted for reasons other than peer review?

**Corpora** (`plan.md` section 1).
- **C1, PLOS** (the outcome cohort): 46,895 research articles e-published from May 2019 to December 2025 with a
  published review history (allofplos snapshot of 2026-01-21). A report is one reviewer's free-text comments in one
  decision letter, from every round.
- **C2, F1000 platforms**: reviewer reports on F1000Research, Wellcome Open Research, Gates Open Research and Open
  Research Europe, 2013-2025. HRB Open Research refused every request (403; D6) and was not circumvented.
- **C3, eLife**: public reviews of reviewed preprints, 2023-2025.
- MDPI, the largest source in the review-mill literature, refused every request and is out of reach.

**Detection** (section 2). Publisher text, quotations and reference strings are removed; reports of at least 100
words are kept; each becomes a set of hashed word 5-grams. A report is **flagged** if at least half of its 5-grams
(containment 0.50) appear in a report on a different article whose authors share no surname-and-initial with its own.
The partner can be in any corpus. A PLOS article is **exposed** if it has at least one flagged report. A recall check
with 2,000 planted duplicates found all planted pairs at containment 0.50 or more (recall 1.0 at the frequency cap
of 500).

**Outcome** (section 3). The first retraction whose Retraction Watch reasons do not mention peer review (or, without
a Retraction Watch record, whose notice does not mention peer review or reviewers). Retractions for peer-review
reasons are competing events, because a review-mill retraction would make the test circular. Follow-up runs from
e-publication to 2026-12-05.

**Order of work.** The plan was committed before any report was compared across papers. The exposure table was frozen
(SHA-256 `ac9418f6...`, D7) before the validation sample was labelled and before any outcome was linked; the linkage
script refuses to run on any other table.

## Results

### H1 and the sensitivity analyses

![Hazard ratios](results/figures/fig1_hazard_ratios.png)

| Analysis | Hazard ratio (95% CI) | Exposed events / exposed articles |
|---|---|---|
| **H1** (flag at 0.50; Cox, stratified, adjusted, robust) | **3.79 (1.82 to 7.90)** | 7 / 501 |
| Exact conditional rate ratio (low-event check) | 5.36 (2.34 to 10.59) | 7 observed, 1.31 expected |
| S2: flag at 0.40 | 3.23 (1.61 to 6.49) | 8 / 706 |
| S2: flag at 0.60 (shown because precision < 0.70) | 3.06 (1.22 to 7.67) | 4 / 341 |
| S5: pairs with the same signed reviewer dropped | 3.48 (1.58 to 7.68) | 6 / 466 |
| S8: unadjusted, stratified | 5.33 (2.52 to 11.28) | 7 / 501 |
| S3: any retraction (partly circular) | 3.65 (2.07 to 6.42) | 15 / 501 |
| S4: expression of concern (partly circular) | 8.01 (3.79 to 16.90) | 13 / 501 |

Four country indicators with no qualifying event (Brazil, Canada, France, United Kingdom) were dropped from the model
by the rule in the committed code (a covariate with no events at one level is not estimable). Cumulative incidence of
a qualifying retraction (S8, Kaplan-Meier): 0.25% at five years for unexposed articles and 2.09% for exposed ones.

### How good is the flag? (G7, G4)

![Flag precision](results/figures/fig2_flag_precision.png)

- **Labellers:** fresh AI agents (the lab's subagents), not human experts. **Sample** (seed 20261207): 150 flagged pairs, 50 in each containment band, plus 50 near-threshold pairs
  (0.30 to 0.50). Labellers saw only the two cleaned texts under random tokens (D8 made the tokens carry no sample
  order).
- **Agreement:** 93.5%, kappa 0.868. All 11 disagreements on flagged pairs were between "template" and "other";
  none involved "reused reviewer text", so the precision is the same under either labeller.
- **Precision:** 98 of 150, 0.653 (0.574 to 0.725). By band: 0.86 at 0.50 to 0.70, 0.68 at 0.70 to 0.90, 0.42 at
  0.90 to 1.00. By corpus pair: PLOS with PLOS 79 of 130 (0.608); F1000 with F1000 15 of 15; F1000 with PLOS 4 of 4.
  Near-threshold pairs: 37 of 50 were reused text, so the threshold also misses some reuse.
- **Error audit** (D9): of the 52 flagged pairs that were not reused reviewer text, 26 shared only journal-side text that
  the template list missed: mostly PLOS notes on the figure tool, data policy, protocols and retraction checks, and
  reviewer form questions; one shared an editor's decision letter and one a screening preamble. Of the other 26, 5 were the same review of the same paper under two records and 2 shared only
  headings. In 19 the labellers saw no shared passage in the 600-word excerpts; in most, one report is a short note
  carrying PLOS question text. The shared text probably lies past the excerpt, and is probably template text; that was
  not checked.
- **The pairs behind the events** (exploratory, D10): 12 flagged pairs touch the 7 exposed events. Two were in the
  sample (both reused text); the other 10 went to two fresh blind labellers, who labelled all 10 reused reviewer text.

### Positive control (S7)

The open data of Oviedo-García, Aquarius and Bishop (2026; OSF k5acw) list 170 reviewed articles in a documented
review mill. 40 are in this study's corpora: 23 of the 36 PLOS articles are exposed at 0.50 (base rate 1.12%), and
none of the 4 F1000Research articles is. At 0.60, 14 of the 40 are exposed. The 36 PLOS articles carry 4 retractions,
all for peer-review reasons (competing events under H1), and 2 expressions of concern; none is among the 7 exposed
events (D11).

### Prevalence and network (S1, S6)

![Prevalence](results/figures/fig3_prevalence.png)

| Corpus | Flagged reports | Exposed articles |
|---|---|---|
| PLOS | 550 of 108,145, 0.51% (0.47 to 0.55%) | 501 of 44,823, 1.12% (1.02 to 1.22%) |
| F1000 platforms | 133 of 30,589, 0.43% (0.37 to 0.52%) | 126 of 13,389, 0.94% (0.79 to 1.12%) |
| eLife | 5 of 18,705, 0.03% (0.01 to 0.06%) | 4 of 4,067, 0.10% (0.04 to 0.25%) |

- Flagged pairs were almost all within one corpus (1,320) rather than across corpora (55).
- 237 clusters link more than one report; the largest links 50 articles.
- 6.5% of flagged reports (4.9 to 8.6%) carried a citation-request co-signal, against 2.1% of unflagged reports.
- Among venues, Wellcome Open Research had the highest flagged share (92 of 7,144 reports, 1.29%). This is
  descriptive: no claim is made about the venue, and the F1000-platform pairs that were labelled were all reused text.
- The flagged share rises over time in PLOS and F1000. Part of that is mechanical: a later report has more earlier
  reports it can match.

## What this does and does not show

**It shows** that, in PLOS, an article with a review report whose text largely reappears on another paper was
retracted for reasons other than peer review more often than comparable articles, by a margin that met the
preregistered bar. The association holds at the other two thresholds, without self-reuse by signed reviewers, and
without adjustment. In an exploratory check added after the result, the reports behind the retracted exposed
articles were all genuine reused reviewer text; and the screen finds most of a known review mill's PLOS articles.

**It does not show:**
- **That reuse causes retraction, or that the flagged papers are fraudulent.** Reuse may mark papers that went through
  a compromised review process, or an investigation of reused reviews may itself have led editors to the papers. The
  study cannot tell these apart.
- **Who reused the text, or why.** A reviewer who recycles their own generic comments and a coordinated mill both
  produce a flag. S5 removes only reviewers who signed.
- **A precise effect size.** With 7 events, the interval runs from 1.82 to 7.90, and at containment 0.60 the
  estimate rests on 4 events.
- **That the flag is clean.** About a third of flagged pairs are template text or duplicates. D9, written before
  outcomes were linked, expected such errors to blur the comparison towards no difference (non-differential
  misclassification), but that is an assumption, not a measured fact.
- **Anything about MDPI or HRB Open Research,** which refused access, or about journals that do not publish reviews.
- **Anything about individual reviewers, authors or papers.** No name, flagged DOI or report text is published.

**A detail of the design to weigh.** A report can be flagged by a partner published after it. That uses later
information to classify an article, but the article's own report text was fixed when the article was published, and
retraction does not change whether others reuse it.

## Prior work

- Oviedo-García, Aquarius and Bishop (2026) traced a review-mill network of 195 boilerplate reports on 170 articles,
  most with requests to cite network members' work (ledger A1); their open data are the S7 control (A14).
- Day (2022) found duplicated comments between different referees very rare in ordinary review (A2); Piniewski et al.
  (2024) reported review plagiarism across 19 journals (A3).
- Labbé, Hubert, Swart and Cabanac (2025) found 0.5 to 1.3% of round-one reports highly similar to another in MDPI,
  BMJ, PeerJ and NLPeer data (A13). This study's PLOS rate, 0.51%, sits at the low end of that range with a stricter
  measure.
- IOP Publishing announced a duplicate-review checker for its own submissions in May 2026 (A4).
- What this study adds: an open, reproducible screen of three open-review corpora, a blind validation of the flag, and
  a preregistered test of whether the flag marks later retraction.

## Deviations

All are in `deviations.md`, with times. D1 to D8 came before any outcome was linked; D9 records the validation before
linkage; D10 and D11 came after the H1 result.

- **D1-D2** (before detection): implementation details of extraction and cleaning; the template list frozen from the
  pilot.
- **D3** (before detection): PLOS Medicine and PLOS Biology letter layouts.
- **D4-D5** (before linkage): estimator fixes from the synthetic check (a robust-variance bug; BFGS then Newton for the
  Cox fit). The synthetic check gave "Supported" in 0.5% of cohorts at a true HR of 1, 42% at HR 3 and 98% at HR 8.
- **D6** (before detection): HRB Open Research refused (403); not circumvented.
- **D7** (before linkage): exposure table frozen.
- **D8** (before labelling): validation tokens made random; the first version encoded the containment band.
- **D9** (before linkage): validation result and error audit; no rule changed.
- **D10** (after H1; exploratory): blind labels for the pairs behind the exposed events.
- **D11** (after H1; S7 is secondary): F1000 version DOIs mapped to article DOIs in the positive control.

## Gates

- **G1** (leakage): the plan lists what was known; outcomes were linked only after the exposure table was frozen,
  through a script that checks its hash.
- **G2** (coverage): `results/tables/coverage.json`. 46,895 PLOS articles; 23,920 of 25,244 F1000-platform versions
  (1,022 HRB refused, 302 with no XML link); all 4,067 eLife preprints; 157,439 of 241,081 reports kept at 100 words
  or more; 265 candidate pairs removed by the author rule; 105 of 198 first retractions qualifying.
- **G3** (plausibility): `results/plausibility.md`. Three articles traced end to end with an independent full-scan
  containment and an independent outcome recomputation; all matched.
- **G4** (error audit): D9 and `results/tables/error_audit.json`.
- **G5** (overclaim check): `review/overclaim_check.md`.
- **G6** (attribution): `results/attribution_ledger.csv`, 14 claims, passes `tools/attribution.py check`.
- **G7** (blind labels): two blind labellers and a blind adjudicator, agreement and kappa above.

## How to reproduce

```
cd research-lab/runs/trust-review-mill-open-screen
# corpora: allofplos snapshot (SHA-256 in plan.md section 0), F1000 and eLife fetchers
venv/bin/python -I code/fetch_f1000.py enumerate && venv/bin/python -I code/fetch_f1000.py fetch
venv/bin/python -I code/fetch_elife.py
sh code/run_full.sh                                   # extract, clean, recall check, detect -> data/exposure.tsv
venv/bin/python -I code/validation.py sample && venv/bin/python -I code/validation.py packets
#   (blind labelling, then code/adjudication_packet.py make / merge, then validation.py score)
venv/bin/python -I code/link_outcomes.py <sha256 of data/exposure.tsv>
venv/bin/python -I code/h1.py && venv/bin/python -I code/prevalence.py && venv/bin/python -I code/positive_control.py
venv/bin/python -I code/coverage_build.py && venv/bin/python -I code/hand_trace.py && venv/bin/python -I code/figures.py
```

Report text, flagged DOIs and labellers' reasons stay in `data/` and are never committed. allofplos is updated over
time, so a later snapshot will give slightly different counts.
