# Did the 2025 NIH grant terminations stop trials posting their results? On-time reporting was about the same as for other NIH trials (-2.2 points, 95% CI -15.5 to +10.5), an interval too wide to rule out a large drop

*Of 31,166 ClinicalTrials.gov studies that list an NIH grant, 529 list a grant that Grant Witness records as
terminated between 28 February and 15 August 2025. For the 68 of these whose results fell due between March 2025 and
October 2026, the share that submitted results within 12 months of completion plus 30 days was compared with 2,102
other NIH trials due in the same months, matched on institute, phase, likely FDAAA coverage and due half-year. The
same comparison for results due in 2023-2024, before any termination, serves as a placebo. The plan was committed and
published before any results, status or stopping-reason field was read.*

**Verdict: H1 Inconclusive.**

- **Before the cuts, these trials tended to report less often.** For results due in 2023-2024, trials whose grants
  would later be terminated submitted on time 41.7% of the time, against 47.8% for other NIH trials: a matched difference of
  **-15.6 points** (95% CI -33.6 to +0.7, just including zero). The placebo condition of the preregistered rule (within
  +-5 points) is not met.
- **After the cuts, the gap was not detectably larger.** For results due March 2025 to October 2026, the shares were 66.2% (68
  terminated-grant trials) and 66.4% (2,102 others): a matched difference of **-2.2 points** (95% CI -15.5 to +10.5).
  The preregistered bar for H1 (-10 points, interval excluding 0) is not reached, and the interval also reaches below
  -5, so the result is not Refuted either.
- **Difference in differences:** +13.4 points (95% CI -7.1 to +35.1): if anything the gap narrowed, but the interval
  includes zero.
- **The same with other choices:** counting the 108 trials with delayed-results certifications, -0.4 points (-14.2 to
  +12.8); logistic regression with the matching variables, odds ratio 0.81 (0.47 to 1.39); trials whose grants were
  all reinstated reported on time 65.2% of the time (46 trials), those with a grant still terminated 68.2% (22).
- **Stopping reasons:** among stopped trials, those of terminated-grant trials mention funding somewhat more
  often (descriptive, not tested): 20 of 56 (36%) against 25% for other NIH trials by a keyword rule; in an audited sample of 100, 12 of 40
  (30%) against 12 of 60 (20%). Stale records (an anticipated completion date already past, no update since March
  2025, still listed as recruiting or active) were rare in both groups: 2 of 32 (6%) and 44 of 988 (4%).
- **The study can only see large effects.** With 68 terminated-grant trials due so far, the interval spans about 26
  points. A drop of 10 points, the size the lead proposed, could be present and not be detected.

![Matched risk differences](results/figures/estimates.png)

## In plain terms

In 2025 the US National Institutes of Health cut off funding for thousands of research grants, some of which paid
for clinical trials. NIH policy requires every NIH-funded trial (and US law most drug and device trials) to post its results on
ClinicalTrials.gov within a year of finishing, because the people who took part were promised their contribution would be shared. We
asked whether trials that lost their funding broke that promise more often than other NIH trials.

We found every trial in the public registry that lists an NIH grant, matched them to a public list of terminated
grants, and checked, for trials whose results deadline has now passed, whether they submitted results on time. So far,
trials that lost their funding did about as well as other NIH trials: around two in three submitted on time in both
groups. The same trials were somewhat worse reporters before the cuts, so there is no sign so far
that the cuts made things worse. But only 68 such trials have reached their deadline so far, so a real drop of ten points or more could still be
hidden in the noise. Trials that lost grants did cite funding somewhat more often as the reason they stopped.
Results reporting across all NIH trials has improved a great deal over the past decade, from about one in six on time
in 2015 to two in three now.

## What was asked

The lead (`trials-registries-nih-termination-results-reporting`) asked whether trials linked to the 2025 NIH grant
terminations missed their results-reporting deadlines more often than other NIH trials.
- Patel, Liu and Jena (2025) found 383 of 11,008 NIH-funded trials (3.5%) lost grant funding between February and
  August 2025, but recorded only the trials' status at termination. A 2026 preprint (Goldt) studies trial continuity.
  No study of results reporting by these trials was found (novelty search in `plan.md`).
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
  due date + 30 days, counting submissions still in quality-control review. Trials with a delayed-results certification
  before their due date are excluded from the primary analysis.
