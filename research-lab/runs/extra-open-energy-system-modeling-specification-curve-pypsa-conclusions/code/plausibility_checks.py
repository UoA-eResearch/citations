"""G3 mechanics checks for one cell (plan.md section 3), safe to run while the grid is solving.

  plausibility_checks.py <weather year> <cost year>     (pixi environment python of PyPSA-Eur v2026.09.0)

Prints only quantities that no claim statistic is computed from: CO2 emissions against the cap, binding volume
limits, zero cross-border flow and expansion under autarky, the near-optimal budget, the cost-optimal runs' cost per
MWh and generation mix, and the cost-ordering invariants as pass/fail. It never prints a cost of a non-reference run,
a cost ratio, an expansion volume ratio or a near-optimal minimum.
"""
import logging
import sys
from pathlib import Path

logging.disable(logging.CRITICAL)
import pypsa  # noqa: E402

EUR = Path("/mnt/work/pypsa/pypsa-eur-v2026.09.0")
CAP = {"e95": 0.05 * 1.487e9, "e100": 0.0}
WIND = ("onwind", "offwind-ac", "offwind-dc", "offwind-float")
SOLAR = ("solar", "solar-hsat")


def load(y, v, h):
    f = EUR / "results" / f"w{y}-{v}" / "networks" / f"solved_{h}.nc"
    return pypsa.Network(f) if f.exists() else None


def total(n):
    return float(n.statistics.capex().sum() + n.statistics.opex().sum())


def emissions(n):
    w = n.snapshot_weightings.generators
    g = n.generators
    co2 = g.carrier.map(n.carriers.co2_emissions).fillna(0) / g.efficiency
    return float((n.generators_t.p.multiply(w, axis=0).sum() * co2).sum())


def xb(n, df):
    return df.index[df.bus0.map(n.buses.country) != df.bus1.map(n.buses.country)]


def volume(n, which):
    dc = n.links[n.links.carrier == "DC"]
    col = {"opt": ("s_nom_opt", "p_nom_opt"), "today": ("s_nom_min", "p_nom_min")}[which]
    return float((n.lines[col[0]].clip(lower=0) * n.lines.length).sum() + (dc[col[1]].clip(lower=0) * dc.length).sum())


def main(y, h):
    runs = {v: load(y, v, h) for v in ["e95-vopt", "e95-autarky", "e95-v1.0", "e95-v1.09", "e95-v1.5", "e100-vopt",
                                      "e100-autarky", "e100-lossless", "e100-mga10-wind", "e100-mga10-h2",
                                      "e100-mga10-grid", "e100-mga10-battery"]}
    print(f"cell: weather {y}, cost year {h}; solved runs: {sum(n is not None for n in runs.values())} of 12")
    for v, n in runs.items():
        if n is None:
            continue
        e = emissions(n)
        cap = CAP[v.split("-")[0]]
        dc = n.links[n.links.carrier == "DC"]
        line = f"{v:20s} CO2 {e / 1e6:7.2f} Mt (cap {cap / 1e6:5.2f})"
        line += f" | extendable lines {n.lines.s_nom_extendable.mean():.0%}, DC {dc.p_nom_extendable.mean():.0%}"
        if v.endswith("autarky"):
            xl, xd = xb(n, n.lines), xb(n, dc)
            flow = max(((n.lines_t.p0[xl] - n.lines_t.p1[xl]) / 2).abs().max().max() if len(xl) else 0.0,
                       n.links_t.p0[xd].abs().max().max() if len(xd) else 0.0)
            dump = float((n.lines_t.p0[xl] + n.lines_t.p1[xl]).multiply(n.snapshot_weightings.generators, axis=0).sum().sum())
            grow = max((n.lines.loc[xl, "s_nom_opt"] - n.lines.loc[xl, "s_nom_min"]).max(),
                       (dc.loc[xd, "p_nom_opt"] - dc.loc[xd, "p_nom_min"]).max())
            line += (f" | cross-border lines {len(xl)}, DC {len(xd)}: max net flow {flow:.2e} MW, max expansion {grow:.2e} MW,"
                     f" loss variable on idle lines {dump / 1e6:.2f} TWh/a")
        if "-v1." in v:
            f = float(v.split("-v")[1])
            line += f" | volume / limit {volume(n, 'opt') / (f * volume(n, 'today')):.4f}"
        if v.endswith("vopt"):
            w = n.snapshot_weightings.generators
            load_mwh = float(n.loads_t.p_set.multiply(w, axis=0).sum().sum())
            gen = n.generators_t.p.multiply(w, axis=0).sum().groupby(n.generators.carrier).sum()
            share = lambda cs: float(gen[gen.index.isin(cs)].sum() / load_mwh)  # noqa: E731
            gas_gw = n.generators.p_nom_opt[n.generators.carrier.isin(["OCGT", "CCGT"])].sum() / 1e3
            line += (f"\n{'':20s} total EUR {total(n) / 1e9:.1f} bn/a, load {load_mwh / 1e6:.0f} TWh, "
                     f"EUR {total(n) / load_mwh:.1f}/MWh | wind {share(WIND):.0%}, solar {share(SOLAR):.0%}, "
                     f"hydro+ror {share(('ror', 'hydro')):.0%} (ror only as generator), gas {share(('OCGT', 'CCGT')):.1%} "
                     f"({gas_gw:.0f} GW) | CO2 shadow price EUR {float(n.global_constraints.mu.iloc[0]):.0f}/t")
        print(line)
    ref = runs["e100-vopt"]
    for v in [k for k in runs if "mga" in k]:
        if runs[v] is not None and ref is not None:
            print(f"{v:20s} total <= 1.10 x e100-vopt: {total(runs[v]) <= 1.10 * total(ref) * (1 + 1e-4)}")
    c = {v: total(runs[v]) for v in ["e95-v1.0", "e95-v1.09", "e95-v1.5", "e95-vopt"] if runs[v] is not None}
    if len(c) == 4:
        tol = 1e-4 * c["e95-vopt"]
        print("invariant cost v1.0 >= v1.09 >= v1.5 >= vopt:",
              c["e95-v1.0"] + tol >= c["e95-v1.09"] and c["e95-v1.09"] + tol >= c["e95-v1.5"]
              and c["e95-v1.5"] + tol >= c["e95-vopt"])
    for e in ("e95", "e100"):
        a, b = runs[f"{e}-autarky"], runs[f"{e}-vopt"]
        if a is not None and b is not None:
            print(f"invariant {e} autarky total >= vopt total: {total(a) + 1e-4 * total(b) >= total(b)}")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
