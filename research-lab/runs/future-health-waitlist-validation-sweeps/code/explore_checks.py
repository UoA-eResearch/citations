"""Exploratory checks written AFTER the confirmatory results were known (deviations.md D3). None changes a verdict.

The confirmatory detector's per-cell thresholds come from all baseline months, 2015-2023. Until about 2018 the FSA
long-waiter stock was near zero nationally (563 in Jun 2017), so log changes in those months are huge. The median
cell's threshold demanded a fall of about 78% beyond trend. These variants recompute the thresholds:

  V1 "comparable-stock": baseline months only where L(t-1) >= 20, the same stock rule as flaggable months. A cell
     needs >= 24 such months.
  V2 "modern baseline": baseline 2022-2023 only (24 months, >= 18 defined), leave-one-year-out between 2022 and 2023.

  V3 "15% rule only": flag when e < ln 0.85 (and the stock and eligibility rules hold), with no percentile; the
     baseline rate comes from 2022-2023, the years most like the window.
For V1 and V2: H1a (A, A_net), H1b (rates, RR), H2 (named districts, district totals) and H3 (W). For V3: H1a and
H1b, with baseline rates by year. Also: the main detector against the 2022-2023 baseline rate alone; injection
recall (remove 20/30/40/60% of a real cell's long-waiter stock from a window month onward, recompute e, and test
the main detector and the 15% rule); and district-total log changes beyond trend, e, Nov 2025-Feb 2026 (South
Island) and May-Jul 2025 (all districts), FSA and elective.

  venv/bin/python -I code/explore_checks.py   -> results/tables/explore_checks.json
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
out = {}

d = L.fsa_long(L.Q4)
di = L.fsa_long(L.Q4, impute=2)
Lw, Lwi = L.wide(d, "L"), L.wide(di, "L")
el = L.load_sheet(L.Q4, "Elective Waitlist")
el.loc[el["U_masked"], "U"] = 2
el.loc[el["T_masked"], "T"] = 2
Ue = L.wide(el, "U")
el["L"] = el["T"] - el["U"]
Lwe = L.wide(el, "L")


def thr_from(E, Lmat, base, min_base, stock_filter):
    Em = E.where(Lmat.shift(1, axis=1) >= L.MIN_STOCK) if stock_filter else E
    return L.thresholds(Em, base, 1.0, min_base)


def run_variant(Lmat, Lmat_imp, base, years, min_base, stock_filter):
    E, _ = L.excess(Lmat)
    thr, n = thr_from(E, Lmat, base, min_base, stock_filter)
    f, ok, D = L.flags_e(Lmat, E, thr, WIN)
    Fb, OKb = [], []
    for y in years:
        ym = [m for m in base if m.year == y]
        other = [m for m in base if m.year != y]
        t2, _ = thr_from(E, Lmat, other, 1, stock_filter)
        t2[thr.isna()] = np.nan
        fb, okb, _ = L.flags_e(Lmat, E, t2, ym)
        Fb.append(fb); OKb.append(okb)
    fb, okb = pd.concat(Fb, axis=1), pd.concat(OKb, axis=1)
    g = lambda x: x.groupby(level=0).sum()  # noqa: E731
    pdx = pd.DataFrame({"num": g(D[WIN].where(f, 0).sum(axis=1)), "F": g(Lmat_imp[JUN24] - Lmat_imp[JUN26]),
                        "fw": g(f.sum(axis=1)), "okw": g(ok.sum(axis=1)), "fb": g(fb.sum(axis=1)), "okb": g(okb.sum(axis=1))}).fillna(0)
    q = pdx.sum()
    rb, rw = q["fb"] / q["okb"], q["fw"] / q["okw"]
    A = q["num"] / q["F"]
    An = A * max(0.0, 1 - rb / rw) if q["fw"] else 0.0

    def an(s):
        if s["F"] <= 0 or s["okw"] == 0 or s["okb"] == 0:
            return np.nan
        return (s["num"] / s["F"]) * max(0.0, 1 - (s["fb"] / s["okb"]) / (s["fw"] / s["okw"])) if s["fw"] else 0.0

    def rr(s):
        return (s["fw"] / s["okw"]) / (s["fb"] / s["okb"]) if s["fb"] > 0 and s["okw"] > 0 else np.nan

    res = dict(cells_eligible=int(thr.notna().sum()), thr_median=float(np.nanmedian(thr)),
               thr_median_pct_drop=float((1 - np.exp(np.nanmedian(thr))) * 100), A=float(A), A_net=float(An),
               rate_window=float(rw), rate_base=float(rb), RR=float(rw / rb) if rb > 0 else None,
               flags_window=int(q["fw"]), flaggable_window=int(q["okw"]), flags_base=int(q["fb"]), flaggable_base=int(q["okb"]),
               flagged_volume=float(q["num"]), F=float(q["F"]))
    res["A_net_ci"] = list(L.district_boot(pdx, an)[:2])
    res["RR_ci"] = list(L.district_boot(pdx, rr)[:2])
    res["base_rate_by_year"] = {int(y): float(fb[[m for m in fb.columns if m.year == y]].to_numpy().sum() /
                                              max(1, okb[[m for m in okb.columns if m.year == y]].to_numpy().sum())) for y in years}
    return res, f, D


variants = {"V1_comparable_stock": (L.BASE, L.BASE_YEARS, 24, True),
            "V2_modern_2022_2023": (pd.period_range("2022-01", "2023-12", freq="M"), [2022, 2023], 18, False)}
for name, (base, years, mb, sf) in variants.items():
    r, f, D = run_variant(Lw, Lwi, base, years, mb, sf)
    # H3 under the variant
    conv = []
    for (dn, sp), row in f.iterrows():
        for m, v in row.items():
            if not v or m + 3 > JUN26 or sp not in L.MAP:
                continue
            keys = [(dn, es) for es in L.MAP[sp] if (dn, es) in Ue.index]
            if not keys:
                continue
            E = Ue.loc[keys].sum(axis=0, min_count=1)
            b0 = E.get(m)
            fut = [E.get(m + k) for k in (1, 2, 3)]
            fut = [x for x in fut if x is not None and not np.isnan(x)]
            if b0 is None or np.isnan(b0) or not fut:
                continue
            dv = D.loc[(dn, sp), m]
            conv.append((dn, dv, max(x - b0 for x in fut) >= 0.10 * dv))
    if conv:
        c = pd.DataFrame(conv, columns=["district", "D", "conv"])
        r["H3_W"] = float((c["D"] * c["conv"]).sum() / c["D"].sum())
        r["H3_n"] = int(len(c))
    # H2 under the variant (district totals)
    Ld = Lwi.groupby(level=0).sum(min_count=1)
    rd, fd, Dd = run_variant(Ld, Ld, base, years, max(12, mb // 2), sf)
    r["H2_flags_dec25_jan26"] = {dn: bool(fd.loc[dn, [P("2025-12"), P("2026-01")]].any()) for dn in L.SOUTH}
    r["H2_district_flags_window"] = {dn: [str(m) for m, x in row.items() if x] for dn, row in fd.iterrows() if row.any()}
    # S4 electives under the variant
    re_, _, _ = run_variant(Lwe, Lwe, base, years, mb, sf)
    r["S4_electives"] = {k: re_[k] for k in ("A", "A_net", "RR", "rate_window", "rate_base", "flags_window", "F", "A_net_ci", "RR_ci")}
    out[name] = r

# district totals: e in Dec 2025 / Jan 2026 for every district, FSA and elective
Ld = Lwi.groupby(level=0).sum(min_count=1)
Ed, rd_ = L.excess(Ld)
Lde = Lwe.groupby(level=0).sum(min_count=1)
Ede, rde = L.excess(Lde)
mm = [P("2025-11"), P("2025-12"), P("2026-01"), P("2026-02")]
out["district_e_nov25_feb26"] = {dn: dict(fsa_e={str(m): round(float(Ed.loc[dn, m]), 4) for m in mm},
                                          fsa_r={str(m): round(float(rd_.loc[dn, m]), 4) for m in mm},
                                          elective_e={str(m): round(float(Ede.loc[dn, m]), 4) for m in mm},
                                          fsa_L={str(m): float(Ld.loc[dn, m]) for m in [P("2025-10")] + mm})
                                 for dn in L.SOUTH}
mj = [P("2025-05"), P("2025-06"), P("2025-07")]
out["district_e_may_jul25"] = {dn: dict(fsa_e={str(m): round(float(Ed.loc[dn, m]), 4) for m in mj},
                                        elective_e={str(m): round(float(Ede.loc[dn, m]), 4) for m in mj}) for dn in Ld.index}

# ---- V3: the 15% rule alone (no percentile), with baseline rates by year; and injection recall (added in D3) ----------
E_all, _ = L.excess(Lw)
thr_main, _ = L.thresholds_e(E_all, L.BASE)
elig = thr_main.notna()
LOG85 = np.log(0.85)


def rule15(months):
    cols = [m for m in months if m in Lw.columns]
    Pm = Lw.shift(1, axis=1)[cols]
    ok = E_all[cols].notna() & Pm.notna() & (Pm >= L.MIN_STOCK) & Lw[cols].notna() & elig.to_numpy()[:, None]
    return ok & (E_all[cols] < LOG85), ok


fw3, okw3 = rule15(WIN)
D_all = Lw.shift(1, axis=1) - Lw
by_year = {}
for y in L.BASE_YEARS:
    fy, oky = rule15([m for m in L.BASE if m.year == y])
    by_year[int(y)] = dict(flags=int(fy.to_numpy().sum()), flaggable=int(oky.to_numpy().sum()),
                           rate=float(fy.to_numpy().sum() / max(1, oky.to_numpy().sum())))
fb3, okb3 = rule15([m for m in L.BASE if m.year in (2022, 2023)])
g = lambda x: x.groupby(level=0).sum()  # noqa: E731
pdx3 = pd.DataFrame({"num": g(D_all[WIN].where(fw3, 0).sum(axis=1)), "F": g(Lwi[JUN24] - Lwi[JUN26]),
                     "fw": g(fw3.sum(axis=1)), "okw": g(okw3.sum(axis=1)), "fb": g(fb3.sum(axis=1)), "okb": g(okb3.sum(axis=1))}).fillna(0)
q3 = pdx3.sum()
rb3, rw3 = q3["fb"] / q3["okb"], q3["fw"] / q3["okw"]
an3 = lambda s: ((s["num"] / s["F"]) * max(0.0, 1 - (s["fb"] / s["okb"]) / (s["fw"] / s["okw"]))) if s["F"] > 0 and s["fw"] > 0 and s["okb"] > 0 else np.nan  # noqa: E731
rr3 = lambda s: (s["fw"] / s["okw"]) / (s["fb"] / s["okb"]) if s["fb"] > 0 and s["okw"] > 0 else np.nan  # noqa: E731
out["V3_rule15_only_base_2022_2023"] = dict(
    flags_window=int(q3["fw"]), flaggable_window=int(q3["okw"]), rate_window=float(rw3),
    flags_base=int(q3["fb"]), flaggable_base=int(q3["okb"]), rate_base=float(rb3), RR=float(rw3 / rb3),
    RR_ci=list(L.district_boot(pdx3, rr3)[:2]), A=float(q3["num"] / q3["F"]), A_net=float(an3(q3)),
    A_net_ci=list(L.district_boot(pdx3, an3)[:2]), rate_by_baseline_year=by_year)
# main detector against modern baseline years only (main thresholds; LOO rates for 2022 and 2023 from lib)
fbL, okbL = L.loo_baseline_flags_e(Lw, E_all)
mod = [m for m in fbL.columns if m.year in (2022, 2023)]
rbm = fbL[mod].to_numpy().sum() / okbL[mod].to_numpy().sum()
fm, okm, Dm = L.flags_e(Lw, E_all, thr_main, WIN)
rwm = fm.to_numpy().sum() / okm.to_numpy().sum()
Am = Dm[WIN].where(fm, 0).to_numpy().sum() / float((Lwi[JUN24] - Lwi[JUN26]).sum())
out["main_detector_vs_2022_2023_rate"] = dict(rate_window=float(rwm), rate_base_2022_2023=float(rbm), RR=float(rwm / rbm),
                                              A=float(Am), A_net=float(Am * max(0.0, 1 - rbm / rwm)))

# injection recall: remove a share c of a cell's long-waiter stock from month t onward, recompute e, test both rules
rng = np.random.default_rng(L.SEED)
cand = [(i, m) for i, row in okw3.iterrows() for m, v in row.items() if v and m <= P("2026-03")]
pick = [cand[k] for k in rng.choice(len(cand), size=min(400, len(cand)), replace=False)]
inj = {}
for c in (0.2, 0.3, 0.4, 0.6):
    hit_main = hit_15 = 0
    for i, m in pick:
        row = Lw.loc[[i]].copy()
        row.loc[:, row.columns >= m] = np.round(row.loc[:, row.columns >= m] * (1 - c))
        e1, _ = L.excess(row)
        ev = e1.loc[i, m]
        hit_15 += bool(ev < LOG85)
        hit_main += bool(ev < LOG85 and ev < thr_main[i])
    inj[f"remove_{int(c*100)}pct"] = dict(n=len(pick), recall_main_detector=hit_main / len(pick), recall_rule15_only=hit_15 / len(pick))
out["injection_recall_real_cells"] = inj


# ---- district totals under the 15% rule (same insensitivity as H2's detector; added in D3) ----------------------------
Pd = Ld.shift(1, axis=1)
okd15 = Ed.notna() & Pd.notna() & (Pd >= L.MIN_STOCK) & Ld.notna()
fd15 = okd15 & (Ed < LOG85)
modm = [m for m in L.BASE if m.year in (2022, 2023)]
out["district_rule15"] = dict(
    window_flags={dn: {str(m): dict(e=round(float(Ed.loc[dn, m]), 4), L_prev=float(Pd.loc[dn, m]), L=float(Ld.loc[dn, m]))
                       for m in WIN if fd15.loc[dn, m]} for dn in Ld.index if fd15.loc[dn, WIN].any()},
    rate_window=float(fd15[WIN].to_numpy().sum() / okd15[WIN].to_numpy().sum()),
    rate_2022_2023=float(fd15[modm].to_numpy().sum() / okd15[modm].to_numpy().sum()),
    flags_window=int(fd15[WIN].to_numpy().sum()), flaggable_window=int(okd15[WIN].to_numpy().sum()),
    flags_2022_2023=int(fd15[modm].to_numpy().sum()), flaggable_2022_2023=int(okd15[modm].to_numpy().sum()),
    june_flags_by_year={int(y): sorted(dn for dn in Ld.index if P(f"{y}-06") in Ld.columns and bool(fd15.loc[dn, P(f"{y}-06")]))
                        for y in (2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025, 2026)})
# South Canterbury, June 2026: which specialties carried the fall (cell level, imputed)
sc = Lwi.loc["South Canterbury", [P("2026-05"), P("2026-06")]]
sc = sc.assign(fall=sc[P("2026-05")] - sc[P("2026-06")]).sort_values("fall", ascending=False)
out["south_canterbury_jun2026_by_specialty"] = {k: dict(may=float(v[P("2026-05")]), jun=float(v[P("2026-06")]))
                                                for k, v in sc.head(8).iterrows()}

(L.TAB / "explore_checks.json").write_text(json.dumps(out, indent=1, default=float))
for k in ("V1_comparable_stock", "V2_modern_2022_2023"):
    print(k, json.dumps({x: out[k][x] for x in out[k] if x not in ("H2_district_flags_window",)}, default=float))
print(json.dumps(out["district_e_nov25_feb26"]))
for k in ("district_rule15", "south_canterbury_jun2026_by_specialty", "V3_rule15_only_base_2022_2023", "main_detector_vs_2022_2023_rate", "injection_recall_real_cells"):
    print(k, json.dumps(out[k], default=float))
