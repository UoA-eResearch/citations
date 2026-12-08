"""Compare the lab's cell sets (crw_lib.station_cells, imported only to obtain them) with the reviewer's
matplotlib.path sets for stations near the antimeridian.  venv/bin/python -I review/reviewer_checks/rc9_antimeridian_cells.py"""
import glob, os, sys
import numpy as np, netCDF4
RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(RUN, "code")); sys.path.insert(0, os.path.dirname(__file__))
import crw_lib as L
from rc1_recompute import polygons, cells_for
f = sorted(glob.glob(os.path.join(RUN, "data/raw/outlook/2021/*010perc*icwk20211121*")))[0]
with netCDF4.Dataset(f) as d:
    lat = np.asarray(d["lat"][:]); lon = np.asarray(d["lon"][:]); valid = np.asarray(d["surface_flag"][:]) == 0
lab_polys = L.station_polygons(); my_polys, _ = polygons()
for s in ["fiji", "wallis_futuna", "northern_tonga", "southern_tonga", "tuvalu", "samoas", "howland_baker", "phoenix_islands"]:
    lab, fb, _ = L.station_cells(lab_polys[s], lat, lon, valid)
    mine, span = cells_for(my_polys[s], lat, lon, valid)
    a, b = set(map(tuple, lab)), set((int(j), int(i)) for j, i in mine)
    lons = sorted({float(lon[i]) for _, i in a | b})
    print(s, "lab", len(a), "reviewer", len(b), "common", len(a & b), "lab-only", len(a - b), "reviewer-only", len(b - a),
          "lon range of cells", (lons[0], lons[-1]) if lons else None, "fallback", fb)
