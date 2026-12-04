"""Exploratory analyses (not preregistered; labelled as such in report.md). Run after analyse.py.

  exploratory.py   (pixi environment python of PyPSA-Eur v2026.09.0) -> results/tables/exploratory.json,
                                                                         results/tables/exploratory_cost_basis.csv

(a) Every verdict without weather year 2009 (deviation D4: its load is the synthetic series, not reported load).
(b) Cost basis of C1 and C6. The preregistered total system cost includes the annualised cost of assets that exist in
    every run and cannot change: hydro plants, and today's transmission capacity. Such fixed costs sit in both terms
    of a cost ratio and pull it towards zero. Two variants:
      B1: total minus the capex of non-extendable assets (existing hydro and any other fixed plant);
      B2: B1 minus the capex of today's grid capacity (s_nom_min / p_nom_min of lines and DC links, at their capital cost).
    For autarky runs the cross-border capex is subtracted first, as preregistered.
    Added after review (D6): BR, total minus the capex of reservoir hydro only (StorageUnits with carrier "hydro"). The
    C6 paper's code pins PyPSA-Eur ae092f0 (v0.1.0), whose add_electricity.py gives reservoir hydro zero capital cost
    unless the config sets hydro_capital_cost (its config does not), while run-of-river and pumped hydro are costed.
    Brown et al. 2018 (C1) treat all hydro as amortised, which is B1.
(c) Added after review (D6): the C6 rule type. C1 holds at half its published magnitude; C6 is held to the paper's full
    40%. Share of cells at or above half of 40% (20%), from claims.csv.
(d) Added after review (D6): hydrogen storage at 10% and 8% slack (C2-h2, C5-h2 minima from claims.csv): cells with a
    positive minimum at each slack, i.e. where dropping hydrogen entirely costs more than that slack.
"""
import json
import logging
from pathlib import Path

import pandas as pd

logging.disable(logging.CRITICAL)
import pypsa  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
EUR = Path("/mnt/work/pypsa/pypsa-eur-v2026.09.0/results")
OUT = RUN / "results" / "tables"
YEARS = [2013, 2021, 2012, 2022, 2020, 2010, 2023, 2024, 2019, 2009]
HORIZONS = [2030, 2040, 2050]
THRESH = {"C1": 0.135, "C6": 0.40}


def verdict(share, n):
    if n < 15:
        return "no verdict (fewer than 15 cells)"
    return "Robust" if share >= 0.8 else "Fragile" if share >= 0.2 else "Not reproduced"


def without_2009():
    c = pd.read_csv(OUT / "claims.csv")
    c = c[c.year != 2009]
    out = {}
    for claim, g in c.groupby("claim"):
        g = g[g.holds.notna()]
        if not len(g):
            continue
        share = float(g.holds.astype(bool).mean())
        out[claim] = dict(cells=len(g), holds_share=share,
                          verdict=verdict(share, len(g)) if claim in ("C1", "C6", "C3", "C4", "C2") else None)
    robust = sum(out[k]["verdict"] == "Robust" for k in ("C1", "C6", "C3", "C4", "C2"))
    out["H1"] = "Supported" if robust >= 4 else "Refuted" if robust <= 2 else "Inconclusive"
    out["robust_claims"] = robust
    return out


