# How long after Australia or the United States does New Zealand list the same medical-device recall? A median of 7 days, and a median of 0 days behind Australia

*New Zealand requires no pre-market approval for medical devices, so its public record of device safety problems is
Medsafe's online recalls database. This study linked every Medsafe device recall action from 2016 to 2025 (2,994) to
recall records of Australia's Therapeutic Goods Administration (TGA) and the US Food and Drug Administration (FDA).
It measured how many days after the first overseas action each New Zealand action started. The plan was committed before any New
Zealand record was compared with an overseas one. The matcher was tuned on 2012-2015 records and frozen, with the
analysis code, before any 2016-2025 pair was generated. The matcher's
accuracy was checked by blind labellers before any lag was computed.*

**Verdict: H1 Refuted.**

- The hypothesis was that New Zealand's lag has a median of at least 14 days and that at least 15% of lags exceed 90
  days.
- The median lag is **7 days (95% CI 6 to 11)**, across 2,591 linked actions. The CI lies wholly below 14, which
  refutes H1 under its preregistered rule.
- 17.1% of lags exceed 90 days (14.2% to 19.6%). That share is probably inflated by false links (an exploratory check, see below). With outright
  rule links alone it is 8.2%.
- **The 7-day median mixes two groups** (exploratory, after the results; D5). Actions linked to both a TGA and an
  FDA action (1,567) have a median of 14 days (10 to 18), at H1's threshold. Actions linked to TGA only (826) have a
  median of 1 day, and FDA only (198) 11.5. With doubtful long-gap language-model links dropped, the both-regulator
  median is 10 (7 to 13). The verdict follows its preregistered rule, but the margin rests on the TGA-only group.

**H2 Supported.** 86.5% of New Zealand actions (82.6% to 89.4%) link to a TGA or FDA action within a year. This
counts every link as correct. A rough, exploratory correction for the matcher's errors gives about 78%, still above
the 70% threshold.

**H3 Refuted.** Diagnostic-test (IVD) and software recalls do not lag 7 or more days longer than implant recalls,
as hypothesised: the difference in medians is 1 day (−3.5 to 5). The verdict depends on how implants are
identified: with New Zealand text alone, the difference is 2 days (−1 to 8), which would be Inconclusive (exploratory,
D5).

**H4 Pending.** A prospective test of high-risk overseas recalls of brands on Pharmac's hospital device schedule,
from February 2027 to January 2028, scored after 1 May 2028.

## In plain terms

When a medical device used in New Zealand has a fault, the supplier usually recalls it in several countries. New
Zealand does not approve devices before they are sold; suppliers only notify a database. One worry is that New
Zealand might hear about problems late, after Australia or the United States has acted.

We matched almost 3,000 New Zealand device recalls from 2016 to 2025 with Australian and American recall records,
by firm, product and fault. About 87% of New Zealand recalls had a
matching overseas recall. For each match we counted the days between the first overseas recall and the New Zealand
one.

The typical gap was a week. Against Australia alone it was zero days: two in three matched Australian and New
Zealand recalls started within a week of each other, and New Zealand went first about a third of the time. Against the United States
the typical gap was 11 days. Laboratory tests and software were recalled about as fast as implants.

So the typical New Zealand listing comes within one to two weeks of the first overseas recall. Where both an
Australian and an American recall were matched, the typical gap was two weeks (checked after the results). Two
cautions. First, a minority of
recalls do start months after the overseas one, but some of these long gaps come from the matching step wrongly
pairing two different recalls by the same company. Second, between a third and two-thirds of the American recalls
whose distribution lists name New Zealand had no matching New Zealand recall within six months, depending on whether
the less certain matches are counted. That may mean the affected batches never
reached New Zealand, or that the matching missed them. It is a question for Medsafe's own records, not a finding of
missed recalls.

## Key results

