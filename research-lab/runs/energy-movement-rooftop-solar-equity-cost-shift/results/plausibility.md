# G3 plausibility: rooftop solar equity and cost shift

## 1. Expected ranges (written 2026-12-06 08:18 NZDT, before the deciding run)

Written before any solar count is joined to covariates and before any DY2025 or DY2022 rate is read. Sources: the
national totals already seen (89,366 residential solar ICPs, 6.1 kW average), the 2023 Census (about 1.8 million
households), PVGIS's Auckland value (1,420 kWh/kWp) and the DY2021 pilot rates (0.035-0.164 $/kWh).

| Quantity | Expected range | Reasoning |
|---|---|---|
| Analysis-set SA2s | 2,200-2,300 | 2,269 in the covariate build (no outcome needed) |
| Residential solar per 100 households, national (midpoint) | 4-6 | 89,366 / 1.78 million = 5.0 |
| Same, by NZDep quintile | 1.5-10 | International gradients are 1.5-3× between top and bottom income groups |
| RR(Q1/Q5), H1 primary | 1.2-3.5 | Wide: TA effects absorb much of the regional pattern (e.g. sunny, owner-occupied districts) |
| NB2 alpha | 0.1-1.5 | SA2 counts overdispersed beyond Poisson, not extremely |
| Calibrated m (suppressed rows) | 1.5-2.5 | Most suppressed streets hold 1-2 installations |
| Σ N_e (DY2025 residential ICPs) | 1.8-2.1 million | DY2021 pilot: 1.997 million |
| r_e (DY2025) | 0.02-0.20 $/kWh | Pilot DY2021 0.035-0.164; the LFC phase-out moves revenue from variable to fixed |
| Y_e | 1,100-1,500 kWh/kWp | Southland lowest, Nelson-Marlborough highest |
| Σ K_e | about 545 MW | 89,366 × 6.1 kW |
| National AR at s = 0.40 | $12-40 million a year | 545 MW × 1,300 kWh/kW × 0.40 × $0.04-0.12 |
| C_e at s = 0.40 | $2-40 a year | National 23 million / 1.9 million ≈ $12; high-uptake, high-rate EDBs (e.g. Top Energy, Nelson) above |
| S9: AR / S at s = 0.40 | $120-400 per solar ICP a year | 6.1 kW × 1,300 × 0.40 × $0.04-0.12 |
| S7: AR under DY2025 rates / DY2022 rates | 0.6-1.6 | The phase-out moved revenue from variable to fixed charges (lower), but the 2025 price reset raised all line charges (higher) |

A result outside its range is not wrong by itself; it gets a hand trace before the report uses it.

## 2. Results against the expected ranges (2026-12-06 11:35 NZDT, after the deciding run)

| Quantity | Expected | Observed | In range? |
|---|---|---|---|
| Analysis-set units | 2,200-2,300 SA2s | 1,880 harmonised units | No: explained below |
| Residential solar per 100 households, national (midpoint) | 4-6 | 5.6 (100,067 / 1,780,215) | Yes |
| Same, by NZDep quintile | 1.5-10 | 3.5 (Q5) to 8.6 (Q1) | Yes |
| RR(Q1/Q5), H1 primary | 1.2-3.5 | 2.41 | Yes |
| NB2 alpha | 0.1-1.5 | 0.141 | Yes |
| Calibrated m | 1.5-2.5 | 1.63 | Yes |
| Σ N_e (DY2025 residential ICPs) | 1.8-2.1 million | 2.05 million | Yes |
| r_e (DY2025) | 0.02-0.20 $/kWh | 0.026 (Network Tasman) to 0.141 (Network Waitaki) | Yes |
| r_e after D8 (added after review) | 0.02-0.20 $/kWh | 0.026 (Network Tasman) to 0.119 (Buller); Network Waitaki 0.045, was 0.141 because its daily fixed charge was unclassified (energy share 1.00) | Yes; the range check could not catch a wrong value inside the range |
| Y_e | 1,100-1,500 kWh/kWp | 1,161 (Buller) to 1,480 (Marlborough) | Yes |
| Σ K_e | about 545 MW | 547 MW | Yes |
| National AR at s = 0.40 | $12-40 million a year | $19.8 million (first version; $19.7 million after D8) | Yes |
| C_e at s = 0.40 | $2-40 a year | $1.81 (Electricity Invercargill) to $60.03 (Westpower) | No for those two: traced below |
| S9: AR / S at s = 0.40 | $120-400 | $222 (first version; $220 after D8) | Yes |
| S7: AR under DY2025 rates / DY2022 rates | 0.6-1.6 | 0.90 | Yes |

