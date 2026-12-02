"""Claim tests over the specification grid (plan.md section 1). Committed before it is run on solved networks.

  analyse.py   (pixi environment python of PyPSA-Eur v2026.09.0)
    -> results/tables/runs.csv        one row per solved run (costs, volumes, capacities)
       results/tables/claims.csv      one row per cell and claim (statistic, sign holds, claim holds)
       results/tables/summary.json    per-claim shares and verdicts, H1, invariants, coverage counts
"""
import json
import math
from pathlib import Path

import pandas as pd
import pypsa

RUN = Path(__file__).resolve().parents[1]
EUR = Path("/mnt/work/pypsa/pypsa-eur-v2026.09.0")
OUT = RUN / "results" / "tables"
YEARS = [2013, 2021, 2012, 2022, 2020, 2010, 2023, 2024, 2019, 2009]
HORIZONS = [2030, 2040, 2050]
VARIANTS = ["e95-vopt", "e95-autarky", "e95-v1.0", "e95-v1.09", "e95-v1.5", "e100-vopt", "e100-autarky",
            "e100-lossless", "e100-mga10-wind", "e100-mga10-h2", "e100-mga10-grid", "e100-mga10-battery",
            "e100-mga8-wind", "e100-mga8-h2", "e100-mga8-grid"]
WIND = ("onwind", "offwind-ac", "offwind-dc", "offwind-float")
SOLAR = ("solar", "solar-hsat", "solar rooftop")
CLAIMS = ["C1", "C6", "C3", "C4", "C2"]


def cross_border(n, df):
    return df.index[df.bus0.map(n.buses.country) != df.bus1.map(n.buses.country)]


def summarise(n, variant):
    total = float(n.statistics.capex().sum() + n.statistics.opex().sum())
    dc = n.links[n.links.carrier == "DC"]
    xl, xd = cross_border(n, n.lines), cross_border(n, dc)
    xcapex = float((n.lines.loc[xl, "capital_cost"] * n.lines.loc[xl, "s_nom_opt"]).sum()
                   + (dc.loc[xd, "capital_cost"] * dc.loc[xd, "p_nom_opt"]).sum())
    vol_exp = float(((n.lines.s_nom_opt - n.lines.s_nom_min.clip(lower=0)) * n.lines.length).sum()
                    + ((dc.p_nom_opt - dc.p_nom_min.clip(lower=0)) * dc.length).sum()) / 1e6        # TWkm
    vol = float((n.lines.s_nom_opt * n.lines.length).sum() + (dc.p_nom_opt * dc.length).sum()) / 1e6
    vol_today = float((n.lines.s_nom_min.clip(lower=0) * n.lines.length).sum()
                      + (dc.p_nom_min.clip(lower=0) * dc.length).sum()) / 1e6
    w = n.snapshot_weightings.generators
    load_twh = float((n.loads_t.p_set.multiply(w, axis=0)).sum().sum()) / 1e6
    gen_twh = n.generators_t.p.multiply(w, axis=0).sum().groupby(n.generators.carrier).sum() / 1e6
    g = n.generators
    st = n.stores
    flows = 0.0
    if variant.endswith("autarky"):
        # net flow (p0 - p1) / 2: a line's p0 also carries half its loss variable, which the solver may set positive on
        # an idle line (a free dump, like curtailment), so p0 alone is not a flow (D3)
        line_flow = ((n.lines_t.p0[xl] - n.lines_t.p1[xl]) / 2).abs().max().max() if len(xl) else 0
        flows = float(line_flow) + float(n.links_t.p0[xd].abs().max().max() if len(xd) else 0)
    return dict(
        cost_total=total,
        cost_xborder_capex=xcapex,
        cost_compared=total - xcapex if variant.endswith("autarky") else total,
        vol_exp_twkm=vol_exp, vol_twkm=vol, vol_today_twkm=vol_today,
        wind_gw=float(g.p_nom_opt[g.carrier.isin(WIND)].sum()) / 1e3,
        solar_gw=float(g.p_nom_opt[g.carrier.isin(SOLAR)].sum()) / 1e3,
        h2_gwh=float(st.e_nom_opt[st.carrier == "H2"].sum()) / 1e3,
        battery_gwh=float(st.e_nom_opt[st.carrier == "battery"].sum()) / 1e3,
        load_twh=load_twh,
        wind_share=float(gen_twh[gen_twh.index.isin(WIND)].sum() / load_twh) if load_twh else math.nan,
        solar_share=float(gen_twh[gen_twh.index.isin(SOLAR)].sum() / load_twh) if load_twh else math.nan,
        max_xborder_flow_mw=flows,
    )


