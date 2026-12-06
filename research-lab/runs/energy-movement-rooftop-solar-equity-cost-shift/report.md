# Who has rooftop solar in New Zealand, and who pays for it?

Lead `energy-movement-rooftop-solar-equity-cost-shift` · Energy Movement · preregistered 2026-12-06 (`plan.md`) ·
draft of 2026-12-06, awaiting independent review.

## Verdict

- **H1 Supported, not fragile.** Residential rooftop solar per household is 2.41 times as common in the least
  deprived fifth of neighbourhoods (NZDep2023 quintile 1) as in the most deprived fifth (quintile 5). The 95% CI is
  2.08 to 3.02 (TA cluster bootstrap). That allows for district and for how urban or rural an area is. Every
  treatment of suppressed street counts gives Supported: lower 2.88, calibrated 2.53, upper 2.19.
- **H2 Refuted, not fragile.** The rule needed the network revenue avoided by residential solar to be under $10 a
  year per non-solar residential connection in at least 25 of the 29 distribution businesses (EDBs).
  - Only **12 of 29** are under $10 at the central self-consumption share of 0.40, and 19 at 0.25.
  - The median across EDBs is $11.84 a year at 0.40. The EDBs run from $1.81 (Electricity Invercargill) to $60.03
    (Westpower).
  - Nationally, the transfer is $19.8 million a year: $10.10 per non-solar residential connection.
  - Splitting or not splitting the shared Tasman region does not change the verdict. Neither does any of the
    preregistered sensitivities (S6): none reaches 25 EDBs at s = 0.40.
- **Who bears it, by area** (S8, descriptive). The transfer runs from more deprived to less deprived areas. If the
  avoided revenue is re-spread evenly over residential connections:
  - households in quintile 5 pay a net $1.60 a year;
  - households in quintile 1 gain a net $9.62 a year.

## In plain terms

Rooftop solar lowers a household's power bill partly by cutting what it pays for the local poles and wires. In most
networks, most of those charges are levied per unit of electricity used. The network company still collects the
total revenue the regulator allows it. So what solar homes stop paying is, in effect, recovered from everyone else
through slightly higher charges.

We asked two questions. First, who has solar? We counted the Electricity Authority's records of home solar
installations in almost every neighbourhood of New Zealand and compared more and less deprived areas, using the
standard deprivation index (NZDep2023). We allowed for district and for how rural an area is. Homes in the least
deprived fifth of neighbourhoods are about 2.4 times as likely to have solar as homes in the most deprived fifth.
Every way of handling the streets where counts are hidden for privacy gave the same answer. Much of the gap goes
with home ownership and detached houses: once they are allowed for, it shrinks from 2.4 to about 1.3.

Second, how big is the shift onto households without solar? We used each network's published charges, the solar
capacity on its network, and how much sunshine a typical panel turns into power there. Assuming a household uses
40% of its own solar output, the shift is about $10 a year per non-solar household nationally. It is under $10 in only 12 of 29 networks, so our prediction that it would be small almost
everywhere was wrong. In a few networks it is $20 to $60 a year.

The amounts are modest. Spread evenly, they run from more deprived areas to less deprived ones. This is a revenue
transfer, not a full cost-benefit account. Solar may also save networks money, and that is not counted here.

## Abstract

New Zealand's Electricity Authority publishes residential solar installations by street. We joined the snapshot of
4 December 2026 to NZDep2023 deprivation, 2023 Census households and tenure for 1,880 harmonised SA2 neighbourhood
units (1.78 million households).
- **H1.** A negative binomial model with territorial-authority (TA) fixed effects, urban-rural class and a
  log-households offset gives RR(Q1/Q5) = 2.41 (TA cluster bootstrap 95% CI 2.08 to 3.02). The preregistered
  rule's verdict is Supported, and it holds under all four treatments of suppressed street counts.
