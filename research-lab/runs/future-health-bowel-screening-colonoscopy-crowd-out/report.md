# Did bowel-screening go-lives push surveillance colonoscopies past their 12-week target? The district data cannot tell: −2.1 points (95% CI −12.1 to +8.0)

*New Zealand's National Bowel Screening Programme went live one district at a time between July 2017 and May 2022.
Using Health NZ's monthly diagnostic wait-time data for 20 districts (January 2015 to June 2026), the study asked
whether a district's go-live lowered the share of follow-up (surveillance) colonoscopies done or still waiting within
84 days, compared with districts not yet live. It also asked whether the 2025-26 lowering of the starting age to 58,
which reached some regions five months before others, did the same. The plan was committed before any outcome value
was looked at.*

**Verdict: H1 Inconclusive.** H2 Inconclusive, H3 Inconclusive, H4 Pending (scored in 2027).

- **Primary estimate (H1).** Over the first twelve months after go-live, the share of surveillance colonoscopies
  within 84 days changed by **−2.1 percentage points** (95% CI −12.1 to +8.0; 16 districts, staggered
  difference-in-differences). The preregistered bar for Supported was a drop of at least 5 points with an interval
  below 0. For Refuted, the interval had to exclude a 5-point drop. The interval does neither.
- **The pre-go-live check is not alarming but is imprecise.** The average pre-period effect, 12 to 2 months before
  go-live, was +5.3 points (−10.3 to +21.0), so the guard was not triggered. With base month g−7 instead of g−1
  (preregistered check S3, made binding by D1), the estimate is −11.1 (−26.7 to +4.4), also Inconclusive.
- **Urgent colonoscopy (H2) was not shown to be unaffected.** Its estimate is −6.2 points (95% CI −15.9 to +3.6;
  90% CI −14.2 to +1.8). H2 needed the 90% interval inside ±2 points. Urgent colonoscopy's estimate is at least as large as surveillance's, so the design cannot attribute any go-live effect to surveillance work in particular.
- **Age-58 extension (H3).** The 9 districts that started inviting 58-year-olds in October 2025 changed by 9.2
  points less than the other 11 over October 2025 to February 2026, against the same months a year earlier
  (weighted: −1.1 against +8.1). The exact permutation p-value is 0.17, above the preregistered 0.05. Starting the
  window in November gives −8.4 (p = 0.25). The waves were assigned by region, so even p = 0.17 overstates the
  precision.
- **Other checks agree that the data cannot resolve 5 points:**
  - unweighted: −5.4 (−13.5 to +2.7);
  - non-urgent colonoscopy: −5.5 (−22.9 to +11.9);
  - surveillance minus urgent in the same district and month: +10.1 (−6.4 to +26.6);
  - surveillance waiting-list size: about 32% higher (log scale +0.28; −0.25 to +0.81);
  - CT and MRI placebos: −3.0 and +5.6, both intervals including 0.
- **Randomisation check.** When go-live months were shuffled among the districts 2,000 times, 80% of the shuffled
  estimates were at least as far from zero as the real one. The shuffled estimates spread more widely (sd 7.9) than
  the bootstrap standard error (4.7), so the intervals above are, if anything, too narrow.
- **What the study could see.** With the bootstrap standard error of 4.7 points, only an effect of about 14 points
  would have been detected four times in five. District surveillance shares move by a median 4 points from one month
  to the next, and late cohorts are compared with a single not-yet-live district.

![Event-time effects of go-live by colonoscopy type](results/figures/fig1_event_study.png)

## In plain terms

People who have had polyps removed are booked for follow-up ("surveillance") colonoscopies, and Health NZ aims to
do these within 12 weeks. The same specialists do the colonoscopies that follow a positive bowel-screening test.
When free screening started, district by district from 2017 to 2022, did those follow-up patients wait longer?

We used Health NZ's public monthly figures for each of the 20 former district health boards. For each district, we
compared the share of follow-up colonoscopies on time in the year after screening began with the change over the
same months in districts that had not started yet.

