"""Resolve-and-inspect checks, one code path per repository (plan section 0).

  python3 -I code/check.py <repo> [main|pilot] [--limit N]      repo in osf, zenodo, figshare_api, dryad, mendeley
  /mnt/citations/impact/.venv/bin/python -I code/check.py figshare_s [main|pilot]   (headless Chromium, 3 pages)

Input: data/pointers_private[_pilot].tsv (in-scope and out-of-scope pointers; S6 uses both).
Output: data/checks[_pilot]/<repo>.jsonl, one line per unique target: state, evidence (keys never written; URLs
with keys are written with the key replaced by <key>), timestamps. Resumable: targets already in the file are skipped.
Check order is a seeded shuffle of targets (seed 20261206), the same for every group (plan section 4).

States: OK_PUBLIC, OK_KEY_ONLY, FAIL_GONE, FAIL_EMPTY, FAIL_AUTH, UNVERIFIABLE (after 3 tries over >= 30 minutes).
"""
import csv
import json
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
UA = "research-lab (open-data study)"
SEED = 20261206
RATE = {"api.osf.io": 2.0, "zenodo.org": 100 / 60, "api.figshare.com": 2.0, "datadryad.org": 1.0,
        "data.mendeley.com": 1.0, "doi.org": 5.0, "figshare.com": 1.0}
_locks, _last = {}, {}
RETRY_WAITS = (60, 600, 1200)   # 3 retries spread over >= 30 minutes before UNVERIFIABLE


class Transient(Exception):
    pass


def throttle(host):
    lock = _locks.setdefault(host, threading.Lock())
    with lock:
        w = _last.get(host, 0) + 1.0 / RATE.get(host, 1.0) - time.time()
        if w > 0:
            time.sleep(w)
        _last[host] = time.time()


DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"), "-")


def ascii_url(url):
    """D5: typographic dashes in a printed URL become ASCII hyphens (as a reader would type them); any other
    non-ASCII character is percent-encoded. Unchanged for ASCII URLs."""
    u = url.translate(DASHES)
    return u if u.isascii() else urllib.parse.quote(u, safe=":/?#[]@!$&'()*+,;=%~")


def fetch(url, accept="application/json", method="GET", body=None, follow=True):
    """Return (status, bytes, final_url). 4xx is returned; 429/5xx/network errors raise Transient."""
    url = ascii_url(url)
    host = urllib.parse.urlparse(url).netloc
    throttle(host)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept}, method=method, data=body)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
        with opener.open(req, timeout=60) as r:
            return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        if e.code == 429 or e.code >= 500:
            raise Transient(f"HTTP {e.code}")
        return e.code, e.read()[:20000], url
    except Exception as e:  # noqa: BLE001
        raise Transient(f"{type(e).__name__}: {str(e)[:120]}")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def jget(url):
    s, b, u = fetch(url)
    try:
        return s, json.loads(b) if b else None, u
    except ValueError:
        return s, None, u


def redact(s, key):
    return s.replace(key, "<key>") if key and s else s


# ---------------------------------------------------------------- handles -------------------------------------------
def handle_registered(doi):
    s, j, _ = jget("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/"))
    if j is None:
        raise Transient(f"handle HTTP {s}")
    return j.get("responseCode")   # 1 registered, 100 not found


# ---------------------------------------------------------------- OSF -----------------------------------------------
OSF = "https://api.osf.io/v2"


def osf_files(href, key, depth=0, budget=None):
    """Count files under a provider/folder listing (to depth 3, at most 25 requests)."""
    budget = budget if budget is not None else [25]
    if budget[0] <= 0:
        return 0
    budget[0] -= 1
    u = href + ("&" if "?" in href else "?") + (f"view_only={key}&" if key else "") + "page[size]=50"
    s, j, _ = jget(u)
    if s != 200 or not j:
        return 0
    n, folders = 0, []
    for it in j.get("data", []):
        a = it.get("attributes", {})
        if a.get("kind") == "file":
            n += 1
        elif a.get("kind") == "folder":
            folders.append(it["relationships"]["files"]["links"]["related"]["href"])
    if n or depth >= 3:
        return n
    for f in folders:
        n += osf_files(f, key, depth + 1, budget)
        if n:
            break
    return n


