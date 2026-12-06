"""IODA v2 raw country signals and outage alerts for the 22 PICTs (plan section 2.2).

  python3 -I code/fetch_ioda.py signals   -> data/ioda/<ISO>_<from>_<until>.json.gz + data/ioda/MANIFEST.tsv
  python3 -I code/fetch_ioda.py alerts    -> data/ioda/alerts_<ISO>_<year>.json.gz

Windows of 60 days from 2022-01-25 (7-day baseline lead-in) to 2026-12-01 00:00 UTC. One stream, >= 2 s between
requests, 3 retries; a response with a non-null "error" field or a failed request is recorded as ERROR (never as an
empty series) and the script exits non-zero at the end. Existing files are skipped, so a rerun resumes.
"""
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "ioda"
BASE = "https://api.ioda.inetintel.cc.gatech.edu/v2"
UA = {"User-Agent": "research-lab (open-data study)"}
ISO = ["AS", "CK", "FM", "FJ", "PF", "GU", "KI", "MH", "NR", "NC", "NU", "MP", "PW", "PG", "PN", "WS", "SB", "TK",
       "TO", "TV", "VU", "WF"]
START = datetime(2022, 1, 25, tzinfo=timezone.utc)
END = datetime(2026, 12, 1, tzinfo=timezone.utc)
STEP = timedelta(days=60)


def get(url):
    err = ""
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                body = r.read()
            d = json.loads(body)
            if d.get("error"):
                err = "api error: " + str(d["error"])[:200]
            else:
                return body, None
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:200]
        time.sleep(5 * (i + 1))
    return None, err


def windows():
    t = START
    while t < END:
        u = min(t + STEP, END)
        yield int(t.timestamp()), int(u.timestamp())
        t = u


def signals():
    OUT.mkdir(parents=True, exist_ok=True)
    man = OUT / "MANIFEST.tsv"
    if not man.exists():
        man.write_text("file\tsha256\tstatus\tfetched_utc\n")
    errors = 0
    for iso in ISO:
        for f, u in windows():
            name = f"{iso}_{f}_{u}.json.gz"
            if (OUT / name).exists():
                continue
            body, err = get(f"{BASE}/signals/raw/country/{iso}?from={f}&until={u}")
            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if body is None:
                errors += 1
                with open(man, "a") as fh:
                    fh.write(f"{name}\t\tERROR {err}\t{now}\n")
                print("ERROR", name, err, flush=True)
            else:
                (OUT / name).write_bytes(gzip.compress(body))
                with open(man, "a") as fh:
                    fh.write(f"{name}\t{hashlib.sha256(body).hexdigest()}\tok\t{now}\n")
            time.sleep(2)
        print("done", iso, datetime.now().strftime("%H:%M"), flush=True)
    print("signals finished; errors:", errors, flush=True)
    sys.exit(1 if errors else 0)


def alerts():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = 0
    for iso in ISO:
        for y in range(2022, 2027):
            name = f"alerts_{iso}_{y}.json.gz"
            if (OUT / name).exists():
                continue
            f = int(max(datetime(y, 1, 1, tzinfo=timezone.utc), START).timestamp())
            u = int(min(datetime(y + 1, 1, 1, tzinfo=timezone.utc), END).timestamp())
            body, err = get(f"{BASE}/outages/events?entityType=country&entityCode={iso}&from={f}&until={u}"
                            f"&limit=2000&format=codf")
            if body is None:
                errors += 1
                print("ERROR", name, err, flush=True)
            else:
                (OUT / name).write_bytes(gzip.compress(body))
            time.sleep(2)
    print("alerts finished; errors:", errors, flush=True)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    {"signals": signals, "alerts": alerts}[sys.argv[1]]()
