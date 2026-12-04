# G3 plausibility: hydro inflow stationarity backtest

All numbers come from `results/tables/*`, `results/g3_traces.txt` and `results/g3_checks.txt`. Run on 2026-12-05.

## 1. Expected ranges

**National level.** Mean annual NZ controlled-lake energy inflow, 1932-2025, is **18,242 GWh** (18.2 TWh). That
falls inside the 10-24 TWh range fixed in D1 before the backtest. The upper end is about total annual hydro
generation, which also counts run-of-river tributaries that this study leaves out. This range check is weaker than
the planned comparison with a published figure, as D1 says.

**Per-lake mean flow against HMD Report 2's site table** (`g3_checks.txt`, item 1):

| lake | ours (m³/s) | Report 2 (m³/s) | difference |
|---|---|---|---|
| Taupō | 125.99 | 125.99 | 0.0% |
| Waikaremoana | 17.71 | 17.78 | −0.4% |
| Tekapo | 83.97 | 83.95 | 0.0% |
| Pūkaki | 127.02 | 127.02 | 0.0% |
| Ōhau | 80.20 | 80.20 | 0.0% |
| Hāwea | 64.70 | 64.70 | 0.0% |
| Wānaka | 198.83 | 198.83 | 0.0% |
| Te Anau | 285.21 | 285.21 | 0.0% |
| Manapōuri | 123.78 | 122.69 | +0.9% |

The two non-zero differences are small. They probably reflect a different averaging period in the report, which was
not checked.

**Specific energy** (`specific_energy.csv`) ranks the lakes as the downstream heads predict:
- Tekapo is highest, at 1.150 GWh/Mm³: its water can pass every Waitaki station.
- Pūkaki and Ōhau share 0.729.
- Waikaremoana, a high-head scheme, is 0.982.
- Taupō, through the Waikato chain, is 0.567.
- Te Anau and Manapōuri share Manapōuri station, at 0.425.
- Hāwea and Wānaka share the Clutha stations, at 0.255.

**Seasonality.** Only 31-34% of South Island inflow energy arrives in May-September, although those months are 42%
of the year. That is the low-flow winter expected of snow-fed catchments. Single years range from 22.7% to 46.2%.

**Zero-flow days.** These occur only in three series, all local inflows derived by subtraction and floored at zero:
- Waikaremoana, 926 days;
- Manapōuri, 756;
- Pūkaki, 77.

No negative flows (G2 dropped none).

## 2. Hand traces (three origins, independent standard-library code)

`code/g3_traces.py` samples three origins with seed 20261205. For each, it recomputes:
- one lake's raw flow converted to energy;
- every member window sum, by direct summation;
- its own Theil-Sen slope, with nested loops;
- its own type-7 quantile and the pinball losses.

All three match `backtest_origins.csv`:

| origin | members | outcome x (GWh) | slope (GWh/yr) | q0.10 E0 | q0.10 E2 | loss E0 | loss E2 |
|---|---|---|---|---|---|---|---|
| 1977-02-19 | 45 | 14,617.7 | +0.29 | 15,297.6 | 15,301.6 | 611.94 | 615.54 |
| 2008-02-12 | 76 | 17,401.2 | +6.52 | 15,486.9 | 15,690.0 | 191.43 | 171.12 |
| 1977-10-08 | 45 | 16,733.2 | −22.44 | 15,738.7 | 15,192.9 | 99.46 | 154.04 |

Each trace starts from the raw Pūkaki flow on the origin day. For example, 136.583 m³/s × 0.0864 × 0.728828 =
8.6007 GWh, matching the built series.

## 3. Full independent recomputation

`code/g3_checks.py` recomputes the primary and H3 statistics over all 2,548 origins with its own window sums,
Theil-Sen and quantile code:
- R at τ = 0.10: **−0.040931**, equal to the backtest's value to 1e-9;
- R at τ = 0.04: **−0.062118**, equal to 1e-9;
- H2's Δ from daily South Island energy: **3.395690 points**, equal to 1e-9 (45 + 45 years).

## 4. Invariants

Over 12,740 origin records (NZ at three horizons, plus SI and NI), there are **0 violations** of:
- member count = Y − 1932;
- E1 count = 40;
- the last member window ending before the origin;
- no NaN loss.

## 5. Coverage (G2)

- 310,662 of 310,662 lake-days are present.
- No window was dropped in any backtest: every comparison has n_dropped = 0.

## 6. Checks on the machinery and the data

- **Synthetic histories with no trend** (D2): mean R is −0.040, the cost of estimating a slope. The real R
  (−0.041) sits at the centre of that distribution (Figure 1).
- **Bootstrap coverage** of the population R is 88.5% on synthetic histories, not 95% (D2). Every interval is
  reported with that caveat, and with a widened version (×1.38).
- **Secondary 8 is uninformative.** The only days with an estimated or infilled quality code are 15 Waikaremoana
  days in 2025 (code 335). They fall in outcome windows only, so no member year is dropped and S8 equals the
  primary. HMD codes whole periods, and most series carry code 320 (manufactured) for 1931-2025. The codes
  therefore cannot separate reconstructed early years from later ones.
- **Where E2 loses.** E2 has a lower τ = 0.10 loss than E0 in 35 of 49 origin years. Three origin years cost it
  more than it gains everywhere else:
  - 1991: −18,452 loss units, slope +20.7 GWh/yr;
  - 2005: −19,952, slope +12.7;
  - 2011: −12,144, slope +7.0.

  The mean 52-week outcome in those years was 13-17% below the long-run mean. Without them, E2 would be net ahead,
  by +15,755 against E0's total of 850,049. This is how a trend shift fails: an upward slope raises the dry-year
  quantile just before a dry year.
