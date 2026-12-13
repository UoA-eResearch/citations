"""Snapshot the National Speed Limit Register (NSLR) FeatureServer.

The register is refreshed nightly and its history is rewritten silently (critic note), so the analysis keeps its own
copies:
  python nslr_snapshot.py --full    all fields + polygons (NZTM, EPSG:2193)  -> data/nslr_snapshots/<date>_full.json.gz
  python nslr_snapshot.py           all fields, no geometry                  -> data/nslr_snapshots/<date>_attrs.json.gz
  python nslr_snapshot.py --daemon  attribute snapshot every day at ~03:30 NZ time, full snapshot on Sundays (lab VM)
  python nslr_snapshot.py --check-fresh 3   exit 1 if the index's last accepted attribute snapshot is over 3 days old
Each file holds {"meta": {...}, "features": [...]}; meta records the server's dataLastEditDate, the record count and
the checks below. Since 2026-12-14 the snapshots are taken by .github/workflows/nslr-snapshot.yml (actions_snapshot.sh).

Partial loads (deviations.md D11). The publisher reloads the whole layer (new OBJECTIDs each time), roughly in order of
whenEffective, and a reload sometimes stops part-way and stays that way for hours. The snapshots of 2026-10-03 (70,029
rows), 12-05 (70,057) and 12-07 (59,062) lack almost every record effective from May 2026, while complete loads then
held about 93,300. The server's own count agrees with such a partial layer, so before D11 they were accepted. Now a
snapshot is accepted only if
  - dataLastEditDate is the same before and after the fetch, and at least QUIET_MIN minutes old when it starts;
  - its rows equal the server's count (when the count query answers; it sometimes times out) and have unique OBJECTIDs;
  - its rows are within BAND of the reference: the median of the last 5 accepted attribute snapshots in the index
    (data/nslr_index.tsv), or SEED before there are any, or --reference.
A snapshot that fails is still written, as <date>_<kind>_unverified.json.gz with the reasons in its meta. Every attempt
is appended to the index. Exit status: 0 accepted, 2 rejected, 1 error.
"""
import argparse
import datetime as dt
import gzip
import json
import statistics
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

SVC = "https://services.arcgis.com/CXBb7LAjgIIdcsPt/arcgis/rest/services/SpeedLimitZoneFull__View/FeatureServer/0"
DATA = Path(__file__).resolve().parents[1] / "data"
OUT = DATA / "nslr_snapshots"
INDEX = DATA / "nslr_index.tsv"
NZ = ZoneInfo("Pacific/Auckland")
PAGE = 2000
THREADS = 4
BAND = 0.03  # complete loads grew from 90,041 to 93,369 rows from 2026-10-10 to 12-13, by under 2.5% a day
QUIET_MIN = 10
SEED = ("2026-12-13", 93369)  # last complete snapshot before the index (release nslr-snapshots-2026-12; D11)
COLS = ["taken", "kind", "rows", "server_count", "zones", "unique", "data_last_edit", "edit_after", "quiet_min",
        "reference", "verdict", "reasons", "file"]


def get(url, params, tries=6):
    q = url + "?" + urllib.parse.urlencode(params)
    for k in range(tries):
        try:
            with urllib.request.urlopen(q, timeout=180) as r:
                d = json.load(r)
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print("retry", k, e, file=sys.stderr)
            time.sleep(10 * (k + 1))


def last_edit():
    return get(SVC, {"f": "json"})["editingInfo"]["dataLastEditDate"]


def server_count():
    try:  # the server sometimes answers this with a 504 after 60 s
        return get(SVC + "/query", {"where": "1=1", "returnCountOnly": "true", "f": "json"}, tries=2)["count"]
    except Exception as e:  # noqa: BLE001
        print("count unavailable:", e, file=sys.stderr)
        return None


def fetch(full):
    """All features, by offset in batches of THREADS pages, until a page comes back with fewer than PAGE."""
    base = {"where": "1=1", "outFields": "*", "orderByFields": "OBJECTID", "resultRecordCount": PAGE, "f": "json",
            "returnGeometry": "true" if full else "false"}
    if full:
        base["outSR"] = 2193
    feats, truncated, off = [], False, 0
    with ThreadPoolExecutor(THREADS) as ex:
        while True:
            pages = list(ex.map(lambda o: get(SVC + "/query", base | {"resultOffset": o}),
                                range(off, off + THREADS * PAGE, PAGE)))
            for d in pages:
                feats += d["features"]
                # a short page that says more records follow was cut by the server: offsets would then skip records
                truncated |= len(d["features"]) < PAGE and bool(d.get("exceededTransferLimit"))
            if len(pages[-1]["features"]) < PAGE:
                return feats, truncated
            off += THREADS * PAGE


def read_index(path):
    lines = path.read_text().splitlines() if path.exists() else []
    return [dict(zip(lines[0].split("\t"), ln.split("\t"))) for ln in lines[1:] if ln] if lines else []