def osf_node_files(kind, nid, key):
    n = osf_files(f"{OSF}/{kind}/{nid}/files/osfstorage/", key)   # D3: osfstorage first
    if n:
        return n, 200
    s, j, _ = jget(f"{OSF}/{kind}/{nid}/files/" + (f"?view_only={key}" if key else ""))
    if s != 200 or not j:
        return 0, s
    n = 0
    provs = [p for p in j.get("data", []) if p.get("attributes", {}).get("name") != "osfstorage"]
    for p in provs:
        href = p["relationships"]["files"]["links"]["related"]["href"]
        n += osf_files(href, key)
        if n:
            break
    return n, s


def check_osf(t):
    nid, key = t["target"].split(":", 1)[1], t["key"]
    ev = {}
    q = f"?view_only={key}" if key else ""
    s0, j0, _ = jget(f"{OSF}/nodes/{nid}/{q}")   # D3: node endpoint first (most pointers); guid only if not a node
    ev["node_first_status"] = s0
    if s0 == 200 and j0:
        s, j, kind = 200, j0, "nodes"
        ev["guid_status"] = "skipped"
    else:
        s, j, _ = jget(f"{OSF}/guids/{nid}/{q}")
        ev["guid_status"] = s
        kind = None
    if s == 200 and j and kind is None:
        kind = j["data"].get("type")
    elif s in (404, 410):
        return ("FAIL_GONE", ev)
    elif s in (401, 403):
        # private and the key (if any) does not open it
        s2, _, _ = jget(f"{OSF}/guids/{nid}/")
        ev["guid_status_nokey"] = s2
        return ("FAIL_AUTH", ev)
    ev["kind"] = kind
    if kind in ("nodes", "registrations"):
        if not (kind == "nodes" and s0 == 200 and j0):
            s, j, _ = jget(f"{OSF}/{kind}/{nid}/{q}")
        ev["node_status"] = s
        if s in (404, 410):
            return ("FAIL_GONE", ev)
        if s in (401, 403):
            return ("FAIL_AUTH", ev)
        a = (j or {}).get("data", {}).get("attributes", {})
        public = bool(a.get("public"))
        ev["public"] = public
        if a.get("withdrawn"):
            ev["withdrawn"] = True
            return ("FAIL_GONE", ev)
        n, fs = osf_node_files(kind, nid, key)
        ev["files"] = n
        if not n:   # direct components (depth 1)
            s3, j3, _ = jget(f"{OSF}/{kind}/{nid}/children/" + (f"?view_only={key}&" if key else "?") + "page[size]=10")
            kids = [c["id"] for c in (j3 or {}).get("data", [])][:10] if s3 == 200 else []
            ev["children"] = len(kids)
            for c in kids:
                cn, _ = osf_node_files("nodes", c, key)
                if cn:
                    n = cn
                    ev["files_in_child"] = cn
                    break
        if not n and kind == "registrations":
            # D2: a registration with no files is a registration form; the form itself is the record
            ev["registration_form_only"] = True
            return ("OK_PUBLIC" if public else "OK_KEY_ONLY", ev)
        if not n:
            return ("FAIL_EMPTY", ev)
        return ("OK_PUBLIC" if public else "OK_KEY_ONLY", ev)
    if kind == "files":
        s, j, _ = jget(f"{OSF}/files/{nid}/{q}")
        ev["file_status"] = s
        if s != 200:
            return ("FAIL_GONE" if s in (404, 410) else "FAIL_AUTH", ev)
        # public if reachable without the key
        s2, _, _ = jget(f"{OSF}/files/{nid}/")
        ev["file_status_nokey"] = s2
        return ("OK_PUBLIC" if s2 == 200 else "OK_KEY_ONLY", ev)
    if kind == "preprints":
        s, j, _ = jget(f"{OSF}/preprints/{nid}/")
        ev["preprint_status"] = s
        return ("OK_PUBLIC" if s == 200 else "FAIL_GONE", ev)
    ev["note"] = f"unhandled guid type {kind}"
    return ("FAIL_EMPTY" if kind == "users" else "UNVERIFIABLE", ev)


# ---------------------------------------------------------------- Zenodo --------------------------------------------
def zen_record(rid):
    s, j, u = jget(f"https://zenodo.org/api/records/{rid}")
    return s, j


