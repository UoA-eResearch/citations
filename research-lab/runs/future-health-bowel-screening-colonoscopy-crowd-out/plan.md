# Plan (preregistration): did bowel-screening go-lives push surveillance colonoscopies past their 12-week target?

Lead: `future-health-bowel-screening-colonoscopy-crowd-out`. Written 2026-12-05 (NZDT), before any outcome value was
looked at: no indicator share, numerator, denominator or waitlist count, and no trend. Committed before the analysis
code runs on the data.

## What had been seen before this plan

- **By the scout (2026-12-02):** the table schema, the list of modalities and districts, and the first six rows of
  the extract (Auckland, January 2015). No trends.
- **By me (2026-12-05):**
  - Snapshot (`code/snapshot.py`; raw responses and SHA256SUMS in `data/raw/`). It printed only row counts, the
    distinct values of District, Region, MONTH_YEAR and Modality, and counts of masked (`<5`) and zero cells.
  - Coverage, as counts only. All 20 districts × 138 months (January 2015 to June 2026) × 3 colonoscopy indicators
    are present. Cells masked or zero:
    - surveillance: 13, in Hawke's Bay 1, MidCentral 8, West Coast 3, Whanganui 1;
    - non-urgent: 7;
    - urgent: 240, mostly West Coast and Tairāwhiti.
  - The dashboard's About page text (rendered headless; numbers were not read):
    - the indicator definitions: within target means scoped within the target time, or still waiting and not yet past
      it. The denominator is people waiting plus people scoped;
    - a note that the data source will soon move to the national health data platform, and some results will change;
    - a note that the latest refresh was on 20 May 2026.
  - The 'Calculation Methodology' and 'Release Notes' pages are hidden in the published report.
- **Known levels from outside the data:**
  - RNZ (April 2025) reported that urgent, non-urgent and surveillance colonoscopy waits all worsened nationally.
  - Ministry three-monthly indicator PDFs for 2019-21, noted by the scout's critic: surveillance within 84 days was
    roughly 50-61% nationally.
  - Neither gives district timing relative to go-live.

## 0. Design

**Data.** Health NZ's diagnostic wait-time dashboard (Power BI publish-to-web), snapshot of 2026-12-05:
- *Diagnostic Extract*: District × month × modality, the published masked measures `Masked_Numerator` and
  `Masked_Denominator`.
- *Waitlist Data*: `Masked_Waitlist`.

20 former DHB districts, January 2015 to June 2026.

**Outcome.** For each district, month and indicator, Y = 100 × numerator / denominator, in percentage points. The
three indicators:
- surveillance colonoscopy within 84 days (primary);
- urgent within 14 days;
- non-urgent within 42 days.

A cell is missing if the numerator or denominator is masked (`<5`) or the denominator is 0. Missing cells are counted
in G2 and never imputed.

**Treatment timing.** The National Bowel Screening Programme go-live date of each DHB (info.health.nz programme page,
checked 2026-12-05). The cohort g is the calendar month containing the go-live date.

| cohort (month) | districts |
|---|---|
| 2017-07 | Hutt Valley, Wairarapa |
| 2018-04 | Southern |
| 2018-07 | Counties Manukau |
| 2018-08 | Nelson Marlborough |
| 2018-10 | Hawke's Bay |
| 2019-02 | Lakes |
| 2019-10 | Whanganui |
| 2019-11 | MidCentral |
| 2020-08 | Tairāwhiti |
| 2020-10 | Canterbury, South Canterbury |
| 2020-11 | Auckland |
| 2021-03 | Waikato |
| 2021-04 | Capital and Coast |
| 2021-05 | West Coast |
| 2021-08 | Taranaki |
| 2021-11 | Northland |
| 2022-05 | Bay of Plenty |

Waitematā (national go-live January 2018) is excluded from the go-live analysis. It ran the Bowel Screening Pilot
for ages 50-74 from January 2012 to December 2017, so it was screened throughout. That leaves 19 districts.

There are no never-treated districts. Bay of Plenty, the last cohort, has no not-yet-treated comparison after
go-live, so it serves only as a control before May 2022. `did` handles this case by using the last cohort as the
comparison group and dropping months from May 2022 on. The go-live analysis therefore uses January 2015 to April
2022; H3 and H4 use later months.

