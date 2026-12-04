# Would tilting New Zealand's inflow record toward a trend have forecast the dry end better? Not in 49 years of backtests: −4.1% (95% CI −15.1 to +4.6); the South Island's winter share of inflow rose 3.4 points

*New Zealand's electricity risk curves model future hydro inflows from the historical inflow record. This study
asked whether a forecast that shifts each past year along a fitted trend would have predicted the next 52 weeks of
national inflow energy better than one that counts every past year equally. It backtested 2,548 weekly forecasts
from 1976 to 2024 on the Electricity Authority's Hydrological Modelling Dataset. It also asked whether winter's share
of South Island inflow has grown. The plan was committed before any inflow data were downloaded, and the backtest code before it ran.*

**Verdict: H1 Refuted (fragile), H3 Refuted (fragile), H2 Supported.**

- **Primary (H1).** Shifting each past year by a fitted linear trend (ensemble E2) changed the 10%-quantile pinball
  loss by **−4.1%** relative to the equal-weight record (E0). Negative means E2 was worse.
  - 95% CI −15.1% to +4.6%; 2,548 weekly origins, 1976-2024; national energy inflow over 52 weeks.
  - The preregistered bar for Supported was an improvement of at least 5% with an interval above 0. The interval
    lies wholly below +5%, so H1 is Refuted.
- **H3, the 4% alert level.** −6.2% (−18.9% to +3.3%), also Refuted.
- **Both Refuted verdicts are fragile.**
  - On synthetic histories, the block-bootstrap intervals covered the true value 88.5% of the time, not 95% (D2).
  - Widened by the factor that would correct that (×1.38, fixed before the real run), the intervals reach +8.0% (H1)
    and +6.9% (H3). Both verdicts then become Inconclusive.
  - What does not change: the point estimate shows E2 losing, and it sits at the centre of what a world with no
    trend produces (Figure 1).
- **H2.** The May-September share of annual South Island inflow energy rose from **31.0%** (1932-1976) to
  **34.4%** (1981-2025), a difference of **+3.4 points** (95% CI +1.0 to +5.9). It clears the 2-point bar, so H2 is
  Supported.
  - Every one of the seven South Island lakes shows a rising winter share, with an interval above zero (Figure 4).
  - Annual totals show no clear trend except at Wānaka.
- **Why the trend shift loses.** E2 beat E0 in 35 of 49 origin years. Three dry years, though, cost it more than it
  gained, net, in all the other years (origin years 1991, 2005 and 2011, whose next 52 weeks came in about 13-17%
  below the long-run mean; `results/tables/year_loss_differences.csv`). In each, the fitted slope was upward on
  average (+7 to +21 GWh a year), which lifted E2's low quantile just before a dry year.
- **Other checks agree:**
  - a recent-40-years ensemble (E1) is no better: −1.2% (−5.2% to +1.8%);
  - nor are 13- and 26-week horizons;
  - nor are origins from 1990 only: −8.9% (−24.0% to +3.3%);
  - nor is either island alone; in the North Island, E2 is worse with an interval below zero.
- **Size of the difference.** For origins in 2024:
  - E2's 10% quantile of 52-week national inflow is 347 GWh (2.2%) above E0's;
  - for the May-September 2024 window, it is 742 GWh (14.0%) above.
- **Winter windows on their own** (exploratory, chosen after the results, D3): E2 is no better, at −2.9% (−17.1% to
  +8.9%).

<!-- figures -->

