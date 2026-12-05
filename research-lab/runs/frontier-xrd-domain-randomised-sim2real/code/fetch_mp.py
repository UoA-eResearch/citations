"""Page all Materials Project structures through the keyless OPTIMADE endpoint (one stream, polite).

  python3 -I code/fetch_mp.py   -> data/raw/mp/page_<offset>.json.gz, data/raw/mp/DONE
Resumable: pages already on disk are skipped. A failed page is retried 5 times, then the script exits non-zero.
"""
import gzip
import json
import sys
import time
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "raw" / "mp"
OUT.mkdir(parents=True, exist_ok=True)
BASE = ("https://optimade.materialsproject.org/v1/structures?page_limit=500&response_fields=lattice_vectors,"
        "cartesian_site_positions,species_at_sites,species,chemical_formula_reduced,nsites,last_modified")
TOTAL = None
off = 0
while True:
    f = OUT / f"page_{off:06d}.json.gz"
    if f.exists():
        d = json.loads(gzip.decompress(f.read_bytes()))
    else:
        for attempt in range(5):
            try:
                req = urllib.request.Request(f"{BASE}&page_offset={off}", headers={"User-Agent": "research-lab"})
                raw = urllib.request.urlopen(req, timeout=120).read()
                d = json.loads(raw)
                if "errors" in d or "data" not in d:
                    raise RuntimeError(str(d.get("errors"))[:300])
                f.write_bytes(gzip.compress(raw))
                break
            except Exception as e:  # noqa: BLE001
                print(f"offset {off} attempt {attempt}: {e}", flush=True)
                time.sleep(10 * (attempt + 1))
        else:
            print(f"Error: offset {off} failed 5 times", flush=True)
            sys.exit(1)
        time.sleep(0.5)
    TOTAL = d["meta"]["data_available"]
    n = len(d["data"])
    if off % 10000 == 0:
        print(f"offset {off}: {n} records of {TOTAL}", flush=True)
    off += n
    if n == 0 or not d["meta"].get("more_data_available", False):
        break
(OUT / "DONE").write_text(json.dumps({"records": off, "data_available": TOTAL, "finished": time.strftime("%Y-%m-%d %H:%M:%S %Z")}))
print("done", off, TOTAL, flush=True)
