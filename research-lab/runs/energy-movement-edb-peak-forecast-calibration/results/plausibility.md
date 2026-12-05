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
