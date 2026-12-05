"""Headline tiles for report.html, rounded once from results/tables/analysis.json.

  python3 -I code/tiles.py   -> results/tables/tiles.json
"""
import json
from pathlib import Path

TAB = Path(__file__).resolve().parents[1] / "results" / "tables"
a = json.loads((TAB / "analysis.json").read_text())
h1, h2, h3 = a["H1"], a["H2"], a["H3"]
pct = lambda x: f"{100 * x:.1f}%"
tiles = [
    ["Median lag (H1)", f"{h1['median']:.0f} days", f"95% CI {h1['median_ci'][0]:.0f} to {h1['median_ci'][1]:.0f}; H1 Refuted"],
    ["Linked to TGA or FDA (H2)", pct(h2["rate"]), f"of {a['n_primary_nz']:,} NZ actions; H2 Supported"],
    ["Against TGA alone", f"{a['S1_tga_only']['median']:.0f} days", f"median; against FDA alone {a['S1_fda_only']['median']:.0f} days"],
    ["Matcher precision", f"{a['g7']['precision_adjudicated']:.2f}", f"95% CI {a['g7']['precision_ci'][0]:.2f} to {a['g7']['precision_ci'][1]:.2f} (G7)"],
]
(TAB / "tiles.json").write_text(json.dumps(tiles, indent=1))
print(json.dumps(tiles, indent=1))
