"""D6 (post-result, prompted by the independent review): the lab's own implementation of the numbers the review asked
for, rather than the reviewer's scripts.

  venv/bin/python -I code/d6_checks.py   -> results/tables/d6_checks.json

1. S5 with district names normalised ("Hawkes Bay" in the two earliest vintages, "Hawke's Bay" later); the as-is
   value is recomputed first and must equal analysis.json's.
2. V3 (15% rule alone, baseline 2022-2023) standardised by stock size: expected window flags at the 2022-2023 rate of
   each L(t-1) stratum (20-49, 50-99, 100-199, 200-499, 500+), observed / expected, district bootstrap (lib).
3. Elective long-waiter totals for the five South Island districts, Nov 2025, Jan 2026, Mar 2026 ("<5" rows left
   out), and the Nov-to-Mar log change: named-district mean, median of the other 15 districts, Southern.
4. National December-to-January change in long-waiters, every year 2016-2026, and the fall to June from each year's
   January-May maximum (monthly_national.csv).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
WIN = list(L.WIN)
out = {}

# ---- 1. S5 with normalised district names -------------------------------------------------------------------------
norm = lambda s: s.replace("Hawkes Bay", "Hawke's Bay").strip()  # noqa: E731


def fsa_long_norm(path, impute=None):
    d = L.fsa_long(path, impute)
    d["District"] = d["District"].map(norm)
    return d


Lw = L.wide(L.fsa_long(L.Q4), "L")
E, _ = L.excess(Lw)
thr, _ = L.thresholds_e(E, L.BASE)
f, ok, D = L.flags_e(Lw, E, thr, WIN)
an = json.loads((L.TAB / "analysis.json").read_text())
s5 = {}
for name, path in L.VINTAGES.items():
    if name == "Q4 2025/26":
        continue
    row = {}
    for label, loader in (("as_is", L.fsa_long), ("normalised", fsa_long_norm)):
        dv = loader(path, 2)
        natv = L.wide(dv, "L").sum()
        Lv = L.wide(loader(path), "L")
        Ev, _ = L.excess(Lv)
        thv, _ = L.thresholds_e(Ev, L.BASE)
        mv = [m for m in WIN if m <= natv.index.max()]
        fv, _, _ = L.flags_e(Lv, Ev, thv, mv)
        q4f = f[mv]
        both = q4f.reindex(index=fv.index).fillna(False) & fv
        vol_q4 = D[mv].where(q4f, 0).to_numpy().sum()
        vol_both = D[mv].reindex(index=fv.index).where(both, 0).to_numpy().sum()
        row[label] = float(vol_both / vol_q4) if vol_q4 else None
    ref = an["S5"][name]["share_q4_flag_volume_also_flagged"]
    assert ref is None or abs(row["as_is"] - ref) < 1e-9, (name, row, ref)
    s5[name] = row
out["S5_normalised"] = s5

# ---- 2. V3 standardised by stock size ------------------------------------------------------------------------------
elig = thr.notna()
LOG85 = np.log(0.85)
Lprev = Lw.shift(1, axis=1)
EDGES = [20, 50, 100, 200, 500, np.inf]
SN = ["20-49", "50-99", "100-199", "200-499", "500+"]


def rule15(months):
    cols = [m for m in months if m in Lw.columns]
    Pm = Lprev[cols]
    okm = E[cols].notna() & Pm.notna() & (Pm >= L.MIN_STOCK) & Lw[cols].notna() & elig.to_numpy()[:, None]
    return okm & (E[cols] < LOG85), okm, Pm


g = lambda x: x.groupby(level=0).sum()  # noqa: E731
cols = {}
strata = []
for per, months in (("w", WIN), ("b", [m for m in L.BASE if m.year in (2022, 2023)])):
    fl, okm, Pm = rule15(months)
    for i, sn in enumerate(SN):
        s = (Pm >= EDGES[i]) & (Pm < EDGES[i + 1])
        cols[f"f{per}{i}"] = g((fl & s).sum(axis=1))
        cols[f"n{per}{i}"] = g((okm & s).sum(axis=1))
pdx = pd.DataFrame(cols).fillna(0)
q = pdx.sum()


def std_ratio(s):
    exp = sum(s[f"nw{i}"] * s[f"fb{i}"] / s[f"nb{i}"] for i in range(len(SN)) if s[f"nb{i}"] > 0)
    obs = sum(s[f"fw{i}"] for i in range(len(SN)))
    return obs / exp if exp > 0 else np.nan


def crude(s):
    fw = sum(s[f"fw{i}"] for i in range(len(SN))); nw = sum(s[f"nw{i}"] for i in range(len(SN)))
    fb = sum(s[f"fb{i}"] for i in range(len(SN))); nb = sum(s[f"nb{i}"] for i in range(len(SN)))
    return (fw / nw) / (fb / nb) if fb > 0 and nw > 0 else np.nan


lo, hi, nb = L.district_boot(pdx, std_ratio)
out["V3_stock_standardised"] = dict(
    strata=[dict(stock=sn, flags_window=int(q[f"fw{i}"]), flaggable_window=int(q[f"nw{i}"]),
                 rate_window=float(q[f"fw{i}"] / q[f"nw{i}"]), flags_2022_23=int(q[f"fb{i}"]),
                 flaggable_2022_23=int(q[f"nb{i}"]), rate_2022_23=float(q[f"fb{i}"] / q[f"nb{i}"]))
            for i, sn in enumerate(SN)],
    observed=int(sum(q[f"fw{i}"] for i in range(len(SN)))),
    expected=float(sum(q[f"nw{i}"] * q[f"fb{i}"] / q[f"nb{i}"] for i in range(len(SN)))),
    ratio=float(std_ratio(q)), ci=[lo, hi], boot_valid=nb, crude_check=float(crude(q)),
    crude_in_explore_checks=json.loads((L.TAB / "explore_checks.json").read_text())["V3_rule15_only_base_2022_2023"]["RR"])

# ---- 3. Elective long-waiter totals, South Island ------------------------------------------------------------------
el = L.load_sheet(L.Q4, "Elective Waitlist")
el["L"] = el["T"] - el["U"]
tot = el.groupby(["District", "month"])["L"].sum(min_count=1).unstack()
months = [P("2025-11"), P("2026-01"), P("2026-03")]
named = ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast"]
others = [dn for dn in tot.index if dn not in named + ["Southern"]]
lc = np.log(tot[P("2026-03")] / tot[P("2025-11")])
lc_prev = np.log(tot[P("2025-03")] / tot[P("2024-11")])
out["elective_south_island"] = dict(
    note="Elective long-waiters (waiting 120 days or more); '<5' rows left out of the sums.",
    totals={dn: {str(m): float(tot.loc[dn, m]) for m in months} for dn in named + ["Southern"]},
    nov_to_mar_log_change_2025_26=dict(named_mean=float(lc[named].mean()), others_median=float(lc[others].median()),
                                       southern=float(lc["Southern"]), n_others=len(others)),
    nov_to_mar_log_change_2024_25=dict(named_mean=float(lc_prev[named].mean()),
                                       others_median=float(lc_prev[others].median()),
                                       southern=float(lc_prev["Southern"])))

# ---- 4. National seasonal pattern ----------------------------------------------------------------------------------
rows = list(csv.DictReader(open(L.TAB / "monthly_national.csv")))
v = {r[""]: float(r["L"]) for r in rows if r["L"] not in ("", "nan")}
nat = {}
for y in range(2016, 2027):
    jan, dec = v.get(f"{y}-01"), v.get(f"{y - 1}-12")
    pk = max((v[f"{y}-{m:02d}"], m) for m in range(1, 6) if f"{y}-{m:02d}" in v)
    jun = v.get(f"{y}-06")
    nat[y] = dict(dec_to_jan=jan - dec if jan is not None and dec is not None else None, peak_month_jan_may=pk[1],
                  peak=pk[0], june=jun, fall_peak_to_june_pct=100 * (1 - jun / pk[0]) if jun else None)
out["national_seasonal"] = nat

(L.TAB / "d6_checks.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps({k: out[k] for k in ("S5_normalised",)}, indent=1))
print(json.dumps({k: v for k, v in out["V3_stock_standardised"].items() if k != "strata"}, indent=1))
print(json.dumps(out["elective_south_island"], indent=1))
print({y: (round(r["dec_to_jan"]) if r["dec_to_jan"] is not None else None, r["peak_month_jan_may"], round(r["fall_peak_to_june_pct"], 1)) for y, r in nat.items()})