| Measure | Linked NZ actions | Median lag (days, 95% CI) | Over 90 days (95% CI) | NZ first | Same day |
|---|---|---|---|---|---|
| **H1: earliest of TGA and FDA** | 2,591 | **7 (6 to 11)** | 17.1% (14.2 to 19.6) | 17.2% | 7.1% |
| S1: against TGA alone | 2,393 | 0 (0 to 1) | 12.2% (9.7 to 14.4) | 35.1% | 15.0% |
| S1: against FDA alone | 1,765 | 11 (8 to 15) | 17.3% (14.5 to 19.7) | 14.8% | 3.4% |
| S6: outright rule links only | 1,974 | 3 (2 to 4) | 8.2% (6.5 to 9.5) | 24.6% | 11.7% |
| S6: ±180-day block | 2,541 | 6 (5 to 7) | 8.1% (6.7 to 9.3) | 18.8% | 8.1% |
| S6: trans-Tasman sponsor (same firm core in NZ and Australia) | 2,077 | 7 (5 to 10) | 17.3% (14.0 to 19.9) | 18.2% | 8.1% |
| S6: other sponsors | 514 | 12 (8 to 15) | 16.1% (11.6 to 20.4) | 13.0% | 3.3% |
| S7: pilot window, 2012-2015 | 1,053 | 12 (9 to 17) | 14.7% (12.0 to 17.2) | 11.6% | 6.0% |

The lag is the Medsafe "Date Commenced" minus the earliest start among the linked overseas actions. A negative lag
means New Zealand started first. CIs come from a cluster bootstrap over New Zealand firms (2,000 resamples). Lags
are limited to ±365 days by the matching window. The interquartile range of H1's lags is 1 to 36 days.

![Distribution of lags](results/figures/fig1_lag_distribution.png)

**H2.** 2,591 of 2,994 primary actions (86.5%, 95% CI 82.6% to 89.4%) have at least one link. Dividing by the
matcher's estimated recall gives 92.3% (exploratory). This is an upper figure, since the recall estimate assumes the
below-band strata hold no true matches. Rule links alone cover 1,974 actions (65.9%). A rough
correction for false links, weighting rule-linked and LLM-only actions by their validated precision, gives about
78% (exploratory, D4).

**H3.** 958 actions were classed as IVD or software-related and 249 as implants. Their median lags are 8 and 7 days;
the difference is 1 day (95% CI −3.5 to 5). The verdict depends on how implants are identified (exploratory, D5).
150 of the 249 implants are classed from the linked overseas notices. With New Zealand text alone (99 implants) the
difference is 2 days (−1 to 8), which would be Inconclusive. Adding the New Zealand issue text to the IVD rule changes
nothing (1 day, −3 to 4).

**Exploratory: lag by which regulators are linked** (after the results, prompted by the independent review; D5).

| Linked to | NZ actions | Median lag (days, 95% CI) | Over 90 days |
|---|---|---|---|
| Both TGA and FDA | 1,567 | 14 (10 to 18) | 21.6% |
| Both, language-model links with a gap over 90 days dropped | 1,435 | 10 (7 to 13) | 7.1% |
| TGA only | 826 | 1 (0 to 1) | 9.1% |
| FDA only | 198 | 11.5 (8 to 14) | 14.6% |

Intervals are from the run's own cluster bootstrap (`analyse.cluster_boot`; D6).

For actions linked to both, FDA's action was the earlier in 1,191 and TGA's in 326 (50 ties). Whether the 826
TGA-only actions truly lack a US recall is unknown: a missed earlier FDA link would make their lags longer.

**S3: by year.** The median lag was 13 days in 2016 and between 5 and 9 days in every year from 2017 to 2025.

![Median lag by year](results/figures/fig2_by_year.png)

**S4: FDA recalls whose distribution list names New Zealand (2016-2024).**

