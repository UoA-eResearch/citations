"""TeleGeography Submarine Cable Map API v3: country and cable records for the 22 PICTs (plan section 2.1).

  python3 -I code/fetch_tg.py   -> data/tg/country_<slug>.json, data/tg/cable_<id>.json, data/tg/MANIFEST.tsv

One stream, at least 1 s between requests. A failed request is retried 3 times and then recorded as an error.
"""
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "tg"
BASE = "https://www.submarinecablemap.com/api/v3"
UA = {"User-Agent": "research-lab (open-data study)"}
PICTS = {"AS": ["american-samoa"], "CK": ["cook-islands"], "FM": ["micronesia", "federated-states-of-micronesia"],
         "FJ": ["fiji"], "PF": ["french-polynesia"], "GU": ["guam"], "KI": ["kiribati"], "MH": ["marshall-islands"],
         "NR": ["nauru"], "NC": ["new-caledonia"], "NU": ["niue"], "MP": ["northern-mariana-islands"],
         "PW": ["palau"], "PG": ["papua-new-guinea"], "PN": ["pitcairn-islands", "pitcairn"], "WS": ["samoa"],
         "SB": ["solomon-islands"], "TK": ["tokelau"], "TO": ["tonga"], "TV": ["tuvalu"], "VU": ["vanuatu"],
         "WF": ["wallis-and-futuna"]}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                body = r.read()
                # the site answers unknown slugs with its HTML app page and status 200: not a record
                return (r.status, body) if body.lstrip()[:1] == b"{" else ("not-json", b"")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, b""
            err = f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            err = repr(e)
        time.sleep(3 * (i + 1))
    return "error: " + err, b""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    man, status, cables = [], {}, set()
    for iso, slugs in PICTS.items():
        for s in slugs:
            st, body = get(f"{BASE}/country/{s}.json")
            time.sleep(1)
            if st == 200:
                (OUT / f"country_{s}.json").write_bytes(body)
                man.append((f"country_{s}.json", hashlib.sha256(body).hexdigest()))
                status[iso] = s
                cables |= {c["id"] for c in json.loads(body).get("cables", [])}
                break
            status[iso] = f"{s}: {st}"
            if st not in (404, "not-json"):
                man.append((f"country_{s}.json", f"ERROR {st}"))
    for cid in sorted(cables):
        st, body = get(f"{BASE}/cable/{cid}.json")
        time.sleep(1)
        if st == 200:
            (OUT / f"cable_{cid}.json").write_bytes(body)
            man.append((f"cable_{cid}.json", hashlib.sha256(body).hexdigest()))
        else:
            man.append((f"cable_{cid}.json", f"ERROR {st}"))
    (OUT / "MANIFEST.tsv").write_text("file\tsha256\n" + "".join(f"{a}\t{b}\n" for a, b in man))
    (OUT / "status.json").write_text(json.dumps(status, indent=1))
    print(json.dumps({"countries": status, "cables": len(cables),
                      "errors": [a for a, b in man if b.startswith("ERROR")]}))
    if any(b.startswith("ERROR") for _, b in man):
        sys.exit(1)


if __name__ == "__main__":
    main()
