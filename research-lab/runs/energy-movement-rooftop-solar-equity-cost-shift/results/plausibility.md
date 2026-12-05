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
