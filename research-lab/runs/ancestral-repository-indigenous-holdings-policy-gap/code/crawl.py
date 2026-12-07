"""Policy-page crawl (plan section 2.4).

  python3 -I code/crawl.py repos   -> data/repos.jsonl (one row per repository: key, clients, re3data id, seed URLs)
  python3 -I code/crawl.py crawl   -> data/policy/<key>/<sha256>.txt + data/policy/<key>/pages.jsonl
                                      results/tables/policy_pages.tsv (key, url, kind, status, fetched_at, sha256, bytes)
                                      results/tables/repo_fetch_state.tsv (key, state, n_pages_ok, reason)

Repository key: the re3data id where a DataCite client links to re3data, otherwise "client:<client id>". Clients that
link to the same re3data record are one repository.

Seed pages: every re3data policyURL. For repositories with no re3data link or no policyURL, the homepage instead
(re3data repositoryURL, else the DataCite client URL).
One hop: from each seed page, same-site links whose URL or link text matches LINK_RE, at most 15 per repository.
Links whose URL or text also matches PRIORITY_RE (indigenous, CARE, cultural, governance, sovereignty, First
Nations, Maori, Aboriginal, tribal, Local Contexts) are taken first, then the rest in order of appearance.
PDFs are converted with pdftotext.

Politeness: one request at a time per host, at least 1 s apart; 8 repositories in parallel; robots.txt is honoured
(a disallowed page is recorded as "robots"); 30 s timeout; 10 MB cap per page. Blocked or dead pages are recorded with
their status and never worked around. No Wayback fallback.

Repository state (plan 2.4):
  fetch_failed     no page fetched (incl. no URL known)
  no_policy_found  pages fetched, but no fetched page is a policyURL or matched LINK_RE, and the homepage text has
                   none of the words policy, terms, deposit, licence/license
  classified       otherwise
"""
import hashlib
import html
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
UA = "research-lab (open-data study)"
LINK_RE = re.compile(r"polic|terms|deposit|collection|governance|indigenous|care|cultur|access|licen|preserv|"
                     r"guideline|faq", re.I)
PRIORITY_RE = re.compile(r"indigenous|\bcare\b|cultur|governance|sovereign|first nations|m[aā]ori|aboriginal|"
                         r"tribal|local ?contexts", re.I)
POLICY_WORDS = re.compile(r"\bpolic(?:y|ies)\b|\bterms\b|\bdeposit|\blicen[cs]e", re.I)
MAX_BYTES = 10_000_000
MAX_HOP = 15


def norm_doi(s):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (s or "").strip(), flags=re.I).lower()


def re3_fields(xml):
    def all_(tag):
        return [html.unescape(m.strip()) for m in re.findall(rf"<r3d:{tag}(?:\s[^>]*)?>([^<]*)</r3d:{tag}>", xml)]
    pols = re.findall(r"<r3d:policy>\s*<r3d:policyName(?:\s[^>]*)?>([^<]*)</r3d:policyName>\s*"
                      r"<r3d:policyURL(?:\s[^>]*)?>([^<]*)</r3d:policyURL>", xml)
    return {"name": (all_("repositoryName") or [""])[0], "repositoryURL": (all_("repositoryURL") or [""])[0],
            "policies": [{"name": html.unescape(n.strip()), "url": html.unescape(u.strip())} for n, u in pols]}


RESOLVERS = {"doi.org", "dx.doi.org", "hdl.handle.net", "n2t.net", "purl.org", "identifiers.org", "w3id.org"}


