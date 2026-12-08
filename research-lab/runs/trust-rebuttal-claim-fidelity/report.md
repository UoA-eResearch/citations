# Do authors make the changes their amendment notes claim? F1000-platform journals, 2013-2025

*A preregistered audit of 2,379 checkable change claims in the amendment notes of 1,847 F1000-platform articles: an estimated 4.9% describe a change not visible in the next version (3.7% to 6.6%), so whether the share exceeds 5% is not settled.*

**Verdict: H1 Inconclusive.** Among 2,379 objectively checkable change claims in the "Amendments from Version N"
notes of 1,847 F1000-platform articles, an estimated 4.9% describe a change that is not visible in the next public
version (one-sided 95% bounds 3.7% to 6.6%). The preregistered bar was 5%: Supported needed the lower bound above it,
Refuted needed the upper bound below it. The interval straddles the bar under the primary interval and under both
of its components. No guard holds (kappa on the fulfilment question 0.73). If claims whose fulfilment the
validation could not settle count as not made (S5), the share is 8.1% (6.1% to 11.2%).

Review: pending (reviewer Claude Opus 5.5, `claude-opus-5-5`; queued after the NAGPRA study).

## In plain terms

When authors on F1000Research publish a revised version of an article, they must add a short note saying what
changed: "we added a table", "two references were added", "the title was changed". Its sister platforms (Wellcome
Open Research, Gates Open Research, Open Research Europe) publish the same kind of note. These notes are the public
record of what changed.
This study checked whether the notes are true for the kinds of change a computer can check: titles, authors,
figures, tables, references and data or code links.

A program found 2,379 such claims in the notes of 1,847 articles and compared each article version with the one
before it. Where the program could not find the claimed change, that was often the program's fault: the note was
about editing an existing figure, say, rather than adding a new one. So two independent AI labellers, with a third
model settling disagreements, checked 334 of the claims against the two versions' lists, and the estimate corrects for
the program's mistakes.

About one claim in twenty describes a change that is not visible in the next version: 4.9%, with a plausible range of 3.7%
to 6.6%. The study set out to decide whether the true share is above or below 5%, and the range covers both, so the
answer is "not settled". If borderline cases (for example a figure "replaced" by one with an identical caption)
count as not made, the share rises to about 8%.

What it cannot show: it covers only changes that leave a visible trace in the article's structure, not new
analyses or reworded conclusions; it cannot see supplementary files held outside the article; and a claim the
lists cannot confirm is not proof that the authors misreported anything. No article or author is named.

## Abstract

F1000-platform journals publish every new article version with a mandatory summary of revisions. We preregistered H1:
more than 5% of objectively checkable change claims in these summaries have no corresponding change in the next
version. A rule-based extractor, tuned on a 10% pilot set of articles, found 2,379 claims of ten types (title
changed; author, figure, table or reference added or removed; external link added) in 1,993 versions of 1,847
articles from 2013 to 2025. A deliberately lenient structural verifier compared each version with its predecessor;
it could not find the claimed change for 284 claims (11.9%). A stratified blind validation (two Claude Sonnet 5.5
labeller roles, Claude Opus 5.5 adjudicator; 159 found, 160 not found and a census of 15 re-called link claims)
estimated, per stratum, the share of genuine claims and of genuine claims not fulfilled. The validation-corrected
share of genuine claims not fulfilled is θ = 4.9% (one-sided 95% bounds 3.7% to 6.6%, union of a percentile
bootstrap and a Jeffreys draw, chosen on synthetic coverage before any label was scored). H1 is Inconclusive.
Counting unsettled cases as not made gives 8.1% (6.1% to 11.2%). Removals of figures, tables and references are
the claims the verifier most often could not find (30% to 34%, raw).

## What was asked

F1000Research requires the update text of a new version to give specific information on all revisions, including
new or revised figures, author-list changes and added data or code, separately from the responses to reviewers
(ledger A1). These notes are public and mandated, so whether they are accurate is a question about the reliability
of the post-publication peer-review record. The nearest prior work audited promises of future changes in
computer-science conference rebuttals with an LLM judge and found about a quarter not implemented (Chen and
Gurevych 2026, a position paper; ledger A2). NLP work on open peer review has aligned article versions and linked
reviews to revisions as tasks for editorial support (Kuznetsov et al. 2022; ledger A3). This study instead measures
claims of changes already made, in journals across disciplines, with a structural check.

