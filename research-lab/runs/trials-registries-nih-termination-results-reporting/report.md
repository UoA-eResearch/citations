# Did trials linked to the 2025 NIH grant terminations post their results on time? About as often as other NIH trials (-2.2 points, 95% CI -15.5 to +10.5), an interval too wide to rule out a large drop

*Of 31,166 ClinicalTrials.gov studies that list their NIH grant on the registry, 529 list a grant that Grant Witness records as
terminated between 28 February and 15 August 2025; two thirds of those grants were later reinstated. For the 68 of
these trials whose results fell due between March 2025 and October 2026, the share that submitted results within 12
months of completion plus 30 days was compared with 2,102 other NIH trials due in the same months, matched on
institute, phase, likely FDAAA coverage and due half-year. The same comparison for results due in 2023-2024, before any
termination, was preregistered as a placebo. The plan was committed and published before any results, status or
stopping-reason field was read.*

**Verdict: H1 Inconclusive.**

- **Primary comparison.** For results due March 2025 to October 2026, 67.2% of trials linked to a terminated grant
  submitted on time, against 69.3% of their matched comparators: a matched difference of **-2.2 points** (95% CI
  -15.5 to +10.5; 67 of 68 trials matched). The preregistered bar for H1 (-10 points with an interval excluding 0) is
  not reached; the interval also reaches below -5, so the result is not Refuted either.
- **Placebo condition not met.** For results due in 2023-2024, trials linked to the same grants (different trials,
  since no trial is due in both windows) differed from their matched comparators by -15.6 points (95% CI -33.6 to
  +0.7; 44 trials), outside the preregistered +-5 band. That estimate is not robust: with a 90-day instead of 30-day
  grace period it is +0.9, with matching on due half-year alone -5.6, and the unmatched difference is -6.1.
- **Difference in differences** (exploratory interval, ignoring that the same grants appear in both windows): +13.4
  points (-7.1 to +35.1).
- **Other choices give the same picture:** with the 108 certified trials included, -0.4 points (-14.2 to +12.8);
  logistic regression, odds ratio 0.81 (0.47 to 1.39). In exploratory subsets the
  difference stays between -4.8 and +3.8 points.