- **H2.** Network revenue avoided by self-consumed solar is AR = s × r × K × Y. It is computed from DY2025
  residential variable line charges (Commerce Commission information disclosures), the EA's residential solar
  capacity by network region, and PVGIS-ERA5 yields. Spread over non-solar residential connections, it is under $10
  a year in 12 of 29 EDBs at s = 0.40 and 19 at s = 0.25, so the verdict is Refuted.
- **Secondaries.**
  - Adding home ownership and separate-house share lowers RR(Q1/Q5) to 1.34. A tenure-only model fits better than
    an NZDep-only model (AIC lower by 722).
  - Under DY2022 rates, before the low-fixed-charge phase-out, the national avoided revenue would have been 11%
    higher in nominal terms.

## Data and method

The plan (`plan.md`) was committed before any solar count was joined to deprivation, tenure or households, and
before any network's charges were read. Six deviations are recorded in `deviations.md` and summarised under
Deviations below. D1-D5 came before any H1 or H2 statistic was computed. D6 is a labelled post-result check.

**Solar.** The Electricity Authority's `SolarInstallationsByStreet` and `SolarInstallationsByRegion` files (EMI
datasets, CC BY 4.0), snapshot fetched 5 December 2026 (files last modified by the EA on 4 December).
- Residential rows (`MarketSegment == "Res"`) of the street file, summed to **harmonised SA2 units** (D4).
  - The street file uses 2018 Statistical Area 2 (SA2) codes for 2,077 of its 2,081 codes.
  - A unit is a connected group of 2018 and 2023 SA2s whose boundaries overlap by at least 5% of either one's area.
  - Of the 1,980 units, 1,739 are a single unchanged 2023 SA2.
- A street with three or fewer installations reads "3 or less". It is counted as 2 (primary), 1 (lower), 3 (upper)
  or a calibrated value (m = 1.63). The calibrated value makes the street total match the national residential total
  in the region file (89,366).
- For H2, the region file's exact residential totals for 39 network reporting regions, mapped to the 29 EDBs.

**Neighbourhoods.** Harmonised units with an NZDep2023 decile (University of Otago, via the Internet Archive) and at
least one household: 1,880 units, 1.78 million households and 67 TAs.
- A unit of several SA2s takes the population-weighted mean of its members' NZDep2023 scores, placed in the decile
  whose lowest 2023 score it reaches.
- Households in occupied private dwellings, home ownership and dwelling type come from Stats NZ's open 2023 Census
  SA2 tables.
- Each unit takes the TA holding most of its usually resident population, and the urban-rural class (IUR2023)
  covering most of its land.

**H1 model.** Negative binomial (NB2) regression of the unit's residential solar count on NZDep quintile (reference
Q5), TA fixed effects and urban-rural class, with log households as the offset.
- **Confidence intervals: TA cluster bootstrap** (999 replicates, percentile).
  - The plan's synthetic check found that TA-clustered Wald intervals covered a true RR of 2.0 only 65.5% of the
    time under the midpoint treatment. That is below the plan's 93% threshold, so its rule switched H1 to the
    bootstrap (D3).
  - The three other suppression treatments use the same bootstrap with the same resampled TAs, so the fragile label
    compares like with like.
- The synthetic check also found that the midpoint treatment biases the RR toward 1: by −6.2% at a true RR of 2.0.
  That is under the plan's 10% flag, so it is reported, not corrected.
- The bootstrap's own coverage was checked on 100 synthetic datasets with a true RR of 2.0 (midpoint treatment).
  It covered 2.0 in 77 of 100 (0.77). All 23 misses fell below 2.0, because of the suppression bias.
  So the interval is too low, not too wide: a true RR of 2.0 can look Refuted, but a false Supported is unlikely.
- Secondary models (S2-S4, S10) keep TA-clustered Wald intervals. Those intervals undercover: 0.875-0.905 with true
  counts in the synthetic check.

