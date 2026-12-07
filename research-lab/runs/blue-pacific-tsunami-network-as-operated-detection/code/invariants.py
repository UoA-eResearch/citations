"""G3 invariants, asserted on the committed inputs and outputs.

  venv/bin/python -I code/invariants.py   -> results/tables/invariants.json (each check and its counts)
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import analysis as A  # noqa: E402


def main():
    z, src, TT = A.load()
    inst, na, slots = z["installed"], z["not_arch"], z["slots"]
    des = inst & ~na
    op = des & (slots >= 48)
    out = {}
    # 1 designed = installed minus not-archived (station-days reconcile)
    assert des.sum() == inst.sum() - (inst & na).sum()
    out["designed_eq_installed_minus_not_archived"] = [int(des.sum()), int(inst.sum()), int((inst & na).sum())]
    # 2 operated is a subset of designed; slots within 0..96
    assert not (op & ~des).any() and slots.min() >= 0 and slots.max() <= 96
    out["operated_subset_of_designed"] = True
    out["slots_range"] = [int(slots.min()), int(slots.max())]
    # 3 T_operated >= T_designed on every source-day; no NaN; designed network never empty
    Td, To = A.detection(TT, des), A.detection(TT, op)
    assert not np.isnan(Td).any() and not np.isnan(To).any()
    assert (To >= Td).all()
    assert np.isfinite(Td).all()
    out["T_operated_ge_T_designed"] = True
    out["designed_finite_all_source_days"] = True
    out["operated_infinite_source_days"] = int((~np.isfinite(To)).sum())
    # 4 every source x station-position travel time exists and is finite and positive
    n_pos = sum(1 for _ in csv.DictReader(open(A.TAB / "inventory.csv")))
    tt = list(csv.DictReader(open(A.TAB / "travel_times.csv")))
    assert len(tt) == len(src) * n_pos == 59 * 103
    vals = np.array([float(r["minutes"]) for r in tt])
    assert np.isfinite(vals).all() and (vals > 0).all()
    out["travel_time_pairs"] = [len(tt), len(src), n_pos]
    # 5 the analysis' source-day count = sources x days
    a = json.loads((A.TAB / "analysis.json").read_text())
    assert a["H1"]["source_days"] == len(src) * slots.shape[1]
    out["source_days"] = a["H1"]["source_days"]
    # 6 avail_summary reconciles with the station-day arrays
    s = json.loads((A.TAB / "avail_summary.json").read_text())
    tot_i = sum(v["installed_station_days"] for v in s.values())
    tot_r = sum(v["reporting_station_days"] for v in s.values())
    assert tot_i == des.sum() and tot_r == op.sum()
    out["avail_summary_reconciles"] = [tot_i, tot_r]
    # 7 H2 eligibility and blindness counts recomputed
    Td0, To0 = A.detection(TT, des, 0.0), A.detection(TT, op, 0.0)
    assert int((Td0 <= 30).sum()) == a["H2"]["eligible_source_days"]
    assert int(((Td0 <= 30) & (To0 > 30)).sum()) == a["H2"]["blind"]
    out["H2_counts_recomputed"] = [a["H2"]["eligible_source_days"], a["H2"]["blind"]]
    (A.TAB / "invariants.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