def accepted(index):
    return [r for r in index if r.get("kind") == "attrs" and r.get("verdict") == "accepted"]


def reference(index, override=None):
    if override:
        return override, "given"
    acc = [int(r["rows"]) for r in accepted(index)][-5:]
    if acc:
        return int(statistics.median(acc)), f"median of the last {len(acc)} accepted"
    return SEED[1], f"seed {SEED[0]}"


def snapshot(full, index_path=INDEX, ref_override=None):
    kind = "full" if full else "attrs"
    ref, ref_src = reference(read_index(index_path), ref_override)
    start = dt.datetime.now(NZ)
    e0 = last_edit()
    n = server_count()
    feats, truncated = fetch(full)
    e1 = last_edit()
    rows = len(feats)
    ids = {f["attributes"]["OBJECTID"] for f in feats}
    zones = len({f["attributes"].get("speedLimitZoneId") for f in feats})
    # rows that differ in more than OBJECTID and GlobalID: complete loads repeat about 2,079 rows, and some reloads
    # repeat a further 1,000-row batch (D11)
    unique = len({tuple(sorted((k, v) for k, v in f["attributes"].items() if k not in ("OBJECTID", "GlobalID")))
                  for f in feats})
    quiet = (start.timestamp() * 1000 - e0) / 60000
    reasons = []
    if e1 != e0:
        reasons.append("layer edited during the fetch")
    elif quiet < QUIET_MIN:
        reasons.append(f"layer edited {quiet:.0f} min before the fetch")
    if n is not None and rows != n:
        reasons.append(f"server count {n}")
    if len(ids) != rows:
        reasons.append(f"{rows - len(ids)} duplicate OBJECTIDs")
    if truncated:
        reasons.append("a page was cut short by the server")
    if abs(rows / ref - 1) > BAND:
        reasons.append(f"{rows / ref - 1:+.1%} against reference {ref} ({ref_src})")
    verdict = "rejected" if reasons else "accepted"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{start:%Y-%m-%d}_{kind}{'' if verdict == 'accepted' else '_unverified'}.json.gz"
    m = {"taken": start.isoformat(), "service": SVC, "count": rows, "server_count": n, "geometry": full,
         "dataLastEditDate": e0, "dataLastEditDate_after": e1, "zones": zones, "unique": unique, "reference": ref,
         "reference_source": ref_src, "verdict": verdict, "reasons": reasons}
    with gzip.open(path, "wt") as fh:
        json.dump({"meta": m, "features": feats}, fh)
    row = {"taken": start.isoformat(timespec="seconds"), "kind": kind, "rows": rows,
           "server_count": "" if n is None else n, "zones": zones, "unique": unique, "data_last_edit": e0,
           "edit_after": e1, "quiet_min": f"{quiet:.0f}", "reference": ref, "verdict": verdict,
           "reasons": "; ".join(reasons), "file": path.name}
    new = not index_path.exists() or index_path.stat().st_size == 0
    index_path.parent.mkdir(parents=True, exist_ok=True)
    with open(index_path, "a") as fh:
        fh.write("\t".join(COLS) + "\n" if new else "")
        fh.write("\t".join(str(row[c]) for c in COLS) + "\n")
    print(f"{start:%F %T} {verdict} {path.name}: {rows} rows ({unique} unique), {zones} zones, server count {n}, "
          f"dataLastEditDate {e0}, reference {ref} ({ref_src})" + (f"; {row['reasons']}" if reasons else ""),
          flush=True)
    return verdict == "accepted"


def check_fresh(days, index_path=INDEX):
    acc = accepted(read_index(index_path))
    last = acc[-1]["taken"][:10] if acc else SEED[0]
    age = (dt.datetime.now(NZ).date() - dt.date.fromisoformat(last)).days
    print(f"last accepted attribute snapshot: {last} ({age} days ago)")
    return age <= days


def daemon():
    while True:
        now = dt.datetime.now(NZ)
        nxt = now.replace(hour=3, minute=30, second=0, microsecond=0)
        if nxt <= now:
            nxt += dt.timedelta(days=1)
        time.sleep((nxt - now).total_seconds())
        try:
            snapshot(full=False)
            if nxt.weekday() == 6:
                snapshot(full=True)
        except Exception as e:  # noqa: BLE001
            print(f"{dt.datetime.now(NZ):%F %T} snapshot failed: {e}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--daemon", action="store_true")
    ap.add_argument("--index", type=Path, default=INDEX)
    ap.add_argument("--reference", type=int, help="reference row count (overrides the index)")
    ap.add_argument("--check-fresh", type=int, metavar="DAYS")
    a = ap.parse_args()
    if a.daemon:
        daemon()
    elif a.check_fresh is not None:
        sys.exit(0 if check_fresh(a.check_fresh, a.index) else 1)
    else:
        sys.exit(0 if snapshot(a.full, a.index, a.reference) else 2)