**H2 quantities, per EDB e.**
- K_e, S_e: residential solar kW and connections (EA region file).
  - The EA's Tasman region holds both Nelson Electricity and Network Tasman. Its totals are split by residential
    connections (Nelson Electricity 0.20; D5b).
  - H2 is also computed with that region unsplit, and would be called fragile if the verdict changed.
- Y_e: PVGIS-ERA5 annual yield of a north-facing 25° system with 14% losses, at each SA2's representative point,
  averaged over the EDB's SA2s weighted by households.
- r_e: the residential variable line-charge rate, distribution plus transmission, from the Commerce Commission's
  information disclosures (Schedule 8) for DY2025 (April 2024 to March 2025).
  - DY2026 has no price-component detail, so D1 moved the primary rate year to DY2025, the lead's original choice.
  - The energy share of line-charge revenue (energy over energy plus fixed) is read from the plain distribution and
    transmission component rows, with discount rows left out (D5a).
  - That share times the residential groups' total line-charge revenue, divided by energy delivered, gives r_e.
  - The share is 0.62 at the median EDB (0.32 to 1.00), and above half in 20 of 29.
- N_e: average residential connections (ICPs), DY2025.
- AR_e = s × r_e × K_e × Y_e is the avoided revenue, and C_e = AR_e / (N_e − S_e) spreads it over non-solar
  residential connections. s, the share of solar output used on site, is 0.40 (central), 0.25 and 0.60.

## Results

### H1: solar by deprivation

**Table 1.** RR(Q1/Q5) by treatment of suppressed street counts (TA cluster bootstrap, 999 replicates).

| Treatment | RR(Q1/Q5) | 95% CI | Verdict |
|---|---|---|---|
| Midpoint (primary) | 2.41 | 2.08 to 3.02 | Supported |
| Lower (1 per suppressed street) | 2.88 | 2.44 to 3.79 | Supported |
| Calibrated (1.63) | 2.53 | 2.18 to 3.22 | Supported |
| Upper (3 per suppressed street) | 2.19 | 1.92 to 2.70 | Supported |
| S10: Poisson QMLE, midpoint (TA-clustered Wald) | 2.39 | 1.88 to 3.04 | |

The other quintiles against Q5, midpoint: Q2 1.75, Q3 1.36, Q4 1.17. NB2 overdispersion alpha = 0.141. TA-clustered
Wald interval for the primary: 1.94 to 2.98.

**Table 2.** Raw residential solar per 100 households by quintile (midpoint; no adjustment).

| NZDep2023 quintile | Units | Households | Solar (midpoint) | Per 100 households |
|---|---|---|---|---|
| 1 (least deprived) | 329 | 313,740 | 26,917 | 8.58 |
| 2 | 379 | 399,201 | 25,926 | 6.49 |
| 3 | 385 | 356,304 | 19,319 | 5.42 |
| 4 | 406 | 391,821 | 16,623 | 4.24 |
| 5 (most deprived) | 381 | 319,149 | 11,282 | 3.54 |

The raw ratio, 8.58 / 3.54 = 2.43, is close to the adjusted 2.41.

**Figure 1** (`results/figures/f1_deprivation_gradient.png`) shows raw solar per 100 households by decile (left) and
adjusted rate ratios against decile 10 (right). The gradient is smooth across all ten deciles. Against decile 10
(S3; TA-clustered Wald): decile 1 2.87 (2.15 to 3.83), decile 2 2.28, decile 3 1.96, decile 5 1.53, decile 7 1.25,
decile 9 1.10.

**S2, per person** (the lead's original exposure, log usually resident population): RR(Q1/Q5) 2.63 (2.29 to 3.01,
TA-clustered Wald).

**S4, tenure and housing.** These are descriptive, not causal. NZDep itself includes a not-owned item, so the two
overlap by construction.
- Adding the owned share and the separate-house share (each per 10 percentage points) to H1's model lowers
  RR(Q1/Q5) from 2.41 to 1.34 (1.08 to 1.66), on the same 1,879 units.