def check_zenodo(t):
    rid, key, ev = t["target"].split(":", 1)[1], t["key"], {}
    if t["form"] == "DOI":
        rc = handle_registered(f"10.5281/zenodo.{rid}")
        ev["handle"] = rc
        if rc == 100:
            return ("FAIL_GONE", ev)
    s, j = zen_record(rid)
    ev["api_status"] = s
    if s == 200 and j:
        acc = j.get("access") or {}
        ev["access_record"], ev["access_files"] = acc.get("record"), acc.get("files")
        ar = (j.get("metadata") or {}).get("access_right")
        ev["access_right"] = ar
        files = j.get("files") or []
        if isinstance(files, dict):
            files = files.get("entries") or []
        ev["files"] = len(files)
        open_files = (acc.get("files") in (None, "public")) and ar in (None, "open")
        if files and open_files:
            return ("OK_PUBLIC", ev)
        if key:   # restricted/embargoed but the token may open the files
            st, ok = zen_token_page(rid, key, ev)
            if ok:
                return ("OK_KEY_ONLY", ev)
        return ("FAIL_EMPTY", ev)
    if s == 410:
        return ("FAIL_GONE", ev)
    if s in (404, 403, 401):
        if key:
            st, ok = zen_token_page(rid, key, ev)
            if ok:
                return ("OK_KEY_ONLY", ev)
            return ("FAIL_GONE" if st in (404, 410) else "FAIL_AUTH", ev)
        return ("FAIL_GONE" if s == 404 else "FAIL_AUTH", ev)
    raise Transient(f"zenodo api {s}")


def zen_token_page(rid, key, ev):
    s, b, u = fetch(f"https://zenodo.org/records/{rid}?token={urllib.parse.quote(key)}", accept="text/html")
    h = b.decode("utf-8", "replace") if b else ""
    nfiles = len(set(re.findall(r"/records/%s/files/([^\"'?<>]+)" % rid, h)))
    ev["token_page_status"], ev["token_page_files"] = s, nfiles
    return s, (s == 200 and nfiles > 0)


# ---------------------------------------------------------------- figshare (API) ------------------------------------
def figshare_article(aid, ev):
    s, j, _ = jget(f"https://api.figshare.com/v2/articles/{aid}")
    ev["api_status"] = s
    if s == 200 and j:
        files = j.get("files") or []
        ev["files"] = len(files)
        ev["is_embargoed"] = j.get("is_embargoed")
        ev["link_only"] = sum(bool(f.get("is_link_only")) for f in files)
        if files and not j.get("is_embargoed"):
            return "OK_PUBLIC"
        return "FAIL_EMPTY"
    if s in (404, 410):
        return "FAIL_GONE"
    # D5: figshare's public API answers 403 when it throttles a client (every request 12:56-13:32 on 2026-12-06);
    # a private or unpublished item answers 404. So 403 is transient: retried, then UNVERIFIABLE.
    raise Transient(f"figshare api {s}")


def check_figshare_api(t):
    aid, ev = t["target"].split(":", 1)[1], {}
    if t["form"] == "DOI":
        rc = handle_registered(f"10.6084/m9.figshare.{aid}")
        ev["handle"] = rc
        if rc == 100:
            return ("FAIL_GONE", ev)
    return (figshare_article(aid, ev), ev)


# ---------------------------------------------------------------- Dryad ---------------------------------------------
def dryad_doi(doi, ev):
    s, j, _ = jget("https://datadryad.org/api/v2/datasets/" + urllib.parse.quote("doi:" + doi, safe=""))
    ev["api_status"] = s
    if s == 200 and j:
        ev["curationStatus"], ev["visibility"] = j.get("curationStatus"), j.get("visibility")
        vh = ((j.get("_links") or {}).get("stash:version") or {}).get("href")
        n = 0
        if vh:
            s2, j2, _ = jget("https://datadryad.org" + vh + "/files")
            ev["files_status"] = s2
            if s2 == 200 and j2:
                n = j2.get("total") or len(((j2.get("_embedded") or {}).get("stash:files")) or [])
        ev["files"] = n
        if j.get("curationStatus") == "Embargoed":
            return "FAIL_EMPTY"
        if j.get("visibility") not in (None, "public") or j.get("curationStatus") not in (None, "Published"):
            return "FAIL_EMPTY"
        return "OK_PUBLIC" if n else "FAIL_EMPTY"
    if s in (404, 410):
        return "FAIL_GONE"
    if s in (401, 403):
        return "FAIL_AUTH"
    raise Transient(f"dryad api {s}")