The answer is unclear. Our best estimate is a fall of about 2 percentage points, but the true effect could plausibly
be anything from a 12-point fall to an 8-point rise. The district figures jump around a lot from month to month,
and by 2021-22 there were almost no districts left that had not yet started screening to compare with. Waits for urgent colonoscopies may have worsened by a similar amount, so the study cannot show that any effect was limited to follow-up patients.

We also looked at the recent lowering of the screening age to 58, which began in the north and the South Island
five months before the rest of the country. Follow-up waits there went 9 points worse relative to the other districts, but about one in six random groupings of districts gives a gap at least that large.

Nationally, the on-time share for follow-up colonoscopies fell from 64% in 2017 to 46% in 2025. This study cannot
say how much of that, if any, was due to screening. A further test, of the move to age 56 that began in eight
districts in late 2026, will be scored in 2027.

## What was asked

Plan: [plan.md](plan.md), committed as 7fde05f before any outcome value was viewed. The analysis code was committed as
3ac6ed9 before it ran on the data.

- **H1 (primary).** Go-live lowered the share of surveillance colonoscopies done, or still waiting, within 84 days,
  by at least 5 percentage points over months 0-11 after go-live.
- **H2.** Go-live did not change the urgent-within-14-days share by 2 points or more (a specificity check).
- **H3.** The age-58 extension, live from October 2025 in the Northern region and the South Island but only from
  late March 2026 elsewhere, lowered surveillance compliance in the early districts by at least 3 points more than in
  the late districts.
- **H4 (prospective).** The same comparison for the age-56 extension in eight districts from late September 2026,
  scored when the dashboard publishes March 2027.

## Data and method

- **Data.** Health NZ's diagnostic wait-time dashboard (Power BI publish-to-web), snapshot of 2026-12-05. Monthly
  district counts for three colonoscopy indicators:
  - surveillance within 84 days;
  - urgent within 14 days;
  - non-urgent within 42 days.

  The numerator is people scoped within the target, plus people still waiting and not yet past it. The denominator
  is people waiting plus people scoped. CT and MRI within 42 days serve as placebos. Cells with fewer than 5 people
  are masked by the publisher; they are dropped, never imputed.
- **Treatment timing.** Each district's National Bowel Screening Programme go-live date, from the programme's public
  page (ledger B1). Seventeen cohorts, from Hutt Valley and Wairarapa (July 2017) to Bay of Plenty (May 2022).
  Waitematā is excluded: it ran the pilot from 2012 and was screened throughout. That leaves 19 districts.
- **Estimator.** Callaway and Sant'Anna's staggered difference-in-differences (R package `did` 2.5.1, in Docker):
  - comparison with districts not yet live;
  - base month the month before go-live;
  - districts weighted by their mean caseload in January 2015 to June 2017, before any go-live;
  - a district-clustered multiplier bootstrap (9,999 draws).

  The window ends in April 2022, the last month with a not-yet-live district. The primary statistic averages event
  months 0-11 over the 16 districts with all twelve months observed (cohorts July 2017 to May 2021).
- **Intervals.** 95% intervals use t critical values with 15 degrees of freedom (D2). H3 uses an exact permutation
  test over all 167,960 ways to choose 9 of the 20 districts.
- **Synthetic check, before any outcome.** On synthetic panels with the real cohort and missingness structure, the
  estimator recovered injected effects without material bias (−5.05 for −5; +0.01 for 0;
  `results/tables/synthetic_bootstrap.csv`).

## Results

**Go-live analysis, ATT over months 0-11 (percentage points)**