def repos():
    lst = (DATA / "probe" / "re3data_list.xml").read_text()
    by_doi = {norm_doi(m.group(2)): m.group(1)
              for m in re.finditer(r"<repository>\s*<id>([^<]+)</id>\s*<doi>([^<]*)</doi>", lst)}
    clients = {json.loads(l)["id"]: json.loads(l) for l in open(DATA / "clients.jsonl")}
    held = {}
    for l in open(DATA / "datasets.jsonl"):
        d = json.loads(l)
        if d["client"]:
            held[d["client"]] = held.get(d["client"], 0) + 1
    out = {}
    for cid in sorted(held):
        c = clients.get(cid, {"id": cid})
        rid = by_doi.get(norm_doi(c.get("re3data")))
        key = rid if rid else f"client:{cid}"
        r = out.setdefault(key, {"key": key, "re3data": rid, "clients": [], "client_urls": [], "name": None,
                                 "policies": [], "repositoryURL": None})
        r["clients"].append(cid)
        if c.get("url"):
            r["client_urls"].append(c["url"])
        r["name"] = r["name"] or c.get("name")
        if rid and not r["policies"] and r["repositoryURL"] is None:
            f = DATA / "re3data" / f"{rid}.xml"
            if f.exists():
                x = re3_fields(f.read_text())
                r.update(policies=x["policies"], repositoryURL=x["repositoryURL"] or None, name=x["name"] or r["name"])
    # D3: when neither re3data nor the DataCite client gives a homepage, the repository's own site is the
    # scheme and host of its DOIs' most common landing page (resolver hosts excluded).
    landing = {}
    for l in open(DATA / "datacite" / "records.jsonl"):
        d = json.loads(l)
        u = d.get("url") or ""
        m = re.match(r"(https?)://([^/?#:]+)", u)
        if d.get("client") and m and m.group(2).lower() not in RESOLVERS:
            c = landing.setdefault(d["client"], {})
            k = f"{m.group(1)}://{m.group(2).lower()}/"
            c[k] = c.get(k, 0) + 1
    for r in out.values():
        seeds = [(p["url"], "policyURL") for p in r["policies"] if p["url"].startswith("http")]
        if not seeds:
            home = r["repositoryURL"] or next((u for u in r["client_urls"] if u.startswith("http")), None)
            if home:
                seeds = [(home, "homepage")]
        if not seeds:
            tally = {}
            for cid in r["clients"]:
                for k, n in landing.get(cid, {}).items():
                    tally[k] = tally.get(k, 0) + n
            if tally:
                r["landing_host"] = max(sorted(tally), key=tally.get)
                seeds = [(r["landing_host"], "landing_host")]
        r["seeds"] = list(dict.fromkeys(seeds))
    with open(DATA / "repos.jsonl", "w") as fh:
        for r in out.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"repos: {len(out)} from {len(held)} clients; with re3data {sum(1 for r in out.values() if r['re3data'])}; "
          f"with policyURL {sum(1 for r in out.values() if r['policies'])}; landing-host seeds "
          f"{sum(1 for r in out.values() if r.get('landing_host'))}; no seed "
          f"{sum(1 for r in out.values() if not r['seeds'])}", flush=True)


class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.links, self.skip, self.a = [], [], 0, None

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip += 1
        elif tag == "a":
            self.a = [dict(attrs).get("href"), []]
        elif tag in ("p", "div", "li", "br", "h1", "h2", "h3", "h4", "tr", "section"):
            self.text.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self.skip:
            self.skip -= 1
        elif tag == "a" and self.a:
            if self.a[0]:
                self.links.append((self.a[0], " ".join("".join(self.a[1]).split())))
            self.a = None

    def handle_data(self, data):
        if self.skip:
            return
        self.text.append(data)
        if self.a is not None:
            self.a[1].append(data)


HOST_LOCK, HOST_LAST, ROBOTS = {}, {}, {}
GLOBAL = threading.Lock()


def host_of(u):
    return (urllib.parse.urlsplit(u).hostname or "").lower()


def site(h):
    return h[4:] if h.startswith("www.") else h


def same_site(a, b):
    a, b = site(a), site(b)
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def polite(host):
    with GLOBAL:
        lk = HOST_LOCK.setdefault(host, threading.Lock())
    return lk


def raw_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*;q=0.5"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read(MAX_BYTES + 1)
        return r.status, r.geturl(), r.headers.get("Content-Type", ""), body


def robots_ok(url):
    p = urllib.parse.urlsplit(url)
    base = f"{p.scheme}://{p.netloc}"
    with GLOBAL:
        rp = ROBOTS.get(base)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            st, _, _, body = raw_get(base + "/robots.txt")
            rp.parse(body.decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as e:
            rp.parse([] if e.code >= 400 else ["User-agent: *", "Disallow: /"])
        except Exception:  # noqa: BLE001 (no robots.txt reachable: allowed)
            rp.parse([])
        with GLOBAL:
            ROBOTS[base] = rp
    return rp.can_fetch(UA, url)


def fetch(url):
    """Returns dict(status, final_url, ctype, text, links, error)."""
    h = host_of(url)
    if not h:
        return {"status": "bad_url", "text": "", "links": []}
    with polite(h):
        wait = HOST_LAST.get(h, 0) + 1.0 - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            if not robots_ok(url):
                return {"status": "robots", "text": "", "links": []}
            st, final, ctype, body = raw_get(url)
        except urllib.error.HTTPError as e:
            return {"status": f"http_{e.code}", "text": "", "links": []}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "error": type(e).__name__, "text": "", "links": []}
        finally:
            HOST_LAST[h] = time.time()
    if len(body) > MAX_BYTES:
        return {"status": "too_big", "text": "", "links": []}
    if "pdf" in ctype.lower() or body[:5] == b"%PDF-":
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tf:
            tf.write(body)
            tf.flush()
            try:
                txt = subprocess.run(["pdftotext", "-layout", "-l", "60", tf.name, "-"], capture_output=True,
                                     timeout=120).stdout.decode("utf-8", "replace")
            except Exception:  # noqa: BLE001
                txt = ""
        return {"status": "ok", "final_url": final, "ctype": "pdf", "text": txt, "links": []}
    if "html" not in ctype.lower() and "text" not in ctype.lower():
        return {"status": f"skip_{ctype.split(';')[0][:40]}", "text": "", "links": []}
    s = body.decode("utf-8", "replace")
    p = Extract()
    try:
        p.feed(s)
    except Exception:  # noqa: BLE001
        pass
    text = re.sub(r"[ \t\r\f\v]+", " ", "".join(p.text))
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    links = []
    for href, lt in p.links:
        u = urllib.parse.urljoin(final, href.strip())
        u = urllib.parse.urldefrag(u)[0]
        if u.startswith("http"):
            links.append((u, lt))
    return {"status": "ok", "final_url": final, "ctype": "html", "text": text, "links": links}


