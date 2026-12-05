"""G2 coverage, plus G3 hand traces and invariants. The hand traces re-read the raw xlsx with openpyxl, not pandas,
and recompute L, r, the local-trend median and e by hand for three cell-months: two flagged and one unflagged.

  venv/bin/python -I code/gates.py   -> results/tables/coverage.json, results/tables/hand_traces.json
"""
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

sys.path.insert(0, str(L.RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

cp = L.TAB / "coverage.json"
if cp.exists():
    cp.unlink()
for stage, c in json.loads((L.TAB / "coverage_build.json").read_text()).items():
    cv = Coverage(stage, cp)
    cv.add_counts(ok=c["ok"], drops={k: v for k, v in c["drop_reasons"].items() if v})
    cv.save()

# ---- independent read with openpyxl ---------------------------------------------------------------------------------
wb = openpyxl.load_workbook(L.Q4, read_only=True)
ws = wb["FSA Waitlist"]
raw = defaultdict(dict)   # (district, specialty) -> {YYYY-MM: (U, T)}
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i == 0:
        continue
    _, dt, _, dist, spec, u, t = row[:7]
    raw[(dist, spec)][f"{dt.year:04d}-{dt.month:02d}"] = (u, t)


def months_between(a, b):
    p = pd.period_range(a, b, freq="M")
    return [str(x) for x in p]


def hand_e(cell, month):
    """Recompute r(t) for t-6..t+6 and e(t) from the raw (U, T) values."""
    allm = months_between("2015-01", "2026-06")
    Ls = {}
    for m in allm:
        v = raw[cell].get(m)
        if v is None or v[0] == "<5" or v[1] == "<5":
            Ls[m] = None
        else:
            Ls[m] = int(v[1]) - int(v[0])
    idx = allm.index(month)

    def r(k):
        a, b = Ls.get(allm[k - 1]), Ls.get(allm[k])
        return None if a is None or b is None else math.log((b + 1) / (a + 1))
    nb = [r(k) for k in range(max(1, idx - 6), min(len(allm), idx + 7)) if k != idx]
    nb = [x for x in nb if x is not None]
    med = statistics.median(nb)
    rt = r(idx)
    return dict(L_prev=Ls[allm[idx - 1]], L=Ls[month], r=rt, local_median=med, e=rt - med, n_neighbours=len(nb),
                raw_prev=raw[cell].get(allm[idx - 1]), raw_t=raw[cell].get(month))


FL = pd.read_csv(L.TAB / "flags_window.csv")
rnd = random.Random(L.SEED)
traces = []
for i in rnd.sample(range(len(FL)), 2):
    r = FL.iloc[i]
    h = hand_e((r["district"], r["specialty"]), r["month"])
    h.update(cell=[r["district"], r["specialty"]], month=r["month"], flagged=True, pipeline_D=float(r["D"]),
             hand_D=h["L_prev"] - h["L"], e_below_ln085=h["e"] < math.log(0.85))
    traces.append(h)
# one unflagged cell-month with a large raw fall
d = L.fsa_long(L.Q4)
Lw = L.wide(d, "L")
D = Lw.shift(1, axis=1) - Lw
win = D[list(L.WIN)]
flagged = set(zip(FL["district"], FL["specialty"], FL["month"]))
cand = [(i, str(m)) for i, row in win.iterrows() for m, v in row.items()
        if v > 50 and (i[0], i[1], str(m)) not in flagged]
c = rnd.choice(cand)
h = hand_e(c[0], c[1])
h.update(cell=list(c[0]), month=c[1], flagged=False, pipeline_D=float(win.loc[c[0], pd.Period(c[1], "M")]), hand_D=h["L_prev"] - h["L"])
traces.append(h)

# ---- invariants -----------------------------------------------------------------------------------------------------
di = L.fsa_long(L.Q4, impute=2)
Lwi = L.wide(di, "L")
Dw = (Lwi.shift(1, axis=1) - Lwi)[list(L.WIN)]
complete = Dw.notna().all(axis=1)
tel = np.allclose(Dw[complete].sum(axis=1), (Lwi[pd.Period("2024-06", "M")] - Lwi[pd.Period("2026-06", "M")])[complete])
unmasked = d[~(d["U_masked"] | d["T_masked"])]
nat = pd.read_csv(L.TAB / "monthly_national.csv", index_col=0)
inv = dict(
    window_D_sums_to_jun24_jun26_change_in_complete_cells=bool(tel), complete_cells=int(complete.sum()),
    L_nonnegative_where_unmasked=bool((unmasked["L"] >= 0).all()), negative_L_rows=int((unmasked["L"] < 0).sum()),
    national_share_u120={m: round(float(nat.loc[m, "share_u120"]) * 100, 2) for m in ("2024-06", "2025-06", "2026-06")},
    published_share_u120={"2024-06": 61.5, "2025-06": 62.0, "2026-06": 66.1},
    national_total_waiting={m: float(nat.loc[m, "T"]) for m in ("2025-06", "2026-06")},
    published_total_waiting={"2025-06": 192537, "2026-06": 196677},
    hand_traces_match=[bool(abs(t["hand_D"] - t["pipeline_D"]) < 1e-9) for t in traces])
out = dict(hand_traces=traces, invariants=inv)
(L.TAB / "hand_traces.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
