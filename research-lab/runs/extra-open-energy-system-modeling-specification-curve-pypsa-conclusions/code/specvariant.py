"""PyPSA-Eur custom_extra_functionality hook: applies one claim-test variant to the composed network's model.

PyPSA-Eur v2026.09.0 drives everything by config and keeps only the {horizon} wildcard, so each variant is a run
(`run.name` = "w<weather year>-<variant>") that reads the weather year's composed networks (shared_resources policy
= the builder run "w<year>") and differs only at solve time. This hook is called after the model is created and
before it is solved (solve_network.extra_functionality), and reads the variant from the run name:

  e95-...   CO2 cap as composed (95% below 1990, set in the builder config)
  e100-...  CO2 cap set to zero (the composed constraint's right-hand side and constant)
  ...-vopt          cost-optimal transmission expansion (as composed)
  ...-autarky       no cross-border flow on any line or DC link (bus countries differ); no cross-border expansion
  ...-v<f>          transmission volume (sum of length x capacity, AC lines and DC links) <= f x today's
  ...-lossless      as vopt; transmission losses are switched off in the run's config (solving.options)
  ...-mga<s>-<t>    minimise target t subject to total system cost (PyPSA statistics: capex + opex, as in PyPSA's
                    optimize_mga) <= (1 + s/100) x the least-cost total of the same
                    weather year, cost year and CO2 level (results of run "w<year>-e100-vopt"); t is
                    wind (GW, all onshore and offshore generators), h2 / battery (GWh of Store energy),
                    grid (TWkm of AC line and DC link capacity)
Nothing here reads a result other than the reference optimum's total cost for the MGA budget.
"""
import logging
import re
from pathlib import Path

import numpy as np
import pypsa
import xarray as xr

logger = logging.getLogger(__name__)
WIND = ("onwind", "offwind-ac", "offwind-dc", "offwind-float")


def parse(run_name):
    m = re.fullmatch(r"w(\d{4})-e(95|100)-(vopt|autarky|lossless|v[\d.]+|mga(\d+)-(wind|h2|battery|grid))", run_name)
    if not m:
        raise ValueError(f"run name {run_name!r} is not a specification variant")
    return dict(year=int(m[1]), co2=int(m[2]), kind=m[3], slack=int(m[4]) / 100 if m[4] else None, target=m[5])


def cross_border(n, c):
    df = n.lines if c == "Line" else n.links[n.links.carrier == "DC"]
    return df.index[df.bus0.map(n.buses.country) != df.bus1.map(n.buses.country)]


def w(var, values):
    """Coefficients aligned to a 1-D variable's own coordinate (avoids broadcasting on mismatched index names)."""
    d = var.dims[0]
    return xr.DataArray(np.asarray(values, dtype=float), coords={d: var.coords[d].values}, dims=d)


def transmission_volume(n, m):
    """Linear expression: sum of length x capacity over AC lines and DC links (MW km)."""
    expr = 0
    if not n.lines.empty:
        ext = n.lines.index[n.lines.s_nom_extendable]
        x = m["Line-s_nom"].loc[ext]
        expr = expr + (x * w(x, n.lines.loc[ext, "length"])).sum()
    dc = n.links.index[(n.links.carrier == "DC") & n.links.p_nom_extendable]
    if len(dc):
        x = m["Link-p_nom"].loc[dc]
        expr = expr + (x * w(x, n.links.loc[dc, "length"])).sum()
    return expr


def todays_volume(n):
    v = (n.lines.s_nom_min.clip(lower=0) * n.lines.length).sum()   # today's capacity is the expansion floor
    dc = n.links[n.links.carrier == "DC"]
    return v + (dc.p_nom_min.clip(lower=0) * dc.length).sum()


def specvariant(n, snapshots, snakemake):
    v = parse(snakemake.config["run"]["name"])
    m = n.model
    if v["co2"] == 100:
        names = [c for c in m.constraints if c.startswith("GlobalConstraint-") and "co2" in c.lower()]
        if len(names) != 1:
            raise RuntimeError(f"expected one CO2 constraint, found {names}")
        m.constraints[names[0]].rhs = 0.0
        n.global_constraints.loc[names[0].removeprefix("GlobalConstraint-"), "constant"] = 0.0
        logger.info(f"specvariant: {names[0]} set to zero")
    kind = v["kind"]
    if kind == "autarky":
        lines, links = cross_border(n, "Line"), cross_border(n, "Link")
        if len(lines):
            m.add_constraints(m["Line-s"].loc[:, lines] == 0, name="specvariant-autarky-lines")
            ext = lines.intersection(n.lines.index[n.lines.s_nom_extendable])
            if len(ext):
                x = m["Line-s_nom"].loc[ext]
                m.add_constraints(x <= w(x, n.lines.loc[ext, "s_nom_min"]), name="specvariant-autarky-line-cap")
        if len(links):
            m.add_constraints(m["Link-p"].loc[:, links] == 0, name="specvariant-autarky-links")
            ext = links.intersection(n.links.index[n.links.p_nom_extendable])
            if len(ext):
                x = m["Link-p_nom"].loc[ext]
                m.add_constraints(x <= w(x, n.links.loc[ext, "p_nom_min"]), name="specvariant-autarky-link-cap")
        logger.info(f"specvariant: autarky on {len(lines)} lines and {len(links)} DC links")
    elif kind.startswith("v") and kind != "vopt":
        f = float(kind[1:])
        m.add_constraints(transmission_volume(n, m) <= f * todays_volume(n), name="specvariant-volume-limit")
        logger.info(f"specvariant: transmission volume <= {f} x today's")
    elif kind.startswith("mga"):
        h = snakemake.wildcards.horizon
        ref = Path(snakemake.output.network).parents[2] / f"w{v['year']}-e100-vopt" / "networks" / f"solved_{h}.nc"
        r = pypsa.Network(ref)
        # PyPSA's own near-optimal budget (OptimizationAbstractMixin._add_near_opt_constraint): the model objective
        # plus the capex of installed capacity (not in the objective) <= (1 + slack) x the reference total cost.
        total = r.statistics.capex().sum() + r.statistics.opex().sum()
        fixed = r.statistics.installed_capex().sum()
        obj = m.objective if not hasattr(m.objective, "expression") else m.objective.expression
        m.add_constraints(obj + fixed <= (1 + v["slack"]) * total, name="specvariant-mga-budget")
        t = v["target"]
        if t == "wind":
            g = n.generators.index[n.generators.carrier.isin(WIND) & n.generators.p_nom_extendable]
            obj = m["Generator-p_nom"].loc[g].sum()
        elif t in ("h2", "battery"):
            s = n.stores.index[(n.stores.carrier == ("H2" if t == "h2" else "battery")) & n.stores.e_nom_extendable]
            obj = m["Store-e_nom"].loc[s].sum()
        else:
            obj = transmission_volume(n, m)
        m.objective = obj
        logger.info(f"specvariant: MGA minimise {t}, slack {v['slack']}, reference total {total:.6e}")