**Estimator.** Callaway & Sant'Anna (2021), R package `did` (version recorded in `results/env.txt`), run in Docker
(`code/Dockerfile`, no credentials):
- `att_gt` with `control_group = "notyettreated"`, `est_method = "dr"` and no covariates (so it is the unconditional
  DiD), `base_period = "universal"` and `anticipation = 0`;
- `allow_unbalanced_panel = TRUE`, because of masked cells;
- clustered multiplier bootstrap by district, `biters = 9999`, seed 20261205;
- fixed district weights `w_i` = the district's mean denominator of the same indicator over January 2015 to June
  2017. Every month in that window is before the first go-live, so no weight depends on treatment.

**Primary statistic.** ATT(0-11) for surveillance: `aggte(type = "dynamic", min_e = 0, max_e = 11,
balance_e = 11)`, the overall average of the event-time effects for months 0-11 after go-live. Only cohorts with all
twelve months identified are included: the 16 districts in cohorts 2017-07 to 2021-05 (Taranaki, Northland and Bay of
Plenty drop out). Reported with its 95% bootstrap CI.

**Pre-trend estimate.** The same aggregation over e = −12 to −2 (universal base period g−1). Its average is called
PT.

## 1. Hypotheses and decision rules

**H1 (primary).** Go-live lowered the share of surveillance colonoscopies done, or still waiting, within 84 days, by
at least 5 percentage points over months 0-11.
- **Supported:** ATT(0-11) ≤ −5.0 and the 95% CI upper bound < 0.
- **Refuted:** the 95% CI lower bound > −5.0. The effect is then credibly smaller than a 5-point drop, including no
  change or a rise.
- **Inconclusive:** otherwise.
- **Pre-trend guard:** if |PT| ≥ 2.5 points and PT's 95% CI excludes 0, a Supported or Refuted verdict becomes
  Inconclusive.

**H2 (specificity, confirmatory secondary).** Go-live did not change the urgent within-14-days share by 2 points or
more. ATT(0-11) as for H1, with the urgent indicator.
- **Supported:** the 90% CI lies inside (−2, +2).
- **Refuted:** the 95% CI lies wholly outside [−2, +2].
- **Inconclusive:** otherwise.
- The pre-trend guard applies as for H1.

**H3 (age-58 extension, confirmatory secondary).** The starting age fell from 60 to 58 in two waves: from October
2025 in the Northern region and the South Island (early: Northland, Waitematā, Auckland, Counties Manukau,
Canterbury, Nelson Marlborough, South Canterbury, Southern, West Coast), and from late March 2026 elsewhere (late: the
6 Central and 5 Te Manawa Taki districts).
- **Statistic.** D = [mean surveillance share of early districts over October 2025 - February 2026, minus the same
  districts over October 2024 - February 2025] − [the same difference for late districts]. These are the weighted
  means (weights `w_i`) of district means over the five months. The same calendar months a year earlier remove
  seasonality. All 20 districts are included.
- **Inference.** An exact permutation test over all C(20, 9) = 167,960 ways of choosing 9 early districts, two-sided.
- **Supported:** D ≤ −3.0 and permutation p < 0.05.
- **Refuted:** D ≥ 0.
- **Inconclusive:** otherwise.
- Assignment was by region (4 regions), so district-level permutation overstates precision. The report says so, and
  also gives D with November 2025 - February 2026 as the window, dropping the partial start month.

**H4 (prospective, scored later).** The starting age fell to 56 in eight districts (Waitematā, Auckland, Counties
Manukau, Waikato, Tairāwhiti, Wairarapa, West Coast and South Canterbury) from late September 2026, and is due in the
other twelve in April 2027.
- **Statistic.** D56 = [mean surveillance share of the eight over October 2026 - March 2027, minus the same districts
  over April - September 2026] − [the same difference for the other twelve]. All twenty districts were at age 58 from
  April to September 2026; seasonality is common to both groups and cancels.
- **Rules:** as H3, over C(20, 8) assignments. Supported if D56 ≤ −3.0 and p < 0.05; Refuted if D56 ≥ 0;
  Inconclusive otherwise.
- **Timing.** Scored from a fresh snapshot once the dashboard publishes March 2027, expected in mid to late 2027.
- If the platform change has altered the history, the test uses the history as republished in that same snapshot.
- None of this test's data exist in the current snapshot.

## 2. Secondary analyses (reported, not confirmatory)

1. **Non-urgent within 42 days:** ATT(0-11) with its CI.
2. **Event studies,** e = −24 to +24, for all three indicators (figures).
3. **Readiness sprint:**
   - ATT(0-11) re-estimated with `anticipation = 6`, so the base period is g−7;
   - the average pre-period effect over e = −6 to −1.
