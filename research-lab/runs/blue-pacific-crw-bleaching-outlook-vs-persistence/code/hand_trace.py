"""G3 hand trace of one (issue, station) pair, computed from the raw files without the scoring pipeline's
aggregation helpers (independent re-implementation of p_c, P_O, E and the baseline features).

  venv/bin/python -I code/hand_trace.py ICWK STATION [sample]   -> prints the trace; compare with pairs.csv
"""
import csv
import sys
from datetime import datetime, timedelta

import netCDF4
import numpy as np

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L


def main(ic, station, sample="primary"):
    files = L.issue_files("outlook/*/*.nc")[ic]
    st = L.Station(station)
    polys = L.station_polygons()
    with netCDF4.Dataset(files[10]) as d:
        lat, lon = np.array(d["lat"][:]), np.array(d["lon"][:])
        valid = np.array(d["surface_flag"][:]) == 0
        start = datetime.strptime(d.getncattr("start_time")[:8], "%Y%m%d").date()
        stop = datetime.strptime(d.getncattr("stop_time")[:8], "%Y%m%d").date()
        print("date_issued", d.getncattr("date_issued"), "window", start, stop)
    cells, fb, cc = L.station_cells(polys[station], lat, lon, valid)
    print(f"{len(cells)} cells, fallback={fb}")
    lv = {}
    for p in L.LEVELS:
        with netCDF4.Dataset(files[p]) as d:
            a = np.ma.filled(d["CRW_BAA_FourMonth"][0], -5)
            lv[p] = [int(a[j, i]) for j, i in cells]
    pc = []
    for k, (j, i) in enumerate(cells):
        levels = [lv[p][k] for p in L.LEVELS]
        reach = [p for p in L.LEVELS if lv[p][k] >= 3]
        pc.append(max(reach) / 100 if reach else 0.0)
        if k < 8:
            print(f"  cell lat {lat[j]:.2f} lon {lon[i]:.2f}: levels at 10..100% {levels} -> p_c {pc[-1]:.1f}")
    s = sorted(pc)
    rank = int(np.ceil(0.9 * (len(s) - 1)))           # numpy percentile method="higher" index
    print(f"p_c sorted {s} -> P_O (90th, 'higher') = {s[rank]:.1f}")
    i0 = (start - L.D0).days
    days = [(start + timedelta(k), st.baa[i0 + k]) for k in range((stop - start).days)]
    hits = [(d, v) for d, v in days[6:] if v >= 3]
    print(f"station BAA_7day_max over window days 7..{len(days)}: max {max(v for _, v in days[6:]):.0f}; "
          f"first day >= 3: {hits[0][0] if hits else None}; E = {int(bool(hits))}")
    t0 = datetime.strptime(ic, "%Y%m%d").date()
    it = (t0 - L.D0).days
    print(f"features at t0 {t0}: DHW {st.dhw[it]:.3f}, BAA {st.baa[it]:.0f}, mean HS 28d "
          f"{np.mean(st.hs90[it - 27:it + 1]):.4f}, mean SSTA 7d {np.mean(st.ssta90[it - 6:it + 1]):.4f}, "
          f"SST-MMM 7d {np.mean(st.sst90[it - 6:it + 1]) - st.mmm:.4f}, RONI {L.roni_at(L.load_roni(), t0)}")
    with open(L.RUN / "results" / "tables" / sample / "pairs.csv") as fh:
        for r in csv.DictReader(fh):
            if r["ic"] == ic and r["station"] == station:
                print("pipeline row:", {k: r[k] for k in ("p_o", "e", "p_b", "p_c", "n_cells", "roni")})


if __name__ == "__main__":
    main(*sys.argv[1:])
