# G3 plausibility

## 1. Expected ranges (written before build_pairs.py, weather.py or analyse.py ran)

| Quantity | Expected | Basis |
|---|---|---|
| 9e maximum coincident demand, per EDB-year | 10-2,000 MW | Smallest EDBs (Buller, Scanpower) are tens of MW; Vector about 1,700-1,900 MW |
| 12b current peak load, per substation | 0.5-80 MVA | Typical 33/11 kV and 110/33 kV zone substations |
| H1 network pairs formed | 230-261 | 29 EDBs × 9 vintages, less Powerco's missing vintages |
| Substation match rate (v to v+5) | 75-95% | Renaming, splits and closures over five years |
| Fuzzy share of matches | under 15% | — |
| Network h = 0 median abs(r) | under 0.05 | Horizon 0 is close to a nowcast |
| H1 median r | −0.10 to +0.20 | — |
| H2 median r | −0.10 to +0.30 | Substation peaks are noisier |
| Utilisation values converted from percent | under 10% of pairs | — |
| Entry errors (abs(r) > ln 3) | under 3% of pairs | — |
| EDB centroids matched to the geospatial layer | ≥ 25 of 29 | — |

## 2. Observed (after the run)

| Quantity | Expected | Observed | Within? |
|---|---|---|---|
| 9e maximum coincident demand | 10-2,000 MW | 7.66-1,918 MW | **No, at the low end.** Buller Electricity reports 7.66 MW for 2026 against 9.7-11.5 MW in 2013-2025. Its 2026 AMP's current-year figure is 11.0 MW. It may be a real drop or an entry error; it cannot be checked from the data. It enters H1 once (vintage 2021, r = 0.36, inside the ln 3 rule) and cannot move a median of 258 pairs by more than one rank (258 after D5) |
| 12b peak load (realised) | 0.5-80 MVA | 0.23-100.2 MVA (1st-99th percentile 0.68-47.9) | **No, at both ends.** 12 pairs are below 0.5 MVA. 7 are above 80, for example Vector's Liverpool 22 kV at 100.2 MVA, a large CBD substation; that is plausible |
| H1 pairs formed | 230-261 | 261 attempted, 258 used (first version 259 and 256: Powerco's 2017 and 2018 plans were dropped by a field-name filter, D5) | Yes. The expected range had built the loss in ("less Powerco's missing vintages"); the vintages were present under other field names |
| Substation match rate | 75-95% | 96.6% (5,982 exact, 335 fuzzy) | **Slightly above.** Names are stable across vintages |
| Fuzzy share of matches | under 15% | 5.3% | Yes |
| Network h = 0 median abs(r) | under 0.05 | 0.0097 (median r exactly 0; first version 0.0099) | Yes. The current-year figure in an AMP is usually the year's measured peak, which confirms the year alignment |
| H1 median r | −0.10 to +0.20 | 0.0254 (first version 0.0256) | Yes |
| H2 median r | −0.10 to +0.30 | 0.0600 | Yes |
| Utilisation converted from percent | under 10% | 114 of 6,317 (1.8%) | Yes |
| Entry errors (abs(r) > ln 3) | under 3% | network 0 of 261; substation 103 of 4,424 (2.3%) | Yes as a count. After the review, 61 of the 103 turned out to be made by the percent rule (D5), so the count says little about distributor errors |
| EDB centroids | ≥ 25 of 29 | 27 (Nelson Electricity and Scanpower are not in the 2026 layer) | Yes |

Also observed:
- Scanpower has no usable 12b substation pairs, so H2 and H3 cover 28 EDBs.
- 1,832 matched substation pairs (29%) have firm capacity +5 of zero or missing. These are mostly single-transformer
  sites, and the plan excludes them, so the substation results describe sites with N-1 firm capacity.

## 3. Hand traces (`code/gates.py` → `results/tables/hand_traces.json`)

The traces re-read the raw parquet with pyarrow, a different reader from the DuckDB pipeline, for three random H1
pairs and three random H2 pairs (seed 20261205). All six match the pipeline's r exactly, to below 1e-12.

- **Electricity Invercargill, vintage 2021 → 2026.** 12c 62.686 MW against 9e 61.686 MW: r = 0.0161.
- **Electra, 2014 → 2019** (redrawn after the D5 re-run; the first version's trace was Firstlight Network, 2014 → 2019, 66.0 against 58.6308 MW, r = 0.1184, also exact). 103.0 against 101.922 MW: r = 0.0105.
- **Marlborough Lines, 2021 → 2026.** 82.5546 against 77.771 MW: r = 0.0597.
- **Aurora Energy, Dalefield, 2015 → 2020.** Utilisation +5 0.9462 × firm capacity +5 3.6 MVA = 3.406, against a
  2020 peak of 1.8 MVA: r = 0.6378.
- **Vector Lines, Sandringham, 2016 → 2021.** 0.8633 × 24.0 = 20.72, against 23.6: r = −0.1302.
- **Vector Lines, Henderson Valley, 2021 → 2026.** 1.0552 × 16.0 = 16.88, against 17.064: r = −0.0107.

## 4. Invariants

All hold:
- every scored network target is ≤ 2026;
- network pairs are unique by (EDB, vintage, horizon);
- substation matches are one-to-one in both directions within each EDB-vintage pair;
- r recomputes from the stored forecast and realised columns for both levels;
- G2 coverage counts add up at every stage (`results/tables/coverage.json`).
