"""Exploratory (D4, after the results): did the two in-window events the lab knew before the plan reach the
detector's threshold? Plan section 5 lists a Manatua cable fault in August 2026 (Cook Islands, Niue, Samoa, French
Polynesia) and a power fault at a PNG landing station in September 2026. Neither is in events.csv.

  python3 -I code/known_events_check.py   -> results/tables/known_events_check.json

For each country and month it reports, per UTC day, the lowest fraction of the 7-day same-slot median reached by
each signal (same baseline and floors as the detector, via the independent code in hand_trace.py), and the lowest
value of the second-lowest signal in any slot (the detector needs two signals at or below 0.5 in the same slot).
"""
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import hand_trace as H  # noqa: E402

CASES = [("CK", 2026, 8), ("NU", 2026, 8), ("WS", 2026, 8), ("PF", 2026, 8), ("PG", 2026, 9)]


def month(iso, y, m):
    t0 = int(datetime(y, m, 1, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=timezone.utc).timestamp())
    ser = H.series(iso, t0 - 8 * 86400, t1)
    days, second = {}, (9.0, None)
    for k in range(t0, t1, 600):
        fr = {}
        for ds in H.FLOOR:
            prev = [ser[ds].get(k - d * 86400) for d in range(1, 8)]
            prev = [p for p in prev if p is not None]
            v = ser[ds].get(k)
            if v is None or len(prev) < 4:
                continue
            b = statistics.median(prev)
            if b <= 0 or (ds != "gtr" and b < 3):
                continue
            fr[ds] = v / b
        day = datetime.fromtimestamp(k, timezone.utc).strftime("%Y-%m-%d")
        for ds, f in fr.items():
            d = days.setdefault(day, {})
            d[ds] = round(min(d.get(ds, 9.0), f), 3)
        if len(fr) >= 2:
            s2 = sorted(fr.values())[1]
            if s2 < second[0]:
                second = (round(s2, 3), datetime.fromtimestamp(k, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))
    low = {d: v for d, v in days.items() if min(v.values()) < 0.6}
    return {"days_with_data": len(days), "days_any_signal_below_0.6": low,
            "lowest_second_signal": {"fraction": second[0], "slot": second[1]}}


def main():
    out = {f"{iso} {y}-{m:02d}": month(iso, y, m) for iso, y, m in CASES}
    (RUN / "results" / "tables" / "known_events_check.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v["lowest_second_signal"], list(v["days_any_signal_below_0.6"])[:6])


if __name__ == "__main__":
    main()
