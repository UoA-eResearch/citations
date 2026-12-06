"""National disruption detector (plan section 2.3). Reads only data/ioda/ and the frozen cable panel.

  python3 -I code/detect.py coverage    -> results/tables/coverage_signals.csv (per country-month, before detection)
  python3 -I code/detect.py run         -> results/tables/events.csv, results/tables/detect_summary.json

Rules (frozen in plan.md, thresholds from the lead):
  grid      10-minute slots; bgp = mean of its 5-minute values in the slot; ping-slash24 as is; each gtr value fills
            its three slots; null stays null
  baseline  median of the same slot on each of the previous 7 days, needing >= 4 non-null values
  down      value non-null, baseline present and >= 3 (bgp, ping-slash24) or > 0 (gtr), value <= 0.5 x baseline
  slot      disruption if >= 2 signals are down
  event     maximal run of disruption slots after merging runs separated by < 1 hour; kept if >= 2 hours
  artefact  events starting within 1 hour of its start in >= 6 of the 22 countries (itself included)
Events are kept if they start in 2022-02-01 .. 2026-11-30 (UTC); the 7 days before are baseline lead-in only.
"""
import csv
import gzip
import json
import sys
import warnings
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
IODA, TAB = RUN / "data" / "ioda", RUN / "results" / "tables"
ISO = ["AS", "CK", "FM", "FJ", "PF", "GU", "KI", "MH", "NR", "NC", "NU", "MP", "PW", "PG", "PN", "WS", "SB", "TK",
       "TO", "TV", "VU", "WF"]
SIGNALS = ["bgp", "ping-slash24", "gtr"]
SLOT, DAY = 600, 144
T0 = int(datetime(2022, 1, 25, tzinfo=timezone.utc).timestamp())
T1 = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
WIN0 = int(datetime(2022, 2, 1, tzinfo=timezone.utc).timestamp())
NSLOT = (T1 - T0) // SLOT
FLOOR = {"bgp": 3.0, "ping-slash24": 3.0, "gtr": 0.0}
MERGE_GAP, MIN_LEN, ARTEFACT_N, ARTEFACT_WIN = 6, 12, 6, 6   # in slots: < 1 h gap, >= 2 h, 6 countries, +-1 h


