"""Daily panel from the GIC workbook (plan.md section 0) plus format checks (section 3).

  venv/bin/python -I code/build_panel.py   -> data/panel.csv, results/tables/panel_checks.json, coverage_panel.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

raw = pd.read_excel(L.DATA / "raw" / "ProductionConsumption.xlsx", sheet_name="Prod_Cons", dtype=object)
raw["date"] = pd.to_datetime(raw["Date"].astype(str), format="ISO8601", errors="coerce")
bad_dates = int(raw["date"].isna().sum())
raw = raw[raw["date"].notna()].copy()
dups = int(raw["date"].duplicated().sum())
raw = raw.drop_duplicates("date", keep="first").set_index("date").sort_index()
full = pd.date_range(raw.index.min(), raw.index.max(), freq="D")
gaps = [str(d.date()) for d in full.difference(raw.index)]
raw = raw.reindex(full)
cols = L.M_COLS + L.G_COLS + L.F_COLS
num = {}
nonnum = {}
for c in cols:
    s = raw[c]
    v = pd.to_numeric(s, errors="coerce")
    nonnum[c] = int((s.notna() & v.isna()).sum())
    num[c] = v
P = pd.DataFrame(num, index=full)
neg = {c: int((P[c] < 0).sum()) for c in cols}
missing = {c: int(P[c].isna().sum()) for c in cols}
miss_year = {c: {str(y): int(n) for y, n in P[c].isna().groupby(P.index.year).sum().items() if n} for c in cols}
# A sum is defined only when every component is present (a blank is missing, not zero).
P["M"] = P[L.M_COLS].sum(axis=1, min_count=len(L.M_COLS))
P["G"] = P[L.G_COLS].sum(axis=1, min_count=len(L.G_COLS))
P["F"] = P[L.F_COLS].sum(axis=1, min_count=len(L.F_COLS))
P.index.name = "date"
P.to_csv(L.DATA / "panel.csv")
checks = dict(first=str(full[0].date()), last=str(full[-1].date()), days=len(full), unparseable_dates=bad_dates,
              duplicate_dates=dups, date_gaps=gaps, non_numeric_cells=nonnum, negative_cells=neg,
              missing_cells=missing, missing_by_year=miss_year,
              days_with_M=int(P["M"].notna().sum()), days_with_G=int(P["G"].notna().sum()), days_with_F=int(P["F"].notna().sum()))
(L.TAB / "panel_checks.json").write_text(json.dumps(checks, indent=1))
cov = {"workbook days -> panel (M, G, F all defined)": dict(
    attempted=len(full), ok=int((P[["M", "G", "F"]].notna().all(axis=1)).sum()),
    drop_reasons={"a component cell missing or non-numeric": int((~P[["M", "G", "F"]].notna().all(axis=1)).sum())})}
(L.TAB / "coverage_panel.json").write_text(json.dumps(cov, indent=1))
print(json.dumps({k: v for k, v in checks.items() if k not in ("missing_by_year",)}, indent=1)[:2500])
