"""Provenance pilot (plan section 2.2): are the archived 15-minute series real-time transmissions or back-filled
recovered data?

  python3 -I code/provenance.py fetch     -> data/provenance/ncei/<file>.zip, data/provenance/geonet_raw/*.json.gz
  python3 -I code/provenance.py compare   -> results/tables/provenance.json

NOAA:
  - The three NOAA deployments with the longest overlap with their NDBC 2009 file: 21413, 32412 and 52401.
  - Each NCEI recovered high-rate file ("-ed.dat") is compared with the NDBC 15-minute rows over the overlap.
  - NCEI holds no recovered file for any deployment after 2010, so the pilot tests how the NDBC archive is
    assembled, on 2009 data.
GeoNet:
  - The two deployments with the longest `15m` span: NZB sensor 42 and NZC sensor 41.
  - `15m` is compared with `raw` (recovered 15-second data) over six calendar months each (every fourth month from
    the first full month).
Measures, per deployment:
  - slots_recovered: 15-minute slots in the overlap with a recovered sample within 1 minute of the slot.
  - slots_archived: slots with an archived 15-minute value.
  - recovered_not_archived: slots where the recovered record has data but the archive has none. These are
    transmission gaps; any of them shows the archive is not back-filled.
  - archived_not_recovered: slots archived with no recovered data.
  - value agreement where both exist (median and 99th percentile absolute difference, metres).
Decision rule (plan): NOAA availability is treated as an upper bound if, for every NOAA deployment, the NDBC series
has no slot recovered-but-not-archived (no gap pattern), or its values duplicate the recovered record at every slot
while showing no gaps.
"""
import csv
import gzip
import io
import json
import sys
import time
import urllib.request
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
P = DATA / "provenance"
UA = {"User-Agent": "research-lab (open-data study)"}
NCEI = "https://www.ngdc.noaa.gov/hazard/data/DART/"
NOAA = {"21413": "21413_20080423to20100615-ed.dat.zip", "32412": "32412_20071101to20091012-ed.dat.zip",
        "52401": "52401_20070714to20090809-ed.dat.zip"}
GEONET = {("NZB", "42"): ("2023-12-07", "2025-12-15"), ("NZC", "41"): ("2021-12-11", "2023-12-19")}


def get(url):
    err = None
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (i + 1))
    print(f"ERROR {url}: {err}", flush=True)
    return None