**H1.** More than 5% of the objectively checkable change claims in "Amendments from Version N" notes describe a
change that the next public version does not contain. Supported if the one-sided 95% lower bound of θ is above 5%;
Refuted if the upper bound is below 5%; Inconclusive otherwise or if a guard holds (fewer than 200 claims; kappa on
the fulfilment question below 0.60; fewer than 40 validated genuine claims in either verifier stratum).

## Data and method

- **Corpus.** The XML of every F1000-platform article version listed by Crossref (prefix 10.12688), fetched on
  2026-12-06 and 12-07 for another study and reused through hard links. HRB Open Research refused access (403) and
  is absent. Versions numbered 2 or later, outside the pilot set (articles whose base DOI hashes to 0 mod 10), with
  an amendments section and the previous version's XML: 6,987 versions (Table 4).
- **Claims.** Sentences in the amendments section matched by change verbs ("added", "removed", "replaced", ...)
  near a noun of a checkable type, with rules for negation, passives and prepositions set on the pilot (D1). One
  claim per (version, type). Supplementary figures and tables are excluded because they sit outside the XML (79
  claims; D1); section-added claims go to secondary S8.
- **Verifier (lenient).** A claim is fulfilled (F) if the new version differs from the previous one in the claimed
  way: one new figure or table caption (similarity below 0.8 to every old one on the first 200 characters) or a
  higher count; one new reference (DOI, else title similarity below 0.9) or a higher count; a different title; a new
  author name; one new external link or DOI. Otherwise not found (U).
- **D2 fix, before any label was scored.** An independent re-implementation of the comparison (G3) showed that the
  platform's own new-version DOI and figure image files were being read as new links, so every data-link claim
  passed. The plan already excluded the platform's DOIs; the filter missed their normalised form. After the fix, 15
  link claims changed from F to U; they form a third stratum (UL), validated in full.
- **Validation (G7).** 160 claims sampled from each of U and F (one per article), shown to two blind labeller roles
  with only the note sentences and the relevant lists from both versions (title, authors, figure and table captions,
  references, links). Each answered q1 (is this a genuine claim of that kind?) and q2 (does the new version contain
  the change: FULFILLED, NOT, UNCLEAR), with q2's options in opposite orders. Disagreements (54 of 320; 2 of 24 in the
  D2 batch) went to an adjudicator who saw both answers unattributed. Nobody saw the verifier's call.
- **θ.** θ = Σ_k N_k · P̂(genuine and not fulfilled | k) / Σ_k N_k · P̂(genuine | k) over strata k ∈ {F, U, UL}.
  UNCLEAR counts as fulfilled (S5 counts it as not).
- **Interval (D2).** Article-cluster bootstrap of the claim population (2,000 draws, seed 20261208) combined with
  either a resample of the validation items (the plan) or a Jeffreys draw (Dirichlet(counts + 0.5)). On 24
  synthetic worlds at this study's structure, the plan's upper bound covered only 83% to 93% of the time; the union
  of the two methods covered 95% to 99% (lower bound) and 92% to 99.5% (upper bound). The union is primary.

## Results

**Table 1. H1.**

| | θ | One-sided 95% bounds | Verdict |
|---|---|---|---|
| Primary (union interval) | 4.9% | 3.7% to 6.6% | Inconclusive |
| Plan's percentile bootstrap | 4.9% | 3.7% to 6.3% | Inconclusive |
| Jeffreys draw | 4.9% | 3.9% to 6.6% | Inconclusive |
| S5: UNCLEAR counted as not made | 8.1% | 6.1% to 11.2% | (secondary) |
| First run, before the D2 link fix (D3) | 4.3% | not computed | (sensitivity) |

Guards: 2,379 claims (bar 200); kappa on q2 0.73 (bar 0.60; q1 0.68); 155 and 75 validated genuine claims in the F
and U strata (bar 40). The 24-item D2 batch had kappa 0.85 on q2 and 0.62 on q1.