def check_dryad(t):
    ev = {}
    if t["target"].startswith("dryad_share:"):
        url = re.sub(r"^http://", "https://", t["raw_url"])
        if not url.startswith("http"):
            url = "https://" + url
        s, b, final = fetch(url, accept="text/html")
        ev["share_status"] = s
        ev["final_url"] = redact(final, t["key"])
        m = re.search(r"(10\.5061/dryad\.[0-9a-z]+)", urllib.parse.unquote(final or ""), re.I)
        if s == 200 and m:
            ev["resolved_doi"] = m.group(1).lower()
            return (dryad_doi(m.group(1).lower(), ev), ev)
        if s == 200:
            h = b.decode("utf-8", "replace")
            m = re.search(r"(10\.5061/dryad\.[0-9a-z]+)", h, re.I)
            ev["doi_on_page"] = bool(m)
            nf = len(set(re.findall(r"/downloads/file_stream/(\d+)", h)))
            ev["page_files"] = nf
            if m:
                st = dryad_doi(m.group(1).lower(), ev)
                if st == "OK_PUBLIC":
                    return (st, ev)
            return ("OK_KEY_ONLY" if nf else "FAIL_EMPTY", ev)
        return ("FAIL_GONE" if s in (404, 410) else "FAIL_AUTH", ev)
    doi = t["target"].split(":", 1)[1]
    if t["form"] == "DOI":
        rc = handle_registered(doi)
        ev["handle"] = rc
        if rc == 100:
            return ("FAIL_GONE", ev)
    return (dryad_doi(doi, ev), ev)


# ---------------------------------------------------------------- Mendeley ------------------------------------------
def check_mendeley(t):
    did, ev = t["target"].split(":", 1)[1], {}
    if t["form"] == "DOI":
        rc = handle_registered(f"10.17632/{did}")
        ev["handle"] = rc
    s, j, _ = jget(f"https://data.mendeley.com/public-api/datasets/{did}")
    ev["api_status"] = s
    if j and isinstance(j, dict) and j.get("error"):
        ev["api_error"] = j["error"].get("status")
        return ("FAIL_AUTH" if t["form"] == "RO" else "FAIL_GONE", ev)
    if s == 200 and j:
        ev["publish_date"] = bool(j.get("publish_date"))
        ev["files"] = len(j.get("files") or [])
        if j.get("publish_date") and ev["files"]:
            return ("OK_PUBLIC", ev)
        return ("FAIL_AUTH" if t["form"] == "RO" and not j.get("publish_date") else "FAIL_EMPTY", ev)
    if s in (404, 410):
        return ("FAIL_AUTH" if t["form"] == "RO" else "FAIL_GONE", ev)
    raise Transient(f"mendeley api {s}")


# ---------------------------------------------------------------- figshare private links (browser) ------------------
def run_figshare_s(targets, out, done):
    from playwright.sync_api import sync_playwright
    import queue
    q = queue.Queue()
    for t in targets:
        q.put(t)
    lock = threading.Lock()

    def worker():
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            pg = b.new_page(user_agent="Mozilla/5.0 (X11; Linux x86_64) research-lab (open-data study)")
            while True:
                try:
                    t = q.get_nowait()
                except queue.Empty:
                    break
                rec = attempt(lambda _t, pg=pg: check_figshare_s(pg, _t), t)
                with lock:
                    write(out, rec)
            b.close()

    ths = [threading.Thread(target=worker) for _ in range(3)]
    for th in ths:
        th.start()
    for th in ths:
        th.join()


