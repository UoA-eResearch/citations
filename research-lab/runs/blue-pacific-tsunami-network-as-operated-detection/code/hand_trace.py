"""G3 hand traces: three source-days recomputed from the raw files with plain loops, then compared with the
vectorised pipeline (avail.py + analysis.detection).

  venv/bin/python -I code/hand_trace.py   -> results/tables/hand_trace_summary.json (no raw values; ids and minutes)

Cases (seed 20261207):
  A. a source-day on which the designed network's nearest station is reporting (no day has every designed station
     reporting; the count is recorded);
  B. a source-day on which the designed network's nearest station (in travel time) is not reporting;
  C. a day inside a partner station-year that is not archived, for the source nearest that station.
The trace re-reads that day's rows from the raw NDBC and GeoNet files, counts the 15-minute slots by hand, applies
the 48-slot rule and the installed and not-archived rules, and takes the minimum travel time + 15 minutes.
"""
import csv
import gzip
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import analysis as A  # noqa: E402

DATA, TAB = RUN / "data", RUN / "results" / "tables"


def raw_slots(key, day):
    """Distinct 15-minute slots with a real-time value on `day`, read directly from the raw files."""
    slots = set()
    if key.startswith("NZ"):
        for f in sorted((DATA / "geonet").glob(f"{key}_*_{day.year}-{day.month:02d}.json.gz")):
            for series in json.loads(gzip.decompress(f.read_bytes())):
                for rec in series.get("data", []):
                    if rec["ts"][:10] == day.isoformat():
                        hh, mm = int(rec["ts"][11:13]), int(rec["ts"][14:16])
                        slots.add(hh * 4 + mm // 15)
    else:
        f = DATA / "ndbc" / f"{key}t{day.year}.txt.gz"
        if f.exists():
            for line in gzip.decompress(f.read_bytes()).decode("ascii", "replace").splitlines():
                p = line.split()
                if line.startswith("#") or len(p) < 8:
                    continue
                if (int(p[0]), int(p[1]), int(p[2])) != (day.year, day.month, day.day):
                    continue
                if p[6] == "1" and p[7].startswith("9999"):
                    continue
                slots.add(int(p[3]) * 4 + int(p[4]) // 15)
    return len(slots)


def main():
    z, src, TT = A.load()
    keys, cls = list(z["keys"]), list(z["cls"])
    inst, na, slots = z["installed"], z["not_arch"], z["slots"]
    des = inst & ~na
    op = des & (slots >= 48)
    Td, To = A.detection(TT, des), A.detection(TT, op)
    rng = np.random.default_rng(A.SEED)
    nday = slots.shape[1]
    cases = {}
    # A: every designed station reporting never occurs (some buoy is always down), so A is a source-day on which
    #    the designed network's nearest station is reporting (T_operated = T_designed)
    # B: nearest designed station not reporting
    full, near_down = [], []
    for s in range(len(src)):
        M = np.where(des, TT[s], np.inf)
        k = M.argmin(axis=0)
        for d in np.flatnonzero(des.any(axis=0)):
            (full if op[k[d], d] else near_down).append((s, int(d)))
    cases["A_all_reporting_days"] = int(sum(np.all(op[des[:, d], d]) for d in range(nday) if des[:, d].any()))
    # C: partner not-archived day
    na_days = [(k, d) for k in range(len(keys)) for d in np.flatnonzero(na[k] & inst[k])]
    picks = {"A": full[rng.integers(len(full))] if full else None,
             "B": near_down[rng.integers(len(near_down))] if near_down else None}
    if na_days:
        k, d = na_days[rng.integers(len(na_days))]
        s = int(np.argmin([TT[i, k, d] for i in range(len(src))]))
        picks["C"] = (s, int(d))
        cases["C_station"] = keys[k]
    else:
        picks["C"] = None
    tt = {}
    for r in csv.DictReader(open(TAB / "travel_times.csv")):
        tt[(r["source_id"], r["station"])] = float(r["minutes"]) if r["minutes"] not in ("", "None") else float("inf")
    dkeys = [json.loads(x) for x in z["deploy_keys"]]
    for name in ("A", "B", "C"):
        if picks[name] is None:
            cases[name] = {"status": "no such source-day"}
            continue
        s, d = picks[name]
        day = A.D0 + timedelta(days=int(d))
        best_des, best_op, rows = float("inf"), float("inf"), []
        for k, key in enumerate(keys):
            if not inst[k, d] or na[k, d]:
                continue
            n = raw_slots(key, day)
            dk = dkeys[k][int(z["deploy"][k, d])]
            t = tt.get((src[s]["source_id"], dk), float("inf"))
            best_des = min(best_des, t)
            if n >= 48:
                best_op = min(best_op, t)
            rows.append({"station": key, "class": cls[k], "slots_by_hand": n, "slots_pipeline": int(slots[k, d]),
                         "travel_min": t})
        rows.sort(key=lambda r: r["travel_min"])
        cases[name] = {"source": src[s]["source_id"], "day": day.isoformat(),
                       "T_designed_by_hand": best_des + 15, "T_designed_pipeline": float(Td[s, d]),
                       "T_operated_by_hand": best_op + 15, "T_operated_pipeline": float(To[s, d]),
                       "nearest_five": rows[:5],
                       "slot_mismatches": sum(r["slots_by_hand"] != r["slots_pipeline"] for r in rows),
                       "match": bool(np.isclose(best_des + 15, Td[s, d]) and
                                     (np.isclose(best_op + 15, To[s, d]) or (np.isinf(best_op) and np.isinf(To[s, d]))))}
    out = TAB / "hand_trace_summary.json"
    out.write_text(json.dumps(cases, indent=1, default=float))
    print(json.dumps({k: (v.get("match"), v.get("slot_mismatches")) for k, v in cases.items() if isinstance(v, dict)}))


if __name__ == "__main__":
    main()