def geonet_months(first):
    d = datetime.strptime(first, "%Y-%m-%d").date()
    y, m = (d.year, d.month + 1) if d.month < 12 else (d.year + 1, 1)
    out = []
    for k in range(6):
        mm = m - 1 + 4 * k
        out.append((y + mm // 12, mm % 12 + 1))
    return out


def fetch():
    (P / "ncei").mkdir(parents=True, exist_ok=True)
    (P / "geonet_raw").mkdir(parents=True, exist_ok=True)
    errors = 0
    for sid, f in NOAA.items():
        out = P / "ncei" / f
        if out.exists():
            continue
        time.sleep(2)
        b = get(NCEI + f)
        if b is None:
            errors += 1
            continue
        out.write_bytes(b)
    for (sta, sc), (first, _) in GEONET.items():
        for y, m in geonet_months(first):
            for method in ("raw", "15m"):
                out = P / "geonet_raw" / f"{sta}_{sc}_{method}_{y}-{m:02d}.json.gz"
                if out.exists():
                    continue
                a = date(y, m, 1)
                b_ = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
                time.sleep(1)
                b = get(f"https://tilde.geonet.org.nz/v4/data/dart/{sta}/water-height/{sc}/{method}/nil/{a}/{b_}")
                if b is None:
                    errors += 1
                    continue
                out.write_bytes(gzip.compress(b))
    print("fetch done; errors", errors)
    sys.exit(1 if errors else 0)


def slot(dt):
    return int((dt - datetime(1970, 1, 1, tzinfo=timezone.utc)).total_seconds() // 900)


def ncei_series(path):
    """Recovered record: {epoch seconds: measured value} from the zip's 15-second member.

    Lines look like "21413|2008.04.23 02.27.00.000|8697.87793|...": station, UTC time, measured value (column 3),
    then model and residual columns. Values of 0 are gaps. The processing summary says gaps can be filled by copying
    the previous value, so runs of 40 or more identical consecutive values (10 minutes) are dropped as no data. The
    measured value is on a different scale from NDBC's heights; compare() rescales by the median ratio.
    """
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if "_15sec" in n][0]
    times, vals, bad = [], [], 0
    for line in io.TextIOWrapper(z.open(name), encoding="ascii", errors="replace"):
        p = line.split("|")
        if len(p) < 3:
            continue
        try:
            dt = datetime.strptime(p[1].strip()[:19], "%Y.%m.%d %H.%M.%S").replace(tzinfo=timezone.utc)
            h = float(p[2])
        except ValueError:
            bad += 1
            continue
        times.append(int(dt.timestamp()))
        vals.append(h)
    t, v = np.array(times), np.array(vals)
    keep = v > 0
    run_start = np.r_[True, v[1:] != v[:-1]]
    ids = np.cumsum(run_start)
    run_len = np.bincount(ids)[ids]
    keep &= run_len < 40
    return dict(zip(t[keep].tolist(), v[keep].tolist())), name, {"unparsed_lines": bad, "dropped_zero": int((v <= 0).sum()),
                                                               "dropped_copied_runs": int(((run_len >= 40) & (v > 0)).sum())}


def compare_one(recovered, archived, lo, hi, rescale=False):
    """recovered: {epoch: h}; archived: {slot: h}; window [lo, hi) as datetimes. With rescale, recovered values are
    multiplied by the median archived/recovered ratio over the matched slots before differencing."""
    rec_slots = {}
    for t, h in recovered.items():
        s, off = divmod(t, 900)
        if off <= 60:
            rec_slots.setdefault(s, h)
        elif off >= 840:
            rec_slots.setdefault(s + 1, h)
    s0, s1 = slot(lo), slot(hi)
    rs = {s for s in rec_slots if s0 <= s < s1}
    ar = {s for s in archived if s0 <= s < s1}
    both = rs & ar
    scale = 1.0
    if rescale and both:
        scale = float(np.median([archived[s] / rec_slots[s] for s in both]))
    diffs = np.array([abs(archived[s] - scale * rec_slots[s]) for s in both]) if both else np.array([])
    return {"window": [lo.isoformat(), hi.isoformat()], "slots_in_window": s1 - s0, "slots_recovered": len(rs),
            "slots_archived": len(ar), "recovered_not_archived": len(rs - ar), "archived_not_recovered": len(ar - rs),
            "both": len(both),
            "median_abs_diff_m": round(float(np.median(diffs)), 4) if len(diffs) else None,
            "p99_abs_diff_m": round(float(np.percentile(diffs, 99)), 4) if len(diffs) else None,
            "share_identical_to_1mm": round(float(np.mean(diffs < 0.001)), 4) if len(diffs) else None,
            "scale_applied": round(scale, 6)}


def compare():
    res = {"noaa": {}, "geonet": {}}
    for sid, f in NOAA.items():
        rec, name, drops = ncei_series(P / "ncei" / f)
        arch = {}
        for line in gzip.decompress((DATA / "ndbc" / f"{sid}t2009.txt.gz").read_bytes()).decode().splitlines():
            p = line.split()
            if line.startswith("#") or len(p) < 8 or p[6] != "1" or p[7].startswith("9999"):
                continue
            dt = datetime(int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), tzinfo=timezone.utc)
            arch[slot(dt)] = float(p[7])
        a = datetime.strptime(f[6:14], "%Y%m%d").replace(tzinfo=timezone.utc)
        b = datetime.strptime(f[16:24], "%Y%m%d").replace(tzinfo=timezone.utc)
        lo = max(a + timedelta(days=1), datetime(2009, 1, 1, tzinfo=timezone.utc))
        hi = min(b, datetime(2010, 1, 1, tzinfo=timezone.utc))
        r = compare_one(rec, arch, lo, hi, rescale=True)
        r.update({"ncei_file": f, "ncei_member": name, "recovered_samples_kept": len(rec), **drops})
        res["noaa"][sid] = r
    for (sta, sc), (first, _) in GEONET.items():
        tot = None
        for y, m in geonet_months(first):
            rec, arch = {}, {}
            for method, tgt in (("raw", rec), ("15m", arch)):
                f = P / "geonet_raw" / f"{sta}_{sc}_{method}_{y}-{m:02d}.json.gz"
                for series in json.loads(gzip.decompress(f.read_bytes())):
                    for d in series.get("data", []):
                        dt = datetime.strptime(d["ts"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                        if method == "raw":
                            tgt[int(dt.timestamp())] = d["val"]
                        else:
                            tgt[slot(dt)] = d["val"]
            lo = datetime(y, m, 1, tzinfo=timezone.utc)
            hi = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=timezone.utc)
            r = compare_one(rec, arch, lo, hi)
            res["geonet"][f"{sta}/{sc}/{y}-{m:02d}"] = r
            if tot is None:
                tot = {k: 0 for k in ("slots_in_window", "slots_recovered", "slots_archived", "recovered_not_archived",
                                      "archived_not_recovered", "both")}
            for k in tot:
                tot[k] += r[k]
        res["geonet"][f"{sta}/{sc}/total"] = tot
    noaa_gaps = [res["noaa"][s]["recovered_not_archived"] for s in res["noaa"]]
    res["decision"] = {
        "noaa_deployments_with_transmission_gaps": sum(g > 0 for g in noaa_gaps),
        "noaa_upper_bound_fallback": all(g == 0 for g in noaa_gaps),
        "geonet_deployments_with_transmission_gaps": sum(
            res["geonet"][k]["recovered_not_archived"] > 0 for k in res["geonet"] if k.endswith("/total")),
    }
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "provenance.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["decision"], indent=1))
    for s, r in res["noaa"].items():
        print(s, {k: r[k] for k in ("slots_in_window", "slots_recovered", "slots_archived", "recovered_not_archived",
                                    "archived_not_recovered", "median_abs_diff_m", "share_identical_to_1mm")})
    for k, r in res["geonet"].items():
        if k.endswith("/total"):
            print(k, r)


if __name__ == "__main__":
    {"fetch": fetch, "compare": compare}[sys.argv[1]]()
