"""NMME comparator for S9 (plan section 3). Forecasts only; no truth.

  venv/bin/python -I code/nmme.py   -> data/nmme/*.nc (hashed into data/truth_manifest.tsv), data/nmme_probs.csv

CPC's real-time NMME tercile probabilities (https://ftp.cpc.ncep.noaa.gov/NMME/prob/netcdf/), available from initial
condition (IC) January 2019. Files prate.YYYYMM.prob.seas.nc (raw; used for S9) and prate.YYYYMM.prob.adj.seas.nc
("adj"; S9 sensitivity). Seasonal "target" is the first month of the three-month season, in months since 1960-01;
lead 0 is the IC month.

Pairing: ICU issue month M is written during month M-1, so it is paired with the NMME run of IC M-1 (released
around the 8th-11th of M-1, before the bulletin) and the season starting in month M (lead 1). Only issues from
February 2019 have such a run.

A group's probabilities are the mean over the unique 1-degree cells containing its points (code/geometry.py),
renormalised to sum to 1. A group with any missing cell value is left out for that issue and counted.
"""
import csv
import sys
import time
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from truth import DATA, get, group_cells, record  # noqa: E402

URL = "https://ftp.cpc.ncep.noaa.gov/NMME/prob/netcdf/"


def months_since_1960(y, m):
    return (y - 1960) * 12 + (m - 1)


def main():
    d = DATA / "nmme"
    d.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(DATA / "outlooks_final.csv")))
    issues = sorted({(int(r["issue"]), int(r["issue_year"]), int(r["issue_month"])) for r in rows})
    need = [(i, y, m) for i, y, m in issues if (y, m) >= (2019, 2)]
    out, missing = [], {"cell missing": 0, "file missing": 0}
    for issue, y, m in need:
        icy, icm = (y, m - 1) if m > 1 else (y - 1, 12)
        for kind, suffix in (("raw", "prob.seas.nc"), ("adj", "prob.adj.seas.nc")):
            name = f"prate.{icy}{icm:02d}.{suffix}"
            p = d / name
            if not p.exists():
                try:
                    body = get(URL + name)
                except RuntimeError:
                    missing["file missing"] += 1
                    print("missing", name, flush=True)
                    continue
                p.write_bytes(body)
                record(p, URL + name, body)
                time.sleep(0.5)
            with Dataset(p) as ds:
                lat = np.asarray(ds["lat"][:], float)
                lon = np.asarray(ds["lon"][:], float)
                tgt = [int(round(t)) for t in ds["target"][:]]
                ic = int(round(float(ds["initial_time"][0])))
                assert ic == months_since_1960(icy, icm), (name, ic)
                k = tgt.index(months_since_1960(y, m))
                P = [np.ma.filled(np.ma.asarray(ds[v][k], float), np.nan)
                     for v in ("prob_below", "prob_norm", "prob_above")]
            cells = group_cells(lat, lon)
            for g in sorted({r["group"] for r in rows if int(r["issue"]) == issue}):
                vals = np.array([[P[c][i, j] for c in range(3)] for i, j in cells[g]])
                if not np.all(np.isfinite(vals)):
                    missing["cell missing"] += 1
                    continue
                pr = vals.mean(axis=0)
                pr = pr / pr.sum()
                out.append(dict(issue=issue, group=g, kind=kind, lead=k, p_below=round(pr[0], 6),
                                p_normal=round(pr[1], 6), p_above=round(pr[2], 6)))
    with (DATA / "nmme_probs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group", "kind", "lead", "p_below", "p_normal", "p_above"])
        w.writeheader()
        w.writerows(out)
    print("issues", len(need), "rows", len(out), missing)


if __name__ == "__main__":
    main()