def runs_table():
    rows = []
    for y in YEARS:
        for h in HORIZONS:
            for v in VARIANTS:
                f = EUR / "results" / f"w{y}-{v}" / "networks" / f"solved_{h}.nc"
                if f.exists():
                    rows.append(dict(year=y, horizon=h, variant=v, **summarise(pypsa.Network(f), v)))
    return pd.DataFrame(rows)


def essential(minimum, least_cost):
    return bool(least_cost > 0 and minimum > 0 and minimum >= 0.1 * least_cost)


def claims_table(r):
    rows = []
    get = {(a.year, a.horizon, a.variant): a for a in r.itertuples()}
    for y in YEARS:
        for h in HORIZONS:
            q = lambda v: get.get((y, h, v))                      # noqa: E731
            def add(claim, stat, sign, holds, **extra):
                rows.append(dict(year=y, horizon=h, claim=claim, statistic=stat, sign_holds=sign, holds=holds, **extra))
            a, b = q("e95-autarky"), q("e95-vopt")
            if a and b:
                s = a.cost_compared / b.cost_total - 1
                add("C1", s, s > 0, s >= 0.135)
            a, b = q("e100-autarky"), q("e100-vopt")
            if a and b:
                s = a.cost_compared / b.cost_total - 1
                add("C6", s, s > 0, s >= 0.40)
            a, b = q("e95-v1.0"), q("e95-v1.5")
            if a and b:
                s = 1 - b.cost_total / a.cost_total
                add("C3", s, s > 0, s >= 0.08)
            a, b = q("e95-v1.0"), q("e95-v1.09")
            if a and b:
                s = 1 - b.cost_total / a.cost_total
                add("C3b", s, s > 0, None)
            a, b = q("e100-lossless"), q("e100-vopt")
            if a and b:
                if b.vol_exp_twkm > 0:
                    s = a.vol_exp_twkm / b.vol_exp_twkm - 1
                    add("C4", s, s > 0, s >= 0.10)
                else:
                    add("C4", math.inf if a.vol_exp_twkm > 0 else 0.0, a.vol_exp_twkm > 0, a.vol_exp_twkm > 0)
            for claim, slack, parts in (("C2", 10, ["wind", "h2", "grid", "battery"]), ("C5", 8, ["wind", "h2", "grid"])):
                ref = q("e100-vopt")
                mins = {p: q(f"e100-mga{slack}-{p}") for p in parts}
                if not ref or not all(mins.values()):
                    continue
                col = dict(wind="wind_gw", h2="h2_gwh", grid="vol_exp_twkm", battery="battery_gwh")
                res = {}
                for p in parts:
                    lc, mn = getattr(ref, col[p]), getattr(mins[p], col[p])
                    res[p] = (not essential(mn, lc)) if p == "battery" else essential(mn, lc)
                    rows.append(dict(year=y, horizon=h, claim=f"{claim}-{p}", statistic=(mn / lc if lc else math.nan),
                                     sign_holds=None, holds=res[p], minimum=mn, least_cost=lc))
                add(claim, None, None, all(res.values()))
    return pd.DataFrame(rows)


