# How big was New Zealand's gas "circuit breaker"? Methanex used 6.6 PJ less gas over July-October 2024, just under the 7 PJ mark, most of it after hydro storage had recovered; across dry spells power stations took up about a quarter of each day's change

*When hydro lakes run low, New Zealand leans on gas-fired power stations. In the dry winter of 2024 the methanol
maker Methanex, the country's largest gas user, stopped production and sold its gas to two electricity generators. This study
measured that release from Gas Industry Co's daily metering data. It covers every dry episode from 2018 to 2025,
defined by national hydro storage, plus July to October 2024. Each release is compared with 7 PJ, the driest-year
liquefied natural gas (LNG) need in the most stressed 2028 scenario of Concept Consulting's modelling for MBIE. The
plan was committed before any daily gas value was read, and the analysis code before it ran.*

**Verdict: H1 Refuted.**

- **The hypothesis.** Between 1 July and 31 October 2024, Methanex's gas use fell below its baseline by at least
  7 PJ, and power stations (the five gas-fired stations the workbook meters) took up at least 75% of each day's
  change.
- **The volume arm fails, narrowly.** Methanex used **6.61 PJ** less than its baseline, the median of the 90 days
  before 1 July (78.0 TJ/day). That is below 7 PJ, so H1 is Refuted under its preregistered rule. Nearby versions of
  this baseline (30-, 60- and 120-day medians, and the 90-day mean) give 6.50 to 6.74 PJ; reaching 7 PJ would need a
  baseline of 81.2 TJ/day (exploratory, D5).
- **Most of it came after the dry spell (exploratory, D5).** 1.87 PJ was released on the 53 days when national
  storage was below its 10th percentile for the date (to 30 August), and 4.74 PJ (72%) on the 70 days above it, in effect all
  from 31 August, after storage had recovered (1-8 July contributed −0.003 PJ).
- **The kind of baseline matters.** The three preregistered alternative baselines give 3.8, 11.1 and 12.8 PJ. The two
  above 7 PJ use Methanex's level before its 2024 cutback, which Methanex attributed to gas supply issues, so they
  count supply-driven cuts as release.
- **The pass-through arm is uninformative on its own.** The estimate is 0.67, with a 95% CI of −0.79 to 1.15. It is
  so wide because four days carry 93% of the window's day-to-day variation in Methanex's offtake: 14-15 August, as
  the plant shut down, and 30-31 October, as it restarted (exploratory, D3). Without those four days the estimate is
  −0.37 (D5). The level comparison around the deal (S2: 0.25, −0.24 to 0.74) answers the hypothesis's wording more
  directly.

**H2 Supported.**

- In no other storage-defined dry episode with a computable baseline did Methanex use more than 7 PJ less than its
  baseline. The largest shortfall, February to June 2021, was 2.8 PJ.
- The January 2018 episode begins on the first day of the data and has no baseline (D2).

**H3 Refuted (fragile: leaving out the 2021 episode, or the 2020 one, makes it Inconclusive).**

- Pooled over all five dry episodes, the same-day pass-through is **0.26 (95% CI 0.09 to 0.46)**, below the
  hypothesised 0.5.
- In other words, with that day's change in field production held fixed, a one-unit fall in Methanex's daily gas use
  came on average with about a quarter of a unit more gas burned at the five metered power stations that day.
- **Leaving out one episode at a time gives 0.18 to 0.42 (exploratory, D5).** Without the February to June 2021
  episode, which supplies 104 of the 248 days, the estimate is 0.42 (0.06 to 0.73), which would be Inconclusive.
  Without the August 2020 episode it is 0.28 (0.11 to 0.50); the upper bound just reaches 0.5, so that too would
  be Inconclusive.
  Without the field-production control the pooled slope is −0.08 (−0.26 to 0.12): when field output falls, Methanex
  and the power stations both use less.

## In plain terms

New Zealand's electricity relies on hydro lakes. In dry years, gas-fired power stations make up the shortfall, but by
these data the country's gas fields produced about two fifths less in 2025 than in 2018. The largest gas user, the
methanol maker Methanex, has acted as a safety valve: in August 2024 it stopped production and sold its gas to two
power companies. Modelling for the Government on a liquefied gas import terminal found that in its most stressed 2028
scenario, the driest year would need 7 petajoules (PJ) of imported gas. We asked how much gas Methanex freed up in dry
spells since 2018, and how much power stations used.