**Table 2. Validation by verifier stratum.**

| Stratum | Claims (N) | Validated | Not a claim of that kind | Change made | Unclear | Change not made |
|---|---|---|---|---|---|---|
| F (verifier found the change) | 2,095 | 159 | 4 | 151 | 3 | 1 |
| U (verifier did not) | 269 | 160 | 85 | 9 | 18 | 48 |
| UL (link claims re-called U by D2) | 15 | 15 (census) | 3 | 0 | 0 | 12 |

Extraction precision (share of validated claims that are genuine) is 0.97 in F and 0.47 in U: more than half of the
verifier's "not found" calls are rule matches that are not claims of that kind, mostly edits inside an existing
figure, table or reference. Of the estimated 106 unfulfilled claims, about 76% come from the U stratum, 12% from the
single unfulfilled F-stratum claim (weighted by 2,095/159) and 11% from UL. That one F-stratum item moves θ by about
0.6 points, which is why the interval is wide. Figure 3 shows the composition.

**Table 3. Raw verifier "not found" share by claim type (S2).** Before validation; the validated rates are lower.

| Type | Claims | Not found | Share |
|---|---|---|---|
| Table removed | 44 | 15 | 34.1% |
| Figure removed | 108 | 36 | 33.3% |
| Reference removed | 40 | 12 | 30.0% |
| Data or code link added | 80 | 15 | 18.8% |
| Figure added | 420 | 67 | 16.0% |
| Table added | 328 | 51 | 15.5% |
| Title changed | 340 | 30 | 8.8% |
| Author added | 104 | 7 | 6.7% |
| Reference added | 912 | 50 | 5.5% |
| Author removed | 3 | 1 | (too few) |

In the validation sample, the U-stratum claims labelled genuine and not made were mostly references said to be added
(20), titles said to be changed (9), tables said to be added (8) and figures said to be added (6); "removed" claims
were mostly not claims of that kind or unclear (for example a figure "replaced" with one whose caption is
unchanged). Figure 2 shows the raw shares.

**Other secondaries.**
- **S1:** raw verifier not-found share 11.9% (284 of 2,379).
- **S3, by venue** (raw not-found share): F1000Research 12.4% of 1,668; Wellcome Open Research 12.8% of 383; Gates
  Open Research 14.8% of 88; Open Research Europe 6.7% of 240. With the pooled validation correction these
  correspond to 5.1%, 4.8%, 5.5% and 3.0%; venue-specific validation was not done, so only the raw shares differ by
  venue in substance.
- **S4, stated counts:** of 303 claims that state a number ("three new references"), 47 (15.5%) show fewer new (or
  removed) items of that type than stated, by both the net count and the number of unmatched items (raw).
- **S6:** no claim is modal in all its sentences (one modal sentence in the whole set), so S6 removes nothing (D3).
- **S7, by period** (raw): to 2019 13.0% of 594; 2020-2022 11.5% of 712; 2023 on 11.6% of 1,073. No trend.
- **S8, sections added:** the verifier could not find a new heading for 96 of 357 claims (26.9%, raw; not validated).
- **S9, strict figure and table rule:** requiring the labelled item ("Figure 3") to appear with a new caption calls
  149 of 355 labelled claims not found, against 45 under the lenient rule; renumbering makes the strict rule noisy.

![Figure 1](results/figures/fig1_theta.png)

*Figure 1. θ with one-sided 95% bounds under each interval, the 5% bar, S5 and the first-run point estimate.*

![Figure 2](results/figures/fig2_by_type.png)

*Figure 2. Raw verifier not-found share by claim type, with counts.*

![Figure 3](results/figures/fig3_validation.png)

*Figure 3. Blind validation results in each verifier stratum.*

**Table 4. Coverage (G2).**

