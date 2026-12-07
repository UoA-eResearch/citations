"""Scoping probes (SCOPING.md): DataCite hit counts for the lexicon, a client record's re3data link, re3data v1 size.

  python3 -I code/probe.py   -> data/probe/*.json, printed counts
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "probe"
UA = {"User-Agent": "research-lab (open-data study)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def dc_count(q):
    u = "https://api.datacite.org/dois?" + urllib.parse.urlencode({"query": q, "resource-type-id": "dataset",
                                                                   "page[size]": 0})
    return json.loads(get(u))["meta"]["total"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    qs = {
        "indigenous": "indigenous",
        "first nations": "\"first nations\"",
        "aboriginal": "aboriginal",
        "maori": "maori OR māori",
        "iwi/hapu": "iwi OR hapu OR hapū",
        "torres strait": "\"torres strait\"",
        "metis/inuit": "metis OR métis OR inuit",
        "sami": "sami OR sámi OR saami",
        "native american": "\"native american\" OR \"american indian\" OR \"alaska native\" OR \"native hawaiian\"",
        "pacific": "\"pacific islander\" OR pasifika OR \"pacific peoples\"",
        "tribal": "tribal OR tribe OR tribes",
        "named nations": "navajo OR diné OR cherokee OR lakota OR ojibwe OR ojibwa OR anishinaabe OR hopi OR "
                         "choctaw OR yupik OR \"yup'ik\" OR inupiat OR iñupiat OR haudenosaunee OR cree",
    }
    counts = {}
    for k, q in qs.items():
        counts[k] = dc_count(q)
        time.sleep(1)
    allq = " OR ".join(f"({q})" for q in qs.values())
    counts["ALL"] = dc_count(allq)
    time.sleep(1)
    counts["ALL_without_tribal"] = dc_count(" OR ".join(f"({q})" for k, q in qs.items() if k != "tribal"))
    (OUT / "datacite_counts.json").write_text(json.dumps(counts, indent=1))
    print(json.dumps(counts))
    c = json.loads(get("https://api.datacite.org/clients/dryad.dryad"))
    (OUT / "client_dryad.json").write_text(json.dumps(c, indent=1))
    print("dryad re3data:", c["data"]["attributes"].get("re3data"))
    time.sleep(1)
    x = get("https://www.re3data.org/api/v1/repositories")
    (OUT / "re3data_list.xml").write_bytes(x)
    print("re3data list bytes", len(x), "repositories", x.count(b"<repository>"))


if __name__ == "__main__":
    main()
