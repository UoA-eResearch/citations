"""Synthetic recall of the frozen detector (plan section 2.3, "Synthetic recall"), and the known-event check.

  venv/bin/python -I code/synthetic_recall.py recall   -> results/tables/synthetic_recall.json, synthetic_recall.csv
  venv/bin/python -I code/synthetic_recall.py known    -> results/tables/known_event_vanuatu.json (needs events.csv)

Recall. For each country, 30 complete outages of each duration (2, 4 and 8 hours) are planted at random times
(seed 20261207, on the 10-minute grid) in the real series of 2022-02-01 to 2022-04-30. Each plant is tested on its own
copy of the series, so plants never overlap or feed one another's baseline. A complete outage sets all three signals
to 0 for its duration. The detector (detect.detect, unchanged) runs on the window from 8 days before the plant to
1 day after; a plant counts as detected if any detected event overlaps it. Real events already in the window are
ignored unless they overlap the plant, and the report gives the share of plants that overlap a real event detected
without the plant (those detections are not credited to the plant).

Known event. Whether events.csv holds a Vanuatu event that starts between 2024-12-16 and 2024-12-30 (UTC); reported
either way.
"""
import csv
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detect as D  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
SEED, PER = 20261207, 30
DURS_H = (2, 4, 8)
P0 = int(datetime(2022, 2, 1, tzinfo=timezone.utc).timestamp())
P1 = int(datetime(2022, 5, 1, tzinfo=timezone.utc).timestamp())
PRE, POST = 8 * D.DAY, 1 * D.DAY


def overlaps(events, a_ts, b_ts):
    return any(e["start"] < b_ts and e["end"] > a_ts for e in events)


def recall():
    rng = random.Random(SEED)
    rows = []
    for iso in D.ISO:
        arrs = D.load_country(iso)
        k0, k1 = (P0 - D.T0) // D.SLOT, (P1 - D.T0) // D.SLOT
        for h in DURS_H:
            n = h * 6
            for rep in range(PER):
                k = rng.randrange(k0, k1 - n)          # plant occupies slots k .. k+n-1, all inside Feb-Apr 2022
                lo, hi = max(0, k - PRE), min(D.NSLOT, k + n + POST)
                win = {ds: x[lo:hi].copy() for ds, x in arrs.items()}
                t0 = D.T0 + lo * D.SLOT
                a_ts, b_ts = D.T0 + k * D.SLOT, D.T0 + (k + n) * D.SLOT
                before = overlaps(D.detect(win, t0), a_ts, b_ts)
                for ds in win:
                    win[ds][k - lo:k - lo + n] = 0.0
                after = overlaps(D.detect(win, t0), a_ts, b_ts)
                rows.append({"iso": iso, "hours": h, "rep": rep,
                             "start_utc": datetime.fromtimestamp(a_ts, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                             "real_event_overlaps": int(before), "detected": int(after and not before)})
    with open(TAB / "synthetic_recall.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    out = {"seed": SEED, "per_duration_per_country": PER, "window": "2022-02-01..2022-04-30", "by_duration": {},
           "by_country": {}, "by_country_duration": {}}
    for h in DURS_H:
        sub = [r for r in rows if r["hours"] == h and not r["real_event_overlaps"]]
        out["by_duration"][f"{h}h"] = {"n": len(sub), "detected": sum(r["detected"] for r in sub),
                                       "recall": round(np.mean([r["detected"] for r in sub]), 4) if sub else None,
                                       "excluded_real_overlap": sum(r["real_event_overlaps"] for r in rows
                                                                    if r["hours"] == h)}
    for iso in D.ISO:
        sub = [r for r in rows if r["iso"] == iso and not r["real_event_overlaps"]]
        out["by_country"][iso] = round(np.mean([r["detected"] for r in sub]), 4) if sub else None
        for h in DURS_H:
            s2 = [r["detected"] for r in sub if r["hours"] == h]
            out["by_country_duration"][f"{iso}/{h}h"] = round(np.mean(s2), 4) if s2 else None
    (TAB / "synthetic_recall.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["by_duration"]), json.dumps(out["by_country"]))


def known():
    lo, hi = "2024-12-16", "2024-12-31"
    ev = [r for r in csv.DictReader(open(TAB / "events.csv"))
          if r["iso"] == "VU" and lo <= r["start_utc"][:10] < hi]
    out = {"window_utc": f"{lo}..2024-12-30", "detected": bool(ev),
           "events": [{k: r[k] for k in ("event_id", "start_utc", "end_utc", "duration_h", "artefact", "status")}
                      for r in ev]}
    (TAB / "known_event_vanuatu.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    {"recall": recall, "known": known}[sys.argv[1]]()
