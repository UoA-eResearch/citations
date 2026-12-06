"""Crawl and freeze the Island Climate Update (ICU) archive: every issue page, its sub-pages and linked PDFs.

  python3 -I code/crawl.py            -> data/archive/<issue>/..., data/archive/MANIFEST.tsv (SHA-256 per file)

Polite: one request at a time, 1.5 s between requests, descriptive User-Agent, no credentials. Resumable: files
already in the manifest with a matching SHA-256 on disk are skipped. A failed request is logged as an error row
(status != 200) and retried once at the end; it is never written as an empty file.
Only the forecast archive is fetched here; no precipitation (truth) data are touched by this script.
"""
import hashlib
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "data" / "raw"
OUT = RUN / "data" / "archive"
MAN = OUT / "MANIFEST.tsv"
BASE = "https://niwa.co.nz"
UA = "research-lab (open-data study)"
PAUSE = 1.5
CAP_S = 4 * 3600


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, b"", url
    except Exception as e:  # network error: recorded as status 0
        return 0, repr(e).encode()[:200], url


def load_manifest():
    done = {}
    if MAN.exists():
        for line in MAN.read_text().splitlines()[1:]:
            f = line.split("\t")
            if len(f) >= 6:
                done[f[1]] = f
    return done


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    urls = [u.strip() for u in (RAW / "issue_urls.txt").read_text().split() if u.strip()]
    pages = sorted({u for u in urls if re.search(r"island-climate-update-\d+-[a-z]+-\d{4}", u)})
    done = load_manifest()
    new = not MAN.exists()
    man = MAN.open("a")
    if new:
        man.write("issue\turl\tpath\tstatus\tbytes\tsha256\tfetched_utc\n")
    queue = [(p, "page") for p in pages]
    seen = set(done)
    failed = []
    i = 0
    while i < len(queue):
        if time.time() - t0 > CAP_S:
            print("cap reached", flush=True)
            break
        rel, kind = queue[i]
        i += 1
        url = rel if rel.startswith("http") else BASE + rel
        m = re.search(r"island-climate-update-(\d+)-", url)
        issue = m.group(1) if m else "pdf"
        if url in seen and url in done and done[url][3] == "200":
            p = OUT / done[url][2]
            if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == done[url][5]:
                body = p.read_bytes()
                if kind == "page":
                    for pdf in re.findall(rb'href="([^"#]+\.pdf)', body, flags=re.I):
                        pdf = urllib.parse.urljoin(url, pdf.decode())
                        if pdf not in seen:
                            seen.add(pdf)
                            queue.append((pdf, f"pdf:{issue}"))
                continue
        seen.add(url)
        status, body, final = get(url)
        time.sleep(PAUSE)
        if kind.startswith("pdf:"):
            issue = kind.split(":")[1]
        name = urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1] or "index"
        if kind == "page" and not name.endswith(".html"):
            name = (urllib.parse.urlparse(url).path.strip("/").replace("/", "__"))[-150:] + ".html"
        rel_path = f"{issue}/{name}"
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if status == 200 and body:
            fp = OUT / rel_path
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_bytes(body)
            sha = hashlib.sha256(body).hexdigest()
            man.write(f"{issue}\t{url}\t{rel_path}\t{status}\t{len(body)}\t{sha}\t{stamp}\n")
            if kind == "page":
                for pdf in re.findall(rb'href="([^"#]+\.pdf)', body, flags=re.I):
                    pdf = urllib.parse.urljoin(url, pdf.decode())
                    if pdf not in seen:
                        seen.add(pdf)
                        queue.append((pdf, f"pdf:{issue}"))
        else:
            man.write(f"{issue}\t{url}\t\t{status}\t0\t\t{stamp}\n")
            failed.append((rel, kind))
        man.flush()
        if i % 50 == 0:
            print(f"{i}/{len(queue)} {int(time.time() - t0)}s failed={len(failed)}", flush=True)
    # one retry of failures; a success is saved and recorded like any other fetch
    for rel, kind in failed:
        url = rel if rel.startswith("http") else BASE + rel
        status, body, _ = get(url)
        time.sleep(PAUSE)
        print("retry", status, url, flush=True)
        if status == 200 and body:
            m = re.search(r"island-climate-update-(\d+)-", url)
            issue = kind.split(":")[1] if kind.startswith("pdf:") else (m.group(1) if m else "pdf")
            name = urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1] or "index"
            if kind == "page" and not name.endswith(".html"):
                name = (urllib.parse.urlparse(url).path.strip("/").replace("/", "__"))[-150:] + ".html"
            fp = OUT / f"{issue}/{name}"
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_bytes(body)
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            man.write(f"{issue}\t{url}\t{issue}/{name}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{stamp}\n")
            man.flush()
    print(f"done {i}/{len(queue)} in {int(time.time() - t0)}s; failed first pass {len(failed)}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