- 959 such FDA events. 638 (66.5%, Wilson 95% CI 63.5% to 69.4%) have a linked Medsafe action within 180 days,
  counting every link. Counting rule links only, 323 (33.7%) do. The two figures show how much rests on the
  language-model links; neither bounds the true share, because missed links (which would raise it) are not counted.
- 38 of the 638 are counted on a Medsafe action that started more than 180 days before the FDA event. Requiring
  the Medsafe action within 180 days either side gives 625 (65.2%).
- Cumulative share with a Medsafe action: 16% by the FDA start date, 44% within 14 days, 56% within 30 days and 69%
  within a year (Kaplan-Meier).
- The remaining third is not evidence of missed recalls. The FDA's distribution list covers all of an event's
  products, and the affected lots may not have reached New Zealand. Medsafe's Recall Code also allows an issue to
  be handled as a "non-recall action", which may not appear in this database. And the matcher misses some true
  links.

![FDA events naming NZ with a Medsafe action](results/figures/fig3_fda_nz_km.png)

**S5: Pharmac-listed brands (2016 to mid-2025).**

- 423 Class I TGA or FDA recalls matched a brand on Pharmac's hospital medical devices schedule.
- 208 of them (49.2%, 44.4% to 53.9%) had no linked Medsafe action within 180 days. Counting rule links only,
  294 (69.5%) had none. False links push the first figure down and missed links push
  the second up; with loose brand matching on top, neither bounds the true gap.
- The brand match is mostly a match on the firm's name. Pharmac's brand field often holds the supplier's name, and
  the shortest matching brand is a single word for 340 of the 423 recalls (for example medtronic 56, baxter 24,
  olympus 21, bd 18). Listing is also by brand, not lot. H4 inherits this, so D5 adds an H4 sensitivity that excludes
  firm-name brands.

## How good was the matching? (G7)

- **Labelling.** Two blind labellers labelled 400 candidate pairs, stratified into five bands of 80. They saw no score, decision or date field, and each had their own shuffled order and sides. Notice text was
  not stripped, though: 10 of the 400 items carry a TGA reference number, which includes a year (D5). They agreed on 397 (kappa 0.98), and a
  blind third pass settled the other 3. Each labeller was two fresh instances of the same model (D2, D3). Each
  instance labelled its 200 pairs in about three minutes, according to the session logs (independent review, D5).
- **Precision.** Validated precision of links is **0.838 (95% CI 0.783 to 0.889)**. This passes the preregistered
  gate of 0.80 on its point estimate, but the CI reaches below 0.80: about 8% of bootstrap resamples fall below
  it, and labeller B's labels alone give 0.818.
- **Recall.** Within blocked pairs, recall is 0.938 (0.855 to 1.000), but only if the two below-band strata hold
  no true matches: 203,633 pairs, none of 160 sampled labelled SAME. Those strata add no variance to the interval.
  At a true rate of 1 in 160 in one of them, recall would be 0.83. At the 95% upper bound for 0 of 80 (3.7%) in
  both, it would be 0.37. True matches that blocking never proposed are not counted either.
- **Where the errors are.** Outright rule links (strong product and fault-text similarity) were correct 96% of the
  time. Links that a local language model judged SAME in both orders were correct 70% of the time.
- **Error audit.** I read 20 sampled false links and both misses. 13 false links were sibling recalls: the same
  firm and the same kind of fault in another product line or software version. 7 were repeat recalls: a different
  fault in the same device. The misses were pairs the language model rejected despite shared catalogue numbers.
- **Precision depends on the date gap** (exploratory, D4). Sampled links whose two dates were more than 90 days
  apart were correct only 18 times in 35, against 115 of 125 within 90 days.
