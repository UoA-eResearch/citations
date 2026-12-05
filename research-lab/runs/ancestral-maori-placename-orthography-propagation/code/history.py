"""Full version history of every matched OSM element from the OSM API (plan.md section 5 item 5).

  python3 -I code/history.py results/tables/cohort_matches.csv   -> data/raw/history/<type><id>.json

At most 1 request a second, one stream. A failed request is retried 3 times and then recorded as an error in
data/raw/history/errors.tsv, never saved as an empty history. Existing files are skipped (resumable).
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
OUT = RUN / "data" / "raw" / "history"
UA = {"User-Agent": "research-lab (open-data study)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    els = sorted({(r["osm_type"], int(r["osm_id"])) for r in rows})
    err = open(OUT / "errors.tsv", "a")
    n_new = n_err = 0
    for k, (t, i) in enumerate(els):
        f = OUT / f"{t}{i}.json"
        if f.exists():
            continue
        url = f"https://api.openstreetmap.org/api/0.6/{t}/{i}/history.json"
        last = ""
        for attempt in range(4):
            t0 = time.time()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                    body = r.read()
                d = json.loads(body)
                if not d.get("elements"):
                    raise ValueError("no elements in history")
                f.write_bytes(body)
                n_new += 1
                last = ""
                break
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (404, 410):
                    break
                time.sleep(5 * (attempt + 1))
            except Exception as e:  # noqa: BLE001
                last = str(e)[:200]
                time.sleep(5 * (attempt + 1))
            finally:
                time.sleep(max(0.0, 1.0 - (time.time() - t0)))
        if last:
            n_err += 1
            err.write(f"{t}\t{i}\t{last}\n")
            err.flush()
        if k % 100 == 0:
            print(k, len(els), n_new, n_err, flush=True)
    print(f"history: {len(els)} elements, {n_new} fetched, {n_err} errors", flush=True)


if __name__ == "__main__":
    main()
