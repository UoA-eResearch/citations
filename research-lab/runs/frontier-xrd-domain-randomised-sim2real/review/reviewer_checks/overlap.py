"""Reviewer: estimate compound overlap between the benchmarks and the Materials Project TRAINING split.
- opXRD-98: exact reduced formulas from the benchmark's own manifest.
- RRUFF-325: ideal end-member formulas hand-mapped by the reviewer from mineral names (None where the mineral is a
  solid solution or too complex to map reliably). An exact (reduced formula, extinction group) match in the training
  split counts as overlap. Exploratory; the mapping is the reviewer's, not a database's.
Then compares arm A and arm B accuracy between overlapping and non-overlapping patterns (cluster bootstrap by mineral)."""
import csv, hashlib, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np, h5py
from pymatgen.core import Composition

RUN = Path(sys.argv[1]); OUT = RUN / "review/reviewer_checks"
F = {
 "Adamite": "Zn2AsO5H", "Afwillite": "Ca3Si2O10H6", "Alacranite": "As8S9", "Allactite": "Mn7As2O16H8",
 "Anglesite": "PbSO4", "Aragonite": "CaCO3", "Argentojarosite": "AgFe3S2O14H6", "Arsenopyrite": "FeAsS",
 "AxiniteFe": "Ca2FeAl2BSi4O16H", "Bahianite": "Al5Sb3O16H2", "Barylite": "BaBe2Si2O7", "Barysilite": "Pb8MnSi6O21",
 "BastnasiteCe": "CeCO3F", "Beryl": "Be3Al2Si6O18", "Bismutotantalite": "BiTaO4", "Bobjonesite": "VSO8H6",
 "Boracite": "Mg3B7O13Cl", "Boussingaultite": "N2H20MgS2O14", "Braunite": "Mn7SiO12", "Brochantite": "Cu4SO10H6",
 "Brookite": "TiO2", "Carrollite": "CuCo2S4", "Cassiterite": "SnO2", "Celestine": "SrSO4", "Cerussite": "PbCO3",
 "Childrenite": "FeAlPO7H4", "Chloritoid": "FeAl2SiO7H2", "ChurchiteY": "YPO6H4", "Claringbullite": "Cu4FClO6H6",
 "Clinoatacamite": "Cu2ClO3H3", "Clinohedrite": "CaZnSiO5H2", "Cobaltomenite": "CoSeO5H4", "Colemanite": "CaB3O8H5",
 "ColumbiteFe": "FeNb2O6", "Correianevesite": "Fe3P2O11H6", "Covellite": "CuS", "Cuspidine": "Ca4Si2O7F2",
 "Datolite": "CaBSiO5H", "Diaboleite": "Pb2CuCl2O4H4", "Dolerophanite": "Cu2SO5", "Dolomite": "CaMgC2O6",
 "Elpidite": "Na2ZrSi6O18H6", "Enargite": "Cu3AsS4", "Eosphorite": "MnAlPO7H4", "Epididymite": "NaBeSi3O8H",
 "Epidote": "Ca2Al2FeSi3O13H", "Esperite": "PbCa3Zn4Si4O16", "Fairfieldite": "Ca2MnP2O10H4", "Famatinite": "Cu3SbS4",
 "Finnemanite": "Pb5As3O9Cl", "FluorapophylliteK": "KCa4Si8O28FH16", "Fluorite": "CaF2", "Gersdorffite": "NiAsS",
 "Gillardite": "Cu3NiCl2O6H6", "Glaucophane": "Na2Mg3Al2Si8O24H2", "Hedenbergite": "CaFeSi2O6", "Hematite": "Fe2O3",
 "Hubnerite": "MnWO4", "Hurlbutite": "CaBe2P2O8", "Jacobsite": "MnFe2O4", "Johannsenite": "CaMnSi2O6",
 "Kottigite": "Zn3As2O16H16", "Krohnkite": "Na2CuS2O10H4", "Krupkaite": "PbCuBi3S6", "Lammerite": "Cu3As2O8",
 "Langite": "Cu4SO12H10", "Laurite": "RuS2", "Leucophanite": "NaCaBeSi2O6F", "Leucophoenicite": "Mn7Si3O14H2",
 "Liebenbergite": "Ni2SiO4", "Magnesiotaaffeite2N2S": "Mg3BeAl8O16", "Magnetite": "Fe3O4", "Mascagnite": "N2H8SO4",
 "Metarossite": "CaV2O8H4", "Metazeunerite": "CuU2As2O20H16", "Microcline": "KAlSi3O8", "Moissanite": "SiC",
 "Mullite": "Al6Si2O13", "Nadorite": "PbSbO2Cl", "Natrolite": "Na2Al2Si3O12H4", "Nordenskioldine": "CaSnB2O6",
 "Olmiite": "CaMnSiO5H2", "Orthoclase": "KAlSi3O8", "Palermoite": "Li2SrAl4P4O20H4", "Parabutlerite": "FeSO7H5",
 "Paralaurionite": "PbClOH", "Pararealgar": "AsS", "Paravauxite": "FeAl2P2O18H18", "Pectolite": "NaCa2Si3O9H",
 "Penikisite": "BaMg2Al2P3O15H3", "Phosphoferrite": "Fe3P2O11H6", "Prehnite": "Ca2Al2Si3O12H2",
 "Prosopite": "CaAl2F4O4H4", "Pseudowollastonite": "CaSiO3", "Pyrobelonite": "PbMnVO5H", "Pyromorphite": "Pb5P3O12Cl",
 "Quartz": "SiO2", "Realgar": "AsS", "Retgersite": "NiSO10H12", "Rhodochrosite": "MnCO3", "Roselite": "Ca2CoAs2O10H4",
 "Rynersonite": "CaTa2O6", "Schaurteite": "Ca3GeS2O17H12", "Scheelite": "CaWO4", "Scottyite": "BaCu2Si2O7",
 "Seligmannite": "PbCuAsS3", "Sillimanite": "Al2SiO5", "Simonkolleite": "Zn5O9Cl2H10", "Sinhalite": "MgAlBO4",
 "Skutterudite": "CoAs3", "Spherocobaltite": "CoCO3", "StillwelliteCe": "CeBSiO5", "Stolzite": "PbWO4",
 "Stromeyerite": "AgCuS", "Strontianite": "SrCO3", "Struvite": "NH16MgPO10", "Talmessite": "Ca2MgAs2O10H4",
 "TantaliteMn": "MnTa2O6", "Tavorite": "LiFePO5H", "Terlinguaite": "Hg2ClO", "Tetradymite": "Bi2Te2S",
 "Topaz": "Al2SiO4F2", "Tremolite": "Ca2Mg5Si8O24H2", "Tsumebite": "Pb2CuPSO9H", "Vanadinite": "Pb5V3O12Cl",
 "Variscite": "AlPO6H4", "Volborthite": "Cu3V2O11H6", "Wagnerite": "Mg2PO4F", "Walstromite": "BaCa2Si3O9",
 "Wendwilsonite": "Ca2MgAs2O10H4", "Whewellite": "CaC2O5H2", "Witherite": "BaCO3", "Wittichenite": "Cu3BiS3",
 "Wollastonite": "CaSiO3", "Wulfenite": "PbMoO4", "Xanthoconite": "Ag3AsS3", "Yttriumaluminumgarnet": "Y3Al5O12",
 "Zincolibethenite": "CuZnPO5H",
}
def red(f):
    try:
        return Composition(f).reduced_formula
    except Exception:
        return None

