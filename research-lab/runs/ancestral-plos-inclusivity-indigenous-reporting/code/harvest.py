"""Retrieval (plan 2.2): Europe PMC candidates per journal and year, then JATS from the PMC open-access S3 bucket.

  python3 -I code/harvest.py search [--pilot]   -> data/candidates.tsv (or data/pilot_candidates.tsv)
  python3 -I code/harvest.py fetch [--pilot]    -> data/jats/<PMCID>.xml.gz
  python3 -I code/harvest.py coverage           -> G2 stages retrieval_queries, full_text (coverage.json)

A failed query is an error (exit 1), never an empty result.
"""
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
LAB = RUN.parents[1]
DATA = RUN / "data"
TAB = RUN / "results" / "tables"
UA = {"User-Agent": "research-lab (open-data study)"}
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
S3 = "https://pmc-oa-opendata.s3.amazonaws.com"

LEX = ('(indigenous OR aboriginal OR "torres strait" OR "first nations" OR "first peoples" OR "native peoples" '
       'OR maori OR "tangata whenua" OR iwi OR hapu OR inuit OR metis OR "american indian*" OR "alaska native*" '
       'OR "native american*" OR "native hawaiian*" OR "pacific islander*" OR sami OR saami OR adivasi '
       'OR "scheduled tribe*" OR "orang asli")')
JOURNALS = {
    "PLOS ONE": ("1932-6203", "plos"), "PLOS Medicine": ("1549-1676", "plos"),
    "PLOS Neglected Tropical Diseases": ("1935-2735", "plos"), "PLOS Biology": ("1545-7885", "plos"),
    "PLOS Global Public Health": ("2767-3375", "plos_gph"),
    "BMC Public Health": ("1471-2458", "comparator"), "BMJ Open": ("2044-6055", "comparator"),
    "IJERPH": ("1660-4601", "comparator"), "Frontiers in Public Health": ("2296-2565", "comparator"),
    "International Journal for Equity in Health": ("1475-9276", "comparator"),
    "BMC Health Services Research": ("1472-6963", "comparator"),
    "Scientific Reports": ("2045-2322", "scirep"),
}
PILOT = {"International Journal of Circumpolar Health": ("2242-3982", "pilot"),
         "Rural and Remote Health": ("1445-6354", "pilot"),
         "Australian and New Zealand Journal of Public Health": ("1753-6405", "pilot")}
YEARS = [2018, 2019, 2020, 2022, 2023, 2024, 2025]
PILOT_YEARS = [2019, 2020, 2021, 2022, 2023, 2024]


def get_json(url, tries=5):
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(4 * 2 ** k)
    raise RuntimeError(f"query failed: {err}")


def search_one(name, issn, group, year, extra=""):
    q = f'(TITLE:{LEX} OR ABSTRACT:{LEX} OR METHODS:{LEX}) AND ISSN:"{issn}" AND PUB_YEAR:{year} AND OPEN_ACCESS:y AND HAS_FT:y{extra}'
    cursor, rows, hit = "*", [], None
    while True:
        u = EPMC + "?" + urllib.parse.urlencode({"query": q, "format": "json", "resultType": "core",
                                                 "pageSize": 1000, "cursorMark": cursor})
        j = get_json(u)
        hit = j.get("hitCount", 0) if hit is None else hit
        res = j.get("resultList", {}).get("result", [])
        for r in res:
            rows.append({"pmcid": r.get("pmcid", ""), "doi": r.get("doi", ""), "journal": name, "group": group,
                         "issn": issn, "year": r.get("pubYear", ""), "title": (r.get("title") or "").replace("\t", " "),
                         "pubtypes": ";".join(r.get("pubTypeList", {}).get("pubType", []))})
        nxt = j.get("nextCursorMark")
        if not res or not nxt or nxt == cursor:
            break
        cursor = nxt
    return hit, rows


def search(pilot=False):
    J, Y = (PILOT, PILOT_YEARS) if pilot else (JOURNALS, YEARS)
    out = DATA / ("pilot_candidates.tsv" if pilot else "candidates.tsv")
    log = []
    allrows = []
    for name, (issn, group) in J.items():
        for y in Y:
            hit, rows = search_one(name, issn, group, y)
            log.append({"journal": name, "year": y, "hitCount": hit, "rows": len(rows)})
            print(name, y, hit, len(rows), flush=True)
            if hit != len(rows):
                raise RuntimeError(f"{name} {y}: hitCount {hit} but {len(rows)} rows")
            allrows += rows
    seen, uniq = set(), []
    for r in allrows:
        if r["pmcid"] and r["pmcid"] not in seen:
            seen.add(r["pmcid"]); uniq.append(r)
    cols = ["pmcid", "doi", "journal", "group", "issn", "year", "title", "pubtypes"]
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in uniq:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    (DATA / ("pilot_search_log.json" if pilot else "search_log.json")).write_text(json.dumps(
        {"queries": log, "rows": len(allrows), "unique_pmcid": len(uniq),
         "no_pmcid": sum(1 for r in allrows if not r["pmcid"])}, indent=1))
    print("unique", len(uniq), "of", len(allrows), flush=True)