- Each extra 10 points of owner-occupation goes with 16% more solar (RR 1.157, 1.120 to 1.195). Each extra 10 points
  of separate houses goes with 13% more (1.128, 1.054 to 1.207).
- AIC: NZDep only 15,908; tenure and housing only 15,186; both 15,112. A tenure-only model fits far better than an
  NZDep-only one.
- At this scale, this agrees with RNZ's 2026 suburb-level finding that ownership matters more than income.

**S5, system size.** Mean residential kW per installation falls with deprivation: 6.52 kW in Q1, 6.16, 5.98, 5.49, and
5.00 kW in Q5.

### H2: the avoided network revenue

**Table 3.** Number of EDBs (of 29) with C_e under $10 a year.

| Self-consumption share s | 0.25 | 0.40 | 0.60 |
|---|---|---|---|
| **Primary** | 19 | **12** | 7 |
| Median C_e across EDBs | $7.40 | $11.84 | $17.76 |
| National C (Σ AR / Σ non-solar residential ICPs) | $6.31 | $10.10 | $15.15 |
| National AR | $12.4 million | $19.8 million | $29.7 million |
| D5b: Tasman region unsplit, Nelson Electricity not under $10 | 18 | 11 | 7 |
| D5b: Tasman region unsplit, Nelson Electricity under $10 | 19 | 12 | 8 |

The rule needs at least 25 at s = 0.40 and 0.60 for Supported; fewer than 25 at s = 0.40 and 0.25 gives Refuted.

**Figure 2** (`results/figures/f2_cost_shift_by_edb.png`) shows C_e for every EDB, with s = 0.40 as the dot and the
0.25-0.60 band as the bar.
- High values come from high uptake (Top Energy 8.9% of residential connections, Centralines 7.3%), high variable
  rates (Network Waitaki $0.141/kWh, Westpower $0.116, Aurora $0.112), or both.
- The lowest come from low uptake and low rates (Electricity Invercargill 1.3%, Vector 2.7% at $0.035/kWh).

**Table 4.** C_e at s = 0.40 by EDB, with its inputs (from `results/tables/s11_edb_table.csv`).

| EDB | Solar share of residential ICPs | r_e ($/kWh) | C_e ($ a year) |
|---|---|---|---|
| Westpower | 2.6% | 0.116 | 60.03 |
| Centralines | 7.3% | 0.109 | 33.77 |
| Top Energy | 8.9% | 0.088 | 26.91 |
| Aurora Energy | 6.2% | 0.112 | 23.60 |
| Waipa Networks | 7.1% | 0.080 | 22.83 |
| Electra | 5.4% | 0.094 | 18.06 |
| Counties Energy | 5.8% | 0.085 | 17.12 |
| Network Waitaki | 3.1% | 0.141 | 16.87 |
| OtagoNet | 4.7% | 0.112 | 16.76 |
| MainPower NZ | 9.1% | 0.048 | 16.57 |
| Powerco | 4.4% | 0.083 | 13.82 |
| Marlborough Lines | 7.6% | 0.050 | 13.55 |
| Nelson Electricity | 9.1% | 0.034 | 12.13 |
| Orion NZ | 5.0% | 0.066 | 11.97 |
| EA Networks | 5.7% | 0.054 | 11.84 |
| Northpower | 6.6% | 0.050 | 11.59 |
| Unison Networks | 5.6% | 0.057 | 11.38 |
| Network Tasman | 9.1% | 0.026 | 9.13 |
| The Lines Company | 2.8% | 0.100 | 8.96 |
| Horizon Networks | 4.2% | 0.059 | 8.12 |
| WEL Networks | 4.3% | 0.051 | 7.95 |
| Firstlight Network | 3.4% | 0.075 | 7.15 |
| The Power Company | 3.0% | 0.068 | 6.37 |
| Buller Electricity | 1.7% | 0.119 | 5.79 |
| Scanpower | 2.0% | 0.097 | 5.43 |
| Alpine Energy | 4.0% | 0.038 | 4.93 |
| Wellington Electricity | 2.9% | 0.044 | 4.35 |
| Vector Lines | 2.7% | 0.035 | 3.08 |
| Electricity Invercargill | 1.3% | 0.056 | 1.81 |