![The real record's skill against synthetic histories](results/figures/fig1_synthetic_vs_real.png)

## In plain terms

New Zealand's grid operator publishes estimates of the risk of the hydro lakes running too low to keep the lights
on.
The rules require that estimate to use the historical record of how much water flowed into the lakes. A natural way
to do that is to treat every past year as equally likely to come round again. If the climate is shifting, though,
old years might mislead, and a forecast that leans the record toward recent trends might do better.

We tested that idea on the Electricity Authority's daily inflow data for the nine big storage lakes, back to 1931.
We pretended to stand at each week from 1976 to 2024 and forecast the next year's inflow using only the years before.
We did this two ways: counting every past year equally, and shifting each past year along the trend fitted to the
years before it. Then we checked which forecast better captured the low end of what actually happened, the dry
years that matter for security of supply.

The trend-shifted forecast was not better. It won in most years, but it was badly wrong in a few dry years, when its
fitted trend had risen just before a dry year arrived. Those few years outweighed everything
else. The test's uncertainty is larger than its standard intervals suggest, so the honest summary is that the trend
shift showed no advantage, not that it can never help.

Separately, the timing of South Island inflows has changed. On average, 34% of each year's inflow arrived in May to
September in 1981-2025, against 31% in 1932-1976, and every South Island lake shows the shift. The total amount each
year has not clearly changed, except at Lake Wānaka.

## What was asked

The Security of Supply Forecasting and Information Policy 2026 requires the electricity risk curves to model the
uncertainty of future hydro inflows using reasonably available historical records of those inflows (clause 6.1(c)).
The clause does not say how past years are weighted. This study takes the simplest reading, every past year counted
once, as its reference forecast E0. It did not check how Transpower weights the years in practice, or from which
year it starts.

Preregistered hypotheses (`plan.md`, commit cd017ab):
- **H1.** A trend-aware ensemble (E2) lowers the τ = 0.10 pinball loss of 52-week national energy-inflow forecasts
  by at least 5% relative to the equal-weight ensemble (E0), over origins 1976-2024.
  - Supported: R ≥ 0.05 and the 95% CI lower bound > 0.
  - Refuted: the upper bound < 0.05.
- **H2.** The winter (May-September) share of annual South Island controlled inflow energy is at least 2 points
  higher in 1981-2025 than in 1932-1976.
  - Supported: Δ ≥ 2 and the lower bound > 0.
  - Refuted: the upper bound < 2.
- **H3.** As H1 at τ = 0.04, the risk level of the alert curve.

## Data and method

- **Data.** Electricity Authority Hydrological Modelling Dataset (HMD), release 20251231 (public Azure blob; hashes
  in `results/raw_sha256.txt`).
  - Daily natural inflows for the nine controlled storage lakes: Taupō and Waikaremoana in the North Island; Tekapo,
    Pūkaki, Ōhau, Hāwea, Wānaka (outflow series), Te Anau and Manapōuri (without the Mararoa) in the South Island.
  - Each series runs 1931-07-01 to 2025-12-31, and all 310,662 lake-days are present.
  - HMD Report 2 describes them as separate local or natural inflows (D1).
- **Energy.** Each day's flow is converted to energy: flow (m³/s) × 0.0864 × the lake's specific energy (GWh per
  million m³). The specific energy is the ratio of active storage in GWh to active storage in Mm³ under today's
  scheme configuration, held fixed for all years. Daily totals are summed for New Zealand (nine lakes), the South
  Island (seven) and the North Island (two). Mean annual national inflow energy is 18,242 GWh.
- **Forecasts.** 52 origins a year (1 January, 8 January, … 24 December), 1976-2024: 2,548 origins. For each
  origin, every earlier year from 1932 contributes one member, its inflow over the same 364 days of the calendar.
  That gives 44 members in 1976 and 92 in 2024.
  - **E0** counts every member once.
  - **E1** keeps the most recent 40.
  - **E2** shifts each member by b × (origin year − member year), where b is the Theil-Sen slope of that origin's
    own members on year.

  The forecast τ-quantile is the type-7 sample quantile of the members.
- **Score.** Pinball loss at τ = 0.10 (H1) and 0.04 (H3). R = 1 − ΣL(E2)/ΣL(E0); R > 0 means E2 is better.
- **Uncertainty.** A circular moving-block bootstrap over origin years (blocks of 3 years, each year with all 52
  origins; 9,999 replicates; seed 20261205).
  - Before the real backtest, the machinery was run on 400 synthetic histories built by resampling whole real years
    (D2). Longer blocks covered worse, so the block length stayed at 3.
  - The intervals cover the true value about 88% of the time. Each H1/H3-type interval is therefore also shown
    widened by ×1.38, as a sensitivity check.

## Results

### Primary and alert level

| comparison | R | 95% CI | widened CI (×1.38) | rule | rule on widened CI |
|---|---|---|---|---|---|
| H1: E2 vs E0, NZ, 52 weeks, τ = 0.10 | −0.041 | −0.151 to +0.046 | −0.193 to +0.080 | **Refuted** | Inconclusive |
| H3: E2 vs E0, NZ, 52 weeks, τ = 0.04 | −0.062 | −0.189 to +0.033 | −0.237 to +0.069 | **Refuted** | Inconclusive |

**Diebold-Mariano check (S5).** Mean loss difference E0 − E2 is −13.7 GWh per origin. The statistic is −0.81 with a
Newey-West lag of 104 origins, so neither ensemble is distinguishable from the other on this test.

![Running total of loss saved by E2](results/figures/fig2_cumulative_loss_difference.png)

### Secondary comparisons (reported, not confirmatory)

| comparison | R | 95% CI |
|---|---|---|
| S1: E1 (recent 40 years) vs E0, τ = 0.10 | −0.012 | −0.052 to +0.018 |
| S1: E1 vs E0, τ = 0.04 | −0.008 | −0.035 to +0.014 |
| S2: E2 vs E0, 13 weeks, τ = 0.10 | −0.030 | −0.091 to +0.032 |
| S2: E2 vs E0, 26 weeks, τ = 0.10 | +0.004 | −0.073 to +0.067 |
| S2: E2 vs E0, 52 weeks, τ = 0.01 | −0.110 | −0.245 to +0.010 |
| S2: E2 vs E0, 52 weeks, CRPS | −0.022 | −0.083 to +0.030 |
| S2: E1 vs E0, 13 weeks, CRPS | +0.012 | −0.002 to +0.025 |
| S3: E2 vs E0, South Island, τ = 0.10 | −0.026 | −0.124 to +0.054 |
| S3: E2 vs E0, North Island, τ = 0.10 | −0.074 | −0.144 to −0.013 |
| S4: E2 vs E0, origins 1990-2024, τ = 0.10 | −0.089 | −0.240 to +0.033 |
| S7: E2 vs E0, members from 1950, τ = 0.10 | −0.121 | −0.325 to +0.044 |
| D3 (exploratory): E2 vs E0, 13-week windows inside May-Sep, NZ, τ = 0.10 | −0.029 | −0.171 to +0.089 |

The full grid (three horizons × three quantile levels × two challengers, both islands, τ = 0.04 versions) is in
`results/tables/backtest_results.json`. No comparison shows E2 or E1 better with an interval above zero. Secondary 8
(dropping member years with estimated or infilled quality codes) is uninformative: the only such days are 15
Waikaremoana days in 2025, which no member window contains.

**S9, size of the difference** (an estimand, not a test). Origins in 2024, national energy inflow:

| window | E0 10% quantile | E2 10% quantile | E0 4% quantile | E2 4% quantile |
|---|---|---|---|---|
| next 52 weeks (mean over 52 origins) | 15,726 GWh | 16,073 GWh | 15,196 GWh | 15,475 GWh |
| 1 May - 30 Sep 2024 | 5,291 GWh | 6,032 GWh | 4,873 GWh | 5,812 GWh |

The May-September window has a Theil-Sen slope of +17.1 GWh a year over 1932-2023. A trend-shifted record would
therefore set the winter dry-year quantile 14-19% higher than the equal-weight record. The backtest did not show that
such shifts forecast better, in winter windows or overall.

### Seasonal shift (H2) and lake trends (S6)

![South Island winter share by year](results/figures/fig3_si_winter_share.png)

H2: Δ = **+3.4 points** (95% CI +1.0 to +5.9): 31.0% in 1932-1976, 34.4% in 1981-2025. **Supported.**

![Trends by lake](results/figures/fig4_lake_trends.png)

| lake | annual energy trend (GWh per decade, 95% CI) | winter-share trend (points per decade, 95% CI) |
|---|---|---|
| Taupō | +7.2 (−16.7 to +30.5) | +0.30 (−0.07 to +0.66) |
| Waikaremoana | −3.2 (−11.0 to +4.6) | −0.20 (−0.83 to +0.43) |
| Tekapo | +28.3 (−3.3 to +60.7) | +0.99 (+0.61 to +1.37) |
| Pūkaki | −6.2 (−36.6 to +24.2) | +0.66 (+0.32 to +1.00) |
| Ōhau | −2.1 (−21.7 to +17.8) | +0.99 (+0.57 to +1.41) |
| Hāwea | +1.8 (−5.3 to +8.8) | +1.08 (+0.58 to +1.58) |
| Wānaka | +22.0 (+2.9 to +41.7) | +0.89 (+0.49 to +1.27) |
| Te Anau | +22.5 (−12.7 to +58.5) | +0.99 (+0.56 to +1.43) |
| Manapōuri | +5.8 (−11.3 to +24.0) | +0.61 (+0.10 to +1.10) |

## What this does and does not show

**What it shows:**
- Over 49 years of out-of-sample forecasts, shifting the inflow record along a fitted linear trend did not forecast
  the low end of next year's national inflow better than counting every year equally. The point estimate says it did
  worse.
- E2's losses came in dry years that followed wetter runs. The trend line had risen, so E2 set the dry-year
  quantile too high just before a dry year. That is the failure that matters for security of supply.
- Inflow timing in the South Island has moved toward winter, in every South Island lake. This agrees with Queen et
  al., who found significant winter flow increases over the last 50+ years in near-natural rivers of the west South
  Island (J. Hydrometeorology 24(2), 2023).

**What it does not show:**
- It does not show that the risk curves are right or wrong. The curves also depend on storage, demand, thermal fuel
  and contingency rules. This study tested only the inflow forecasts that feed them.
- It does not show that no trend-aware method could help. It tested one simple adjustment: a whole-distribution
  shift by a linear slope fitted to each origin's own members. Season-specific quantile methods, climate-index
  conditioning (E3) and storage simulation were not run (plan section 2).
- It does not show that the climate is stable. The annual totals show no clear trend, except Wānaka's rise of about
  1.4% of its mean per decade. The seasonal timing did change. Queen et al. also report decadal variability in some
  seasons and regions, and 49 origin years cannot separate a slow trend from such swings.
- The seasonal shift's meaning for security of supply is not settled here. More inflow in winter, when demand peaks,
  would ease winter risk if it continues. Yet even for windows inside May-September, the trend shift did not
  forecast better (exploratory, D3).

## Limits

- **Intervals are too narrow.** On synthetic histories, the 95% intervals covered the true R in about 88% of cases
  (D2). Resampling origin years cannot resample the 1932-1975 record that every forecast shares, so the intervals are
  conditional on that record. The two Refuted verdicts become Inconclusive when the intervals are widened to
  compensate. H2's interval was not checked this way.
- **Partly reconstructed record.** HMD Report 2 codes most of the nine series as manufactured (code 320) for
  1931-2025, so the codes cannot separate reconstructed early years from measured later ones. A reconstruction that
  altered early seasonality or variance would affect H2 and the backtest alike.
- **Natural Taupō inflow excludes the Tongariro Power Development diversions** (HMD Report 2). The North Island's
  energy is therefore understated.
- **Today's configuration.** Specific energy is held at today's value, which affects levels, not the comparison of
  ensembles.
- **Controlled lakes only.** Run-of-river tributaries and smaller schemes are left out, and the North Island has only
  two lakes.
- **The reference forecast is a reading, not a quoted rule.** SOSFIP 2026 requires historical records but does not
  specify weights or a start year. Transpower's practice was not checked.
- **Known outcomes.** The low 2025 inflows, the outcomes of the last origins, were public before the plan. All 49
  origin years were fixed in advance.

## Deviations

All are in `deviations.md`, with NZ timestamps.
- **D1 (before the backtest).** Structural check passed with no change. Quality-code rule fixed for secondary 8. The
  G3 benchmark weakened to a range.
- **D2 (before the backtest).** The synthetic check's "covers 0" target was the wrong one (the no-trend R is about
  −0.04). Coverage of the true R was 88.5%. A pre-set rule kept the 3-year block, and the ×1.38 widened-interval
  sensitivity was added.
- **D3 (after the results).** One exploratory check on winter windows. No verdict rests on it.

## How to reproduce

```
cd research-lab/runs/energy-movement-hydro-inflow-stationarity-backtest
uv venv venv && uv pip install --python venv/bin/python -r code/requirements.txt
venv/bin/python -I code/fetch.py            # HMD 20251231 files into data/raw (about 0.2 GB)
venv/bin/python -I code/build_series.py     # daily energy series, coverage.json
venv/bin/python -I code/synthetic_check.py  # D2 synthetic histories (about 8 min)
venv/bin/python -I code/synthetic_blocks.py
venv/bin/python -I code/backtest.py         # all hypotheses and secondaries (about 1 min)
venv/bin/python -I code/exploratory_winter.py
python3 -I code/g3_traces.py && python3 -I code/g3_checks.py
venv/bin/python -I code/figures.py && venv/bin/python -I code/build_report_html.py
```