| analysis | estimate | 95% CI | pre-period average (e −12 to −2) | districts |
|---|---|---|---|---|
| **H1: surveillance within 84 days** | **−2.1** | −12.1 to +8.0 | +5.3 (−10.3 to +21.0) | 16 of 19 |
| H1 check, base month g−7 (S3; D1) | −11.1 | −26.7 to +4.4 | −6.3 (−16.0 to +3.4) | 16 of 19 |
| **H2: urgent within 14 days** (90% CI −14.2 to +1.8) | **−6.2** | −15.9 to +3.6 | +1.0 (−6.3 to +8.3) | 16 of 19 |
| H2 check, base month g−7 (S3b; D1) | −10.5 | −20.3 to −0.7 | −4.2 (−10.8 to +2.5) | 16 of 19 |
| S1 non-urgent within 42 days | −5.5 | −22.9 to +11.9 | −0.3 (−6.4 to +5.8) | 16 of 19 |
| S4 surveillance, before COVID-19 (to Feb 2020) | +10.0 | −11.4 to +31.5 | +26.4 (−3.6 to +56.4) | 7 of 19 |
| S5 surveillance, unweighted | −5.4 | −13.5 to +2.7 | +5.1 (−5.7 to +15.9) | 16 of 19 |
| S7 log(1 + surveillance waiting list), unweighted | +0.28 | −0.25 to +0.81 | −0.12 (−0.77 to +0.53) | 16 of 19 |
| S8 surveillance minus urgent | +10.1 | −6.4 to +26.6 | +10.0 (−1.6 to +21.7) | 16 of 19 |
| S9 placebo: CT within 42 days | −3.0 | −9.9 to +3.8 | −2.1 (−9.6 to +5.5) | 16 of 19 |
| S9 placebo: MRI within 42 days | +5.6 | −3.1 to +14.4 | +7.9 (+0.4 to +15.3) | 16 of 19 |

- **S6 randomisation inference.** Two-sided p = 0.80 over 2,000 shuffles of go-live months. The shuffled estimates
  have mean −0.2 and sd 7.9; 95% of them lie within −13.8 to +16.0 (figure 3).
- **S10.** 446 post-go-live (cohort, month) cells are identified, with a per-cohort table in
  `results/tables/attgt_surv.csv`.

The pre-COVID estimate is not informative. It rests on 7 districts, and its pre-period average (+26.4) is as large
as any plausible effect. The MRI placebo also drifts before go-live. Both show that district series drift apart for
reasons unrelated to screening.

**Age-58 extension (H3)**

| window | D (early − late, points) | exact two-sided p | verdict rule |
|---|---|---|---|
| Oct 2025 - Feb 2026 vs Oct 2024 - Feb 2025 (preregistered) | **−9.2** | 0.17 | Supported needs D ≤ −3 and p < 0.05 → Inconclusive |
| Nov 2025 - Feb 2026 vs Nov 2024 - Feb 2025 (sensitivity) | −8.4 | 0.25 | Inconclusive |

![Age-58 extension: change by district](results/figures/fig2_age58_change.png)

Year on year, the 9 early districts changed by −1.1 points on a weighted average, and the 11 late districts by +8.1.
Individual districts ranged from −15 to +29 points, so the gap between the group averages is small next to the
spread within each group (figure 2).

![Randomisation distribution](results/figures/fig3_randomisation.png)

## What this does and does not show

**It shows:**
- At the district level, the go-live effect on the surveillance indicator is not estimated precisely enough to
  support or rule out a 5-point drop. Effects from about −12 to +8 points fit the data.
- Urgent colonoscopy was not shown to be stable, so the design cannot attribute a change to surveillance work in
  particular.
- The dashboard extract agrees with the Ministry's own published national totals. In November 2020 to January 2021,
  every indicator was within 1 point (`results/plausibility.md`).

**It does not show:**
- **That go-live had no effect.** "Inconclusive" means the study could not decide. Only an effect of about 14 points
  would have been detected reliably.
- **What caused the national decline** in on-time surveillance colonoscopy (64% in 2017, 46% in 2025, by sum of
  district counts). Every district eventually went live, and the design compares the timing of go-live, not
  screening against no screening.
- **Anything about individual patients.** The indicator counts people still waiting within target as well as
  people seen, so it reflects queue length as much as completed waits.