**Westpower (D6, post-result check, not preregistered).** The EA region file gives Westpower's residential segment
40.5 kW per installation, against 6.1 kW nationally, so some large systems are probably labelled residential.
- The confirmatory number keeps the file as published.
- At 6.1 kW per installation, Westpower's C_e would be $5.66, $9.05 and $13.57 at s = 0.25, 0.40 and 0.60.
- The H2 counts would then be 20 and 13. The verdict does not change.

**S6, preregistered sensitivities.** Number of EDBs under $10 at s = 0.25 / 0.40 / 0.60:
- DY2026 rates, scaled (DY2025 rate × the change in residential revenue per kWh to DY2026): 18 / 9 / 6.
- Distribution-only rates (no transmission): 21 / 15 / 7.
- Yield × 0.85 (east- or west-facing or flatter roofs): 24 / 14 / 8.
- Strict residential classifier: 16 / 11 / 6.

None reaches 25 at s = 0.40.

**S7, the low-fixed-charge phase-out.** The phase-out began on 1 April 2022. Here the same solar stock is priced at
two years' rates, with s = 0.40, in nominal dollars:
- national AR under DY2022 rates: $22.0 million a year;
- under DY2025 rates: $19.8 million (ratio 0.90).

Networks moved revenue from per-kWh to fixed charges, so solar now avoids less of it, despite the general rise in line
charges.

**S8, incidence by area** (s = 0.40, avoided revenue re-spread evenly over residential connections). Net transfer per
household a year (paid minus saved):

| NZDep2023 quintile | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Net per household | −$9.62 | −$4.87 | −$2.35 | −$0.40 | +$1.60 |

Negative means the area's households save more through their own solar than they pay towards others'. This is
descriptive:
- households and ICPs differ;
- solar counts by SA2 are suppressed;
- the even re-spread is an assumption about how networks recover revenue.

**S9, against Concept Consulting (2017).** Avoided line-charge revenue per solar installation is $139, $222 and $333 a
year at s = 0.25, 0.40 and 0.60. Concept reported that solar cut a household's bill by about $450 a year while saving
networks about $200, leaving about $250 to be recovered from others. The quantities differ:
- Concept's figure covers the whole bill and nets off a network saving.
- Ours counts line charges only and nets nothing off.

Our $222 is the line-charge part of the bill saving, before any network saving.

## What this shows, and what it does not

**It shows:**
- Rooftop solar in New Zealand is concentrated in less deprived neighbourhoods, by about 2.4 to 1 between the
  extreme fifths. This holds within districts and urban-rural classes, and under every treatment of suppressed
  counts.
- The gradient is smooth across the deprivation deciles.
- Home ownership and detached housing account for much of it.
- Under DY2025 tariffs, the network revenue avoided by self-consumed solar is about $10 a year per non-solar
  residential connection nationally. It is over $10 in most networks and $20-60 in five.
- Spread evenly, the transfer runs from more deprived areas to less deprived ones.

**It does not show:**
- **That solar households cause a net cost to others.** H2 measures a revenue transfer.
  - Solar can lower network costs (peak demand, losses, deferred upgrades), and that is not counted.
  - Exports, the 2A peak-export rebate and battery behaviour are not modelled.
  - Avoided revenue overstates the true cost shift wherever solar defers investment.
- **The self-consumption share.** It is assumed (0.40, band 0.25-0.60), not observed. H2's rule spans the band for
  that reason.
- **Household-level patterns.** Everything is by area. A deprived area can contain owners with solar, and a wealthy
  one renters without. No individual-level data are used or implied.
