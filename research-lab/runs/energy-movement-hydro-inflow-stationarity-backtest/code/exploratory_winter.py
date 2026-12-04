"""D3 (exploratory, after results): E2 vs E0 for 91-day windows inside May-September (origins 30 Apr - 2 Jul).

  venv/bin/python -I code/exploratory_winter.py   -> results/tables/exploratory_winter.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as B  # noqa: E402
import bt_lib as bt  # noqa: E402

WINTER_MD = set(bt.ORIGIN_MD[17:27])          # 30 Apr ... 2 Jul in the 365-day reference year
assert min(WINTER_MD) == (4, 30) and max(WINTER_MD) == (7, 2), sorted(WINTER_MD)


def main():
    start, cols, _ = B.load()
    out = {}
    for reg in ("NZ", "SI"):
        recs = [r for r in B.run_backtest(bt.Series(start, cols[reg]), 91) if (r["m"], r["d"]) in WINTER_MD]
        for tau in (0.1, 0.04):
            out[f"{reg}_h91_winter_tau{tau}_E2_vs_E0"] = B.compare(recs, f"L_E0_{tau}", f"L_E2_{tau}")
        out[f"{reg}_h91_winter_mean_slope_gwh_per_year"] = float(np.mean([r["slope"] for r in recs]))
    (B.TAB / "exploratory_winter.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v if not isinstance(v, dict) else f"R {v['R']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] "
              f"{v['verdict_rule']} widened {v['verdict_widened']} n={v['n_origins']}")


if __name__ == "__main__":
    main()