def costs(n, autarky):
    total = float(n.statistics.capex().sum() + n.statistics.opex().sum())
    c = n.buses.country
    dc = n.links[n.links.carrier == "DC"]
    xl = n.lines.index[n.lines.bus0.map(c) != n.lines.bus1.map(c)]
    xd = dc.index[dc.bus0.map(c) != dc.bus1.map(c)]
    xcapex = float((n.lines.loc[xl, "capital_cost"] * n.lines.loc[xl, "s_nom_opt"]).sum()
                   + (dc.loc[xd, "capital_cost"] * dc.loc[xd, "p_nom_opt"]).sum())
    base = total - xcapex if autarky else total
    fixed = 0.0
    for comp, nom, ext in (("generators", "p_nom_opt", "p_nom_extendable"), ("storage_units", "p_nom_opt", "p_nom_extendable"),
                           ("stores", "e_nom_opt", "e_nom_extendable"), ("links", "p_nom_opt", "p_nom_extendable"),
                           ("lines", "s_nom_opt", "s_nom_extendable")):
        df = getattr(n, comp)
        fixed += float((df.capital_cost * df[nom])[~df[ext]].sum())
    # today's grid capacity on extendable lines and DC links; for autarky runs only the domestic part remains in base
    keep_l = n.lines.index.difference(xl) if autarky else n.lines.index
    keep_d = dc.index.difference(xd) if autarky else dc.index
    today = float((n.lines.loc[keep_l, "capital_cost"] * n.lines.loc[keep_l, "s_nom_min"].clip(lower=0))[n.lines.loc[keep_l, "s_nom_extendable"]].sum()
                  + (dc.loc[keep_d, "capital_cost"] * dc.loc[keep_d, "p_nom_min"].clip(lower=0))[dc.loc[keep_d, "p_nom_extendable"]].sum())
    su = n.storage_units
    reservoir = float((su.capital_cost * su.p_nom_opt)[(su.carrier == "hydro") & ~su.p_nom_extendable].sum())
    return dict(base=base, br=base - reservoir, b1=base - fixed, b2=base - fixed - today, fixed=fixed,
                today_grid=today, reservoir=reservoir)


def cost_basis():
    rows = []
    for y in YEARS:
        for h in HORIZONS:
            for claim, e in (("C1", "e95"), ("C6", "e100")):
                a = costs(pypsa.Network(EUR / f"w{y}-{e}-autarky/networks/solved_{h}.nc"), True)
                b = costs(pypsa.Network(EUR / f"w{y}-{e}-vopt/networks/solved_{h}.nc"), False)
                row = dict(year=y, horizon=h, claim=claim, fixed_bn=b["fixed"] / 1e9, today_grid_bn=b["today_grid"] / 1e9,
                           reservoir_bn=b["reservoir"] / 1e9)
                for k in ("base", "br", "b1", "b2"):
                    row[f"stat_{k}"] = a[k] / b[k] - 1
                    row[f"holds_{k}"] = row[f"stat_{k}"] >= THRESH[claim]
                rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "exploratory_cost_basis.csv", index=False)
    summ = {}
    for claim, g in df.groupby("claim"):
        summ[claim] = {k: dict(holds_share=float(g[f"holds_{k}"].mean()), median=float(g[f"stat_{k}"].median()),
                               min=float(g[f"stat_{k}"].min()), max=float(g[f"stat_{k}"].max()),
                               verdict=verdict(float(g[f"holds_{k}"].mean()), len(g))) for k in ("base", "br", "b1", "b2")}
    return summ


def c6_rule_type():
    c = pd.read_csv(OUT / "claims.csv")
    g = c[c.claim == "C6"]
    share = float((g.statistic >= 0.20).mean())
    return dict(threshold=0.20, cells=len(g), holds=int((g.statistic >= 0.20).sum()), holds_share=share,
                min=float(g.statistic.min()), verdict=verdict(share, len(g)))


def hydrogen_slack():
    c = pd.read_csv(OUT / "claims.csv")
    key = ["year", "horizon"]
    h10 = c[c.claim == "C2-h2"].set_index(key).statistic
    h8 = c[c.claim == "C5-h2"].set_index(key).statistic
    pos10, pos8 = h10 > 1e-9, h8 > 1e-9
    return dict(cells=len(h10), positive_at_10=int(pos10.sum()), positive_at_8=int(pos8.sum()),
                positive_at_10_not_8=int((pos10 & ~pos8).sum()), between_8_and_10=int((pos8 & ~pos10).sum()),
                max_at_8=float(h8.max()), max_at_10=float(h10.max()),
                essential_at_8=int(c[c.claim == "C5-h2"].holds.astype(bool).sum()))


def main():
    res = {"without_2009": without_2009()}
    print("without 2009:", json.dumps(res["without_2009"]))
    res["c6_rule_type"] = c6_rule_type()
    print("C6 at half the published magnitude:", json.dumps(res["c6_rule_type"]))
    res["hydrogen_slack"] = hydrogen_slack()
    print("hydrogen at 10% and 8% slack:", json.dumps(res["hydrogen_slack"]))
    res["cost_basis"] = cost_basis()
    print("cost basis:", json.dumps(res["cost_basis"], indent=1))
    (OUT / "exploratory.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
