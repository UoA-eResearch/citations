"""Checks raised by the independent review (D5; after the results; exploratory, no verdict changes).

  venv/bin/python -I code/review_checks.py   -> results/tables/review_checks.json

1. The H1 release split by the storage flag, and the September-October part.
2. Nearby versions of the preregistered baseline, and the baseline that would give 7 PJ.
3. The Table 2 comparison (1 Jul - 31 Oct against the 90 days before 1 July) in every year 2018-2025.
4. Major users (the workbook's `Rep Major Users` sheet) over the H1 window against the 90 days before.
5. H3 leaving out one episode at a time, and without the field-production control.
6. H1 pass-through without the four largest |dM| days.
"""
import json
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

P = L.load_panel()
EPS = json.loads((L.TAB / "episodes.json").read_text())["episodes"]
W0, W1 = "2024-07-01", "2024-10-31"
out = {}

# 1. split by storage flag
st = pd.read_csv(L.DATA / "storage_daily.csv", parse_dates=["date"]).set_index("date")
base, _ = L.baseline_median(P, W0)
w = P.loc[W0:W1]
d = (base - w["M"]).dropna()
below = st["below"].reindex(d.index).astype(str).str.lower() == "true"
out["H1_split"] = dict(baseline=base, total_pj=float(d.sum()) / 1000, below_p10_pj=float(d[below].sum()) / 1000,
                       above_p10_pj=float(d[~below].sum()) / 1000, days_below=int(below.sum()), days_above=int((~below).sum()),
                       sep_oct_pj=float(d.loc["2024-09-01":"2024-10-31"].sum()) / 1000,
                       last_day_below=str(d.index[below][-1].date()) if below.any() else None,
                       from_31aug_pj=float(d.loc["2024-08-31":"2024-10-31"].sum()) / 1000,
                       jul1_8_pj=float(d.loc["2024-07-01":"2024-07-08"].sum()) / 1000,
                       days_M_below_1=int((w["M"] < 1).sum()))

# 2. nearby baselines
s = pd.Timestamp(W0)
alt = {}
for days in (30, 60, 120):
    b, n = L.baseline_median(P, W0, days=days)
    alt[f"median_{days}d"] = dict(baseline=b, release_pj=L.release(P, W0, W1, b)[0])
bm = float(P.loc[s - pd.Timedelta(days=90): s - pd.Timedelta(days=1), "M"].mean())
alt["mean_90d"] = dict(baseline=bm, release_pj=L.release(P, W0, W1, bm)[0])
m = w["M"].dropna()
alt["baseline_for_7pj"] = float((7000.0 + m.sum()) / len(m))
out["H1_nearby_baselines"] = alt

# 3. the same comparison every year
yr = {}
for y in range(2018, 2026):
    a0, a1 = pd.Timestamp(f"{y}-07-01"), pd.Timestamp(f"{y}-10-31")
    pre = P.loc[a0 - pd.Timedelta(days=90): a0 - pd.Timedelta(days=1)]
    win = P.loc[a0:a1]
    if len(pre) < 81:
        continue
    dF, dM, dG = (win[c].mean() - pre[c].mean() for c in ("F", "M", "G"))
    yr[str(y)] = dict(dF=float(dF), dM=float(dM), dG=float(dG), d_residual=float(dF - dM - dG))
out["jul_oct_vs_prior90_by_year"] = yr

# 4. major users
wb = openpyxl.load_workbook(L.DATA / "raw" / "ProductionConsumption.xlsx", read_only=True, data_only=True)
ws = wb["Rep Major Users"]
rows = list(ws.iter_rows(values_only=True))
hdr_i = next(i for i, r in enumerate(rows) if r and any(isinstance(c, str) and "Fonterra" in c for c in r))
hdr = [str(c).strip() if c is not None else "" for c in rows[hdr_i]]
recs = []
for r in rows[hdr_i + 1:]:
    if r and r[0] is not None and hasattr(r[0], "year"):
        recs.append(r)
mu = pd.DataFrame(recs, columns=hdr).rename(columns={hdr[0]: "date"})
mu["date"] = pd.to_datetime(mu["date"])
mu = mu.set_index("date").sort_index()
cols = [c for c in hdr[1:] if c and c.lower() not in ("total", "")]
mu = mu[cols].apply(pd.to_numeric, errors="coerce")
pre = mu.loc[s - pd.Timedelta(days=90): s - pd.Timedelta(days=1)]
win = mu.loc[W0:W1]
out["major_users_H1"] = dict(columns=cols, change_by_user={c: float(win[c].mean() - pre[c].mean()) for c in cols},
                             change_total=float(win[cols].sum(axis=1).mean() - pre[cols].sum(axis=1).mean()),
                             days_window=int(len(win)), days_pre=int(len(pre)))

# 5. H3 sensitivity
def pooled(eps, drop_dF=False):
    Xs, ys, gs = [], [], []
    for i, e in enumerate(eps):
        X, y = L.design(P, e["start"], e["end"])
        Xs.append(X.assign(**{f"ep{j}": float(j == i) for j in range(1, len(eps))}))
        ys.append(y)
        gs += [i] * len(y)
    Xp, yp = pd.concat(Xs).reset_index(drop=True), pd.concat(ys).reset_index(drop=True)
    if drop_dF:
        Xp = Xp.drop(columns="dF")
    b = L.passthrough(Xp, yp)
    lo, hi, _ = L.block_boot(Xp, yp, L.passthrough, groups=gs)
    return dict(beta=b, ci=[lo, hi], reg_days=len(yp))


h3 = {"all": pooled(EPS), "without_field_control": pooled(EPS, drop_dF=True)}
for i, e in enumerate(EPS):
    h3[f"without_{e['start']}"] = pooled([x for j, x in enumerate(EPS) if j != i])
out["H3_sensitivity"] = h3

# 6. H1 without the four largest |dM| days
X, y = L.design(P, W0, W1)
top = X["dM0"].abs().sort_values(ascending=False).index[:4]
share = float((X.loc[top, "dM0"] ** 2).sum() / (X["dM0"] ** 2).sum())
keep = ~X.index.isin(top)
out["H1_top4"] = dict(days=[str(t.date()) for t in top], share_of_sum_dM2=share,
                      beta_all=L.passthrough(X, y), beta_without_top4=L.passthrough(X[keep], y[keep]))

(L.TAB / "review_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
