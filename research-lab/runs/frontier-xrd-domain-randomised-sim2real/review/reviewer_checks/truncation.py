"""Reviewer: how much integrated intensity does the 512-peak cap drop? Recompute full pymatgen peak lists for a random
sample of truncated structures (CPU, no GPU) and report the dropped share of total stick intensity in 5-90 deg."""
import glob, gzip, json, sys
from pathlib import Path
import numpy as np
from pymatgen.analysis.diffraction.xrd import XRDCalculator
from pymatgen.core import Lattice, Structure
RUN = Path(sys.argv[1]); N = int(sys.argv[2])
z = np.load(RUN / "data/peaks/all.npz")
ok = z["status"] == 0; tr = ok & (z["ntrunc"] > 0)
rng = np.random.default_rng(8)
cand = np.flatnonzero(tr & (z["nsites"] <= 160))
pick = set(z["ids"][rng.choice(cand, N, replace=False)].tolist())
print("truncated:", int(tr.sum()), "of", int(ok.sum()), "; median ntrunc among truncated", float(np.median(z["ntrunc"][tr])),
      "; sampled from nsites<=160:", len(cand))
calc = XRDCalculator(wavelength="CuKa1"); out = []
for p in sorted(glob.glob(str(RUN / "data/raw/mp/page_*.json.gz"))):
    if not pick: break
    for r in json.loads(gzip.decompress(open(p, "rb").read()))["data"]:
        if r["id"] not in pick: continue
        pick.discard(r["id"]); a = r["attributes"]
        names = {sp["name"]: sp for sp in a["species"]}
        spec = [names[s]["chemical_symbols"][0] for s in a["species_at_sites"]]
        s = Structure(Lattice(a["lattice_vectors"]), spec, a["cartesian_site_positions"], coords_are_cartesian=True)
        pt = calc.get_pattern(s, scaled=True, two_theta_range=(3, 100))
        tt, I = np.asarray(pt.x), np.asarray(pt.y)
        o = np.argsort(-I, kind="stable"); kept = np.zeros(len(I), bool); kept[o[:512]] = True
        w = (tt >= 5) & (tt <= 90)
        out.append({"id": r["id"], "npeaks": int(len(I)), "dropped_share_5_90": float(I[w & ~kept].sum() / I[w].sum()),
                    "max_dropped_rel": float(I[~kept].max() / I.max()) if (~kept).any() else 0.0,
                    "dropped_in_5_90": int((w & ~kept).sum())})
        print(out[-1], flush=True)
sh = [o["dropped_share_5_90"] for o in out]
print("dropped intensity share in 5-90 deg: median", np.median(sh), "max", np.max(sh))
json.dump(out, open(RUN / "review/reviewer_checks/truncation.json", "w"), indent=1)
