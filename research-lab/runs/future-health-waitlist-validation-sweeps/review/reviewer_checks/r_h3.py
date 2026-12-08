"""H3 recomputation (flagged W and the unflagged-fall placebo) with the reviewer's own elective reader."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

MAP = {"Cardiology": ["Cardiology"], "Cardiothoracic": ["Cardiothoracic Surgery"], "Dermatology": ["Dermatology"],
       "Ear, Nose & Throat": ["Otorhinolaryngology (ENT)"], "Endoscopy": ["Gastroenterology"], "Gastroenterology": ["Gastroenterology"],
       "General Medicine": ["General Medicine"], "General Surgery": ["General Surgery", "Gastroenterological Surgery"],
       "Gynaecology": ["Gynaecology"], "Neurosurgery": ["Neurosurgery"], "Ophthalmology": ["Ophthalmology"],
       "Oral Maxillofacial": ["Maxillo-Facial Surgery", "Dental Surgery"], "Orthopaedics": ["Orthopaedic Surgery"],
       "Paediatric Cardiology": ["Specialist Paediatric Cardiology"], "Paediatric Medicine": ["Paediatric Medicine"],
       "Paediatric Surgery": ["Specialist Paediatric Surgery [Others]"], "Pain": ["Anaesthesia service(s) and Pain Management"],
       "Plastics": ["Plastic Surgery [excluding burns]", "Burns Surgery"], "Renal Medicine": ["Renal Medicine"],
       "Respiratory": ["Respiratory Medicine"], "Thoracic": ["Thoracic Surgery"], "Urology": ["Urology"], "Vascular": ["Vascular Surgery"]}
z = np.load(R.CACHE / "core.npz"); k = json.load(open(R.CACHE / "keys.json"))
cells = [tuple(c) for c in k["cells"]]
Lm, e, thr = z["Lm"], z["e"], z["thr"]
ecells, _, Ue, _ = R.load(R.CACHE / "el_q4.csv", impute=2)
eidx = {c: i for i, c in enumerate(ecells)}
espec = set(c[1] for c in ecells)
missing = sorted(set(sum(MAP.values(), [])) - espec)
print("mapped elective names absent from the sheet:", missing)
W = R.WIN
f, ok = R.detect(Lm, e, thr, W)
D = np.full_like(Lm, np.nan); D[:, 1:] = Lm[:, :-1] - Lm[:, 1:]
J26 = R.mi("2026-06")


def conv(i, t):
    dn, sp = cells[i]
    keys = [eidx[(dn, s)] for s in MAP.get(sp, []) if (dn, s) in eidx]
    if not keys:
        return None
    E = np.where((~np.isnan(Ue[keys])).any(0), np.nansum(Ue[keys], 0), np.nan)
    if np.isnan(E[t]):
        return None
    fut = [E[t + h] for h in (1, 2, 3) if not np.isnan(E[t + h])]
    if not fut:
        return None
    return max(x - E[t] for x in fut) >= 0.10 * D[i, t]


fl, pl = [], []
for i in range(Lm.shape[0]):
    for j, t in enumerate(W):
        if not ok[i, j] or t + 3 > J26 or cells[i][1] not in MAP:
            continue
        c = conv(i, t)
        if c is None:
            continue
        if f[i, j]:
            fl.append((D[i, t], c))
        elif D[i, t] > 0:
            pl.append((D[i, t], c))
fl, pl = np.array(fl, float), np.array(pl, float)
print("flagged tested", len(fl), "W", (fl[:, 0] * fl[:, 1]).sum() / fl[:, 0].sum())
print("placebo n", len(pl), "W", (pl[:, 0] * pl[:, 1]).sum() / pl[:, 0].sum(), "median D flagged", np.median(fl[:, 0]), "placebo", np.median(pl[:, 0]))
# placebo restricted to falls of comparable size (D >= 20)
m = pl[:, 0] >= 20
print("placebo D>=20 n", int(m.sum()), "W", (pl[m, 0] * pl[m, 1]).sum() / pl[m, 0].sum())
