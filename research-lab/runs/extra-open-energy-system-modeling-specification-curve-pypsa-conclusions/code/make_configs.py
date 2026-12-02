"""Write the PyPSA-Eur configs for the specification grid (plan.md section 3).

  make_configs.py <solver option set>  ->  configs/w<year>_h<cost year>.yaml (builder) and
                                        configs/w<year>-<variant>_h<cost year>.yaml

Builder run "w<year>" (one config per cost year: overnight foresight takes one horizon at a time; the composed
networks and cost files are keyed by horizon, so the three builds share the weather year's other resources): electricity only, 40 nodes, 3-hourly, weather year <year> (snapshots and pre-built cutout),
cost years = planning horizons 2030/2040/2050 (overnight foresight: the horizon only selects the cost year and the
CO2 budget), CO2 cap 95% below 1990 for every horizon, cost-optimal transmission, greenfield generation and storage
except hydro (power plant filter keeps hydro only; today's wind and solar not imposed), today's grid as the floor.
Variant runs "w<year>-<variant>" read the builder's composed networks (shared_resources policy = builder run) and
change only the solve: the custom hook code/specvariant.py, and transmission losses off for "lossless".
"""
import sys
from pathlib import Path

import yaml

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "configs"
YEARS = [2009, 2010, 2012, 2013, 2019, 2020, 2021, 2022, 2023, 2024]
HORIZONS = [2030, 2040, 2050]
TIER1 = ["e95-vopt", "e95-autarky", "e95-v1.0", "e95-v1.09", "e95-v1.5",
         "e100-vopt", "e100-autarky", "e100-lossless",
         "e100-mga10-wind", "e100-mga10-h2", "e100-mga10-grid", "e100-mga10-battery"]
TIER2 = ["e100-mga8-wind", "e100-mga8-h2", "e100-mga8-grid"]
SYNTHETIC_LOAD_END = 2023       # last year of data/synthetic_electricity_demand v2 (1941-2023)
CO2_95 = 0.05 * 1.487            # Gt CO2 per year (PyPSA-Eur absolute budgets are in Gt; 74.35 Mt)

GUROBI = {
    "default": {"threads": 8, "method": 2, "crossover": 0, "BarConvTol": 1.0e-5, "Seed": 123, "AggFill": 0,
                "PreDual": 0, "GURO_PAR_BARDENSETHRESH": 200, "TimeLimit": 7200},
    "numeric": {"threads": 8, "NumericFocus": 3, "method": 2, "crossover": 0, "BarHomogeneous": 1,
                "BarConvTol": 1.0e-5, "FeasibilityTol": 1.0e-4, "OptimalityTol": 1.0e-4, "ObjScale": -0.5,
                "Seed": 123, "TimeLimit": 7200},
}


def builder(year, opt, h):
    c = {
        "run": {"name": f"w{year}", "shared_resources": {"policy": False}},
        "sector": {"enabled": False},
        "foresight": "overnight",
        "planning_horizons": [h],          # overnight: one horizon per config; outputs are keyed by horizon
        "snapshots": {"start": f"{year}-01-01", "end": f"{year + 1}-01-01", "inclusive": "left"},
        "atlite": {"default_cutout": f"europe-{year}-sarah3-era5", "nprocesses": 4},
        # 95% below 1990 power-sector CO2: absolute, 0.05 x PyPSA-Eur's electricity co2base 1.487e9 t (v0.13.0 config), in Gt;
        # the relative budget of v2026.09.0 uses economy-wide 1990 emissions (about 4.6 Gt), three times too loose (D1)
        "co2_budget": {"emissions_scope": "CO2", "relative": False, "upper": {h: CO2_95}},
        "clustering": {"cluster_network": {"n_clusters": 40}, "temporal": {"averaging": "3h"}},
        "electricity": {
            "transmission_limit": "vopt",
            "estimate_renewable_capacities": {"enable": False},
            "powerplants_filter": "Fueltype == 'Hydro'",
            "everywhere_powerplants": ["OCGT", "CCGT"],   # zero-capacity gas at every node, so gas can be built (D1)
        },
        "solving": {
            "solver": {"name": "gurobi", "options": "spec"},
            "solver_options": {"spec": GUROBI[opt]},
            "mem_mb": 30000,
        },
    }
    if year > SYNTHETIC_LOAD_END:
        # PyPSA-Eur's synthetic load (used only to fill gaps in reported load) ends in 2023; 2024's reported load is
        # complete for all 34 countries after PyPSA-Eur's own gap filling, so the supplement is switched off (D2)
        c["load"] = {"supplement_synthetic": False}
    return c


def variant(year, v, opt, h):
    c = builder(year, opt, h)
    c["run"] = {"name": f"w{year}-{v}", "shared_resources": {"policy": f"w{year}"}}
    c["solving"]["options"] = {"custom_extra_functionality": str(RUN / "code" / "specvariant.py")}
    if v.endswith("lossless"):
        c["solving"]["options"]["transmission_losses"] = 0
    return c


def main():
    opt = sys.argv[1] if len(sys.argv) > 1 else "default"
    for d, o in ((OUT, opt), (OUT / "numeric", "numeric")):     # numeric/: the one retry (plan.md section 0)
        d.mkdir(parents=True, exist_ok=True)
        for y in YEARS:
            for h in HORIZONS:
                (d / f"w{y}_h{h}.yaml").write_text(yaml.safe_dump(builder(y, o, h), sort_keys=False))
                for v in TIER1 + TIER2:
                    (d / f"w{y}-{v}_h{h}.yaml").write_text(yaml.safe_dump(variant(y, v, o, h), sort_keys=False))
    print(f"{len(YEARS)} builder and {len(YEARS) * (len(TIER1) + len(TIER2))} variant configs in {OUT} (+ numeric/)")


if __name__ == "__main__":
    main()
