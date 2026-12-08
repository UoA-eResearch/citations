"""Reviewer: H1 under differential suppression treatments (not in the plan): suppressed rows counted 1 in Q1-Q2
units and 3 in Q4-Q5 units (2 in Q3), the extreme against Supported; and a milder version 1.5 / 2.5.
Also a B = 99 TA cluster bootstrap of the primary with independent code. Run: venv/bin/python -I ...
"""
import json, os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm, warnings
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parent
U = pd.read_csv(OUT / "h1_units_reviewer.csv", dtype={"unit": str})
A = U[U.decile.notna() & (U.hh >= 1) & U.ta.notna() & U.ur.notna()].copy().reset_index(drop=True)
A["q"] = np.ceil(A.decile / 2)
def X_of(a):
    cols = [pd.Series(1.0, index=a.index, name="c")] + [(a.q == v).astype(float).rename(f"q{v}") for v in (1, 2, 3, 4)]
    cols += [pd.get_dummies(a.ta, prefix="ta", drop_first=True, dtype=float), pd.get_dummies(a.ur, prefix="ur", drop_first=True, dtype=float)]
    return pd.concat(cols, axis=1)
def fit(a, y):
    m = sm.NegativeBinomial(np.asarray(y, float), X_of(a), loglike_method="nb2", offset=np.log(a.hh.values))
    r = m.fit(method="bfgs", maxiter=3000, disp=0)
    return float(np.exp(r.params["q1"]))
res = {}
for name, (lo, mid, hi) in {"extreme_1_2_3": (1, 2, 3), "mild_1.5_2_2.5": (1.5, 2, 2.5)}.items():
    m = np.where(A.q <= 2, lo, np.where(A.q >= 4, hi, mid))
    y = A.known + m * A.nsup
    res[name] = dict(rr=fit(A, y), total=float(y.sum()))
rng = np.random.default_rng(7)
tas = A.ta.unique(); idx = {t: np.flatnonzero(A.ta.values == t) for t in tas}
bs = []
for b in range(99):
    pick = rng.choice(tas, len(tas), replace=True)
    rows = np.concatenate([idx[t] for t in pick])
    B = A.iloc[rows].reset_index(drop=True).assign(ta=np.concatenate([[f"b{k}"] * len(idx[t]) for k, t in enumerate(pick)]))
    try: bs.append(fit(B, B.mid))
    except Exception: pass
bs = np.array(bs)
res["boot99_primary"] = dict(n=len(bs), lo=float(np.quantile(bs, 0.025)), hi=float(np.quantile(bs, 0.975)), median=float(np.median(bs)))
json.dump(res, open(OUT / "h1_adversarial_suppression.json", "w"), indent=1)
print(json.dumps(res, indent=1))