z = np.load(RUN / "data/peaks/all.npz")
ok = z["status"] == 0
form = z["formula"][ok]; eg = z["eg"][ok].astype(int)
val = np.array([int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 == 0 for f in form])
cache = {}
idx = defaultdict(lambda: {"train": set(), "val": set()})
for f, e, v in zip(form, eg, val):
    r = cache.get(f) or cache.setdefault(f, red(f))
    idx[r]["val" if v else "train"].add(int(e))
P = np.load(RUN / "data/eval_probs_main.npz", allow_pickle=False)
def hits(arm, bm, y, k):
    p = np.mean([P[f"{arm}_s{s}__{bm}"].astype(np.float64) for s in range(3)], 0)
    return (np.argsort(-p, 1)[:, :k] + 1 == y[:, None]).any(1)

def cboot(d, cl, seed=11, nb=10000):
    u, inv = np.unique(cl, return_inverse=True); rng = np.random.default_rng(seed)
    res = []
    return None

def summarise(bm, y, status, clusters):
    out = {}
    for arm in ("A", "B", "C4", "C8"):
        for k in (1, 5):
            h = hits(arm, bm, y, k)
            out[f"{arm}_top{k}"] = {s: [round(float(h[status == s].mean()), 4) if (status == s).any() else None, int((status == s).sum())]
                                    for s in ("formula+eg in train", "formula in train, other eg only", "no formula match", "unmapped")}
    # cluster bootstrap: (A-B) gap in overlap vs no-match, Top-5
    hA, hB = hits("A", bm, y, 5).astype(float), hits("B", bm, y, 5).astype(float)
    m1 = status == "formula+eg in train"; m0 = (status == "no formula match") | (status == "formula in train, other eg only")
    rng = np.random.default_rng(5); cl = np.array(clusters); u = np.unique(cl)
    stats = {"A_top5_overlap_minus_nonoverlap": [], "AminusB_overlap_minus_nonoverlap": []}
    groups = {c: np.flatnonzero(cl == c) for c in u}
    for _ in range(5000):
        pick = np.concatenate([groups[c] for c in rng.choice(u, len(u))])
        a1, a0 = pick[m1[pick]], pick[m0[pick]]
        if len(a1) == 0 or len(a0) == 0: continue
        stats["A_top5_overlap_minus_nonoverlap"].append(hA[a1].mean() - hA[a0].mean())
        stats["AminusB_overlap_minus_nonoverlap"].append((hA[a1] - hB[a1]).mean() - (hA[a0] - hB[a0]).mean())
    out["cluster_boot"] = {k: {"point": round(float(np.mean(hA[m1]) - np.mean(hA[m0])) if k.startswith("A_top5") else float((hA[m1]-hB[m1]).mean() - (hA[m0]-hB[m0]).mean()), 4),
                               "ci95": [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])]} for k, v in stats.items()}
    return out

