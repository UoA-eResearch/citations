You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/blue-pacific-tsunami-network-as-operated-detection/ (read-only except your
output in review/).

**The question.** Over 2016-2025, how much later would a tsunami from the Southwest Pacific trenches (or Hunga
Tonga-Hunga Ha'apai) have been first recorded by the Pacific DART network as it actually reported, than by the same
network with every installed buoy reporting? DART-only: IOC coastal gauges need an API registration the lab cannot
make.

**Data and definitions.**
- **Stations (D1).** 57 NDBC stations (37 NOAA, 20 partner) and 12 GeoNet stations in 46 sensor deployments; 103
  positions.
- **Reporting.** A slot is reporting if it has an NDBC type-1 value (not 9999), any type 2 or 3 row, or a GeoNet
  `15m` or `15s` record. A station-day reports if at least 48 of its 96 slots do.
- **Designed network:** installed from the first to the last archived value. A partner station-year with no file or
  under 3 months of values is "not archived" and drops out of both networks.
- **Operated network:** the designed stations on the days they report.
- **Sources.** 59: 100 km PB2002 trench segments (27 Tonga-Kermadec, 14 New Hebrides, 17 Solomon-Bougainville) and
  the HTHH vent.
- **Travel times.** ETOPO 2022 block-averaged to 2 arcmin, Mercator, √(gh)/cos(lat), scikit-fmm second order, 20 m
  barrier; stations moved to the nearest cell at least 500 m deep.
- **Detection time.** T = the minimum travel time to a reporting station, plus 15 min.
- **H1.** R = median(T_op)/median(T_des) over all 215,527 source-days, with a month-block bootstrap (B 5,000, seed
  20261207). Supported if R ≥ 1.25 and the lower bound is above 1.10; Refuted if the upper bound is below 1.25.
- **H2.** The share of source-days with a designed station within 30 min (offset 0) but no operated station within
  30 min (D2), with a Wilson CI. Supported if ≥ 5% with the lower bound above 2%.

**Reported.** H1 Refuted, H2 Supported.
- **H1:** R 1.080 (1.058 to 1.141); medians 75.1 against 69.5 min; mean loss 14.8 min. S3 to S6 are all Refuted.
- **H2:** 13,689 of 77,826 source-days, 17.6% (Wilson 17.3 to 17.9; month-block E1 14.2 to 21.3).
- **Synthetic check:** coverage 0.89; widened interval 1.053 to 1.154.
- **Exploratory:**
  - E5: from 2020, R 1.311 (1.108 to 1.471) with a mean loss of 5.7 min;
  - 2016: mean loss 80.5 min;
  - 65% of blind days have NZF, NZL or NZI as the nearest designed station.
- **Validation (D7).** Blind visual picks 3.95% (n 9); v2 code picks 14.5% (n 4, three on glitches).
- **Provenance (D5).** The NDBC 2009 archive shows transmission gaps against NCEI recovered records, so no fallback
  was applied.

**What to read:**
- plan.md, committed as fd32d4b0 before the inventory or any availability or travel time, and SCOPING.md.
- deviations.md, D1-D8. D4 is post-result (the pick rule, before any model comparison). D8 came after the capitals
  run and before any S7 statistic.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: analysis.json, s6.json, explore.json, synthetic_check.json, avail_summary.json, coverage.json,
  coverage_detail.json, hand_trace_summary.json, invariants.json, provenance.json, validation_*, travel_times*.csv,
  inventory.csv, sources.csv.
- code/: inventory.py, sources.py, fetch_avail.py, avail.py, travel.py, validate.py, provenance.py, analysis.py,
  s6_shift.py, hand_trace.py, invariants.py, explore.py, synthetic_check.py, coverage_build.py, figures.py.
- Data in data/ (git-ignored): ndbc/<id>t<year>.txt.gz, geonet/*.json.gz, station_days.npz, grid_2m.npz,
  provenance/, visual_picks*.json and MANIFEST.tsv. Source quotes are in data/attribution_quotes/.

**Git.** Read-only git is fine. Verify the order of work:
- plan (fd32d4b0);
- D1 inventory and sources frozen (dc136458);
- fetch, availability and analysis code with D2 (b752425a), before any availability series;
- validation and provenance (D3-D7);
- travel times and hand traces (f967e2c4);
- results (8865f01d).

analysis.py is claimed unchanged since b752425a. avail.py changed only its output file name (181eaa41). travel.py
changed only for D8 (763e4e75).

**Environment.**
- Use `venv/bin/python -I` (numpy, matplotlib, scikit-fmm, tifffile) or system `python3 -I`.
- Do not pip install. Do not read ~/.config. Never contact NOAA, GeoNet, PTWC or anyone else.
- Do not re-download ETOPO. The travel times are committed in results/tables/, and the grids are in data/ if this
  machine still has them. On a new machine, extract the LFS bundle first: `git lfs pull`, then
  `zstd -d --long=31 -c archive/inputs_20261207.tar.zst | tar -x -C data`.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).

Check at least:
1. **Reporting flags and installed spans.** Re-derive slot counts for a handful of station-days independently from
   the raw NDBC and GeoNet files, including event-mode rows and 9999 values, and check them against
   data/station_days.npz.
   - Are the installed-span and partner rules implemented as plan 2.1 states?
   - GeoNet gaps between sensor deployments count as outages (E7: 506 of 2,953 down-days). Is that the plan's rule,
     and is it fair?
2. **Detection and H1/H2.** Recompute T_des, T_op, R, the month-block bootstrap and H2 with your own code. Do not
   reuse analysis.py's functions; re-implement them.
   - Check the deployment indexing (a GeoNet station with several positions), and that infinite values cannot occur
     or are handled.
   - Check each verdict against its preregistered rule.
3. **Travel times.** Spot-check a few source-station times, for example with your own great-circle distance over
   mean depth, to catch gross errors.
   - Check the 500 m station move (59 pairs) and the source placement.
   - Is the validation honestly reported? The primary code picks missed the target; the visual picks came from a
     subagent and are supplementary.
4. **Provenance.** Does D5's evidence (2009 only) support treating the 2016-2025 NDBC archive as real-time? Is the
   limit stated clearly enough?
5. **Interpretation.**
   - Is the ratio of medians a sensible primary, given the bimodal detection times the report describes?
   - Is the E5 era contrast (post hoc split) labelled clearly enough?
   - Is the S7 capital table framed correctly (detection, not warning)?
   - Is anything in the report a de facto operator ranking (S8, E4)? The plan forbids one.
6. **Report.** Check every number against the tables. Check that the title, the verdict bullets and "In plain terms"
   are accurate. Spot-check the G6 claims against the quote files; A3 (the NRC 30% claim) is "not found" and must
   not be used.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding. G7 applies only to the arrival picks: a rule and a blind
> visual picker, with disagreements listed in D7.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