We compared Methanex's daily metered gas use with its usual level over the previous three months. From July to October
2024, Methanex used 6.6 PJ less than that level, just under 7 PJ. Only 1.9 PJ of that came while the hydro lakes were
low; most came in September and October, after they had recovered. Other preregistered ways of defining "usual" give
3.8, 11.1 and 12.8 PJ, but the two larger ones count Methanex's earlier cutbacks, which it put down to gas shortages.
In three earlier dry spells, in 2018, 2020 and 2021, Methanex cut its use by at most 2.8 PJ.

Power stations did not burn the freed gas one for one. Across the five dry spells, allowing for changes in gas-field
output, when Methanex's use fell on a given day, power stations' use rose on average by about a quarter as
much. That figure leans heavily on the 2021 and 2020 dry spells.

So the 2024 release was a little below the modelled import need and came mostly after the dry spell.

## Key results

**Table 1. Release and pass-through by window.** Baseline = median Methanex offtake over the 90 days before the
window. Release = Σ(baseline − offtake) over the window, net. Pass-through = same-day β with 95% week-block bootstrap
CI.

| Window | Days | Baseline, TJ/day | Mean offtake in window, TJ/day | Release, PJ | Pass-through β (95% CI) |
|---|---|---|---|---|---|
| **H1: 1 Jul - 31 Oct 2024** | 123 | 78.0 | 24.3 | **6.61** | 0.67 (−0.79 to 1.15) |
| Episode 1 Jan - 1 Feb 2018 | 32 | no data before 2018 | 224.6 | not computable (D2) | 0.40 (−0.87 to 1.22) |
| Episode 16 Oct - 9 Nov 2018 | 25 | 176.8 | 131.6 | 1.13 | 0.42 (−0.76 to 1.20) |
| Episode 19 Aug - 22 Sep 2020 | 35 | 165.7 | 134.4 | 1.09 | 0.20 (−0.23 to 0.86) |
| Episode 23 Feb - 6 Jun 2021 | 104 | 178.9 | 151.7 | 2.83 | 0.15 (−0.03 to 0.37) |
| Episode 9 Jul - 30 Aug 2024 | 53 | 78.6 | 42.8 | 1.90 | 1.09 (−0.47 to 1.29) |
| **All five episodes, pooled (H3)** | 248 | — | — | — | **0.26 (0.09 to 0.46)** |
| May - Jun 2026 (S4, descriptive) | 61 | 61.2 | 2.1 | 3.60 | not identified (Methanex idle almost throughout) |

![Daily gas use by Methanex and by power stations, 2018-2026](results/figures/fig1_daily_2018_2026.png)

*Figure 1. Seven-day means of daily gas use by Methanex (blue) and gas-fired power stations (orange). Grey bands:
the five storage-defined dry episodes. Dashed box: the H1 window.*

![The 2024 window](results/figures/fig2_2024_window.png)

*Figure 2. Daily gas use, 2 April to 31 October 2024, with the preregistered baseline (dashed). The H1 release is
the area between the dashed line and the blue curve. Vertical line: 13 August 2024.*

**Table 2. Change in mean daily flows: each window against the 90 days before (TJ/day, S6).** Descriptive: the
changes include seasonal effects (Table 3). The residual is field production minus Methanex minus the five metered
power stations. It includes other industrial users, retail users and net injection into the Ahuroa gas store. The
workbook's major-users sheet shows its five other large users up 5.7 TJ/day over the H1 window, mostly Fonterra
(+7.2) (exploratory, D5).

| Window | Field production | Methanex | Power stations | Residual |
|---|---|---|---|---|
| H1: Jul - Oct 2024 | −20.4 | −54.8 | +4.9 | +29.5 |
| Episode Oct - Nov 2018 | −81.8 | −41.6 | −31.0 | −9.2 |
| Episode Aug - Sep 2020 | −22.7 | −28.1 | −15.4 | +20.7 |
| Episode Feb - Jun 2021 | −19.3 | −24.5 | +7.7 | −2.4 |
| Episode Jul - Aug 2024 | −11.2 | −36.5 | +22.1 | +3.3 |
| May - Jun 2026 (S4) | −25.7 | −62.2 | +4.1 | +32.4 |

**Table 3. The same comparison in every year: 1 July - 31 October against the 90 days before 1 July (TJ/day;
exploratory, D5).** In 2023, with no deal, Methanex fell by 64.4 TJ/day and power stations rose by 41.7. The residual
ranges from −3.3 to +43.4 TJ/day. These flows change between the seasons in every year, so
Table 2's 2024 row cannot on its own say where the released gas went.

