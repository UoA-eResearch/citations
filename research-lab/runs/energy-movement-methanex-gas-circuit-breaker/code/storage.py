"""National controlled hydro storage S(t) in GWh, its date-wise 10th percentile, and dry episodes (plan.md section 0).

  venv/bin/python -I code/storage.py   -> data/storage_daily.csv, results/tables/episodes.json, coverage_storage.json,
                                          specific_energy.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

H = L.DATA / "raw" / "hmd"
LAKES = {"TPO": "NI_TPO_Storage_LakeTaupo", "WKA": "NI_WKA_Storage_LakeWaikaremoana", "TKA": "SI_TKA_Storage_LakeTekapo",
         "PKI": "SI_PKI_Storage_LakePukaki", "HWE": "SI_HWE_Storage_LakeHawea", "TAU": "SI_TAU_Storage_LakeTeAnau",
         "MAN": "SI_MAN_Storage_LakeManapouri"}
cap = pd.read_csv(H / "20251231_EnergyStorageCapacity(DerivedForScheme).csv", dtype={"SiteCode": str},
                  keep_default_na=False, na_values=[""])
cap["Date"] = pd.to_datetime(cap["Date"])
se = {}
for k in LAKES:
    c = cap[(cap["SiteCode"] == k) & (cap["Date"].dt.year.between(2000, 2025))]
    r = (c["ActiveStorageCapacityScheme_GigaWattHours"] / c["ActiveStorageCapacityScheme_MillionCubicMeters"]).replace([np.inf, -np.inf], np.nan).dropna()
    r = r[r > 0]
    se[k] = dict(gwh_per_mm3=float(r.median()), min=float(r.min()), max=float(r.max()), days=int(len(r)))
(L.TAB / "specific_energy.json").write_text(json.dumps(se, indent=1))

days = pd.date_range("2000-01-01", "2025-12-31", freq="D")
series, cov_lake = {}, {}
for k, f in LAKES.items():
    d = pd.read_csv(H / f"{f}.csv", keep_default_na=False, na_values=[""])
    d["Date"] = pd.to_datetime(d["Date"])
    v = pd.to_numeric(d.iloc[:, 3], errors="coerce")  # "Active storage (Mm³)"
    s = pd.Series(v.values, index=d["Date"]).groupby(level=0).last().reindex(days)
    raw_ok = int(s.notna().sum())
    s = s.ffill(limit=3)
    series[k] = s * se[k]["gwh_per_mm3"]
    cov_lake[k] = dict(days=len(days), raw_days=raw_ok, after_ffill=int(s.notna().sum()))
S = pd.DataFrame(series)
total = S.sum(axis=1, min_count=len(LAKES))
# date-wise 10th percentile, pooled 2000-2025 within +-7 days (on a 365-day calendar; 29 Feb maps to 28 Feb)
doy = np.array([(pd.Timestamp(2001, d.month, 28 if (d.month == 2 and d.day == 29) else d.day)).dayofyear for d in days])
vals = total.values
p10 = np.full(366, np.nan)
for d0 in range(1, 366):
    dist = np.minimum(np.abs(doy - d0), 365 - np.abs(doy - d0))
    w = vals[(dist <= 7) & np.isfinite(vals)]
    p10[d0] = np.percentile(w, 10) if len(w) else np.nan
thr = pd.Series(p10[doy], index=days)
below = (total < thr) & total.notna()
out = pd.DataFrame({"S_gwh": total, "p10_gwh": thr, "below": below})
out.index.name = "date"
out.to_csv(L.DATA / "storage_daily.csv")

# episodes: runs of >= 21 consecutive below days in 2018-2025; merge runs separated by < 7 days
b = below.loc["2018-01-01":"2025-12-31"]
runs, start = [], None
for t, v in b.items():
    if v and start is None:
        start = t
    if not v and start is not None:
        runs.append([start, t - pd.Timedelta(days=1)]); start = None
if start is not None:
    runs.append([start, b.index[-1]])
long = [r for r in runs if (r[1] - r[0]).days + 1 >= 21]   # plan: at least 21 consecutive below days ...
merged = []
for r in long:                                               # ... then episodes separated by fewer than 7 days merge
    if merged and (r[0] - merged[-1][1]).days - 1 < 7:
        merged[-1][1] = r[1]
    else:
        merged.append(list(r))
eps = [dict(start=str(s.date()), end=str(e.date()), days=(e - s).days + 1) for s, e in merged]
s1825 = total.loc["2018-01-01":"2025-12-31"]
cov = {"HMD storage days 2018-2025 (all seven lakes defined)": dict(attempted=len(s1825), ok=int(s1825.notna().sum()),
                                                                    drop_reasons={"a lake missing after 3-day fill": int(s1825.isna().sum())}),
       "HMD storage days 2000-2025 (percentile base)": dict(attempted=len(total), ok=int(total.notna().sum()),
                                                            drop_reasons={"a lake missing after 3-day fill": int(total.isna().sum())})}
(L.TAB / "coverage_storage.json").write_text(json.dumps(cov, indent=1))
(L.TAB / "episodes.json").write_text(json.dumps(dict(episodes=eps, runs_before_merge=len(runs), lakes=cov_lake,
                                                     share_2018_2025_defined=float(s1825.notna().mean())), indent=1))
print(json.dumps(dict(episodes=eps, share_defined=float(s1825.notna().mean()), lakes=cov_lake, specific_energy=se), indent=1)[:3000])