- **What that means.**
  - For an action that also has a true link, a false link can only make the earliest overseas date earlier and the
    lag longer.
  - For an action whose only links are false (most likely among the 617 linked only by the language model), the lag
    is arbitrary within ±365 days, in either direction.
  - On the same 1,974 rule-linked actions, the median is 3 days with rule links only and 7 with all links. A
    language-model link sets the earliest overseas date in 574 of them, and in 316 of all 443 lags over 90 days.
    For these actions the true median lies between 3 and 7 days, depending on how many of those links are correct.
  - Excluding the 617 actions linked only by the language model leaves the median at 7. So including that group, whatever its errors,
    does not pull the overall median down (its own median is 8).
  - Errors push both ways. False links added to a true one lengthen lags. Missed earlier links shorten them, most plausibly among the
    826 actions linked to TGA only, and so does the ±365-day window. The 90-day tail is probably overstated (D4). The median
    could be understated if earlier FDA actions were missed (D5).

## What this does and does not show

**It shows:**

- When a device recall reaches New Zealand's public database and a matching Australian or US recall exists, the
  New Zealand action typically starts within one to two weeks of the first overseas one: a median of 7 days
  overall, and 14 where both an Australian and a US action are linked
  (exploratory, D5).
- Against Australia alone, the typical gap is zero. New Zealand starts first in about a third of linked pairs, on
  the same day in 15%, and within a week either way in 65% (descriptive, D4).
- This fits trans-Tasman sponsors issuing one notice for both countries. Medsafe's Recall Code asks sponsors to
  inform Medsafe "as soon as possible" when a recall occurs overseas.
- The typical lag has not grown over 2016-2025.

**It does not show:**

- **Whether every overseas recall that should have reached New Zealand did.** S4 and S5 give all-links and
  rule-links figures, and neither bounds the true value, because missed links are not counted. Lot-level distribution data would settle it, and they are not public.
- **How long New Zealand patients were exposed.** "Date Commenced" is when the recall action started, not when
  every device was retrieved or corrected.
- **Like-for-like start dates.** Regulators define them differently. FDA's date is when the firm first began
  notifying the public or its consignees. Some lag may be administrative rather than a delay in protecting
  patients.
- **Anything about recalls with no overseas counterpart.** These are the 13.5% of New Zealand actions not linked.
- **Health Canada.** The scouted lead named it, but its open file has no recall start date, so it was left out
  before any linkage.

## Deviations (full list in [deviations.md](deviations.md))

- **D1, before primary data (matcher tuned on 2012-2015 only).**
  - The outright rule's identifier arm was disabled, because the same model numbers carry several recalls.
  - The language-model band gained an identifier arm, and a 33-entry firm alias table was added.
  - The TGA extractor's log wrongly reported 86 months as failed. A second concurrent session caused this, and all
    173 monthly files were validated by their content.
- **D2, before labels or lags.** Each labeller ran as two fresh agents of 200 items, to fit context.
- **D3, before lags.** The G7 results and error audit were logged, with the prediction that false links bias lags
  upward.
- **D4, after the results (exploratory).** Link precision by date gap, the hand traces and the rough
  precision-adjusted H2 share. None changes a verdict.
- **D5, after the independent review.**
  - Added the lag split by regulator and corrected the reading of the rule-only figures.
  - Recall is now stated as conditional, and S4 and S5 as two figures, neither a bound (D6).
  - Added the firm-name caveat and a new H4 sensitivity (logged before any 2027 data).
  - Reworded G1, and added the H3 sensitivity and the G7 disclosures.
  - No verdict changes.
- **D6, after the confirmation pass.** The H4 firm-name sensitivity is now a mechanical rule (`code/h4_firm_name.py`,
  before any H4 data); S4 wording; split-table intervals from the run's own bootstrap (one bound: 7 to 13); plain
  terms trimmed. No verdict changes.

## Gates

- **G1 (leakage).** Date fields entered only the ±365-day block, and the matcher saw no file names. Notice text,
  however, was not stripped of years or reference numbers. 297 of 15,236 band prompts contain a TGA recall
  reference (RC-YYYY-…), which carries a year; so do 71 of the 2,697 language-model links and 10 of the 400
  labeller items. The item layout also reveals each side's country. This touches under 3% of language-model links
  (D5). Tuning used pilot New Zealand actions only.