def to_grid(series, t0=T0, nslot=NSLOT):
    """series: list of (timestamp, value or None, step). Returns float array with NaN for missing."""
    s, n = np.zeros(nslot), np.zeros(nslot)
    for ts, v, step in series:
        if v is None or not isinstance(v, (int, float)):
            continue
        if step >= 1800:   # gtr: fill each slot the value covers
            for k in range((ts - t0) // SLOT, (ts + step - t0) // SLOT):
                if 0 <= k < nslot:
                    s[k] += v
                    n[k] += 1
        else:
            k = (ts - t0) // SLOT
            if 0 <= k < nslot:
                s[k] += v
                n[k] += 1
    out = np.full(nslot, np.nan)
    m = n > 0
    out[m] = s[m] / n[m]
    return out


def load_country(iso):
    raw = defaultdict(dict)   # signal -> {timestamp: (value, step)}
    for f in sorted(IODA.glob(f"{iso}_*.json.gz")):
        d = json.loads(gzip.decompress(f.read_bytes()))
        for s in (d.get("data") or [[]])[0]:
            ds = s.get("datasource")
            if ds not in SIGNALS:
                continue
            for i, v in enumerate(s["values"]):
                raw[ds][s["from"] + i * s["step"]] = (v, s["step"])
    return {ds: to_grid([(ts, v, st) for ts, (v, st) in raw[ds].items()]) for ds in SIGNALS}


def baseline(x):
    """Median of the same slot on each of the previous 7 days; NaN unless >= 4 of 7 are present."""
    n = len(x)
    lag = np.full((7, n), np.nan)
    for d in range(1, 8):
        lag[d - 1, d * DAY:] = x[:n - d * DAY]
    cnt = np.sum(~np.isnan(lag), axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)   # all-NaN columns: median NaN, masked below anyway
        med = np.nanmedian(lag, axis=0)
    med[cnt < 4] = np.nan
    return med


def down_mask(x, base, floor):
    with np.errstate(invalid="ignore"):
        ok = ~np.isnan(x) & ~np.isnan(base) & (base >= floor) & (base > 0)
        return ok & (x <= 0.5 * base), ok


def runs(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    out, a, b = [], idx[0], idx[0]
    for k in idx[1:]:
        if k - b - 1 < MERGE_GAP:   # gap of < 1 hour (fewer than 6 empty slots): merge
            b = k
        else:
            out.append((a, b))
            a = b = k
    out.append((a, b))
    return [(a, b) for a, b in out if b - a + 1 >= MIN_LEN]


def detect(arrs, t0=T0):
    downs, frac = {}, {}
    for ds, x in arrs.items():
        base = baseline(x)
        downs[ds], _ = down_mask(x, base, FLOOR[ds])
        with np.errstate(all="ignore"):
            frac[ds] = x / base
    cnt = sum(downs[ds].astype(int) for ds in downs)
    events = []
    for a, b in runs(cnt >= 2):
        ev = {"start": t0 + a * SLOT, "end": t0 + (b + 1) * SLOT, "slots": int(b - a + 1),
              "disruption_slots": int((cnt[a:b + 1] >= 2).sum())}
        for ds in arrs:
            seg = frac[ds][a:b + 1]
            ev[f"down_slots_{ds}"] = int(downs[ds][a:b + 1].sum())
            ev[f"minfrac_{ds}"] = (float(np.nanmin(seg)) if np.any(~np.isnan(seg)) else None)
        events.append(ev)
    return events


def iso_month(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m")


def panel():
    return {(r["iso"], r["month"]): r for r in csv.DictReader(open(TAB / "cable_panel.csv"))}


def coverage():
    rows = []
    for iso in ISO:
        arrs = load_country(iso)
        bases = {ds: baseline(x) for ds, x in arrs.items()}
        months = np.array([iso_month(T0 + k * SLOT) for k in range(NSLOT)])
        usable = {ds: down_mask(arrs[ds], bases[ds], FLOOR[ds])[1] for ds in SIGNALS}
        two = sum(usable[ds].astype(int) for ds in SIGNALS) >= 2
        for m in sorted(set(months)):
            if m < "2022-02":
                continue
            sel = months == m
            row = {"iso": iso, "month": m}
            for ds in SIGNALS:
                row[f"present_{ds}"] = round(float(np.mean(~np.isnan(arrs[ds][sel]))), 4)
                row[f"usable_{ds}"] = round(float(np.mean(usable[ds][sel])), 4)
            row["detectable_2plus"] = round(float(np.mean(two[sel])), 4)
            rows.append(row)
    with open(TAB / "coverage_signals.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("coverage rows:", len(rows))


def run():
    P = panel()
    allev = []
    for iso in ISO:
        for ev in detect(load_country(iso)):
            if WIN0 <= ev["start"] < T1:
                ev["iso"] = iso
                ev["status"] = P[(iso, iso_month(ev["start"]))]["status"]
                allev.append(ev)
    for ev in allev:
        near = {e["iso"] for e in allev if abs(e["start"] - ev["start"]) <= ARTEFACT_WIN * SLOT}
        ev["countries_within_1h"] = len(near)
        ev["artefact"] = int(len(near) >= ARTEFACT_N)
    allev.sort(key=lambda e: (e["start"], e["iso"]))
    cols = ["event_id", "iso", "status", "start_utc", "end_utc", "duration_h", "artefact", "countries_within_1h",
            "disruption_slots"] + [f"down_slots_{ds}" for ds in SIGNALS] + [f"minfrac_{ds}" for ds in SIGNALS]
    with open(TAB / "events.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for i, ev in enumerate(allev, 1):
            w.writerow([f"E{i:03d}", ev["iso"], ev["status"],
                        datetime.fromtimestamp(ev["start"], timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                        datetime.fromtimestamp(ev["end"], timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                        round(ev["slots"] / 6, 2), ev["artefact"], ev["countries_within_1h"], ev["disruption_slots"]]
                       + [ev[f"down_slots_{ds}"] for ds in SIGNALS]
                       + [None if ev[f"minfrac_{ds}"] is None else round(ev[f"minfrac_{ds}"], 3) for ds in SIGNALS])
    real = [e for e in allev if not e["artefact"]]
    summ = {"events": len(allev), "artefacts": len(allev) - len(real),
            "by_status": {s: sum(e["status"] == s for e in real) for s in ("single", "multi", "none")},
            "by_country": {i: sum(e["iso"] == i for e in real) for i in ISO}}
    (TAB / "detect_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    {"coverage": coverage, "run": run}[sys.argv[1]]()
