"""D7 (post-result, prompted by the confirmation pass): elective long-waiter totals for the South Island districts
with "<5" counted as 2 (the study's convention for national and district totals), beside D6's sums that left "<5"
rows out.

  venv/bin/python -I code/d7_checks.py   -> results/tables/d7_checks.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
el = L.load_sheet(L.Q4, "Elective Waitlist")
el.loc[el["U_masked"], "U"] = 2
el.loc[el["T_masked"], "T"] = 2
el["L"] = (el["T"] - el["U"]).clip(lower=0)
tot = el.groupby(["District", "month"])["L"].sum(min_count=1).unstack()
months = [P("2025-11"), P("2026-01"), P("2026-03")]
named = ["Canterbury", "Nelson Marlborough", "South Canterbury", "West Coast", "Southern"]
out = {"elective_south_island_lt5_as_2": {
    "note": "Elective long-waiters (waiting 120 days or more); '<5' in U or T counted as 2, L clipped at 0.",
    "totals": {dn: {str(m): float(tot.loc[dn, m]) for m in months} for dn in named}}}
d6 = json.loads((L.TAB / "d6_checks.json").read_text())["elective_south_island"]["totals"]
out["direction_jan_to_mar_same_as_d6"] = {
    dn: (out["elective_south_island_lt5_as_2"]["totals"][dn]["2026-03"] - out["elective_south_island_lt5_as_2"]["totals"][dn]["2026-01"] > 0)
    == (d6[dn]["2026-03"] - d6[dn]["2026-01"] > 0) for dn in named}
(L.TAB / "d7_checks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