- **G2 (coverage).** All 4,515 Medsafe pages, 36,053 parse units, 173 TGA months and 20,504 language-model pair
  judgements (each asked in both orders) succeeded (`results/tables/coverage.json`).
- **G3 (plausibility).** Every observed quantity was inside its pre-written range except precision (0.838 against
  0.85 to 0.98), which was explained by the error audit. Three hand traces from raw files reproduced the pipeline's
  lags exactly, and all invariants held (`results/plausibility.md`).
- **G4 and G7.** As above.
- **G5 and G6.** Overclaim check and attribution ledger (`results/attribution_ledger.csv`).

## How to reproduce

```
cd research-lab/runs/future-health-nz-device-recall-reliance-lag
python3 -m venv venv && venv/bin/pip install -r code/requirements.txt
mkdir -p data/raw && sh code/download_bulk.sh data/raw   # openFDA recall + enforcement, Pharmac schedule
venv/bin/python -I code/crawl_mord.py          # Medsafe detail pages (1 request a second, about 1.5 hours)
env -u DISPLAY PY_WITH_PLAYWRIGHT -I code/extract_tga.py   # TGA monthly Excel exports; needs Playwright + Chromium; run ONE session only
venv/bin/python -I code/parse_sources.py
venv/bin/python -I code/pilot_pairs.py         # refits the TF-IDF model (run_matcher.py stops if its hash differs from the frozen one)
venv/bin/python -I code/run_matcher.py primary && venv/bin/python -I code/run_matcher.py pilot
venv/bin/python -I code/make_g7_sample.py      # then label data/g7 items with two blind labellers (code/labeller_brief.md)
python3 -I code/g7_merge.py gather A && python3 -I code/g7_merge.py gather B && python3 -I code/g7_merge.py agree
python3 -I code/g7_merge.py final && venv/bin/python -I code/g7_metrics.py
venv/bin/python -I code/analyse.py && venv/bin/python -I code/figures.py && python3 -I code/tiles.py
venv/bin/python -I code/hand_trace.py && python3 -I code/coverage_all.py
```

- **The language model.** The adjudication uses a local vLLM server (`nemotron_3_nano_omni`, temperature 0), so
  results may differ slightly with another model.
- **What changes on a later run.** Medsafe, TGA and openFDA are live sources, so later downloads include newer
  records. Re-running on the same windows should reproduce the counts closely, but not exactly, because records can
  be revised.
- **What was not kept.** Raw downloads, notice texts and the fitted TF-IDF model (a pickle) are git-ignored and were
  not archived. A refit with the pinned library versions on the same pilot inputs should give the same model;
  `run_matcher.py` refuses to run if the hash differs.
- **What is committed.** IDs, dates and scores derived from them are in `results/tables/`.

## References

- Medsafe. *New Zealand Medicines and Medical Devices Recall Code*, September 2015 (sections 2.1 and 6.3.2).
  https://medsafe.govt.nz/Safety/RecallCode.pdf
- Medsafe. *Explanation of the WAND database*. https://www.medsafe.govt.nz/regulatory/DevicesNew/3-2Explanation.asp
- openFDA. *Device recall API fields* (`event_date_initiated`). https://open.fda.gov/fields/devicerecall.yaml
- Perry LT, Bhasale AL, Fabbri A, et al. Comparative analysis of medicines safety advisories released by Australia,
  Canada, the United States, and the United Kingdom. *JAMA Internal Medicine* 2019;179(7):982-984.
  doi:10.1001/jamainternmed.2019.0294. This is the closest prior work, on cross-regulator concordance for
  medicines, not devices.
- Independent review: [review/review.md](review/review.md) and [review/confirmation.md](review/confirmation.md).
