# G3 plausibility

## 1. Expected ranges (written before `analyse.py`, `build_panel.py` or `storage.py` was run on real data)

| Quantity | Expected | Basis |
|---|---|---|
| M, Methanex offtake, 2018 mean | 150-260 TJ/day | Roughly 60-90 PJ a year before the decline |
| F, field production, 2018 mean | 450-600 TJ/day | About 190 PJ a year in 2018 |
| F, 2025 mean | 250-350 TJ/day | GIC: 112 PJ in 2025 |
| G, power stations, 2018-2025 daily mean | 40-200 TJ/day | Huntly, TCC, Junction Road and peakers |
| H1 baseline (median M, 2 Apr - 30 Jun 2024) | 40-160 TJ/day | EA: 150 TJ/day early 2024, 50 TJ/day by August (D1) |
| Mean M over 1 Jul - 31 Oct 2024 | 5-60 TJ/day | About 50 TJ/day to 12 Aug, then idle |
| H1 release | 3-17 PJ | Baseline × 123 days minus M consumed in the window |
| S2: G after the deal minus G before | +5 to +60 TJ/day | EA: Huntly rose from 40-50 to about 60 TJ/day; Huntly 5 rose too |
| S2 ratio ΔG / −ΔM | 0.1-1.2 | Kupe outages and rising wind and hydro offset part of the release |
| β (H1 pass-through) | 0.2-1.0 | — |
| National storage S(t), seven lakes | 300-4,100 GWh; winter 10th percentile 1,000-2,500 GWh | Sum of scheme capacities 3,660-4,080 GWh |
| Dry episodes, 2018-2025 | 1-6 | 2021 and 2024 were widely reported as low-storage years |
| Days with M, G and F all defined | ≥ 95% | — |

## 2. Observed against expected (after the run)

| Quantity | Expected | Observed | In range? |
|---|---|---|---|
| M, 2018 mean | 150-260 | 151.3 TJ/day | yes |
| F, 2018 mean | 450-600 | 408.1 TJ/day | **no**, see note 1 |
| F, 2025 mean | 250-350 | 251.7 TJ/day | yes |
| G, yearly means 2018-2025 | 40-200 | 64.6-105.7 TJ/day | yes |
| H1 baseline | 40-160 | 78.0 TJ/day | yes |
| Mean M, Jul-Oct 2024 | 5-60 | 24.3 TJ/day | yes |
| H1 release | 3-17 | 6.61 PJ | yes |
| S2: G after minus before | +5 to +60 | +13.8 TJ/day | yes |
| S2 ratio | 0.1-1.2 | 0.25 | yes |
| β, H1 | 0.2-1.0 | 0.67 | yes |
| S(t) range | 300-4,100 | 895-4,198 GWh | **no** (upper end), see note 2 |
| Winter 10th percentile | 1,000-2,500 | 1,321-1,922 GWh | yes |
| Dry episodes | 1-6 | 5 | yes |
| Days with M, G, F defined | ≥ 95% | 100% | yes |

1. **Field production.** F is metered injection at welded points, net of field own-use, flaring and LPG extraction.
   The range was set from gross production. The 2025 figure, 252 TJ/day against GIC's 112 PJ (307 TJ/day), shows
   the same gap of about 18%.
2. **Storage maximum.** On 8 days in 2019 and 2023, S exceeded 4,100 GWh. At the maximum, on 2023-06-04, Te Anau
   (1,113 Mm³), Manapōuri (531 Mm³) and Pukaki (2,491 Mm³) held more than the HMD's "scheme capacity" (648, 382 and
   2,425 Mm³). That capacity is a nominal operating range, not a physical ceiling. Only the upper tail is affected.
   The 10th-percentile thresholds that define episodes are not.
3. **Zero cells.** The workbook has no blank cells (D2). The long zero runs match known events:
   - Junction Road before its 2020 commissioning;
   - Waitara Valley after its 2021 closure;
   - Methanex idle from 16 Aug to 16 Oct 2024, from 14 May to 26 Jun 2025, and from 5 May to 22 Jun 2026.

## 3. Hand traces (`code/gates.py`, raw workbook re-read with openpyxl; `results/tables/hand_traces.json`)

| Date (seeded draw) | M raw = panel | G raw = panel | F raw = panel |
|---|---|---|---|
| 2018-03-01 | 163.32 | 83.794 | 408.088 |
| 2022-07-29 | 71.744 | 104.421 | 396.161 |
| 2026-02-20 | 61.176 | 37.819 | 234.562 |

- **H1 release by hand.** The median of the 90 raw daily M values is 78.028 TJ/day, and Σ(78.028 − M) over 123 days
  is 6.610477 PJ. That equals `analyse.py`'s value to 10⁻⁹.
- **2024 episode release by hand.** 1.899894 PJ, again equal.

## 4. Invariants

- **R = days × (baseline − mean M) holds for H1.** Every window day has data.
- **Every episode lies within 2018-2025.**
- **No computable release is NaN.**
- **The pass-through fits agree.** An independent least-squares fit (normal equations, dummies built by hand)
  reproduces all six β estimates to 6 decimal places.
- **Raw days equal panel days:** 3,259 and 3,259.