**Analysis-set count.** The expected range was written for 2023 SA2s, before D4 introduced harmonised units: 2018 and
2023 SA2s merged wherever the EA's street file uses 2018 codes. The build has 1,980 harmonised units. 100 are
dropped: 99 have no NZDep2023 decile (mostly oceanic, inlet and inland-water units) and 1 has no households. That
leaves 1,880. Only 12 of 100,079 midpoint installations fall outside the analysis set, so the drop loses almost no
outcome.

**Electricity Invercargill, $1.81.** Low uptake (203 residential solar ICPs of 15,623) and a below-median rate
($0.056/kWh). Nothing in it looks wrong.

**Westpower, $60.03.** Hand-traced (trace 2 below). The arithmetic is right, but one input is odd. The EA's region
file gives Westpower's residential segment 12,180.7 kW across 301 ICPs: 40.5 kW per installation, against 6.1 kW
nationally. The West Coast regional council row shows the same: 33.9 kW per residential ICP. Some large systems are
probably labelled residential in the EA data. The plan takes K_e from that file as published, so the confirmatory
number stands.
- **Post-result check, not preregistered.** At the national 6.1 kW per installation, Westpower's C_e would be $5.66,
  $9.05 and $13.57 at s = 0.25, 0.40 and 0.60.
- The H2 counts would then be 20 (s = 0.25) and 13 (s = 0.40) instead of 19 and 12 (first version; after D8, 21 and 14 instead of 20 and 13). Both are still below 25, so the
  verdict does not change.
- No other EDB exceeds 10 kW per residential installation.

## 3. Hand traces (from raw files, independent code)

1. **SA2 100100 (North Cape), outcome counts.**
   - Raw street file, segment Res: 24 rows. 6 carry a count, totalling 79 ICPs; 18 read "3 or less".
   - Lower 79 + 18 = 97, midpoint 79 + 36 = 115, upper 79 + 54 = 133, calibrated 79 + 1.6314 × 18 = 108.37.
   - `solar_sa2.csv` (unit U100100) gives 97, 115, 133 and 108.37. **Match.**
2. **Westpower, C_e at s = 0.40, from the ComCom parquet (DY2025, network "All", latest version).**
   - Residential groups: WP1D and WP1L.
   - Plain distribution and transmission component rows: energy components ($/kWh, none excluded) against all
     components gives an energy share of 0.6754.
   - Group total revenue is $11,519,662 and energy delivered 67,270,734 kWh, so r = 0.6754 × 11,519,662 /
     67,270,734 = $0.11566/kWh.
   - AR = 0.40 × 0.11566 × 12,180.7 kW × 1,218.19 kWh/kWp = $686,481.
   - C = 686,481 / (11,737 − 301) = $60.03.
   - `s11_edb_table.csv` gives r 0.11566, AR_0.4 686,481 and C_0.4 60.03. **Match.**
3. **S8 incidence, all quintiles, recomputed from the unit and EDB tables with separate code.**
   - paid = households × AR_e / N_e and saved = midpoint solar × AR_e / S_e; the sums by quintile equal
     `s8_incidence.csv` to the cent (Q1 paid $2,864,254, saved $5,880,938).
   - The per-household nets match once the 5 analysis-set units with no EDB polygon overlap (1,818 households;
     G2's "no EDB polygon overlap") are left out of the denominator, as analyse.py does: Q1 −$9.62, Q5 +$1.60.
     Keeping them in would move Q5 by $0.003. **Match.**

## 4. Invariants

- Midpoint solar inside the analysis set (100,067) plus outside it (12) equals the total over all units (100,079).
- lower ≤ calibrated ≤ midpoint ≤ upper holds for all 1,838 units with any residential row.
- AR at s = 0.60 is exactly 2.4 times AR at s = 0.25 for every EDB (AR is linear in s).
- The 39 EA network reporting regions hold 89,298 residential solar ICPs and 547,341 kW, against national totals of
  89,366 and 547,734 (0.08% and 0.07% not assigned to a region).
- H1's RR falls steadily from the lower to the upper treatment (2.88, calibrated 2.53, midpoint 2.41, upper 2.19).
  Suppressed street rows sit mostly in low-uptake, more deprived SA2s, so counting each one higher lifts those SA2s
  most. The direction is as expected.
- The Poisson QMLE check (S10) gives 2.39, beside NB2's 2.41.

**Added after the independent review (D8).** Two invariants G3 lacked; both now hold (`results/tables/d8_review.json`):
- In the balanced S8, Σ paid = Σ saved = AR within every EDB (sum of paid minus saved over the set: −4.7e−10 dollars).
  The preregistered S8 formula does not satisfy it: it collects $16.6 million and credits $22.0 million on a $19.7
  million transfer, because households differ from ICPs and midpoint installations from the EA's residential count.
- Every EDB's DY2025 energy share lies strictly between 0 and 1: 0.32 (Alpine Energy) to 0.87 (Scanpower), median 0.54,
  above half in 19 of 29. Before the D8 fix Network Waitaki's was 1.00, although it has a daily fixed charge.