**Context.** Programme leaders report that waiting lists for symptomatic colonoscopy grew markedly during the
rollout, more than expected and more than in the pilot, despite efforts to add capacity (Parry et al. 2025; ledger
B7). That account concerns symptomatic patients and has no district timing. This study's estimate for urgent
colonoscopy points the same way, but is not decisive either.

## Limits

- **Few clusters, thin late comparisons.** There are 19 districts. From mid-2021, Bay of Plenty (with Taranaki and
  Northland briefly) is the only comparison, so one district's swing can become a large "effect". A traced cell
  shows a 17-point swing in Bay of Plenty becoming a −16.8-point effect for West Coast (`results/plausibility.md`).
- **The intervals are probably optimistic.** The randomisation spread (7.9) exceeds the bootstrap standard error
  (4.7), and the synthetic pilot showed the bootstrap slightly under-covering.
- **COVID-19.** Ten of the 19 go-lives fall in or near the pandemic period, which disrupted endoscopy unevenly by
  region. The pre-COVID check has 7 districts and a large pre-trend.
- **Net, not demand, effect.** Go-live came with readiness assessments and capacity work (ledger B7). The estimate
  is extra screening demand net of any capacity added.
- **Surveillance demand builds over years** as polyps found by screening come due for follow-up (ledger B8). A
  12-month window catches only the start. The 2020 national change to longer intervals for low-risk polyps applied
  to all districts at once, so it is absorbed by the comparison, unless its effect differed by district.
- **Month-0 dilution.** The go-live month is counted as treated even when go-live fell at its very end (Auckland 30
  November, Tairāwhiti 31 August, West Coast 31 May).
- **H3 is low-powered and region-assigned.** Five months, and two waves defined by region. District-level
  permutation treats 20 districts as independent.
- **Masked cells** drop small district-months, mostly urgent colonoscopy in West Coast and Tairāwhiti. These are small
  districts, and their gaps say nothing about the quality of their services.
- **Data source.** The dashboard is due to move to a new national data platform, and some results may change.
  Outsourced procedures are included to an extent that varies by district.

## Deviations

From [deviations.md](deviations.md), both made on synthetic data before any outcome was viewed:

- **D1 (anticipation-consistency rule).** A synthetic dip in the six months before go-live biased a true −5 to
  −1.1 with base month g−1, and the pre-trend guard flagged it only 8% of the time. Base month g−7 recovered −4.9. The
  H1 and H2 verdicts therefore stand only if the g−7 specification gives the same verdict. It did: Inconclusive in
  both cases.
- **D2 (t critical values).** With normal critical values, the clustered bootstrap's 95% intervals covered 88.5-91%
  on synthetic panels. With t(15) they covered 91.5-94.5%. All intervals use t with (treated districts − 1) degrees of
  freedom.

Added after the results, descriptive only:
- figures 1-3 and `results/tables/h3_per_district.csv`;
- the comparison with the Ministry's January 2021 report;
- the randomisation spread and the month-to-month volatility quoted above;
- the power figure: about 14 points at 80% power, from the stored standard error and t(15).

## How to reproduce

```
cd research-lab/runs/future-health-bowel-screening-colonoscopy-crowd-out
python3 -I code/snapshot.py              # dashboard snapshot -> data/raw (hashes in results/snapshot_sha256.txt)
python3 -I code/build_panel.py           # -> data/panel.csv, results/tables/coverage.json, cohorts.csv
docker build -t lab-r-did:1 code/        # R 4.5.2 + did 2.5.1
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/work -w /work lab-r-did:1 Rscript code/did_analysis.R
python3 -I code/extension_test.py data/panel.csv
python3 -I code/verdicts.py              # -> results/tables/verdicts.json
python3 -I code/g3_traces.py
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/work -w /work lab-r-did:1 Rscript code/figures.R
```

A fresh snapshot may differ once the dashboard moves platform. The raw responses of 2026-12-05 are hashed in
`results/snapshot_sha256.txt`.
