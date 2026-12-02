# PyPSA-Eur setup for the specification-curve lead

- PyPSA-Eur v2026.09.0 (commit c8209014), pixi environment (PyPSA 1.2.4, linopy 0.8.0, HiGHS 1.13.1).
- `timing37.yaml`: timing probe (40 clusters, the v2026.09.0 minimum; 3-hourly; electricity only; 2013 weather).
- `archive_sources.yaml`: switches datasets to data.pypsa.org mirrors (Zenodo was ~60 KB/s from this VM).
- `patches/0001-build_co2_prices-index-by-date.patch`: upstream build_co2_prices.py broke on the live Instrat API
  (an "indeks" column now comes first); `prices_eu_ets_all.csv` is the snapshot used, with its sha256.
- Solver probes: `export_mps.py` (LP to MPS), `pdlp_probe.py` (HiGHS PDLP), `gurobi_probe.py` (Gurobi barrier).
  cuOpt 26.10: `cuopt_cli net40.mps --method 0 --time-limit 3600` (769 s, optimal). Gurobi: 728 s, status 13.
