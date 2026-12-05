"""Wikidata items with P5104 (NZ Gazetteer place ID), with English and Māori labels, on the run date.

  python3 -I code/fetch_wikidata.py   -> data/wikidata_p5104.json, data/raw/wikidata/p5104_<UTC>.json (raw, hashed)
"""
import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "research-lab (open-data study)", "Accept": "application/sparql-results+json"}
Q = """SELECT ?item ?gid ?en ?mi WHERE {
  ?item wdt:P5104 ?gid .
  OPTIONAL { ?item rdfs:label ?en FILTER(LANG(?en) = "en") }
  OPTIONAL { ?item rdfs:label ?mi FILTER(LANG(?mi) = "mi") }
}"""


def main():
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": Q, "format": "json"})
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        raw = r.read()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
    out = RUN / "data" / "raw" / "wikidata" / f"p5104_{stamp}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    rows = []
    for b in json.loads(raw)["results"]["bindings"]:
        rows.append(dict(qid=b["item"]["value"].rsplit("/", 1)[1], name_id=b["gid"]["value"].strip(),
                         label_en=b.get("en", {}).get("value"), label_mi=b.get("mi", {}).get("value")))
    (RUN / "data" / "wikidata_p5104.json").write_text(json.dumps(rows, ensure_ascii=False))
    print(f"{len(rows)} rows; raw {out.name} sha256 {hashlib.sha256(raw).hexdigest()}")


if __name__ == "__main__":
    main()
