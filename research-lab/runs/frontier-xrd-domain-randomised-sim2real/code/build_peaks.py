"""Peak lists and labels for every Materials Project structure (plan.md section 0).

  venv/bin/python -I code/build_peaks.py [--workers 28] [--limit-pages N]
    -> data/peaks/shard_<offset>.npz (one per OPTIMADE page), then data/peaks/all.npz and results/tables/build_peaks.json

Per structure: spglib space group (symprec 0.1) -> extinction group (InformedXRD FINAL_SPG_ExtG_CrysS_Table.csv);
pymatgen XRDCalculator(CuKa1) peaks over 2-theta 3-100 deg: d-spacing, intensity, first listed hkl (3-index), and the
crystallographic reciprocal lattice (for March-Dollase directions). At most 512 peaks, strongest kept.
Status codes: 0 ok, 1 species not simple, 2 spglib failed, 3 no peak in 5-90 deg, 4 exception.
"""
import argparse
import csv
import glob
import gzip
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
MP = RUN / "data" / "raw" / "mp"
OUT = RUN / "data" / "peaks"
TAB = RUN / "results" / "tables"
LOOKUP = Path("/mnt/work/informedxrd-src/assets/lookups/FINAL_SPG_ExtG_CrysS_Table.csv")
MAXPK = 512
LAM1 = 1.540598


def sg2eg():
    return {int(r["Space Group"]): int(r["Extinction Group"]) for r in csv.DictReader(open(LOOKUP))}


def work(path):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from pymatgen.analysis.diffraction.xrd import XRDCalculator
    from pymatgen.core import Lattice, Structure
    import spglib
    S2E = sg2eg()
    calc = XRDCalculator(wavelength="CuKa1")
    recs = json.loads(gzip.decompress(open(path, "rb").read()))["data"]
    n = len(recs)
    ids = np.empty(n, dtype="U24"); form = np.empty(n, dtype="U64")
    sg = np.zeros(n, np.int16); eg = np.zeros(n, np.int16); status = np.zeros(n, np.int8)
    npk = np.zeros(n, np.int16); ntr = np.zeros(n, np.int16); nsites = np.zeros(n, np.int16)
    d = np.zeros((n, MAXPK), np.float32); I = np.zeros((n, MAXPK), np.float32)
    hkl = np.zeros((n, MAXPK, 3), np.int16); rec = np.zeros((n, 3, 3), np.float32)
    for i, r in enumerate(recs):
        a = r["attributes"]
        ids[i] = r["id"]; form[i] = a.get("chemical_formula_reduced") or ""; nsites[i] = a.get("nsites") or 0
        try:
            names = {sp["name"]: sp for sp in a["species"]}
            if any(len(sp["chemical_symbols"]) != 1 or sp["concentration"] != [1.0] for sp in names.values()):
                status[i] = 1; continue
            spec = [names[s]["chemical_symbols"][0] for s in a["species_at_sites"]]
            s = Structure(Lattice(a["lattice_vectors"]), spec, a["cartesian_site_positions"], coords_are_cartesian=True)
            ds = spglib.get_symmetry_dataset((s.lattice.matrix, s.frac_coords, [x.Z for x in s.species]), symprec=0.1)
            if ds is None or ds.number not in S2E:
                status[i] = 2; continue
            sg[i] = ds.number; eg[i] = S2E[ds.number]
            p = calc.get_pattern(s, scaled=True, two_theta_range=(3, 100))
            tt = np.asarray(p.x); inten = np.asarray(p.y)
            if not np.any((tt >= 5) & (tt <= 90)):
                status[i] = 3; continue
            dd = LAM1 / (2 * np.sin(np.radians(tt / 2)))
            hk = []
            for fam in p.hkls:
                t = fam[0]["hkl"]
                hk.append((t[0], t[1], t[3]) if len(t) == 4 else tuple(t))
            hk = np.asarray(hk, dtype=np.int64)
            order = np.argsort(-inten, kind="stable")
            if len(order) > MAXPK:
                ntr[i] = len(order) - MAXPK
                order = order[:MAXPK]
            m = len(order)
            npk[i] = m
            d[i, :m] = dd[order]; I[i, :m] = inten[order]; hkl[i, :m] = np.clip(hk[order], -32767, 32767)
            rec[i] = s.lattice.reciprocal_lattice_crystallographic.matrix
        except Exception as e:  # noqa: BLE001
            status[i] = 4
            print(f"{r['id']}: {type(e).__name__}: {str(e)[:120]}", file=sys.stderr, flush=True)
    off = Path(path).name.split("_")[1].split(".")[0]
    np.savez(OUT / f"shard_{off}.npz", ids=ids, formula=form, sg=sg, eg=eg, status=status, npk=npk, ntrunc=ntr,
             nsites=nsites, d=d, I=I, hkl=hkl, recip=rec)
    return off, n, int((status == 0).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=28)
    ap.add_argument("--limit-pages", type=int, default=0)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pages = sorted(glob.glob(str(MP / "page_*.json.gz")))
    if a.limit_pages:
        pages = pages[:a.limit_pages]
    todo = [p for p in pages if not (OUT / f"shard_{Path(p).name.split('_')[1].split('.')[0]}.npz").exists()]
    t0 = time.time()
    with Pool(a.workers, maxtasksperchild=4) as pool:
        for k, (off, n, ok) in enumerate(pool.imap_unordered(work, todo), 1):
            if k % 20 == 0 or k == len(todo):
                print(f"{k}/{len(todo)} pages, last {off}: {ok}/{n} ok, {time.time() - t0:.0f} s", flush=True)
    if a.limit_pages:
        return
    # merge
    parts = [np.load(f) for f in sorted(glob.glob(str(OUT / "shard_*.npz")))]
    M = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}
    np.savez(OUT / "all.npz", **M)
    st = M["status"]
    ok = st == 0
    summ = {"structures": int(len(st)), "ok": int(ok.sum()),
            "status_counts": {str(c): int((st == c).sum()) for c in range(5)},
            "status_legend": {"0": "ok", "1": "species not simple", "2": "spglib failed or unmapped",
                              "3": "no peak in 5-90 deg", "4": "exception"},
            "extinction_groups_seen": int(len(set(M["eg"][ok].tolist()))),
            "peaks_median": float(np.median(M["npk"][ok])), "structures_truncated": int((M["ntrunc"][ok] > 0).sum()),
            "unique_ids": int(len(set(M["ids"].tolist()))), "seconds": round(time.time() - t0)}
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "build_peaks.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