def verdict(share, n):
    if n < 15:
        return "no verdict (fewer than 15 cells)"
    return "Robust" if share >= 0.8 else "Fragile" if share >= 0.2 else "Not reproduced"


def invariants(r):
    out = []
    get = {(a.year, a.horizon, a.variant): a for a in r.itertuples()}
    for y in YEARS:
        for h in HORIZONS:
            c = {v: get[(y, h, v)].cost_total for v in ["e95-v1.0", "e95-v1.09", "e95-v1.5", "e95-vopt"] if (y, h, v) in get}
            if len(c) == 4:
                tol = 1e-4 * c["e95-vopt"]
                out.append(dict(year=y, horizon=h, check="cost v1.0 >= v1.09 >= v1.5 >= vopt",
                                ok=c["e95-v1.0"] + tol >= c["e95-v1.09"] and c["e95-v1.09"] + tol >= c["e95-v1.5"] and c["e95-v1.5"] + tol >= c["e95-vopt"]))
            for e in ("e95", "e100"):
                a, b = get.get((y, h, f"{e}-autarky")), get.get((y, h, f"{e}-vopt"))
                if a and b:
                    out.append(dict(year=y, horizon=h, check=f"{e} autarky: total >= vopt and zero cross-border flow",
                                    ok=a.cost_total + 1e-4 * b.cost_total >= b.cost_total and a.max_xborder_flow_mw < 1e-3))
            ref = get.get((y, h, "e100-vopt"))
            for v in VARIANTS:
                if "mga" in v and (y, h, v) in get and ref:
                    slack = int(v.split("-")[1][3:]) / 100
                    out.append(dict(year=y, horizon=h, check=f"{v}: total <= (1+slack) x optimum",
                                    ok=get[(y, h, v)].cost_total <= (1 + slack) * ref.cost_total * (1 + 1e-4)))
    return pd.DataFrame(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r = runs_table()
    r.to_csv(OUT / "runs.csv", index=False)
    c = claims_table(r)
    c.to_csv(OUT / "claims.csv", index=False)
    inv = invariants(r)
    summary = {"runs_solved": len(r), "cells_planned": len(YEARS) * len(HORIZONS), "claims": {}}
    robust = verdicts = 0
    for k in CLAIMS + ["C5", "C3b"] + [f"C2-{p}" for p in ("wind", "h2", "grid", "battery")] + [f"C5-{p}" for p in ("wind", "h2", "grid")]:
        d = c[c.claim == k]
        if d.empty:
            continue
        e = dict(cells=len(d), years=int(d.year.nunique()))
        if d.holds.notna().any():
            e["holds_share"] = float(d.holds.astype(bool).mean())
        if d.sign_holds.notna().any():
            e["sign_share"] = float(d.sign_holds.astype(bool).mean())
        if d.statistic.notna().any():
            s = pd.to_numeric(d.statistic, errors="coerce").replace([math.inf], math.nan).dropna()
            if len(s):
                e.update(stat_median=float(s.median()), stat_min=float(s.min()), stat_max=float(s.max()))
        if k in CLAIMS:
            e["verdict"] = verdict(e.get("holds_share", 0.0), len(d))
            verdicts += not e["verdict"].startswith("no verdict")
            robust += e["verdict"] == "Robust"
        summary["claims"][k] = e
    summary["H1"] = ("Inconclusive (fewer than 3 claims with a verdict)" if verdicts < 3
                     else "Supported" if robust >= 4 else "Refuted" if robust <= 2 else "Inconclusive")
    summary["robust_claims"] = robust
    summary["claims_with_verdict"] = verdicts
    summary["invariants"] = {"checked": len(inv), "failed": int((~inv.ok).sum()) if len(inv) else 0,
                             "failures": inv[~inv.ok].to_dict("records") if len(inv) else []}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps({k: summary[k] for k in ("runs_solved", "H1", "robust_claims", "claims_with_verdict")}))


if __name__ == "__main__":
    main()