res = {}
# RRUFF-325
with h5py.File(RUN / "data/raw/bench/benchmark_payloads/RRUFF_usable_plus_recoverable_325_with_labels_maxnorm.hdf5", "r") as h:
    mins = [m.decode() for m in h["minerals"][:]]; y = h["y_test"][:].astype(int)
status, per_min = [], {}
for m, t in zip(mins, y):
    f = F.get(m)
    if f is None:
        s = "unmapped"
    else:
        r = red(f); e = idx.get(r)
        if e and t in e["train"]:
            s = "formula+eg in train"
        elif e and e["train"]:
            s = "formula in train, other eg only"
        else:
            s = "no formula match"
        per_min[m] = {"formula": r, "true_eg": int(t), "mp_train_egs": sorted(e["train"]) if e else [], "mp_val_egs": sorted(e["val"]) if e else [], "status": s}
    status.append(s)
status = np.array(status)
res["RRUFF-325"] = {"minerals_total": len(set(mins)), "minerals_mapped": len({m for m in mins if m in F}),
                    "patterns_by_status": {s: int((status == s).sum()) for s in np.unique(status)},
                    "minerals_by_status": {s: len({m for m, st in zip(mins, status) if st == s}) for s in np.unique(status)},
                    **summarise("RRUFF-325", y, status, mins)}
res["RRUFF-325_per_mineral"] = per_min
# opXRD-98
o = np.load(RUN / "data/raw/bench/benchmark_payloads/opxrd/opxrd_cukalpha_10_80_maxnorm.npz", allow_pickle=False)
man = {r["record"]: r for r in csv.DictReader(open(RUN / "data/raw/bench/benchmark_payloads/opxrd/opxrd_cukalpha_10_80_manifest.csv"))}
yo = o["eg"].astype(int); st, fo = [], []
for rec, t in zip(o["record"], yo):
    r = red(man[str(rec)]["reduced_formula"]); fo.append(r); e = idx.get(r)
    st.append("formula+eg in train" if e and t in e["train"] else ("formula in train, other eg only" if e and e["train"] else "no formula match"))
st = np.array(st)
res["opXRD-98"] = {"patterns_by_status": {s: int((st == s).sum()) for s in np.unique(st)}, "distinct_formulas": len(set(fo)),
                   **summarise("opXRD-98", yo, st, fo)}
json.dump(res, open(OUT / "overlap.json", "w"), indent=1)
for bm in ("RRUFF-325", "opXRD-98"):
    print(bm, json.dumps({k: v for k, v in res[bm].items()}, indent=0)[:3000])
