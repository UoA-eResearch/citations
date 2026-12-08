"""How noisy were D1's synthetic worlds compared with the real cells? Re-generates cells with the generator described
in code/synthetic_checks.py (log random walk, AR(1) phi 0.5, innovation sd 0.06; no sweeps) and reports the share of
2022-23 flaggable months with e < ln 0.85 (the '15% rule'), against the real data's 24.1%."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_core as R  # noqa: E402

rng = np.random.default_rng(1)
n = 600
L = np.zeros((n, R.NM))
for i in range(n):
    x, eps = np.log(np.exp(rng.uniform(np.log(15), np.log(800)))), 0.0
    for t in range(R.NM):
        drift = 0.004 if t < R.mi("2017-01") else (0.012 if t < R.mi("2024-07") else -0.02)
        eps = 0.5 * eps + rng.normal(0, 0.06); x += drift
        L[i, t] = np.round(np.exp(x + eps))
e, r = R.excess(L)
b = [t for t in R.BASE if 2015 + t // 12 in (2022, 2023)]
okm = (L[:, np.array(b) - 1] >= 20)
print("synthetic 15%-rule rate, 2022-23:", float((e[:, b] < R.LOG85)[okm].mean()))
print("synthetic sd of r:", float(np.nanstd(r[:, 1:])))
z = np.load(R.CACHE / "core.npz"); Lr = z["Lm"]
rr = np.full_like(Lr, np.nan); rr[:, 1:] = np.log((Lr[:, 1:] + 1) / (Lr[:, :-1] + 1))
m = (Lr[:, np.array(b) - 1] >= 20)
print("real sd of r (2022-23, L(t-1)>=20):", float(np.nanstd(rr[:, b][m])), " synthetic same:", float(np.nanstd(r[:, b][okm])))
