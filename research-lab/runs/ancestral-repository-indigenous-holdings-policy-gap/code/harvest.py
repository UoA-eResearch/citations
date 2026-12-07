"""Harvest (plan section 2.1): DataCite datasets matching the frozen lexicon, their clients, and linked re3data records.

  python3 -I code/harvest.py datacite   -> data/datacite/records.jsonl (one compact record per DOI), pages.log
  python3 -I code/harvest.py clients    -> data/clients.jsonl
  python3 -I code/harvest.py re3data    -> data/re3data/<id>.xml
Failed requests are retried 5 times and then logged as ERROR (exit 1); never written as empty results.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"
UA = {"User-Agent": "research-lab (open-data study)"}
GROUPS = {
    "indigenous": "indigenous",
    "first_nations": "\"first nations\"",
    "aboriginal": "aboriginal",
    "maori": "maori OR māori",
    "iwi_hapu": "iwi OR hapu OR hapū",
    "torres_strait": "\"torres strait\"",
    "metis_inuit": "metis OR métis OR inuit",
    "sami": "sami OR sámi OR saami",
    "native_american": "\"native american\" OR \"american indian\" OR \"alaska native\" OR \"native hawaiian\"",
    "pacific": "\"pacific islander\" OR pasifika OR \"pacific peoples\"",
    "tribal": "tribal OR tribe OR tribes",
    "named_nations": "navajo OR diné OR cherokee OR lakota OR ojibwe OR ojibwa OR anishinaabe OR hopi OR choctaw OR "
                     "yupik OR \"yup'ik\" OR inupiat OR iñupiat OR haudenosaunee OR cree",
}
QUERY = " OR ".join(f"({q})" for q in GROUPS.values())
KEEP = ["titles", "descriptions", "subjects", "rightsList", "relatedIdentifiers", "publisher", "publicationYear",
        "version", "types", "url", "created", "registered"]


def get(url, tries=5):
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read(), None
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
            if e.code == 404:
                return None, err
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:200]
        time.sleep(5 * (k + 1))
    return None, err


def datacite():
    out = DATA / "datacite"
    out.mkdir(parents=True, exist_ok=True)
    url = "https://api.datacite.org/dois?" + urllib.parse.urlencode(
        {"query": QUERY, "resource-type-id": "dataset", "page[size]": 1000, "page[cursor]": 1,
         "fields[dois]": ",".join(KEEP + ["client"])})   # "client" keeps the relationship (sparse fieldsets drop it)
    n, total, page, seen = 0, None, 0, set()
    with open(out / "records.jsonl", "w") as fh, open(out / "pages.log", "w") as log:
        while url:
            body, err = get(url)
            if body is None:
                log.write(f"ERROR page {page} {err}\n")
                print("ERROR", page, err, flush=True)
                sys.exit(1)
            j = json.loads(body)
            total = j["meta"]["total"] if total is None else total
            for x in j["data"]:
                if x["id"] in seen:
                    continue
                seen.add(x["id"])
                a = x["attributes"]
                rec = {"doi": x["id"], "client": x.get("relationships", {}).get("client", {}).get("data", {}).get("id")}
                rec.update({k: a.get(k) for k in KEEP})
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
            log.write(f"page {page} got {len(j['data'])} cum {n} total {total}\n")
            page += 1
            url = j.get("links", {}).get("next")
            time.sleep(1)
    print(f"datacite: {n} records of meta.total {total}", flush=True)
    (out / "summary.json").write_text(json.dumps({"records": n, "meta_total": total, "query": QUERY}, indent=1))


def clients():
    ids = sorted({json.loads(l)["client"] for l in open(DATA / "datacite" / "records.jsonl") if json.loads(l)["client"]})
    errors = 0
    with open(DATA / "clients.jsonl", "w") as fh:
        for c in ids:
            body, err = get(f"https://api.datacite.org/clients/{urllib.parse.quote(c)}")
            if body is None:
                errors += 1
                fh.write(json.dumps({"id": c, "error": err}) + "\n")
                print("ERROR client", c, err, flush=True)
            else:
                a = json.loads(body)["data"]["attributes"]
                fh.write(json.dumps({"id": c, "name": a.get("name"), "url": a.get("url"), "re3data": a.get("re3data"),
                                     "clientType": a.get("clientType"), "repositoryType": a.get("repositoryType")},
                                    ensure_ascii=False) + "\n")
            time.sleep(0.5)
    print(f"clients: {len(ids)}; errors {errors}", flush=True)
    sys.exit(1 if errors else 0)


def re3data():
    out = DATA / "re3data"
    out.mkdir(parents=True, exist_ok=True)
    lst = (DATA / "probe" / "re3data_list.xml").read_text()
    by_doi = {}
    for m in re.finditer(r"<repository>\s*<id>([^<]+)</id>\s*<doi>([^<]*)</doi>", lst):
        by_doi[m.group(2).strip().lower().replace("https://doi.org/", "")] = m.group(1)
    want = set()
    for l in open(DATA / "clients.jsonl"):
        c = json.loads(l)
        d = (c.get("re3data") or "").lower().replace("https://doi.org/", "").replace("http://doi.org/", "").strip()
        if d:
            want.add(by_doi.get(d, "?" + d))
    errors = 0
    for rid in sorted(want):
        if rid.startswith("?"):
            print("no re3data id for", rid, flush=True)
            continue
        f = out / f"{rid}.xml"
        if f.exists():
            continue
        body, err = get(f"https://www.re3data.org/api/v1/repository/{rid}")
        if body is None:
            errors += 1
            print("ERROR re3data", rid, err, flush=True)
        else:
            f.write_bytes(body)
        time.sleep(1)
    print(f"re3data: {len(want)} wanted; errors {errors}", flush=True)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    {"datacite": datacite, "clients": clients, "re3data": re3data}[sys.argv[1]]()