- **The exposure is weaker than "lost funding".** Of the 68 trials, 46 are linked only to grants that were later reinstated (for 30, the latest restoration came
  before the trial's results deadline; median disruption about four months), 37 had completed before
  the disruption, 6 had their outcome settled before it, and for 28 the terminated grant is a centre or infrastructure award
  (P30, P50, U54, UL1, KL2, UM1, OT2, U24), which may not fund the trial directly. Intention to treat was preregistered; such dilution would be expected to
  push the estimate toward zero.
- **Only trials that list their grant.** NIH's ExPORTER table links 665 trials to the terminated grants; the
  registry's own grant numbers find 528 of them (79%). Of the 137 not found, 118 list no NIH grant on
  ClinicalTrials.gov and are outside the study; of the 12 of those with results due in the primary window, 3
  submitted on time (exploratory, no comparators). The study population may lean toward careful registrants.
- **Stopping reasons** (descriptive): among stopped trials, 36% of those linked to terminated grants mention funding by
  the preregistered keyword rule, against 25% of other NIH trials. Among records updated since March 2025
  (exploratory), 62% (16 of 26) against 30%.
- **What the study can see.** With 68 trials due so far, the interval spans about 26 points; a drop of 10 points
  could be present and not be detected.

![Matched risk differences](results/figures/estimates.png)

## In plain terms

In 2025 the US National Institutes of Health terminated thousands of research grants, some of which supported
clinical trials; most were later reinstated. NIH policy requires every NIH-funded trial to post its results on
ClinicalTrials.gov within a year of finishing, and US law requires it for most drug and device trials. We asked
whether trials linked to a terminated grant missed that deadline more often than other NIH trials.

We found every trial in the public registry that lists an NIH grant, matched them to a public list of terminated
grants, and checked, for trials whose deadline has passed, whether they submitted results on time. Trials that
do not list their NIH grant on the registry could not be included. So far, trials
linked to a terminated grant did about as well as other NIH trials: around two in three submitted on time in both
groups. Only 68 such trials have reached their deadline, and many were linked to grants that were soon reinstated or
had finished before the termination, so a real drop of ten points or more could still be hidden. Trials linked to
terminated grants did cite funding more often when they stopped. Across all NIH trials, on-time reporting has risen a
great deal, from about one in six for deadlines in 2015 to about seven in ten for deadlines in 2026.

## What was asked

The lead (`trials-registries-nih-termination-results-reporting`) asked whether trials linked to the 2025 NIH grant
terminations missed their results-reporting deadlines more often than other NIH trials.
- Patel, Liu and Jena (2025) found that 383 of 11,008 NIH-funded trials (3.5%) lost grant funding between February and
  August 2025, recording the trials' status at termination. Goldt (2026, SSRN), the closest prior work and built from
  the same sources (Grant Witness, ClinicalTrials.gov, RePORTER), found that 7.8% of 422 trials linked to disrupted
  grants were halted within a year, against 3.1% of matched controls; it measures registry continuity, not results
  reporting. No study of results reporting by these trials was found (novelty search in `plan.md`).
- The outcome rests on the NIH dissemination policy (81 FR 64922): it covers all NIH-funded clinical trials, and
  results are due not later than one year after the primary completion date, with delay of up to two more years by
  certification for unapproved FDA-regulated products.

## How it was done

- **Cohort** (`code/fetch_cohort.py`, `code/link.py`): all 31,166 ClinicalTrials.gov studies with an NIH grant as a
  secondary ID; design fields only before the plan. Grant serials (institute code + six digits) linked to Grant Witness
  (Zenodo, version 2026-11-30, CC0): 3,311 grants terminated in the window. A trial is exposed if any linked grant was
  terminated in the window, reinstated or not (intention to treat); trials linked only to freezes or other disruptions
  are left out; unexposed trials have no linked disrupted grant.
- **Eligible trials:** interventional, actual primary completion date, not withdrawn. Results due one year after
  completion. Primary window: due March 2025 to October 2026; placebo: due 2023-2024.
- **Outcome** (`code/fetch_outcomes.py`, pulled 2 December 2026 10:47 NZDT, after the plan): results submitted by the
  due date + 30 days. A first submission released to quality control counts even if it was later returned and not yet
  posted (3 terminated-grant and 138 other trials in the primary window are decided this way), which is more lenient
  than the compliance measures in the literature. Trials with a delayed-results certification before their due date
  are excluded from the primary analysis.
- **Analysis** (`code/analyse.py`): coarsened exact matching on institute, phase group, likely FDAAA coverage and due
  half-year; risk difference weighted by exposed trials per stratum; 95% interval from 2,000 bootstrap resamples
  clustered by the trial's first terminated grant (seed 20261202). Terminations were partly institution-wide, so the
  interval may be slightly narrow. Exploratory analyses added after the review are in `code/exploratory.py` (D1).
- **Gates:** G2 coverage: all 31,166 studies returned by the outcome pull. G3 (`results/plausibility.md`): the reporting
  trend checked against published benchmarks, four trials traced from the live registry (`code/g3_traces.py`), join
  invariants. G4/G7 (`code/g4_audit.py`): the funding-mention rule audited on 100 stopping reasons (40 terminated-grant,
  60 other) labelled blind by two labellers (agreement 99 of 100, kappa 0.97): recall 1.0, precision 0.65 for a narrow
  definition (an explicit mention of funding or a grant), because "terminated due to poor accrual" also matches. Two
  stops attributed to "the new administration" or "executive orders" were labelled not funding under that definition.

## Results

| Analysis | Terminated-grant trials | Matched comparators | Matched difference (95% CI) |
|---|---|---|---|
| **Primary:** results due Mar 2025 - Oct 2026 | 67.2% on time (67) | 69.3% | **-2.2 points** (-15.5 to +10.5) |
| Placebo: results due 2023-2024 | 38.6% (44) | 54.2% | -15.6 (-33.6 to +0.7) |
| Difference in differences | | | +13.4 (-7.1 to +35.1) |
| Primary with certified trials | | | -0.4 (-14.2 to +12.8) |
| Logistic regression (odds ratio) | | | 0.81 (0.47 to 1.39) |

*Unmatched shares: primary 66.2% (68) against 66.4% (2,102); placebo 41.7% (48) against 47.8% (2,302).*

| Exploratory (after the review) | Estimate |
|---|---|
| Primary, outcome not settled before the disruption (62 trials) | -3.9 |
| Primary, completed on or after the disruption (31) | -4.8 |
| Primary, grant still terminated (22) | -1.9 |
| Primary, grace 0 / 90 / 180 days | +2.6 / -3.9 / +3.8 |
| Primary, half-year-only matching | -1.2 |
| Primary, plus the 4 ExPORTER-only trials inside the registry cohort (72) | -0.3 |
| ExPORTER-only trials outside the cohort (no comparators) | 3 of 12 on time (primary); 3 of 14 (placebo) |
| Placebo, grace 0 / 90 / 180 days | -13.6 / +0.9 / -3.6 |
| Placebo, half-year-only matching / unmatched | -5.6 / -6.1 |

![On-time reporting by due year](results/figures/trend.png)

- **The trend.** On-time submission rose almost every year across NIH trials: 16% for deadlines in 2015, 35% in 2022,
  60% in 2025 and 72% for January to October 2026. This is why the two windows differ so much; the matching includes
  the due half-year, so the trend does not enter the comparison. Among likely applicable trials due in DeVito et al.'s window (January 2018 to September 2019), 41.7% submitted on
  time (120 trials), close to the 40.9% FDAAA compliance they reported; the 2015 figure is of the same
  order as the 13.4% Anderson et al. (2015) reported for 2008-2012.
- **Time to submission** (planned Kaplan-Meier, unmatched, trials completed after February 2025): by the deadline 68% of
  terminated-grant trials (34) and 62% of others (925) had submitted; by 90 days after it, 77% and 80% (7 and 136 still
  at risk).
- **Stale records** (planned): of the trials still listed as recruiting or active whose anticipated completion date
  has passed, those with no record update since March 2025 were 2 of 17 terminated-grant trials (12%) and 44 of 352
  others (12.5%); with the plan's three statuses (enrolling by invitation left out), 1 of 15 and 41 of 325. The
  preregistered denominators (32 and 988) include withdrawn and unknown-status trials, which cannot be stale.
- **Who was linked.** 529 trials list a terminated grant (Patel et al. counted 383 from NIH ExPORTER with an earlier
  list); 528 of the 529 are also linked through ExPORTER, and in the other direction the registry link finds 528 of
  the 665 trials ExPORTER links to terminated grants. Of the 529, 224 are completed, 138 recruiting and 39
  terminated.

## What this does and does not show

- **Small numbers.** 68 terminated-grant trials have reached their deadline, so only a difference of about 13 points
  or more would have met the bar. The result is compatible with no difference and with a 15-point drop.
- **A diluted exposure.** Most linked grants were reinstated, often within months, many trials had finished before the
  termination, and some links are to centre awards rather than the trial's own grant. A narrower exposure (grant still
  terminated, completion after the termination) leaves too few trials to say more.