- **Causes.** NZDep, tenure and housing type overlap. S4 is descriptive.
- **Exact counts.** About 29,000 streets read "3 or less". The synthetic check found that the midpoint treatment pulls
  the RR toward 1 (by about 6% at a true RR of 2.0). The true gradient may therefore be somewhat steeper than 2.41;
  the lower treatment gives 2.88.
- **The future.** Network pricing is changing in 2026-27, so these are DY2025 rates.

**Coverage (G2).**
- Of 2,395 SA2 records, 2,269 have covariates. 126 are dropped: 125 have no NZDep decile and 1 has no households.
- 36 of 35,973 residential street rows carry an SA2 code in neither the 2018 nor the 2023 boundaries.
- 32 SA2s overlap no EDB polygon. 39 SA2s take an EDB by the TA rule (Nelson City or Tararua).
- Two EDBs (Nelson Electricity and Network Tasman) take a split of the Tasman region.
- Only 12 of 100,079 midpoint installations fall outside the analysis set.

**Plausibility (G3)** is in `results/plausibility.md`: expected ranges written before the run, three hand traces from
raw files (all matched), and invariants.
- All but two quantities fell in their expected ranges.
- The analysis-set count fell outside because harmonised units replaced SA2s (D4).
- C_e at s = 0.40 fell outside at both ends: Electricity Invercargill
  ($1.81) below and Westpower ($60.03) above. Both are traced in `results/plausibility.md`.

## Deviations

From `deviations.md`. Times are NZDT.
- **D1 (08:06, before any deciding data).** DY2026 has no price-component detail, so H2's rates and N_e come from
  DY2025. S6 reports scaled DY2026 rates instead.
- **D2 (08:14, pilot years only).** Fixes to the Schedule 8 parser:
  - sub-network rows;
  - exact duplicate rows;
  - the DY2025 label template;
  - total and distribution-only revenue rows;
  - residential groups in older years.
- **D3 (08:25, before the deciding run).** The synthetic check moved H1's interval to the TA cluster bootstrap, by the
  plan's rule. The S1 treatments use the same bootstrap.
- **D4 (09:13, after the deciding build, before any statistic).** The EA street file uses 2018 SA2 codes, so counts
  and covariates are joined on harmonised 2018/2023 units.
- **D5 (09:26, before any H2 statistic).**
  - D5a: the energy share is read from the plain component rows and applied to group totals. DY2025 mixes dollar and
    thousand-dollar units, and treats discounts inconsistently.
  - D5b: the shared Tasman region is split by residential connections, and the unsplit version is a fragility check.
- **D6 (11:35, after the results).** The Westpower post-result check above. No rule was changed.
- **Presentation only.** Figure 1's caption said "2023 SA2s"; it now says harmonised SA2 units, matching D4.

## How to reproduce

```
cd research-lab/runs/energy-movement-rooftop-solar-equity-cost-shift
python3 -m venv venv && venv/bin/pip install -r code/requirements.txt
python3 -I code/fetch.py all               # EA snapshots, census layers, NZDep, ComCom, SA2 boundaries
venv/bin/python -I code/pvgis.py          # PVGIS-ERA5 yields (one request per SA2)
venv/bin/python -I code/build.py          # units, covariates, solar counts, EDB table
venv/bin/python -I code/synthetic_check.py wald && venv/bin/python -I code/synthetic_check.py bootstrap
venv/bin/python -I code/analyse.py        # H1, H2, S1-S11, figures, results/summary.json
venv/bin/python code/build_report_html.py # report.html
```

- The EA solar files change monthly. The study's snapshot is identified by SHA-256 in `plan.md`, and from
  2026-12-08 the `EA solar installations snapshot` workflow keeps monthly copies as release assets.
- The SA2 layers and PVGIS yields used here are in this run's LFS archive (`archive/inputs_20261206`).