| Stage | Count | Dropped |
|---|---|---|
| Versions numbered 2 or later | 8,416 | |
| ... with XML, outside the pilot, with amendments and the previous XML | 6,987 | 496 no XML; 818 pilot; 2 seen in scoping; 39 no amendments; 74 previous XML missing |
| ... with at least one rule-matched claim | 2,234 | 4,753 |
| Claims extracted | 2,815 | |
| Primary claims | 2,379 | 357 section-added (S8); 79 supplementary (D1) |
| Validated claims used | 334 | 10 first labels replaced in the D2 batch |

## What it does and does not show

- **It does show** that about one genuine checkable claim in twenty (3.7% to 6.6%) is not visible in the next
  version's structure, and that the raw not-found share is similar across periods (11.5% to 13.0%) and across three
  of the four venues.
- **It does not settle** whether the share exceeds 5%. With 160 validated U-stratum claims and a rare error in the
  large F stratum, the interval is about three points wide; larger validation samples, especially in the F stratum,
  where one validated error stands for about 13 claims, would narrow it.
- **Unclear cases matter.** The verdict turns on 18 U-stratum and 3 F-stratum claims whose fulfilment the lists
  could not settle: 15 figure or table claims (by the labellers' notes, mostly a replaced item that kept its
  caption) and 6 reference claims (by the adjudicator's notes, mostly an entry that moved or gained a DOI with no new
  entry). Counting them as not made gives 8.1%.
- **"Not made" is not misconduct.** A claim the lists cannot confirm may describe a change that lives in the text, in
  a figure's image, or in a file outside the XML; an amendment note may also describe an earlier draft. The labels
  judge the claim against the article's structure only.
- **Scope.** Only claims a structural comparison can check. New analyses, reworded conclusions and supplementary
  files are out of scope, and they may be the more consequential claims. HRB Open Research is absent. Results apply
  to F1000-platform journals, not to journals with private revision.
- **Not comparable with Chen and Gurevych (2026).** Their 25% concerns promises of future changes in conference
  rebuttals judged by an LLM; this study concerns statements of changes already made, checked structurally.
- **The labellers are models.** Two Sonnet 5.5 roles and an Opus 5.5 adjudicator, not human experts. Agreement was
  substantial (kappa 0.73 on fulfilment), and they saw only lists, not the full article.

## Deviations

- **D1** (before the main run): extraction rules set on the pilot; supplementary items excluded; analysis code
  frozen before the main set was touched.
- **D2** (after the labels were collected, before any was scored): the link-filter fix (15 claims re-called, UL
  census stratum, 9 link items relabelled from corrected packets); the union interval, chosen on synthetic coverage;
  labelling-process notes (a shared scratch file was overwritten mid-run; no label information crossed).
- **D3** (after the results, secondary only): the first-run sensitivity was recomputed correctly (4.3%, not the
  11.1% the first version printed, kept in `analysis_v1.json`); S6 is empty.

## How to reproduce

```
cd research-lab/runs/trust-rebuttal-claim-fidelity
# corpus: data/f1000/ from trust-review-mill-open-screen (code/fetch_f1000.py there; ~18 h to re-fetch)
python3 -I code/extract_claims.py pilot && python3 -I code/verify.py pilot     # pilot (rules, D1)
python3 -I code/extract_claims.py main && python3 -I code/verify.py main       # main set
python3 -I code/validation.py sample                                           # 160 + 160 items
python3 -I code/validation.py sample_d2                                        # D2 batch (needs claims_verified_v1.jsonl)
# labels: data/validation/labels_role{1,2}.tsv, adjudicated.tsv, labels_d2_role{1,2}.tsv, adjudicated_d2.tsv
python3 -I code/validation.py score && python3 -I code/analyse.py
python3 -I code/hand_traces.py && python3 -I code/coverage_build.py
PY=../blue-pacific-connectivity-disruption-ledger/venv/bin/python   # any Python with numpy and matplotlib
$PY -I code/synthetic_coverage.py && $PY -I code/figures.py
```

Per-claim tables, amendment sentences, packets and labels stay in the git-ignored `data/` folder: a list of
articles with "not made" calls would single out authors. Committed: aggregates (`results/tables/`), code, the
SHA-256 of `claims.tsv` (in D2), and an age-encrypted copy of the per-claim files and labels that only the lab owner
can open (`archive/README.md`), so the study can be re-scored after the lab VM is gone.