def methods_only_share():
    """Plan section 6: per journal and period, how many candidates match the lexicon only in METHODS."""
    res = {}
    for name, (issn, group) in JOURNALS.items():
        for era, yrs in (("pre", "[2018 TO 2020]"), ("post", "[2022 TO 2025]")):
            base = f'ISSN:"{issn}" AND PUB_YEAR:{yrs} AND OPEN_ACCESS:y AND HAS_FT:y'
            n_all = get_json(EPMC + "?" + urllib.parse.urlencode({"query": f"(TITLE:{LEX} OR ABSTRACT:{LEX} OR METHODS:{LEX}) AND {base}", "format": "json", "pageSize": 1, "resultType": "lite"}))["hitCount"]
            n_ta = get_json(EPMC + "?" + urllib.parse.urlencode({"query": f"(TITLE:{LEX} OR ABSTRACT:{LEX}) AND {base}", "format": "json", "pageSize": 1, "resultType": "lite"}))["hitCount"]
            res[f"{name}/{era}"] = {"all": n_all, "title_or_abstract": n_ta, "methods_only": n_all - n_ta}
            print(name, era, res[f"{name}/{era}"], flush=True)
    (TAB / "retrieval_methods_only.json").write_text(json.dumps(res, indent=1))


def s3_get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return e.code, b""
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * 2 ** k)
    raise RuntimeError("s3 unreachable")


def fetch_one(p):
    out = DATA / "jats" / f"{p}.xml.gz"
    if out.exists():
        return p, "cached"
    try:
        s, b = s3_get(f"{S3}/?list-type=2&delimiter=/&prefix={p}.")
        vers = [int(v) for v in re.findall(r"<Prefix>%s\.(\d+)/</Prefix>" % p, b.decode())] if s == 200 else []
        src = None
        if vers:
            v = max(vers)
            s, b = s3_get(f"{S3}/{p}.{v}/{p}.{v}.xml")
            if s == 200 and b:
                src = f"s3 v{v}"
        if src is None:
            s, b = s3_get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{p}/fullTextXML")
            if s == 200 and b and b.lstrip().startswith(b"<"):
                src = "europepmc"
        if src is None:
            return p, "absent"
    except RuntimeError as e:
        return p, f"error {e}"
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wb") as fh:
        fh.write(b)
    tmp.rename(out)
    return p, "ok " + src


def fetch(pilot=False):
    (DATA / "jats").mkdir(parents=True, exist_ok=True)
    f = DATA / ("pilot_candidates.tsv" if pilot else "candidates.tsv")
    ids = [l.split("\t")[0] for l in f.read_text(encoding="utf-8").splitlines()[1:]]
    status = {}
    with ThreadPoolExecutor(16) as ex:
        for i, (p, st) in enumerate(ex.map(fetch_one, ids)):
            status[p] = st
            if i % 500 == 0:
                print(i, p, st, flush=True)
    prev = {}
    sf = DATA / "fetch_status.json"
    if sf.exists():
        prev = json.loads(sf.read_text())
    for p, st in status.items():
        if st != "cached" or p not in prev:
            prev[p] = st
    sf.write_text(json.dumps(prev, indent=0))
    from collections import Counter
    print(Counter(v.split(" ")[0] for v in status.values()), flush=True)


def coverage():
    sys.path.insert(0, str(LAB / "tools"))
    from coverage import Coverage
    TAB.mkdir(parents=True, exist_ok=True)
    log = json.loads((DATA / "search_log.json").read_text())
    c = Coverage("retrieval_queries", TAB / "coverage.json")
    for q in log["queries"]:
        u = f"{q['journal']}/{q['year']}"
        c.attempt(u)
        c.ok(u) if q["hitCount"] == q["rows"] else c.drop(u, "rows differ from hitCount")
    c.save()
    st = json.loads((DATA / "fetch_status.json").read_text())
    ids = [l.split("\t")[0] for l in (DATA / "candidates.tsv").read_text(encoding="utf-8").splitlines()[1:]]
    c = Coverage("full_text", TAB / "coverage.json")
    for p in ids:
        c.attempt(p)
        s = st.get(p, "missing")
        if s.startswith("ok") or s == "cached":
            c.ok(p)
        else:
            c.drop(p, "no JATS in the PMC S3 bucket or Europe PMC" if s == "absent" else s)
    c.save()


if __name__ == "__main__":
    cmd = sys.argv[1]
    pilot = "--pilot" in sys.argv
    if cmd == "search":
        search(pilot)
    elif cmd == "methods_only":
        methods_only_share()
    elif cmd == "fetch":
        fetch(pilot)
    elif cmd == "coverage":
        coverage()
