"""G3 hand traces: an independent re-implementation of the detector rules (plan section 2.3) for single events.

  python3 -I code/hand_trace.py E013 E008 E010   -> results/tables/hand_traces.json

Written without importing detect.py. For the event's country it reads the raw IODA files directly, builds each
signal's 10-minute series with plain dictionaries, takes the 7-day same-slot median baseline (4+ of 7 non-null),
marks a signal down at <= 0.5 x baseline (baseline >= 3 for bgp and ping-slash24, > 0 for gtr), and a slot as a
disruption when 2+ signals are down. It then grows the run containing the event's first slot, merging gaps of
under 1 hour, and compares start, end and the minimum fraction of baseline with events.csv.
"""
import csv
import gzip
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
IODA, TAB = RUN / "data" / "ioda", RUN / "results" / "tables"
S = 600
FLOOR = {"bgp": 3.0, "ping-slash24": 3.0, "gtr": 0.0}


def ts(s):
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())


def iso_t(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def series(iso, t0, t1):
    acc = {k: {} for k in FLOOR}
    for f in sorted(IODA.glob(f"{iso}_*.json.gz")):
        a, b = map(int, f.name[len(iso) + 1:-8].split("_"))
        if b <= t0 or a >= t1:
            continue
        for s in json.load(gzip.open(f))["data"][0]:
            ds = s["datasource"]
            if ds not in acc:
                continue
            step = s["step"]
            for i, v in enumerate(s["values"]):
                if not isinstance(v, (int, float)):
                    continue
                t = s["from"] + i * step
                slots = range(t - t % S, t + step, S) if step >= 1800 else [t - t % S]
                for k in slots:
                    if t0 <= k < t1 and (step < 1800 or k < t + step):
                        acc[ds].setdefault(k, []).append(v)
    return {ds: {k: sum(v) / len(v) for k, v in d.items()} for ds, d in acc.items()}


def trace(ev):
    e0, e1 = ts(ev["start_utc"]), ts(ev["end_utc"])
    t0, t1 = e0 - 9 * 86400, e1 + 86400
    ser = series(ev["iso"], t0, t1)

    def base(ds, k):
        prev = [ser[ds].get(k - d * 86400) for d in range(1, 8)]
        prev = [x for x in prev if x is not None]
        return statistics.median(prev) if len(prev) >= 4 else None

    def down(ds, k):
        v, b = ser[ds].get(k), base(ds, k)
        if v is None or b is None or not (b >= FLOOR[ds] if ds != "gtr" else b > 0):
            return False, None
        return v <= 0.5 * b, v / b

    def disrupted(k):
        return sum(down(ds, k)[0] for ds in FLOOR) >= 2

    k = e0
    assert disrupted(k), "first slot not disrupted"
    start = k
    gap = 0
    while start - S >= t0 + 7 * 86400:
        j = start - S
        g = 0
        while g < 6 and not disrupted(j - g * S):
            g += 1
        if g < 6 and j - g * S >= t0 + 7 * 86400:
            start = j - g * S
        else:
            break
    end = e0
    while True:
        g = 1
        while g <= 6 and not disrupted(end + g * S):
            g += 1
        if g <= 6 and end + g * S < t1:
            end = end + g * S
        else:
            break
    minfrac = {}
    for ds in FLOOR:
        fr = [down(ds, k)[1] for k in range(start, end + S, S)]
        fr = [x for x in fr if x is not None]
        minfrac[ds] = round(min(fr), 4) if fr else None
    got = {"start_utc": iso_t(start), "end_utc": iso_t(end + S), "duration_h": round((end + S - start) / 3600, 2),
           "minfrac": minfrac}
    want = {"start_utc": ev["start_utc"], "end_utc": ev["end_utc"], "duration_h": float(ev["duration_h"]),
            "minfrac": {ds: (round(float(ev[f"minfrac_{ds}"]), 4) if ev[f"minfrac_{ds}"] not in ("", "nan") else None)
                        for ds in FLOOR}}
    match = got["start_utc"] == want["start_utc"] and got["end_utc"] == want["end_utc"]
    return {"event_id": ev["event_id"], "iso": ev["iso"], "independent": got, "events_csv": want,
            "start_end_match": match}


def main():
    ids = sys.argv[1:]
    ev = {r["event_id"]: r for r in csv.DictReader(open(TAB / "events.csv"))}
    out = [trace(ev[i]) for i in ids]
    (TAB / "hand_traces.json").write_text(json.dumps(out, indent=1))
    for o in out:
        print(o["event_id"], o["start_end_match"], o["independent"], o["events_csv"])


if __name__ == "__main__":
    main()
