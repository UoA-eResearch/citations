"""G3 hand traces (METHODS.md G3.2): three random cell x claim units, recomputed end to end with code written
independently of analyse.py (costs summed component by component from capital_cost x optimal capacity and
marginal_cost x weighted dispatch, not PyPSA's statistics module), then compared with results/tables/claims.csv.

  g3_traces.py     (pixi environment python of PyPSA-Eur v2026.09.0) -> prints the traces for results/plausibility.md
"""
import logging
import math
import random
from pathlib import Path

import pandas as pd

logging.disable(logging.CRITICAL)
import pypsa  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
EUR = Path("/mnt/work/pypsa/pypsa-eur-v2026.09.0/results")
YEARS = [2013, 2021, 2012, 2022, 2020, 2010, 2023, 2024, 2019, 2009]
HORIZONS = [2030, 2040, 2050]
CLAIMS = ["C1", "C6", "C3", "C4", "C2"]
SEED = 20261205   # the date of the trace, fixed before drawing


def net(y, v, h):
    return pypsa.Network(EUR / f"w{y}-{v}" / "networks" / f"solved_{h}.nc")


def dense(n, comp, attr, df_t):
    """Static attribute, overridden per snapshot where a time series exists."""
    static = getattr(n, comp)[attr]
    out = pd.DataFrame({c: static[c] for c in static.index}, index=n.snapshots)
    ts = getattr(df_t, attr, None)
    if ts is not None and len(ts.columns):
        out[ts.columns] = ts
    return out


def cost(n):
    """Annual system cost, by hand: capex of every asset at its optimal size plus weighted marginal costs."""
    w = n.snapshot_weightings
    parts = {}
    parts["gen capex"] = float((n.generators.capital_cost * n.generators.p_nom_opt).sum())
    mc = dense(n, "generators", "marginal_cost", n.generators_t)
    parts["gen opex"] = float((n.generators_t.p * mc).multiply(w.generators, axis=0).sum().sum())
    parts["storage-unit capex"] = float((n.storage_units.capital_cost * n.storage_units.p_nom_opt).sum())
    if len(n.storage_units):
        mcs = dense(n, "storage_units", "marginal_cost", n.storage_units_t)
        disp = n.storage_units_t.p.clip(lower=0)
        parts["storage-unit opex"] = float((disp * mcs).multiply(w.stores, axis=0).sum().sum())
    parts["store capex"] = float((n.stores.capital_cost * n.stores.e_nom_opt).sum())
    if len(n.stores):
        mcst = dense(n, "stores", "marginal_cost", n.stores_t)
        parts["store opex"] = float((n.stores_t.p.clip(lower=0) * mcst).multiply(w.stores, axis=0).sum().sum())
    parts["line capex"] = float((n.lines.capital_cost * n.lines.s_nom_opt).sum())
    parts["link capex"] = float((n.links.capital_cost * n.links.p_nom_opt).sum())
    mcl = dense(n, "links", "marginal_cost", n.links_t)
    parts["link opex"] = float((n.links_t.p0 * mcl).multiply(w.generators, axis=0).sum().sum())
    return sum(parts.values()), parts


def xborder_capex(n):
    c = n.buses.country
    xl = n.lines.index[n.lines.bus0.map(c) != n.lines.bus1.map(c)]
    dc = n.links[n.links.carrier == "DC"]
    xd = dc.index[dc.bus0.map(c) != dc.bus1.map(c)]
    return (float((n.lines.loc[xl, "capital_cost"] * n.lines.loc[xl, "s_nom_opt"]).sum()
                  + (dc.loc[xd, "capital_cost"] * dc.loc[xd, "p_nom_opt"]).sum()), len(xl), len(xd))


def expansion_twkm(n):
    dc = n.links[n.links.carrier == "DC"]
    return float(((n.lines.s_nom_opt - n.lines.s_nom_min.clip(lower=0)) * n.lines.length).sum()
                 + ((dc.p_nom_opt - dc.p_nom_min.clip(lower=0)) * dc.length).sum()) / 1e6


