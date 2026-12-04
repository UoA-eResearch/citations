"""Raw collection: every Medsafe (MORD) device recall detail page listed in data/raw/mord_device_list.html.
One stream, >= 1 s between requests, generic user agent, 3-hour cap. Links nothing; computes nothing.

  python3 -I code/crawl_mord.py   -> data/raw/mord/<ID>.html, results/tables/coverage_crawl.json
"""
import re
import sys
import time
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

OUT = RUN / "data" / "raw" / "mord"
OUT.mkdir(parents=True, exist_ok=True)
ids = sorted(set(re.findall(r"RecallDetail\.asp\?ID=(\d+)", (RUN / "data" / "raw" / "mord_device_list.html").read_text(encoding="latin-1"))), key=int)
cov_path = RUN / "results" / "tables" / "coverage_crawl.json"
if cov_path.exists():
    cov_path.unlink()
cov = Coverage("MORD device detail pages", cov_path, allowed=())
T0, CAP = time.time(), 3 * 3600
for i in ids:
    cov.attempt(i)
    f = OUT / f"{i}.html"
    if f.exists() and f.stat().st_size > 2000:
        cov.ok(i)
        continue
    if time.time() - T0 > CAP:
        cov.drop(i, "time cap")
        continue
    err = None
    for k in range(3):
        try:
            req = urllib.request.Request(f"https://www.medsafe.govt.nz/hot/Recalls/RecallDetail.asp?ID={i}",
                                         headers={"User-Agent": "research-lab crawl (single stream, 1 req/s)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001
            err = type(e).__name__
            time.sleep(5 * (k + 1))
    else:
        cov.drop(i, f"fetch failed: {err}")
        time.sleep(1)
        continue
    if len(body) < 2000:
        cov.drop(i, "page too short")
    else:
        f.write_bytes(body)
        cov.ok(i)
    time.sleep(1.0)
cov.save()
