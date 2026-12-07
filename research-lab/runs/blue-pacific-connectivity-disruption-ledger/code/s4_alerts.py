"""S4 (plan section 3): overlap between the detected events and IODA's own country outage alerts. No verdict.

  python3 -I code/s4_alerts.py   -> results/tables/s4_alerts.json

Reads results/tables/events.csv and data/ioda/alerts_<ISO>_<year>.json.gz (GET /v2/outages/events, one file per
country and year; the API extends each request window by 14 days, so alerts are de-duplicated on
(datasource, start, duration)). Written after detection and before this script was first run.

Definitions:
  alert interval  [start, start + duration) for one alert, any datasource, kept if it intersects the window
                  2022-02-01 .. 2026-12-01 (UTC)
  A (events -> alerts)  share of detected non-artefact events that overlap at least one alert interval in the same
                  country; also by datasource
  B (alerts -> events)  alert intervals of a country are merged where they overlap (union over datasources) into
                  alert episodes; share of episodes that overlap a detected event in the same country. Reported for
                  all episodes, for episodes lasting at least 2 h (the detector's minimum), and for episodes of 2 h
                  to 7 days (longer ones are mostly long statistical alerts on a single signal)
Overlap means the two half-open intervals intersect.
"""
import csv
import gzip
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB, IODA = RUN / "results" / "tables", RUN / "data" / "ioda"
W0 = int(datetime(2022, 2, 1, tzinfo=timezone.utc).timestamp())
W1 = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())


def ts(s):
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())


def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


def main():
    ev = [r for r in csv.DictReader(open(TAB / "events.csv")) if r["artefact"] == "0"]
    alerts, seen, nfile, full = defaultdict(list), set(), 0, 0
    for f in sorted(IODA.glob("alerts_*.json.gz")):
        d = json.load(gzip.open(f))
        nfile += 1
        assert not d.get("error"), (f.name, d["error"])
        rows = d["data"] or []
        full += len(rows) >= 2000
        iso = f.name.split("_")[1]
        for a in rows:
            assert a["location"] == f"country/{iso}"
            key = (iso, a["datasource"], a["start"], a["duration"])
            if key in seen:
                continue
            seen.add(key)
            s, e = a["start"], a["start"] + a["duration"]
            if overlaps(s, e, W0, W1):
                alerts[iso].append((s, e, a["datasource"]))
    n_alerts = sum(len(v) for v in alerts.values())
    # A
    hit, by_ds = 0, Counter()
    rows_a = []
    for r in ev:
        s, e = ts(r["start_utc"]), ts(r["end_utc"])
        ds = sorted({d for a0, a1, d in alerts[r["iso"]] if overlaps(s, e, a0, a1)})
        hit += bool(ds)
        for d in ds:
            by_ds[d] += 1
        rows_a.append({"event_id": r["event_id"], "iso": r["iso"], "overlaps_alert": bool(ds), "datasources": ds})
    # B
    episodes = []
    for iso, v in alerts.items():
        v = sorted(v)
        cur = None
        for a0, a1, d in v:
            if cur and a0 <= cur[1]:
                cur[1] = max(cur[1], a1)
                cur[2].add(d)
            else:
                if cur:
                    episodes.append((iso, *cur))
                cur = [a0, a1, {d}]
        if cur:
            episodes.append((iso, *cur))
    evi = defaultdict(list)
    for r in ev:
        evi[r["iso"]].append((ts(r["start_utc"]), ts(r["end_utc"])))

    def b_share(eps):
        k = sum(any(overlaps(a0, a1, s, e) for s, e in evi[iso]) for iso, a0, a1, _ in eps)
        return {"episodes": len(eps), "overlap_event": k, "share": round(k / len(eps), 4) if eps else None}

    long2 = [x for x in episodes if x[2] - x[1] >= 7200]
    mid = [x for x in long2 if x[2] - x[1] <= 7 * 86400]
    multi = [x for x in mid if len(x[3]) >= 2]
    out = {
        "files": nfile, "files_at_limit_2000": full, "alerts_in_window_dedup": n_alerts,
        "alerts_by_datasource": dict(Counter(d for v in alerts.values() for _, _, d in v)),
        "A_events_to_alerts": {"events": len(ev), "overlap_any_alert": hit,
                               "share": round(hit / len(ev), 4) if ev else None, "by_datasource": dict(by_ds)},
        "B_alerts_to_events": {"all_episodes": b_share(episodes), "episodes_ge_2h": b_share(long2),
                               "episodes_2h_to_7d": b_share(mid),
                               "episodes_2h_to_7d_two_plus_datasources": b_share(multi)},
        "events": rows_a,
    }
    (TAB / "s4_alerts.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "events"}))


if __name__ == "__main__":
    main()