| Year | Field production | Methanex | Power stations | Residual |
|---|---|---|---|---|
| 2018 | +68.7 | +68.8 | −9.3 | +9.3 |
| 2019 | +51.3 | +10.8 | +17.6 | +22.9 |
| 2020 | −10.7 | −31.2 | +4.8 | +15.6 |
| 2021 | +3.3 | −2.9 | −6.2 | +12.4 |
| 2022 | +31.2 | +2.7 | −15.0 | +43.4 |
| 2023 | −19.3 | −64.4 | +41.7 | +3.4 |
| 2024 | −20.4 | −54.8 | +4.9 | +29.5 |
| 2025 | −2.0 | +35.9 | −34.6 | −3.3 |

**The 2024 release in more detail.**
- **Around the deal (S2).** Over the 28 days before 13 August 2024, Methanex averaged 59.1 TJ/day and power stations
  95.2 TJ/day. Over the 28 days from 13 August, the figures were 2.9 and 109.1 TJ/day. The ratio of the power-station
  rise to Methanex's fall is 0.25 (95% CI −0.24 to 0.74).
- **The Electricity Authority's account matches.**
  - Huntly's gas use rose from 40-50 TJ/day to about 60 TJ/day after the deal.
  - Kupe outages on 27 August and 17-20 September cut it again.
  - Contact began injecting gas into Ahuroa storage after 13 August, and Nova by the end of August.
- **Adding lags leaves the estimate uninformative (S3).** Adding Methanex's changes on the two previous days gives a
  summed pass-through of 0.29 (−0.93 to 1.15), against 0.67 without them.
- **In electricity terms (S5).** At an assumed 7 to 11 GJ of gas per MWh, the 6.61 PJ would generate about 600 to
  940 GWh. This range is an assumption, not an estimate. It is not a measured contribution to supply, because most of
  the gas was not burned on the day it was released.

![Release by window](results/figures/fig3_release_by_window.png)

*Figure 3. Net release by window, with the three alternative baselines for H1 (dots) and the 7 PJ line.*

![Pass-through](results/figures/fig4_passthrough.png)

*Figure 4. Same-day pass-through with 95% week-block bootstrap intervals, and the preregistered thresholds.*

**Timing (S7, descriptive).** The search starts 30 days before each episode. In each of the four episodes with a
baseline, Methanex's offtake first fell below 80% of its baseline before the episode began: 29, 17, 7 and 18 days
before the episodes of October 2018, August 2020, February 2021 and July 2024.
- The first figure is close to the search limit.
- These first dips include short trips. In 2024 it was two days below the mark, 21 and 22 June, after which offtake
  recovered to its baseline by 25 June.
- S7 therefore says little about whether the releases were timed to storage.

## What this does and does not show

- **The volume answer is an accounting identity, and it is only as good as its baseline.**
  - The preregistered baseline, the median over 2 April to 30 June 2024, is 78.0 TJ/day. Methanex was already well
    below its January to March level by then.
  - A baseline from before the cutback (January to March 2024, 128.1 TJ/day) gives 12.8 PJ. The same months of 2023
    give 11.1 PJ. Counting only use below a 50 TJ/day floor gives 3.8 PJ.
  - Nearby recent-level baselines all give 6.5 to 6.7 PJ (D5). The two pre-cutback baselines count as release a
    cutback that Methanex attributed to gas supply issues (Electricity Authority review, paragraph 4.4).
  - "Refuted" is therefore a statement about the preregistered baseline. It does not mean the release was clearly
    smaller than the modelled need.
- **Most of the 2024 release came after the storage shortage.** The window was preregistered as July to October.
  National storage was back above its 10th percentile from 31 August, and the Electricity Authority reports higher
  hydro inflows towards the end of August. About 4.7 of the 6.61 PJ came after that (D5).
- **The same-day pass-through answers a narrower question than "where did the gas go".**
  - A pass-through well below 1 is consistent with the gas being stored, sold to other users, or offsetting falling
    field production. The Electricity Authority reports storage injections from mid-August 2024.
  - It does not show that the released gas was wasted, nor that it failed to help electricity supply later.
  - The H1 slope is set by the four shutdown and restart days. It cannot see any uptake during the two months when
    Methanex sat at zero (62 days below 1 TJ/day, 16 August to 16 October).
  - Most single-window intervals are too wide to separate 0.2 from 1, including the
    2024 winter's. The 2020 and 2021 episodes' intervals exclude 1, and the pooled estimate is the most informative.
- **Flow changes are not a gas ledger.** Table 2 compares four months with the three before. The same comparison in
  other years swings widely (Table 3), so it cannot show where the released gas went.
