"""Large district-month falls in the window: cell decomposition, persistence, flags, and other vintages."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

z = np.load(R.CACHE / "core.npz"); k = json.load(open(R.CACHE / "keys.json"))
cells = [tuple(c) for c in k["cells"]]; dists = k["dists"]
Li, Lm, Ld, ed = z["Li"], z["Lm"], z["Ld"], z["ed"]
W = R.WIN
nat = np.nansum(Li, 0)
# all district-month falls in the window, sorted by size
falls = []
for i, d in enumerate(dists):
    for t in W:
        falls.append((float(Ld[i, t - 1] - Ld[i, t]), d, R.lab(t), float(Ld[i, t - 1]), float(Ld[i, t]), round(float(ed[i, t]), 3)))
falls.sort(reverse=True)
print("largest district-month falls in window:")
for x in falls[:12]:
    print("  ", x)
F = 8192.0
for d, m in (("Auckland", "2024-10"), ("Hawke's Bay", "2025-02"), ("Lakes", "2026-04"), ("South Canterbury", "2026-06")):
    i = dists.index(d); t = R.mi(m)
    ser = {R.lab(s): float(Ld[i, s]) for s in range(t - 4, min(R.NM, t + 8))}
    print(d, m, "series", ser)
    rows = [(cells[j][1], float(Li[j, t - 1]), float(Li[j, t])) for j, c in enumerate(cells) if c[0] == d]
    rows = sorted(rows, key=lambda x: -(x[1] - x[2]) if not np.isnan(x[1] - x[2]) else 0)[:6]
    print("   top cells", rows)
# Share of F: these two district-month drops
a = dists.index("Auckland"); h = dists.index("Hawke's Bay")
tot2 = (Ld[a, R.mi("2024-09")] - Ld[a, R.mi("2024-10")]) + (Ld[h, R.mi("2025-01")] - Ld[h, R.mi("2025-02")])
print("two drops total", tot2, "share of F", tot2 / F)
# Jun24 -> Jun26 change per district
print("district change Jun24->Jun26:", sorted([(float(Ld[i, R.mi('2024-06')] - Ld[i, R.mi('2026-06')]), d) for i, d in enumerate(dists)], reverse=True)[:8])