def check_figshare_s(pg, t):
    ev = {}
    url = t["raw_url"] if t["raw_url"].startswith("http") else "https://" + t["raw_url"]
    throttle("figshare.com")
    try:
        r = pg.goto(url, wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(2500)
    except Exception as e:  # noqa: BLE001
        raise Transient(f"browser {type(e).__name__}")
    status = r.status if r else None
    title = pg.title() or ""
    h = pg.content()
    ev["status"], ev["title_404"] = status, ("404" in title or "not found" in title.lower())
    if "challenge" in title.lower() or (status == 202 and len(h) < 5000):
        raise Transient("waf challenge not passed")
    if ev["title_404"]:
        return ("FAIL_GONE", ev)
    files = set(re.findall(r"ndownloader/files/(\d+)", h))
    ev["files"] = len(files)
    ids = [int(x) for x in re.findall(r"/articles/(?:[^/\"'\s<>]+/)*?(\d{6,})(?:/\d+)?[\"'?]", h)]
    ids += [int(x) for x in re.findall(r'"articleId"\s*:\s*(\d{6,})', h)]
    ev["item_ids_on_page"] = len(set(ids))
    for aid in sorted(set(ids))[:3]:
        e2 = {}
        st = figshare_article(aid, e2)
        ev.setdefault("public_check_status", []).append(e2.get("api_status"))   # D5: recorded for audit
        if st == "OK_PUBLIC":
            ev["public_item"] = True
            return ("OK_PUBLIC", ev)
    return ("OK_KEY_ONLY" if files else "FAIL_EMPTY", ev)


# ---------------------------------------------------------------- driver --------------------------------------------
CHECK = {"osf": check_osf, "zenodo": check_zenodo, "figshare_api": check_figshare_api, "dryad": check_dryad,
         "mendeley": check_mendeley}


def attempt(fn, t):
    errs = []
    for k in range(len(RETRY_WAITS) + 1):
        try:
            state, ev = fn(t)
            break
        except Transient as e:
            errs.append(str(e))
            if k < len(RETRY_WAITS):
                time.sleep(RETRY_WAITS[k])
    else:
        state, ev = "UNVERIFIABLE", {"errors": errs}
    if errs and state != "UNVERIFIABLE":
        ev["transient_errors"] = errs
    return dict(repo=t["repo"], form=t["form"], target=t["target"], key_sha=t["key_sha"], state=state,
                evidence={k: redact(v, t["key"]) if isinstance(v, str) else v for k, v in ev.items()},
                checked_at=time.strftime("%Y-%m-%dT%H:%M:%S%z"))


def write(out, rec):
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def targets_for(repo, mode):
    f = D / ("pointers_private_pilot.tsv" if mode == "pilot" else "pointers_private.tsv")
    rows = list(csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"))
    pick = {}
    for r in rows:
        if repo == "figshare_s":
            ok = r["repo"] == "figshare" and r["form"] == "RO"
        elif repo == "figshare_api":
            ok = r["repo"] == "figshare" and r["form"] != "RO"
        else:
            ok = r["repo"] == repo
        if ok:
            pick.setdefault((r["repo"], r["form"], r["target"], r["key_sha"]), r)
    ts = [pick[k] for k in sorted(pick)]
    random.Random(SEED).shuffle(ts)
    return ts


def main():
    repo = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "main"
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    outdir = D / ("checks_pilot" if mode == "pilot" else "checks")
    outdir.mkdir(exist_ok=True)
    out = outdir / f"{repo}.jsonl"
    done = set()
    if out.exists():
        for l in open(out):
            r = json.loads(l)
            done.add((r["repo"], r["form"], r["target"], r["key_sha"]))
    ts = [t for t in targets_for(repo, mode) if (t["repo"], t["form"], t["target"], t["key_sha"]) not in done]
    if limit:
        ts = ts[:limit]
    print(f"{repo} {mode}: {len(ts)} targets to check ({len(done)} already done)", flush=True)
    t0 = time.time()
    if repo == "figshare_s":
        run_figshare_s(ts, out, done)
    else:   # D3: 3 threads; the per-host throttle still caps the request rate
        from concurrent.futures import ThreadPoolExecutor
        lock = threading.Lock()
        cnt = [0]

        def one(t):
            rec = attempt(CHECK[repo], t)
            with lock:
                write(out, rec)
                cnt[0] += 1
                if cnt[0] % 200 == 0:
                    print(f"{repo} {cnt[0]}/{len(ts)} {time.time() - t0:.0f}s", flush=True)
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(one, ts))
    print(f"{repo} DONE {len(ts)} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