def crawl_repo(r):
    d = DATA / "policy" / r["key"].replace(":", "_").replace("/", "_")
    done = d / "pages.jsonl"
    if done.exists():
        return [json.loads(l) for l in open(done)]
    d.mkdir(parents=True, exist_ok=True)
    pages, seen = [], set()

    def record(url, kind, res):
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        sha = nbytes = None
        if res["status"] == "ok" and res["text"]:
            b = res["text"].encode()
            sha, nbytes = hashlib.sha256(b).hexdigest(), len(b)
            (d / f"{sha}.txt").write_bytes(b)
        pages.append({"key": r["key"], "url": url, "final_url": res.get("final_url"), "kind": kind,
                      "status": res["status"] if (res["status"] != "ok" or res["text"]) else "empty",
                      "fetched_at": now, "sha256": sha, "bytes": nbytes, "error": res.get("error")})

    cand = []
    for url, kind in r["seeds"]:
        if url in seen:
            continue
        seen.add(url)
        res = fetch(url)
        record(url, kind, res)
        h = host_of(res.get("final_url") or url)
        for u, lt in res["links"]:
            if u in seen or not same_site(host_of(u), h):
                continue
            if LINK_RE.search(u) or LINK_RE.search(lt):
                cand.append((0 if (PRIORITY_RE.search(u) or PRIORITY_RE.search(lt)) else 1, len(cand), u))
    hop = []
    for _, _, u in sorted(cand):
        if u not in seen and u not in hop:
            hop.append(u)
        if len(hop) >= MAX_HOP:
            break
    for u in hop:
        seen.add(u)
        record(u, "hop", fetch(u))
    with open(done, "w") as fh:
        for p in pages:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    return pages


def state_of(r, pages):
    ok = [p for p in pages if p["status"] == "ok"]
    if not r["seeds"]:
        return "fetch_failed", "no URL known"
    if not ok:
        return "fetch_failed", ";".join(sorted({p["status"] for p in pages}))
    if any(p["kind"] in ("policyURL", "hop") for p in ok):
        return "classified", ""
    home = [p for p in ok if p["kind"] == "homepage"]
    d = DATA / "policy" / r["key"].replace(":", "_").replace("/", "_")
    if any(POLICY_WORDS.search((d / f"{p['sha256']}.txt").read_text()) for p in home):
        return "classified", ""
    return "no_policy_found", ""


def crawl():
    rs = [json.loads(l) for l in open(DATA / "repos.jsonl")]
    TAB.mkdir(parents=True, exist_ok=True)
    n = [0]
    lock = threading.Lock()

    def one(r):
        pg = crawl_repo(r)
        with lock:
            n[0] += 1
            if n[0] % 50 == 0:
                print(f"{n[0]}/{len(rs)} repositories {datetime.now().strftime('%H:%M:%S')}", flush=True)
        return r, pg

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, rs))
    with open(TAB / "policy_pages.tsv", "w") as fh, open(TAB / "repo_fetch_state.tsv", "w") as fs:
        fh.write("key\turl\tkind\tstatus\tfetched_at\tsha256\tbytes\n")
        fs.write("key\tstate\tn_pages_ok\treason\n")
        counts = {}
        for r, pg in res:
            for p in pg:
                fh.write("\t".join(str(p[k] if p[k] is not None else "") for k in
                                   ("key", "url", "kind", "status", "fetched_at", "sha256", "bytes")) + "\n")
            st, why = state_of(r, pg)
            counts[st] = counts.get(st, 0) + 1
            fs.write(f"{r['key']}\t{st}\t{sum(p['status'] == 'ok' for p in pg)}\t{why}\n")
    print("crawl done", counts, flush=True)


if __name__ == "__main__":
    {"repos": repos, "crawl": crawl}[sys.argv[1]]()
