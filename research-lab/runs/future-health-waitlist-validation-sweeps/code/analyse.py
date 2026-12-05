"""H1a, H1b, H2, H3 and S1-S9 (plan.md sections 1-2, as amended by D1). Q4 2025/26 vintage unless stated.

  venv/bin/python -I code/analyse.py   -> results/tables/analysis.json, results/tables/flags_window.csv,
                                          results/tables/coverage_build.json, results/tables/monthly_national.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
JUN24, JUN26 = P("2024-06"), P("2026-06")
WIN = list(L.WIN)
res, cov = {}, {}


def per_district(f, ok, D, fb, okb, Lwi, extra=None):
    """Additive per-district quantities for the bootstrap."""
    g = lambda x: x.groupby(level=0).sum()  # noqa: E731
    out = pd.DataFrame({
        "num": g(D[WIN].where(f, 0).sum(axis=1)),
        "F": g(Lwi[JUN24] - Lwi[JUN26]),
        "fw": g(f.sum(axis=1)), "okw": g(ok.sum(axis=1)),
        "fb": g(fb.sum(axis=1)), "okb": g(okb.sum(axis=1)),
    })
    if extra is not None:
        out = out.join(extra)
    return out.fillna(0)


def A_raw(q):
    return q["num"] / q["F"] if q["F"] > 0 else np.nan


def RR(q):
    rb, rw = q["fb"] / q["okb"], q["fw"] / q["okw"]
    return rw / rb if rb > 0 else np.nan


def A_net(q):
    if q["F"] <= 0:
        return np.nan
    if q["fw"] == 0:
        return 0.0
    rb, rw = q["fb"] / q["okb"], q["fw"] / q["okw"]
    return (q["num"] / q["F"]) * max(0.0, 1 - rb / rw)


def detect(Lw, rel=L.REL, pct=L.PCT, min_stock=L.MIN_STOCK, raw=False):
    """Returns f (window flags), ok, D, fb, okb (LOO baseline), thr."""
    D = Lw.shift(1, axis=1) - Lw
    if raw:
        thr, _ = L.thresholds(D, L.BASE, pct)
        f, ok, _ = L.flags(Lw, thr, WIN, rel, min_stock)
        fb, okb = L.loo_baseline_flags(Lw, D, rel, pct, min_stock)
    else:
        E, _ = L.excess(Lw)
        thr, _ = L.thresholds_e(E, L.BASE, 100 - pct)
        f, ok, _ = L.flags_e(Lw, E, thr, WIN, rel, min_stock)
        fb, okb = L.loo_baseline_flags_e(Lw, E, rel, 100 - pct, min_stock)
    return f, ok, D, fb, okb, thr


def summarise(pdx, boot=True):
    q = pdx.sum()
    out = dict(A=float(A_raw(q)), A_net=float(A_net(q)), RR=float(RR(q)), F=float(q["F"]), flagged_volume=float(q["num"]),
               flags_window=int(q["fw"]), flaggable_window=int(q["okw"]), flags_base=int(q["fb"]), flaggable_base=int(q["okb"]),
               rate_window=float(q["fw"] / q["okw"]) if q["okw"] else None, rate_base=float(q["fb"] / q["okb"]) if q["okb"] else None)
    if boot:
        for k, fn in (("A_net", A_net), ("A", A_raw), ("RR", RR)):
            lo, hi, nb = L.district_boot(pdx, fn)
            out[f"{k}_ci"] = [lo, hi]
            out[f"{k}_boot_valid"] = nb
    return out


# ---------------- data ---------------------------------------------------------------------------------------------
d = L.fsa_long(L.Q4)
di = L.fsa_long(L.Q4, impute=2)
Lw, Lwi = L.wide(d, "L"), L.wide(di, "L")
masked = (d["U_masked"] | d["T_masked"])
cov["FSA rows (Q4 2025/26)"] = dict(attempted=int(len(d)), ok=int((~masked).sum()), drop_reasons={"'<5' in U or T (masked)": int(masked.sum())})

# ---------------- H1a / H1b ------------------------------------------------------------------------------------------
f, ok, D, fb, okb, thr = detect(Lw)
elig = thr.notna()
cov["FSA cells eligible (>= 36 baseline months of e)"] = dict(attempted=int(len(thr)), ok=int(elig.sum()),
                                                            drop_reasons={"fewer than 36 baseline months": int((~elig).sum())})
cov["FSA window cell-months flaggable"] = dict(attempted=int(len(thr) * len(WIN)), ok=int(ok.to_numpy().sum()),
                                               drop_reasons={"not flaggable (masked, stock < 20, ineligible cell or no local trend)": int(len(thr) * len(WIN) - ok.to_numpy().sum())})
pdx = per_district(f, ok, D, fb, okb, Lwi)
H = summarise(pdx)
H["cells"], H["cells_eligible"] = int(len(thr)), int(elig.sum())
if elig.sum() < 200:
    H["H1a_verdict"] = H["H1b_verdict"] = "Inconclusive (fewer than 200 eligible cells)"
else:
    H["H1a_verdict"] = L.verdict_share(H["A_net"], *H["A_net_ci"]) if H["F"] > 0 else "Inconclusive (national fall <= 0)"
    H["H1b_verdict"] = L.verdict_rr(H["RR"], *H["RR_ci"])
v = (H["H1a_verdict"], H["H1b_verdict"])
H["H1_verdict"] = "Supported" if all(x == "Supported" for x in v) else ("Refuted" if any(x == "Refuted" for x in v) else "Inconclusive")
res["H1"] = H
fl = [(i[0], i[1], str(m), float(D.loc[i, m]), float(Lw.loc[i, m - 1]), float(Lw.loc[i, m]))
      for i, row in f.iterrows() for m, val in row.items() if val]
FL = pd.DataFrame(fl, columns=["district", "specialty", "month", "D", "L_prev", "L"])
FL.to_csv(L.TAB / "flags_window.csv", index=False)

# ---------------- H2: district totals ----------------------------------------------------------------------------------
Ld = Lwi.groupby(level=0).sum(min_count=1)
Ed, _ = L.excess(Ld)
thr_d, _ = L.thresholds_e(Ed, L.BASE)
fd, okd, Dd = L.flags_e(Ld, Ed, thr_d, WIN)
named = ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast"]
ctl = [P("2025-12"), P("2026-01")]
h2 = {dn: dict(flag_dec25_jan26=bool(fd.loc[dn, ctl].any()), e={str(m): float(Ed.loc[dn, m]) for m in ctl},
               thr=float(thr_d[dn]), flaggable=bool(okd.loc[dn, ctl].all())) for dn in named + ["Southern"]}
n_named = sum(h2[x]["flag_dec25_jan26"] for x in named)
south_flag = h2["Southern"]["flag_dec25_jan26"]
h2v = "Supported" if (n_named >= 3 and not south_flag) else ("Refuted" if n_named <= 1 else "Inconclusive")
res["H2"] = dict(districts=h2, n_named_flagged=n_named, southern_flagged=south_flag, verdict=h2v,
                 all_district_flags_window={dn: [str(m) for m, x in row.items() if x] for dn, row in fd.iterrows()})

# ---------------- H3: conversion -----------------------------------------------------------------------------------------
el = L.load_sheet(L.Q4, "Elective Waitlist")
el.loc[el["U_masked"], "U"] = 2
el.loc[el["T_masked"], "T"] = 2
Ue = L.wide(el, "U")   # district x elective specialty, summed over ethnicity
conv_rows, h3cov = [], {"flagged in window": 0, "t+3 after Jun 2026": 0, "unmapped FSA specialty": 0, "no elective series": 0, "tested": 0}
for r in FL.itertuples():
    h3cov["flagged in window"] += 1
    t = P(r.month)
    if t + 3 > JUN26:
        h3cov["t+3 after Jun 2026"] += 1; continue
    if r.specialty not in L.MAP:
        h3cov["unmapped FSA specialty"] += 1; continue
    keys = [(r.district, es) for es in L.MAP[r.specialty] if (r.district, es) in Ue.index]
    if not keys:
        h3cov["no elective series"] += 1; continue
    E = Ue.loc[keys].sum(axis=0, min_count=1)
    base, fut = E.get(t), [E.get(t + k) for k in (1, 2, 3)]
    if base is None or np.isnan(base) or all(x is None or np.isnan(x) for x in fut):
        h3cov["no elective series"] += 1; continue
    rise = np.nanmax([x - base for x in fut if x is not None and not np.isnan(x)])
    h3cov["tested"] += 1
    conv_rows.append(dict(district=r.district, specialty=r.specialty, month=r.month, D=r.D, rise=float(rise),
                          converted=bool(rise >= 0.10 * r.D)))
CV = pd.DataFrame(conv_rows)
cov["H3 flagged FSA drops tested for conversion"] = dict(attempted=h3cov["flagged in window"], ok=h3cov["tested"],
                                                        drop_reasons={k: v for k, v in h3cov.items() if k not in ("flagged in window", "tested") and v})
if len(CV):
    CV["convD"] = CV["D"] * CV["converted"]
    pc = CV.groupby("district")[["convD", "D"]].sum()
    W = float(pc["convD"].sum() / pc["D"].sum())
    lo, hi, nb = L.district_boot(pc, lambda q: q["convD"] / q["D"] if q["D"] > 0 else np.nan)
    res["H3"] = dict(n_tested=int(len(CV)), volume_tested=float(CV["D"].sum()), W=W, ci=[lo, hi], boot_valid=nb,
                     share_converted_unweighted=float(CV["converted"].mean()), verdict=L.verdict_conv(W, lo, hi))
    CV.to_csv(L.TAB / "h3_conversion.csv", index=False)
else:
    res["H3"] = dict(n_tested=0, verdict="Inconclusive (no testable flagged drops)")
# placebo for H3 (descriptive): the same conversion rule applied to every flaggable, unflagged window cell-month with D > 0
pl = []
for (dn, sp), row in ok.iterrows():
    if sp not in L.MAP:
        continue
    keys = [(dn, es) for es in L.MAP[sp] if (dn, es) in Ue.index]
    if not keys:
        continue
    E = Ue.loc[keys].sum(axis=0, min_count=1)
    for m, okv in row.items():
        if not okv or f.loc[(dn, sp), m] or m + 3 > JUN26:
            continue
        dv = D.loc[(dn, sp), m]
        if not (dv > 0):
            continue
        b0, fut = E.get(m), [E.get(m + k) for k in (1, 2, 3)]
        if b0 is None or np.isnan(b0):
            continue
        fut = [x for x in fut if x is not None and not np.isnan(x)]
        if not fut:
            continue
        pl.append((dv, max(x - b0 for x in fut) >= 0.10 * dv))
if pl:
    a = np.array(pl, dtype=float)
    res["H3"]["placebo_unflagged_falls"] = dict(n=int(len(a)), W=float((a[:, 0] * a[:, 1]).sum() / a[:, 0].sum()))

# ---------------- secondaries ------------------------------------------------------------------------------------------
S1 = {}
for rel in (0.10, 0.15, 0.20):
    for pct in (95.0, 99.0):
        f1, ok1, D1, fb1, okb1, _ = detect(Lw, rel=rel, pct=pct)
        S1[f"rel{rel}_p{int(pct)}"] = summarise(per_district(f1, ok1, D1, fb1, okb1, Lwi), boot=False)
for imp in (1, 4):
    Lwi2 = L.wide(L.fsa_long(L.Q4, impute=imp), "L")
    S1[f"impute{imp}"] = summarise(per_district(f, ok, D, fb, okb, Lwi2), boot=False)
for ms in (10, 50):
    f1, ok1, D1, fb1, okb1, _ = detect(Lw, min_stock=ms)
    S1[f"min_stock{ms}"] = summarise(per_district(f1, ok1, D1, fb1, okb1, Lwi), boot=False)
res["S1"] = S1
# S2 excess beyond local trend
E_all, r_all = L.excess(Lw)
m_all = r_all - E_all
expL = (Lw.shift(1, axis=1) + 1) * np.exp(m_all) - 1
X = (expL - Lw)[WIN].where(f, 0).sum(axis=1).groupby(level=0).sum()
res["S2"] = dict(excess_volume=float(X.sum()), share_excess=float(X.sum() / pdx["F"].sum()),
                 share_excess_net=float(X.sum() / pdx["F"].sum() * max(0, 1 - H["rate_base"] / H["rate_window"])))
# S3 June 2025 drive
mj = [P("2025-05"), P("2025-06"), P("2025-07")]
s3 = {dn: [str(m) for m in mj if fd.loc[dn, m]] for dn in Ld.index}
res["S3"] = dict(flags_may_jul_2025=s3, south_flagged=sum(bool(s3[x]) for x in L.SOUTH),
                 north_flagged=sum(bool(v) for k, v in s3.items() if k not in L.SOUTH), n_north=int(len(Ld) - len(L.SOUTH)))
# S4 electives
el["L"] = el["T"] - el["U"]
Lwe = L.wide(el, "L")
fe, oke, De, fbe, okbe, thre = detect(Lwe)
res["S4"] = summarise(per_district(fe, oke, De, fbe, okbe, Lwe))
res["S4"]["cells"], res["S4"]["cells_eligible"] = int(len(thre)), int(thre.notna().sum())
# S6 timing: national flagged volume by month, national L / U / T by month
nat = pd.DataFrame({"L": Lwi.sum(), "U": L.wide(di, "U").sum(), "T": L.wide(di, "T").sum()})
nat["flagged_D"] = D[WIN].where(f, 0).sum().reindex(nat.index).fillna(0)
nat["C"] = nat["flagged_D"].where(nat.index >= P("2024-07"), 0).cumsum()
nat["share_u120"] = nat["U"] / nat["T"]
nat["share_u120_adjusted"] = nat["U"] / (nat["T"] + nat["C"])   # S7 (upper bound on the distortion)
nat.index = nat.index.astype(str)
nat.to_csv(L.TAB / "monthly_national.csv")
res["S6"] = {m: float(v) for m, v in nat.loc[[str(x) for x in WIN], "flagged_D"].items()}
res["S7"] = dict(official_jun2024=float(nat.loc["2024-06", "share_u120"]), official_jun2026=float(nat.loc["2026-06", "share_u120"]),
                 adjusted_jun2026=float(nat.loc["2026-06", "share_u120_adjusted"]), official_jun2025=float(nat.loc["2025-06", "share_u120"]),
                 adjusted_jun2025=float(nat.loc["2025-06", "share_u120_adjusted"]))
# S8 seasonal pattern of LOO baseline flags
fbm = fb.sum(axis=0); okbm = okb.sum(axis=0)
bym = pd.DataFrame({"f": fbm, "ok": okbm}).groupby(lambda m: m.month).sum()
res["S8"] = {int(k): dict(flags=int(r.f), flaggable=int(r.ok), rate=float(r.f / r.ok) if r.ok else None) for k, r in bym.iterrows()}
# D4: plan.md S8 specifies 2016-2019; the all-baseline-years version above is kept
c1619 = [m for m in fb.columns if 2016 <= m.year <= 2019]
bym2 = pd.DataFrame({"f": fb[c1619].sum(axis=0), "ok": okb[c1619].sum(axis=0)}).groupby(lambda m: m.month).sum()
res["S8_2016_2019"] = {int(k): dict(flags=int(r.f), flaggable=int(r.ok), rate=float(r.f / r.ok) if r.ok else None) for k, r in bym2.iterrows()}
# S9 lead's raw detector
f9, ok9, D9, fb9, okb9, _ = detect(Lw, raw=True)
res["S9"] = summarise(per_district(f9, ok9, D9, fb9, okb9, Lwi))
# S5 vintage audit
s5 = {}
for name, path in L.VINTAGES.items():
    dv = L.fsa_long(path, impute=2)
    natv = L.wide(dv, "L").sum()
    s5[name] = dict(first=str(natv.index.min()), last=str(natv.index.max()), months=int(len(natv)))
    if name != "Q4 2025/26":
        common = natv.index.intersection(Lwi.columns)
        diff = (natv[common] - Lwi.sum()[common])
        s5[name].update(max_abs_revision=float(diff.abs().max()), month_of_max=str(diff.abs().idxmax()),
                        mean_abs_revision_pct=float((diff.abs() / Lwi.sum()[common]).mean() * 100))
        Lv = L.wide(L.fsa_long(path), "L")
        Ev, _ = L.excess(Lv)
        thv, _ = L.thresholds_e(Ev, L.BASE)
        mv = [m for m in WIN if m <= natv.index.max()]
        fv, okv, _ = L.flags_e(Lv, Ev, thv, mv)
        q4f = f[mv]
        both = q4f.reindex(index=fv.index).fillna(False) & fv
        vol_q4 = D[mv].where(q4f, 0).to_numpy().sum()
        vol_both = D[mv].reindex(index=fv.index).where(both, 0).to_numpy().sum()
        s5[name].update(window_months_covered=len(mv), q4_flag_volume_in_covered=float(vol_q4),
                        share_q4_flag_volume_also_flagged=float(vol_both / vol_q4) if vol_q4 else None)
res["S5"] = s5
cov["S5 vintages parsed"] = dict(attempted=len(L.VINTAGES), ok=len(s5), drop_reasons={})
(L.TAB / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
(L.TAB / "coverage_build.json").write_text(json.dumps(cov, indent=1))
print(json.dumps({k: res["H1"][k] for k in ("H1a_verdict", "H1b_verdict", "H1_verdict")} | {"H2": res["H2"]["verdict"], "H3": res["H3"].get("verdict")}))
