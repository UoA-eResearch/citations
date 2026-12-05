"""H1-H3 and S1-S7 (plan.md sections 1-2). Run after build_panel.py and storage.py.

  venv/bin/python -I code/analyse.py   -> results/tables/analysis.json, results/tables/windows.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

P = L.load_panel()
EPS = json.loads((L.TAB / "episodes.json").read_text())["episodes"]
W0, W1 = "2024-07-01", "2024-10-31"
BAR = 7.0
res, rows = {}, []


def window_block(label, start, end, base=None, kind="primary 90-day median"):
    if base is None:
        base, nb = L.baseline_median(P, start)
    else:
        nb = None
    r, nd, nw = L.release(P, start, end, base)
    X, y = L.design(P, start, end)
    beta = L.passthrough(X, y)
    lo, hi, nboot = L.block_boot(X, y, L.passthrough)
    w = P.loc[pd.Timestamp(start): pd.Timestamp(end)]
    pre = P.loc[pd.Timestamp(start) - pd.Timedelta(days=90): pd.Timestamp(start) - pd.Timedelta(days=1)]
    out = dict(label=label, start=start, end=end, baseline_tj_day=base, baseline_kind=kind, baseline_days=nb,
               release_pj=r, release_days=nd, window_days=nw, beta=beta, beta_ci=[lo, hi], boot_valid=nboot, reg_days=len(y),
               mean_M=float(w["M"].mean()), mean_G=float(w["G"].mean()), mean_F=float(w["F"].mean()),
               pre_mean_M=float(pre["M"].mean()), pre_mean_G=float(pre["G"].mean()), pre_mean_F=float(pre["F"].mean()))
    out["baseline_computable"] = bool(nb is None or nb >= 81)  # D2: need >= 90% of the 90 pre-window days
    out["mass_balance_change"] = dict(dF=out["mean_F"] - out["pre_mean_F"], dM=out["mean_M"] - out["pre_mean_M"],
                                      dG=out["mean_G"] - out["pre_mean_G"],
                                      d_residual=(out["mean_F"] - out["mean_M"] - out["mean_G"]) - (out["pre_mean_F"] - out["pre_mean_M"] - out["pre_mean_G"]))
    rows.append({k: v for k, v in out.items() if not isinstance(v, (list, dict))})
    return out


# ---- H1 --------------------------------------------------------------------------------------------------------
h1 = window_block("H1 winter 2024", W0, W1)
a_ok = h1["release_pj"] >= BAR
b_ok = h1["beta"] >= 0.75 and h1["beta_ci"][0] >= 0.5
if a_ok and b_ok:
    v = "Supported"
elif (not a_ok) or h1["beta_ci"][1] < 0.75:
    v = "Refuted"
else:
    v = "Inconclusive"
h1.update(volume_arm=bool(a_ok), passthrough_arm=bool(b_ok), verdict=v)
res["H1"] = h1

# ---- H2 and per-episode -------------------------------------------------------------------------------------------
ep_res = []
for e in EPS:
    o = window_block(f"episode {e['start']}..{e['end']}", e["start"], e["end"])
    o["overlaps_W"] = not (e["end"] < W0 or e["start"] > W1)
    ep_res.append(o)
others = [o for o in ep_res if not o["overlaps_W"] and o["baseline_computable"]]   # D2
not_computable = [o["label"] for o in ep_res if not o["baseline_computable"]]
sto = json.loads((L.TAB / "episodes.json").read_text())
if sto["share_2018_2025_defined"] < 0.90 or not others:
    v2 = "Inconclusive"
else:
    v2 = "Supported" if all(o["release_pj"] <= BAR for o in others) else "Refuted"
res["H2"] = dict(episodes=ep_res, n_other=len(others), not_computable=not_computable, max_other_release_pj=max((o["release_pj"] for o in others), default=None),
                 storage_share_defined=sto["share_2018_2025_defined"], verdict=v2)

# ---- H3 pooled pass-through with episode fixed effects -------------------------------------------------------------
if EPS:
    Xs, ys, gs = [], [], []
    for i, e in enumerate(EPS):
        X, y = L.design(P, e["start"], e["end"])
        Xs.append(X.assign(**{f"ep{j}": float(j == i) for j in range(1, len(EPS))}))
        ys.append(y)
        gs += [i] * len(y)
    Xp, yp = pd.concat(Xs).reset_index(drop=True), pd.concat(ys).reset_index(drop=True)
    bp = L.passthrough(Xp, yp)
    lo, hi, nb = L.block_boot(Xp, yp, L.passthrough, groups=gs)
    res["H3"] = dict(beta=bp, beta_ci=[lo, hi], boot_valid=nb, reg_days=len(yp), episodes=len(EPS), verdict=L.three_way_ge(lo, hi, 0.5))
else:
    res["H3"] = dict(verdict="Inconclusive", note="no episodes")

# ---- S1 baseline sensitivity for W --------------------------------------------------------------------------------
w = P.loc[W0:W1]
m23 = P.loc["2023-01-01":"2023-12-31", "M"].groupby(P.loc["2023-01-01":"2023-12-31"].index.month).mean()
base_i = pd.Series(w.index.month.map(m23).values, index=w.index)
r_i = L.release(P, W0, W1, base_i)
r_ii = float(np.maximum(0, 50 - w["M"].dropna()).sum()) / 1000
b_iii = float(P.loc["2024-01-01":"2024-03-31", "M"].median())
r_iii = L.release(P, W0, W1, b_iii)
res["S1"] = dict(same_months_2023=dict(release_pj=r_i[0], monthly_base={int(k): float(v) for k, v in m23.items() if k in (7, 8, 9, 10)}),
                 floor_50=dict(release_pj=r_ii), q1_2024_median=dict(baseline_tj_day=b_iii, release_pj=r_iii[0]))

# ---- S2 around the deal (28 days before / after 13 August 2024) ---------------------------------------------------
deal = pd.Timestamp("2024-08-13")
bef = P.loc[deal - pd.Timedelta(days=28): deal - pd.Timedelta(days=1)]
aft = P.loc[deal: deal + pd.Timedelta(days=27)]


def ratio(bf, af):
    dm = bf["M"].mean() - af["M"].mean()
    return (af["G"].mean() - bf["G"].mean()) / dm if dm else np.nan


rng = np.random.default_rng(L.SEED)
bb = [bef.iloc[i * 7:(i + 1) * 7] for i in range(4)]
ab = [aft.iloc[i * 7:(i + 1) * 7] for i in range(4)]
rs = []
for _ in range(L.B):
    rb = pd.concat([bb[k] for k in rng.integers(0, 4, 4)])
    ra = pd.concat([ab[k] for k in rng.integers(0, 4, 4)])
    rs.append(ratio(rb, ra))
rs = np.array(rs)
rs = rs[np.isfinite(rs)]
res["S2"] = dict(before=dict(M=float(bef["M"].mean()), G=float(bef["G"].mean()), F=float(bef["F"].mean())),
                 after=dict(M=float(aft["M"].mean()), G=float(aft["G"].mean()), F=float(aft["F"].mean())),
                 ratio=float(ratio(bef, aft)), ratio_ci=[float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5))])

# ---- S3 lagged pass-through --------------------------------------------------------------------------------------
X3, y3 = L.design(P, W0, W1, lags=(0, 1, 2))
f3 = lambda X, y: L.passthrough(X, y, lags=(0, 1, 2))  # noqa: E731
lo, hi, nb = L.block_boot(X3, y3, f3)
res["S3"] = dict(beta_sum=f3(X3, y3), ci=[lo, hi], boot_valid=nb)

# ---- S4 2026 (descriptive) ----------------------------------------------------------------------------------------
res["S4"] = window_block("S4 May-June 2026 (descriptive)", "2026-05-01", "2026-06-30")

# ---- S5 implied generation ------------------------------------------------------------------------------------------
gwh = lambda pj, hr: pj * 1000.0 / hr  # noqa: E731  (1 PJ = 1e6 GJ; / (GJ/MWh) = MWh; / 1000 = GWh)
res["S5"] = {lbl: dict(release_pj=x, gwh_at_7=gwh(x, 7), gwh_at_11=gwh(x, 11))
             for lbl, x in [("H1", h1["release_pj"]), ("S4", res["S4"]["release_pj"])] + [(o["label"], o["release_pj"]) for o in ep_res]}

# ---- S7 timing --------------------------------------------------------------------------------------------------------
tim = []
for e, o in zip(EPS, ep_res):
    s0 = pd.Timestamp(e["start"])
    win = P.loc[s0 - pd.Timedelta(days=30): pd.Timestamp(e["end"]), "M"]
    hit = win[win < 0.8 * o["baseline_tj_day"]]
    tim.append(dict(episode=o["label"], start=e["start"], first_M_below_80pct=str(hit.index[0].date()) if len(hit) else None,
                    days_from_start=int((hit.index[0] - s0).days) if len(hit) else None))
res["S7"] = tim

(L.TAB / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
pd.DataFrame(rows).to_csv(L.TAB / "windows.csv", index=False)
print(json.dumps({k: (v.get("verdict") if isinstance(v, dict) else None) for k, v in res.items() if k.startswith("H")}))
