"""Harvest amendment notices (plan.md section 0, sources 1-3). Prints counts only; links nothing to the cohort.

  python3 -I code/harvest_notices.py   -> data/notices.jsonl, data/retraction_watch.csv,
                                          results/tables/harvest.json, results/tables/coverage_harvest.json
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

ZIP = RUN / "data" / "raw" / "allofplos.zip"
XMLDIR = RUN / "data" / "notices_xml"
TYPES = {"correction": "Correction", "retraction": "Retraction", "expression-of-concern": "Expression of Concern"}
UA = {"User-Agent": "research-lab notice harvest (single stream)"}
RW_URL = "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv"
T0, CAP_S = time.time(), 3 * 3600


def text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def parse_notice(x):
    m = re.search(r'<article [^>]*article-type="([^"]+)"', x[:3000])
    typ = m.group(1) if m else ""
    if typ not in TYPES:
        return None
    doi = re.search(r'<article-id pub-id-type="doi">([^<]+)</article-id>', x)
    d = re.search(r'<pub-date pub-type="epub">.*?<day>(\d+)</day>\s*<month>(\d+)</month>\s*<year>(\d+)</year>', x, re.S)
    rel = [h.lower().replace("info:doi/", "").strip() for h in
           re.findall(r'<related-article[^>]*xlink:href="([^"]+)"', x)]
    title = re.search(r"<article-title>(.*?)</article-title>", x, re.S)
    b0, b1 = x.find("<body"), x.find("</body>")
    return dict(notice_doi=doi.group(1).strip().lower() if doi else "", type=typ,
                date=date(int(d.group(3)), int(d.group(2)), int(d.group(1))).isoformat() if d else "",
                related=sorted(set(r for r in rel if r.startswith("10.1371/"))),
                title=text(title.group(1)) if title else "", body=text(x[b0:b1]) if b0 >= 0 else "")


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (k + 1))
    raise err


def solr_list(typ, since="2026-01-01T00:00:00Z"):
    out, start = [], 0
    while True:
        q = f'article_type:"{typ}" AND publication_date:[{since} TO NOW]'
        url = ("https://api.plos.org/search?" + urllib.parse.urlencode(
            {"q": q, "fq": "doc_type:full", "fl": "id,publication_date", "rows": 1000, "start": start, "wt": "json",
             "sort": "id asc"}))  # D3 addendum 2: without a sort, paging dropped and repeated documents
        r = json.loads(get(url))["response"]
        out += [d["id"].lower() for d in r["docs"]]
        if start + 1000 >= r["numFound"]:
            assert len(set(out)) == r["numFound"], f"listing has {len(set(out))} unique ids, numFound {r['numFound']}"
        start += 1000
        if start >= r["numFound"]:
            return out, r["numFound"]
        time.sleep(1)


def main():
    # D3: the listing start is an argument. v1 used 2026-01-01; v2 lists from the window start, 2019-05-01, because
    # the snapshot holds no notice after October 2025 and only some from August-October 2025.
    since = (sys.argv[1] if len(sys.argv) > 1 else "2026-01-01") + "T00:00:00Z"
    XMLDIR.mkdir(parents=True, exist_ok=True)
    cov_path = RUN / "results" / "tables" / "coverage_harvest.json"
    if cov_path.exists():
        cov_path.unlink()
    cov = Coverage("notices (corpus + post-snapshot fetch)", cov_path, allowed=())
    notices = {}
    z = zipfile.ZipFile(ZIP)
    for n in z.namelist():
        h = z.read(n)[:1500].decode("utf-8", "replace")
        if not any(f'article-type="{t}"' in h for t in TYPES):
            continue
        rec = parse_notice(z.read(n).decode("utf-8", "replace"))
        if rec and rec["notice_doi"]:
            rec["source"] = "allofplos"
            notices[rec["notice_doi"]] = rec
    n_corpus = len(notices)
    listed = {}
    for t, label in TYPES.items():
        ids, nf = solr_list(label, since)
        listed[t] = nf
        for i in ids:
            if i in notices:
                continue
            u = f"fetch {i}"
            cov.attempt(u)
            if time.time() - T0 > CAP_S:
                cov.drop(u, "time cap reached")
                continue
            f = XMLDIR / (i.replace("/", "_") + ".xml")
            try:
                if not f.exists():
                    f.write_bytes(get("https://journals.plos.org/plosone/article/file?" +
                                      urllib.parse.urlencode({"id": i, "type": "manuscript"})))
                    time.sleep(0.5)
                rec = parse_notice(f.read_text(encoding="utf-8", errors="replace"))
            except Exception as e:  # noqa: BLE001
                cov.drop(u, f"fetch failed: {type(e).__name__}")
                continue
            if not rec or not rec["notice_doi"]:
                cov.drop(u, "not a notice on parse")
                continue
            rec["source"] = "fetched"
            notices[rec["notice_doi"]] = rec
            cov.ok(u)
    cov.save()
    with open(RUN / "data" / "notices.jsonl", "w") as f:
        for r in sorted(notices.values(), key=lambda r: r["notice_doi"]):
            f.write(json.dumps(r) + "\n")
    (RUN / "data" / "retraction_watch.csv").write_bytes(get(RW_URL))
    with open(RUN / "data" / "retraction_watch.csv", newline="", encoding="utf-8", errors="replace") as f:
        n_rw = sum(1 for _ in csv.reader(f)) - 1
    cutoff = datetime.now(timezone.utc).astimezone().date().isoformat()
    from collections import Counter
    h = dict(listing_since=since, cutoff=cutoff, harvested_at=datetime.now().astimezone().isoformat(timespec="minutes"),
             corpus_notices=n_corpus, solr_listed_since=listed, total_notices=len(notices),
             by_type=dict(Counter(r["type"] for r in notices.values())),
             by_source=dict(Counter(r["source"] for r in notices.values())),
             without_related_doi=sum(not r["related"] for r in notices.values()), retraction_watch_rows=n_rw)
    (RUN / "results" / "tables" / "harvest.json").write_text(json.dumps(h, indent=1))
    print(json.dumps(h, indent=1))


if __name__ == "__main__":
    main()