- **Earlier "releases" may be supply shocks.** In the October 2018 episode, field production fell 81.8 TJ/day and
  power stations' use fell 31.0 (Table 2). H2 is an upper bound, so its verdict is unaffected, but for the earlier
  episodes the measured quantity is how much Methanex cut its use, not gas offered to generators.
- **Storage-defined episodes miss releases made outside a dry spell.**
  - Methanex was idle from 14 May to 26 June 2025, and from 5 May to 22 June 2026.
  - In May and June 2025, national storage stayed above its 10th percentile for the date. So H2's episode rule, fixed
    in the lead before this study, does not count that release.
  - 2026 has no open daily storage series yet. The May to June 2026 release, 3.6 PJ, is reported descriptively.
- **What "national storage" means here.**
  - It is the sum of seven lakes' active storage, converted with the HMD's own ratio of scheme storage energy to
    scheme volume (2000-2025 medians).
  - It is not the market operator's official series, and the percentile threshold depends on that construction.
- **Metering.**
  - The workbook has no blank cells, so a meter outage recorded as zero cannot be told apart from a true zero. Long
    zero runs match known events (D2).
  - Field production is metered at welded points and is lower than gross production (`results/plausibility.md`).
- **The 7 PJ figure is a modelling output, not a target.**
  - It comes from a draft slide pack for one stressed 2028 scenario. That scenario assumes high demand, committed
    renewables only, two Rankine units and no Tariki storage.
  - The same model can call on Methanex diversion only while Methanex operates.
  - The study compares magnitudes. It does not test the model.
- **No causal claim.** The study measures how much less gas Methanex used and how power stations' use changed at the
  same time. It does not estimate what would have happened without the 2024 deal.
- **Out of scope.** Concept's scenarios assume Methanex leaves New Zealand in 2027 or 2028. Whether the circuit
  breaker exists after that is outside the data.

## Deviations (full list in [deviations.md](deviations.md))

- **D1, before any real value was read.**
  - The plan's prediction that the volume arm would fail (about 4 PJ) was withdrawn as unfounded. The Electricity
    Authority's review does not date Methanex's move to one train, so the expected range was widened to 3-17 PJ.
  - The synthetic check showed the estimator is unbiased, with week-block CI coverage of 90-93%, slightly below the
    nominal 95%.
  - An episode-rule ordering slip in the first draft of `storage.py` was corrected before any run.
- **D2, after the panel and storage were built, before `analyse.py` ran.** An episode's release counts toward H2
  only if at least 81 of its 90 baseline days have data. That excludes the January 2018 episode, which starts on the
  first day of the data.
- **D3, after the results; no verdict changes.**
  - A cosmetic fix: `passthrough_arm` was serialised as 0.0, because a numpy boolean fell through to `float`. The
    first output is kept as `results/tables/analysis_v1.json`, and every other value is identical.
  - Exploratory checks: the concentration of the 2024 changes in four days, and an independent re-fit.
  - Descriptive facts read after the results: the 2025 and 2026 idle spells, and storage in 2025.
- **D4, after the results, before the independent review; wording only.** Two factual corrections (the June 2024 dip
  lasted two days, not five; the 2020 and 2021 single-window intervals exclude 1) and one unsupported heading removed.
- **D5, after the independent review; no verdict changes.** Exploratory checks the reviewer raised, computed in the
  study's own code (`code/review_checks.py`, `results/tables/review_checks.json`): the H1 release by storage state,
  nearby baselines, the Table 2 comparison in every year, the major-users sheet, H3 leaving out each episode and
  without the field control, and H1 without the four largest days. The headline, H1 and H3 wording and the Table 2
  reading were rewritten accordingly; H3 is now labelled fragile. The synthetic check's departure from the plan is
  recorded (G4 below).
- **D6, after the confirmation pass; no verdict changes.** H3's fragility label now names both episodes whose
  omission makes it Inconclusive (2021, and 2020 at 0.28, 0.11 to 0.50). The last sentence of "In plain terms"
  no longer repeats the seasonally confounded comparison. The G4 note says the reviewer's simulation held the design
  fixed.

## Gates

- **G1 (leakage and analyst freedom).** No model is trained. Windows, baselines, the episode rule, the regression,
  blocks and seed were fixed in `plan.md` before any value was read. The 2026 window came from a GIC report and is
  labelled descriptive. One exposure was not recorded in the plan: the Electricity Authority's winter 2024 review,
  read before the plan, charts daily gas use by Methanex, generators and other large users for 2018-2024 (its
  Figure 15). The window, the baseline and the episode rule had already been fixed in the lead (D5).