- **Analysis** (`code/analyse.py`): coarsened exact matching on institute, phase group, likely FDAAA coverage and due
  half-year; risk difference weighted by exposed trials per stratum; 95% interval from 2,000 bootstrap resamples
  clustered by grant (seed 20261202).
- **Gates:** G2 coverage: all 31,166 studies returned by the outcome pull (`results/tables/coverage.json`). G3
  (`results/plausibility.md`): the rise in on-time reporting checked against published benchmarks, three trials traced
  from the live registry, join invariants. G4/G7: the funding-mention rule audited on 100 stopping reasons labelled
  blind by two labellers (agreement 99 of 100, kappa 0.97): recall 1.0, precision 0.65, because "terminated due to poor
  accrual" also matches.

## Results

| Analysis | Terminated-grant trials | Other NIH trials | Matched difference (95% CI) |
|---|---|---|---|
| **Primary:** results due Mar 2025 - Oct 2026 | 66.2% on time (68) | 66.4% (2,102) | **-2.2 points** (-15.5 to +10.5) |
| Placebo: results due 2023-2024 | 41.7% (48) | 47.8% (2,302) | -15.6 (-33.6 to +0.7) |
| Difference in differences | | | +13.4 (-7.1 to +35.1) |
| Primary with certified trials | 64.3% (70) | 64.1% (2,208) | -0.4 (-14.2 to +12.8) |
| Logistic regression (odds ratio) | | | 0.81 (0.47 to 1.39) |

*Shares are unmatched; differences are matched (67 of 68 and 44 of 48 terminated-grant trials found matches).*

![On-time reporting by due year](results/figures/trend.png)

- **The trend.** On-time submission rose almost every year across NIH trials, from 16% in 2015 to 35% in 2022 and
  67% in 2026, which is why both windows differ so much. The matching includes the due half-year, so the trend does not
  enter the comparison. The early figures match the 13.4% that Anderson et al. (2015) reported for 2008-2012.
- **Who was linked.** 529 trials list a terminated grant (Patel et al. counted 383 through NIH ExPORTER, with a
  different link and an earlier list). Of the 529, 224 are completed, 138 recruiting and 39 terminated.

## What this does and does not show

- **Small numbers.** 68 terminated-grant trials have reached their deadline, so only a difference of about 13 points
  or more would have met the bar. The result is compatible with no effect and with a 15-point drop.
- **The placebo failed its own test.** Trials funded by the grants later terminated were already reporting less often,
  by about 16 points, though with a wide interval. A simple post-cut comparison would have blamed the cuts for a gap
  that existed before them.
- **Only trials that updated their records are counted.** A trial that stopped without updating its completion date
  never shows a deadline. Such stale records were rare (6% and 4%), but the deadlines of the trials hit hardest may
  not have arrived yet: 138 of the 529 still list themselves as recruiting.
- **The link misses trials.** Grants are linked through the registry's own grant numbers; NIH's ExPORTER link table,
  which Patel et al. used, could not be downloaded non-interactively, and Grant Witness may miss terminations.
- **On time is not the same as eventually.** The outcome is submission within 13 months; late submissions are not
  counted as reporting.
- **The funding-mention rule over-counts.** Its precision is 0.65 against blind labels; the audited sample gives a
  smaller gap (30% against 20%) than the rule (36% against 25%).

## Process and deviations

- The plan (`plan.md`, commit `bdd890b`) was committed and pushed at 10:46 on 2 December 2026, after a design-only
  cohort pull and before any results, status or stopping-reason field was read; the outcome pull followed at 10:47.
- No deviations from the plan so far.

## Reproducing it

```bash
uv venv venv && uv pip install --python venv/bin/python -r code/requirements.txt
python3 -I code/fetch_cohort.py      # design fields (ClinicalTrials.gov API v2)
python3 -I code/link.py              # Grant Witness link, due dates (needs data/gw/ from Zenodo record 24689736)
python3 -I code/fetch_outcomes.py    # outcome fields
venv/bin/python -I code/analyse.py   # preregistered analysis
venv/bin/python -I code/figures.py   # figures
```