4. **Before COVID-19:** the data truncated at February 2020. The cohorts with all twelve months before March 2020
   (2017-07 to 2019-03: 7 districts) are compared with not-yet-treated districts.
5. **Unweighted** (each district equal).
6. **Randomisation inference:**
   - 2,000 random permutations of the 19 cohort months across the 19 districts (seed 20261205), recomputing the H1
     point estimate;
   - two-sided p = the share of permutations with |ATT| ≥ |observed|.
7. **Waitlist:** ATT(0-11) of log(1 + surveillance waitlist count), unweighted. Masked counts are missing.
8. **Within-district comparison:** ATT(0-11) of (surveillance share − urgent share) in the same district and month.
9. **Placebo indicators:** CT and MRI within 42 days. Go-live should not affect them.
10. **Cohort detail:** ATT(g, t) by cohort, and the count of identified (g, e) cells.

The lead's forecast of regional compliance for July 2026 - June 2027 is replaced by H4. The dashboard's move to a new
data platform could change its levels, which would make a point forecast uninterpretable; a difference between
district groups is more robust to that.

## 3. Leakage audit (G1)

- **Outcome-correlated fields.**
  - The pipeline uses District, MONTH_YEAR, Modality and the masked measures only.
  - Go-live dates come from an external page, not from the data.
  - Weights come from January 2015 to June 2017, before any go-live.
  - Row order and the Region field carry no outcome information. Region defines the H3 and H4 groups, fixed here
    from published schedules.
- **Blindness until code freeze.**
  - `code/snapshot.py` prints no outcome values.
  - The analysis code (`code/build_panel.py`, `code/did_analysis.R`, `code/extension_test.py`) is committed before
    it runs on the snapshot.
  - The estimator is first checked on synthetic panels with the real cohort structure and missingness pattern, and
    known injected effects (0 and −5 points) under several noise levels. The check uses no real outcome values.
- **Masking.** It correlates with small counts, and so with district size and possibly with performance. Missing
  cells are dropped and counted by district (G2), never imputed.
- **No LLM- or agent-judged steps** are used in the analysis. The reviewer re-implements checks independently.

## 4. Other gates

- **G2:** `results/tables/coverage.json`, with cells by indicator and district (ok / missing as masked / missing as
  zero), and the (g, e) cells identified.
- **G3:** `results/plausibility.md`:
  - three district-months traced from the raw JSON to the share;
  - national surveillance levels for 2019-21 against the Ministry's three-monthly indicator figures (about 50-61%);
  - invariants: shares within 0-100; numerator ≤ denominator; 19 districts × 138 months accounted for.
- **G4 and G7:** not applicable (no labelled data).
- **G5 and G6:** before review. The ledger covers the go-live dates, the age-58 and age-56 schedules, the pilot
  dates, the indicator definitions and the literature.

## 5. Compute and data

- Under 5 MB of data; R in Docker.
- The bootstrap and 2,000 permutations take minutes.
- The analysis is run once. Any later change is a D-entry, labelled before or after results.
- **Stopping rule:** analysis, report and review are completed with this snapshot; there is no re-download to "update"
  results (H4 excepted).

## 6. Limits stated in advance

- **The indicator mixes stock and flow.** It counts people still waiting within target as well as people scoped
  within target, so it responds to queue length, not only to completed waits.
- **Net effect.** Go-live came with readiness investment in endoscopy capacity (Parry et al. 2025). The estimate is
  the net effect of go-live, extra screening demand minus any capacity added, not the demand effect alone.
- **COVID-19.** Ten of the 19 go-lives fall in or near the COVID-19 period, which disrupted endoscopy unevenly by
  region. Secondary 4 is the pre-COVID check.
- **Few clusters and thin late comparisons.** 19 districts. In 2021-22, Bay of Plenty (and briefly Taranaki and
  Northland) are the only not-yet-treated districts, so late cohorts lean on very few comparisons.
- **Masked cells** drop small district-months, mostly urgent colonoscopy in West Coast and Tairāwhiti.
- **The data source** includes outsourced procedures to an extent that varies by district, and may change when the
  dashboard moves platform.
- **H3 is low-powered:** a five-month window, and assignment by region.
- **Scope.** Districts are the pre-2022 DHBs. Results describe district-level indicators, not individual patients.