def show(label, n):
    total, parts = cost(n)
    top = sorted(parts.items(), key=lambda kv: -abs(kv[1]))[:4]
    print(f"    {label}: total {total / 1e9:.3f} bn EUR/a  (largest parts: "
          + ", ".join(f"{k} {v / 1e9:.2f}" for k, v in top) + ")")
    return total


def main():
    claims = pd.read_csv(RUN / "results/tables/claims.csv")
    units = [(y, h, c) for y in YEARS for h in HORIZONS for c in CLAIMS]
    for y, h, c in random.Random(SEED).sample(units, 3):
        print(f"\n## Trace: weather {y}, cost year {h}, claim {c}")
        reported = claims[(claims.year == y) & (claims.horizon == h) & (claims.claim == c)].iloc[0]
        if c in ("C1", "C6"):
            e = "e95" if c == "C1" else "e100"
            a, b = net(y, f"{e}-autarky", h), net(y, f"{e}-vopt", h)
            ta, tb = show(f"{e}-autarky", a), show(f"{e}-vopt", b)
            xc, nl, nd = xborder_capex(a)
            print(f"    autarky: {nl} cross-border AC lines, {nd} DC links; their annualised cost {xc / 1e9:.3f} bn EUR/a "
                  f"is subtracted (plan section 1)")
            stat = (ta - xc) / tb - 1
            thr = 0.135 if c == "C1" else 0.40
        elif c == "C3":
            a, b = net(y, "e95-v1.0", h), net(y, "e95-v1.5", h)
            ta, tb = show("e95-v1.0 (today's grid)", a), show("e95-v1.5 (+50%)", b)
            stat, thr = 1 - tb / ta, 0.08
        elif c == "C4":
            a, b = net(y, "e100-lossless", h), net(y, "e100-vopt", h)
            va, vb = expansion_twkm(a), expansion_twkm(b)
            print(f"    expansion volume: lossless {va:.2f} TWkm, with losses {vb:.2f} TWkm")
            stat, thr = va / vb - 1, 0.10
        else:  # C2
            ref = net(y, "e100-vopt", h)
            tref = show("e100-vopt", ref)
            st = lambda n, car: float(n.stores.e_nom_opt[n.stores.carrier == car].sum()) / 1e3   # noqa: E731
            wind = lambda n: float(n.generators.p_nom_opt[n.generators.carrier.isin(  # noqa: E731
                ["onwind", "offwind-ac", "offwind-dc", "offwind-float"])].sum()) / 1e3
            meas = dict(wind=(wind, "GW"), h2=(lambda n: st(n, "H2"), "GWh"), grid=(expansion_twkm, "TWkm"),
                        battery=(lambda n: st(n, "battery"), "GWh"))
            ok = {}
            for p, (f, unit) in meas.items():
                m = net(y, f"e100-mga10-{p}", h)
                tm, _ = cost(m)
                lc, mn = f(ref), f(m)
                ess = mn > 0 and mn >= 0.1 * lc
                ok[p] = (not ess) if p == "battery" else ess
                print(f"    minimise {p}: {mn:.4g} {unit} vs least-cost {lc:.4g} {unit} (ratio {mn / lc if lc else math.nan:.3g}); "
                      f"cost {tm / tref:.4f} x optimum; {'essential' if ess else 'not essential'}")
            holds = all(ok.values())
            print(f"    -> claim holds: {holds}; claims.csv says {bool(reported.holds)}  "
                  f"{'MATCH' if holds == bool(reported.holds) else 'MISMATCH'}")
            continue
        holds = stat >= thr
        diff = abs(stat - reported.statistic)
        print(f"    statistic by hand {stat:.5f} (threshold {thr}) -> holds {holds}; claims.csv {reported.statistic:.5f}, "
              f"holds {bool(reported.holds)}; |difference| {diff:.2e}  {'MATCH' if diff < 1e-3 and holds == bool(reported.holds) else 'MISMATCH'}")


if __name__ == "__main__":
    main()