- **The placebo comparison is fragile.** It failed the preregistered band, but its estimate swings from -15.6 to +0.9
  with the grace period, so it says little about whether these grants' trials were worse reporters beforehand.
- **Completion dates are edited by trial teams.** Eligibility and the deadline rest on the actual primary completion
  date, which is set or changed after a termination; changes cannot be seen without registry history. Trials whose
  completion date is still marked estimated were not differentially common (4.1% and 7.5%).
- **On time is lenient and not eventual.** A submission returned by quality control counts; late submissions do not.
- **The study covers trials that list their NIH grant.** 118 trials ExPORTER links to terminated grants list none on
  ClinicalTrials.gov and could not enter; the few with deadlines in the window reported less often (3 of 12), with
  no comparators. Grant Witness may also miss terminations.
- **Registered late.** Five terminated-grant trials in the primary window were first registered after the
  disruption, three of them also after their completion.

## Process and deviations

- The plan (`plan.md`, commit `bdd890b`) was committed and pushed at 10:46 on 2 December 2026, after a design-only
  cohort pull and before any results, status or stopping-reason field was read; the outcome pull followed at 10:47.
- **D1 (after the results and the review):** staleness also reported with the plan's three statuses and on active-only
  denominators; stopping reasons also restricted to recently updated records; the planned Kaplan-Meier analysis added;
  the planned cross-check against NIH's count of 28 not done (source not verified); trend restricted to deadlines that
  had passed; exploratory exposure and placebo sensitivities, an ExPORTER cross-check and gate scripts added
  (`deviations.md`).

## Reproducing it

```bash
uv venv venv && uv pip install --python venv/bin/python -r code/requirements.txt
python3 -I code/fetch_cohort.py      # design fields (ClinicalTrials.gov API v2)
python3 -I code/link.py              # Grant Witness link, due dates (needs data/gw/ from Zenodo record 24689736)
python3 -I code/fetch_outcomes.py    # outcome fields
venv/bin/python -I code/analyse.py   # preregistered analysis
venv/bin/python -I code/exploratory.py   # post-review exploratory analyses (needs data/exporter_clinicalstudies.csv)
venv/bin/python -I code/g3_traces.py && venv/bin/python -I code/g4_audit.py check && venv/bin/python -I code/g4_audit.py score
venv/bin/python -I code/figures.py   # figures
```