- **G2 (coverage).** Every stage is fully covered, apart from the one episode excluded by D2 and one regression day
  lost at the data's left edge (`results/tables/coverage.json`):
  - all 3,259 workbook days;
  - all 2,922 storage days for 2018-2025 and all 9,497 for 2000-2025;
  - all regression days.
- **G3 (plausibility).** `results/plausibility.md`.
  - Every quantity is inside its pre-written range except two, both explained there: 2018 field production (net
    welded-point metering against a gross-production range) and the top of the storage range (three lakes exceed the
    HMD's nominal scheme capacity).
  - Three hand traces from the raw workbook, read with openpyxl rather than pandas, reproduce the panel exactly.
  - The H1 and 2024-episode releases recomputed in plain Python match to 10⁻⁹.
  - An independent least-squares fit reproduces all six pass-through estimates (`results/tables/explore_checks.json`).
- **G4 and G7.** These do not apply: there is no classifier and no labelled sample. The synthetic check in D1
  stands in for G4. It used assumed noise, not the real data's variance and autocorrelation as `plan.md` section 3
  asked; the departure was not recorded until D5. The reviewer's own simulation on the real design, with real
  residuals, found 92% coverage for the H1 and H3 intervals (`review/review.md`, finding 9). That simulation held the
  design fixed, and its intervals were narrower than the real ones.
- **Independent review.** Reviewed on 2026-12-07 by **Claude Opus 5.5** (`claude-opus-5-5`), a fresh agent. It is the
  same model as the agent that ran the study, so the review is independent in context only. Recommendation: publish
  with edits; the edits are D5. The same reviewer's confirmation pass (2026-12-07 21:58, `review/confirmation.md`)
  found all ten findings resolved and every new number matching; it asked for one more edit (H3's fragility also
  covers leaving out the 2020 episode), applied with two optional ones as D6.
- **G5 and G6.** Overclaim check in `review/overclaim_check.md`; attribution ledger in
  `results/attribution_ledger.csv`.

## How to reproduce

```
cd research-lab/runs/energy-movement-methanex-gas-circuit-breaker
uv venv venv && VIRTUAL_ENV=$PWD/venv uv pip install -r code/requirements.txt
mkdir -p data/raw/hmd
curl -o data/raw/ProductionConsumption.xlsx 'https://weblink.blob.core.windows.net/$web/ProductionConsumption.xlsx'
B=https://emidatasets.blob.core.windows.net/publicdata/Datasets/Environment/HydrologicalModellingDataset
for f in NI_TPO_Storage_LakeTaupo NI_WKA_Storage_LakeWaikaremoana SI_TKA_Storage_LakeTekapo SI_PKI_Storage_LakePukaki \
         SI_HWE_Storage_LakeHawea SI_TAU_Storage_LakeTeAnau SI_MAN_Storage_LakeManapouri; do
  curl -o data/raw/hmd/$f.csv $B/3_StorageAndSpill_20251231/3.1_Storage/$f.csv; done
curl -o 'data/raw/hmd/20251231_EnergyStorageCapacity(DerivedForScheme).csv' \
  "$B/1_InfrastructureAndHydroConstraintAttributes/DerivedSeriesForStorageCapacityAndSpecificEnergy/20251231_EnergyStorageCapacity(DerivedForScheme).csv"
venv/bin/python -I code/synthetic_checks.py
venv/bin/python -I code/build_panel.py && venv/bin/python -I code/storage.py
venv/bin/python -I code/analyse.py && venv/bin/python -I code/gates.py && venv/bin/python -I code/figures.py
```

- **Live data.** The GIC workbook is updated in place, so later downloads add days and may revise recent ones. The
  file used is identified by its sha256 in `results/raw_sha256.txt`.
- **Run time.** Everything runs on a CPU in a few minutes.

## References

- Electricity Authority. *Review of winter 2024*, sections 4.4-4.8, 5.65-5.68 and 9.8-9.9.
  https://www.ea.govt.nz/documents/7069/Review_of_winter_2024.pdf
- MBIE. *Draft Concept Consulting slide pack for LNG analysis, and MBIE explanatory note* (document 32086).
  https://www.mbie.govt.nz/dmsdocument/32086-draft-concept-consulting-slide-pack-for-lng-analysis-and-mbie-explanatory-note
- Gas Industry Co. *Gas production and consumption* daily workbook (sheet `Prod_Cons`).
  https://www.gasindustry.co.nz/data/resources/gas-production-and-consumption/
- Electricity Authority. *Hydrological Modelling Dataset*, storage and spill to 31 December 2025, and derived storage
  capacity and specific energy. https://www.emi.ea.govt.nz/Environment/Datasets/HydrologicalModellingDataset
