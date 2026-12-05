"""Shared code for the waitlist validation-sweep study (plan.md). Parsing, the abrupt-drop detector, and the district
bootstrap."""
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
RAW, DATA, TAB = RUN / "data" / "raw", RUN / "data", RUN / "results" / "tables"
Q4 = RAW / "waitlist-detail-extract-q4-2025-26.xlsx"
VINTAGES = {"Q3 2024/25 (to Mar 2025)": RAW / "Waitlist-detail-extract.xlsx", "Q1 2025/26": RAW / "Waitlist-detail-extract-Q1-2025-26.xlsx",
            "Q2 2025/26": RAW / "waitlist-detail-extract-q2-25-26.xlsx", "Q3 2025/26": RAW / "waitlist-detail-extract-q3-2025-26.xlsx",
            "Q4 2025/26": Q4}
SEED, B = 20261205, 2000
REL, PCT, MIN_STOCK, MIN_BASE = 0.15, 99.0, 20, 36
WIN = pd.period_range("2024-07", "2026-06", freq="M")
COVID = pd.period_range("2020-03", "2021-12", freq="M")
BASE = pd.period_range("2015-02", "2023-12", freq="M").difference(COVID)
BASE_YEARS = [2015, 2016, 2017, 2018, 2019, 2022, 2023]
SOUTH = ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast", "Southern"]
MAP = {"Cardiology": ["Cardiology"], "Cardiothoracic": ["Cardiothoracic Surgery"], "Dermatology": ["Dermatology"],
       "Ear, Nose & Throat": ["Otorhinolaryngology (ENT)"], "Endoscopy": ["Gastroenterology"],
       "Gastroenterology": ["Gastroenterology"], "General Medicine": ["General Medicine"],
       "General Surgery": ["General Surgery", "Gastroenterological Surgery"], "Gynaecology": ["Gynaecology"],
       "Neurosurgery": ["Neurosurgery"], "Ophthalmology": ["Ophthalmology"],
       "Oral Maxillofacial": ["Maxillo-Facial Surgery", "Dental Surgery"], "Orthopaedics": ["Orthopaedic Surgery"],
       "Paediatric Cardiology": ["Specialist Paediatric Cardiology"], "Paediatric Medicine": ["Paediatric Medicine"],
       "Paediatric Surgery": ["Specialist Paediatric Surgery [Others]"],
       "Pain": ["Anaesthesia service(s) and Pain Management"],
       "Plastics": ["Plastic Surgery [excluding burns]", "Burns Surgery"], "Renal Medicine": ["Renal Medicine"],
       "Respiratory": ["Respiratory Medicine"], "Thoracic": ["Thoracic Surgery"], "Urology": ["Urology"],
       "Vascular": ["Vascular Surgery"]}


def _num(s):
    """'<5' -> NaN (masked); numeric strings -> float."""
    s = s.astype(str).str.strip()
    return pd.to_numeric(s.where(s != "<5"), errors="coerce"), s.eq("<5")


def load_sheet(path, sheet):
    d = pd.read_excel(path, sheet_name=sheet, dtype=str, keep_default_na=False)
    d.columns = [c.strip() for c in d.columns]
    d["month"] = pd.to_datetime(d["Month End Date"]).dt.to_period("M")
    d["U"], d["U_masked"] = _num(d["Waiting under 120 days"])
    d["T"], d["T_masked"] = _num(d["Total Waiting"])
    return d


def fsa_long(path=Q4, impute=None):
    """Long-waiter stock L = T - U per district x specialty x month. impute=None masks '<5' (NaN); a number imputes it."""
    d = load_sheet(path, "FSA Waitlist")
    if impute is not None:
        d.loc[d["U_masked"], "U"] = impute
        d.loc[d["T_masked"], "T"] = impute
    d["L"] = d["T"] - d["U"]
    if impute is not None:
        d["L"] = d["L"].clip(lower=0)
    return d


def wide(d, col, keys=("District", "Specialty")):
    """cells x months matrix (full monthly index), NaN where absent or masked."""
    w = d.groupby(list(keys) + ["month"])[col].sum(min_count=1).unstack("month")
    allm = pd.period_range(d["month"].min(), d["month"].max(), freq="M")
    return w.reindex(columns=allm)


def thresholds(Dw, base_months, pct=PCT, min_base=MIN_BASE):
    """Per-row percentile of D over base months (type 7); NaN when fewer than min_base defined values."""
    X = Dw.loc[:, Dw.columns.isin(base_months)].to_numpy(float)
    n = np.sum(~np.isnan(X), axis=1)
    with np.errstate(all="ignore"):
        q = np.nanpercentile(X, pct, axis=1)
    q[n < min_base] = np.nan
    return pd.Series(q, index=Dw.index), pd.Series(n, index=Dw.index)


def flags(Lw, thr, months, rel=REL, min_stock=MIN_STOCK):
    """Boolean frame (rows x months): flaggable & D > rel*L(t-1) & D > thr. Also returns the flaggable mask and D."""
    Lprev = Lw.shift(1, axis=1)
    D = Lprev - Lw
    cols = [m for m in months if m in Lw.columns]
    Dm, Pm = D[cols], Lprev[cols]
    ok = Dm.notna() & Pm.notna() & (Pm >= min_stock) & thr.notna().to_numpy()[:, None]
    f = ok & (Dm > rel * Pm) & (Dm.gt(thr, axis=0))
    return f, ok, D


