"""Key-result tiles for report.html, from analysis.json (rounded once here).

  python3 -I code/tiles.py   -> results/tables/tiles.json
"""
import json
from pathlib import Path

TAB = Path(__file__).resolve().parents[1] / "results" / "tables"
A = json.loads((TAB / "analysis.json").read_text())
s1 = A["S1"]
alts = sorted([s1["floor_50"]["release_pj"], s1["same_months_2023"]["release_pj"], s1["q1_2024_median"]["release_pj"]])
tiles = [
    ["Released, Jul-Oct 2024 (H1)", f"{A['H1']['release_pj']:.2f} PJ", f"bar 7 PJ; other baselines {alts[0]:.1f} to {alts[-1]:.1f} PJ"],
    ["Largest other dry episode (H2)", f"{A['H2']['max_other_release_pj']:.1f} PJ", "Feb-Jun 2021; H2 Supported"],
    ["Pooled pass-through (H3)", f"{A['H3']['beta']:.2f}", f"95% CI {A['H3']['beta_ci'][0]:.2f} to {A['H3']['beta_ci'][1]:.2f}; H3 Refuted"],
    ["Power-station rise, Jul-Oct 2024", f"+{A['H1']['mass_balance_change']['dG']:.1f} TJ/day", f"while Methanex fell {-A['H1']['mass_balance_change']['dM']:.1f} TJ/day"],
]
(TAB / "tiles.json").write_text(json.dumps(tiles, indent=1))
print(tiles)