def loo_baseline_flags(Lw, Dw, rel=REL, pct=PCT, min_stock=MIN_STOCK):
    """Leave-one-year-out baseline flags: each baseline year flagged with percentiles from the other baseline years.
    Eligibility (>= MIN_BASE baseline months) is judged on the full baseline."""
    _, nfull = thresholds(Dw, BASE, pct)
    F, OK = [], []
    for y in BASE_YEARS:
        ym = [m for m in BASE if m.year == y]
        other = [m for m in BASE if m.year != y]
        thr, _ = thresholds(Dw, other, pct, min_base=1)
        thr[nfull < MIN_BASE] = np.nan
        f, ok, _ = flags(Lw, thr, ym, rel, min_stock)
        F.append(f); OK.append(ok)
    return pd.concat(F, axis=1), pd.concat(OK, axis=1)


def district_boot(per_district, stat, b=B, seed=SEED):
    """per_district: DataFrame indexed by district with additive columns; stat(sum_row) -> float. Percentile CI."""
    rng = np.random.default_rng(seed)
    idx = per_district.index.to_numpy()
    vals = per_district.to_numpy(float)
    out = []
    for _ in range(b):
        s = vals[rng.integers(0, len(idx), len(idx))].sum(axis=0)
        v = stat(pd.Series(s, index=per_district.columns))
        if np.isfinite(v):
            out.append(v)
    out = np.array(out)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), int(len(out))


def verdict_share(a, lo, hi):
    if a >= 0.25 and lo >= 0.15:
        return "Supported"
    if hi < 0.25:
        return "Refuted"
    return "Inconclusive"


def verdict_rr(rr, lo, hi):
    if rr >= 4 and lo > 1:
        return "Supported"
    if hi < 4:
        return "Refuted"
    return "Inconclusive"


def verdict_conv(w, lo, hi):
    if w <= 0.50 and hi < 0.75:
        return "Supported"
    if lo > 0.50:
        return "Refuted"
    return "Inconclusive"


# ---- D1: trend-adjusted detector (chosen after the synthetic check, before any real data) ---------------------------
HALF = 6        # local-trend window: t-6..t+6, excluding t
MIN_LOCAL = 6   # at least 6 defined neighbouring changes


def excess(Lw, half=HALF, min_local=MIN_LOCAL):
    """e(t) = r(t) - median of r over t-half..t+half excluding t, with r(t) = log((L(t)+1)/(L(t-1)+1)).
    Returns (e, r) frames (rows x months)."""
    r = np.log((Lw + 1) / (Lw.shift(1, axis=1) + 1))
    R = r.to_numpy(float)
    E = np.full_like(R, np.nan)
    n = R.shape[1]
    for t in range(n):
        lo, hi = max(0, t - half), min(n, t + half + 1)
        nb = np.concatenate([R[:, lo:t], R[:, t + 1:hi]], axis=1)
        cnt = np.sum(~np.isnan(nb), axis=1)
        with np.errstate(all="ignore"):
            med = np.nanmedian(nb, axis=1)
        med[cnt < min_local] = np.nan
        E[:, t] = R[:, t] - med
    return pd.DataFrame(E, index=Lw.index, columns=Lw.columns), r


def thresholds_e(Ew, base_months, pct=100 - PCT, min_base=MIN_BASE):
    """Per-row low percentile (1st) of e over base months; NaN when fewer than min_base defined values."""
    return thresholds(Ew, base_months, pct, min_base)


def flags_e(Lw, Ew, thr, months, rel=REL, min_stock=MIN_STOCK):
    """Trend-adjusted flag: L(t-1) >= min_stock & e < log(1-rel) & e < thr (the cell's 1st percentile)."""
    Lprev = Lw.shift(1, axis=1)
    D = Lprev - Lw
    cols = [m for m in months if m in Lw.columns]
    Em, Pm = Ew[cols], Lprev[cols]
    ok = Em.notna() & Pm.notna() & (Pm >= min_stock) & Lw[cols].notna() & thr.notna().to_numpy()[:, None]
    f = ok & (Em < np.log(1 - rel)) & (Em.lt(thr, axis=0))
    return f, ok, D


def loo_baseline_flags_e(Lw, Ew, rel=REL, pct=100 - PCT, min_stock=MIN_STOCK):
    _, nfull = thresholds(Ew, BASE, pct)
    F, OK = [], []
    for y in BASE_YEARS:
        ym = [m for m in BASE if m.year == y]
        other = [m for m in BASE if m.year != y]
        thr, _ = thresholds(Ew, other, pct, min_base=1)
        thr[nfull < MIN_BASE] = np.nan
        f, ok, _ = flags_e(Lw, Ew, thr, ym, rel, min_stock)
        F.append(f); OK.append(ok)
    return pd.concat(F, axis=1), pd.concat(OK, axis=1)
