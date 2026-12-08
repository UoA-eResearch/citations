"""E1 (D11, exploratory, after all results): re-check figshare /s/ pointers the checker called FAIL_EMPTY.

  env -u DISPLAY /mnt/citations/impact/.venv/bin/python -I code/e1_figshare_recheck.py   -> data/checks_e1/figshare_s_recheck.jsonl

Same as check.py's check_figshare_s except: the page waits as in D10 (DOMContentLoaded, up to 20 s for network
idle, then 4 s), and folder downloads (ndownloader/articles/<id>?folder_path=) count as files. Resumable.
"""
import json
import queue
import re
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as C  # noqa: E402

OUT = C.D / "checks_e1"
OUT.mkdir(exist_ok=True)
out = OUT / "figshare_s_recheck.jsonl"


def recheck(pg, t):
    ev = {}
    url = t["raw_url"] if t["raw_url"].startswith("http") else "https://" + t["raw_url"]
    C.throttle("figshare.com")
    try:
        r = pg.goto(C.ascii_url(url), wait_until="domcontentloaded", timeout=60000)
    except Exception as e:  # noqa: BLE001
        raise C.Transient(f"browser {type(e).__name__}")
    try:
        pg.wait_for_load_state("networkidle", timeout=20000)
    except Exception:  # noqa: BLE001
        ev["networkidle_timeout"] = True
    pg.wait_for_timeout(4000)
    status = r.status if r else None
    title = pg.title() or ""
    h = pg.content()
    ev["status"], ev["title_404"] = status, ("404" in title or "not found" in title.lower())
    if "challenge" in title.lower() or (status == 202 and len(h) < 5000):
        raise C.Transient("waf challenge not passed")
    if ev["title_404"]:
        return ("FAIL_GONE", ev)
    files = set(re.findall(r"ndownloader/files/(\d+)", h))
    folders = set(re.findall(r"ndownloader/articles/(\d+)\?folder_path", h))
    ev["files"], ev["folders"] = len(files), len(folders)
    ids = [int(x) for x in re.findall(r"/articles/(?:[^/\"'\s<>]+/)*?(\d{6,})(?:/\d+)?[\"'?]", h)]
    ids += [int(x) for x in re.findall(r'"articleId"\s*:\s*(\d{6,})', h)]
    ev["item_ids_on_page"] = len(set(ids))
    for aid in sorted(set(ids))[:3]:
        e2 = {}
        st = C.figshare_article(aid, e2)
        ev.setdefault("public_check_status", []).append(e2.get("api_status"))
        if st == "OK_PUBLIC":
            ev["public_item"] = True
            return ("OK_PUBLIC", ev)
    return ("OK_KEY_ONLY" if files or folders else "FAIL_EMPTY", ev)


def one(pg, t):
    errs = []
    for k in range(3):   # shorter than check.py's retry ladder: E1 is exploratory and time-boxed
        try:
            state, ev = recheck(pg, t)
            break
        except C.Transient as e:
            errs.append(str(e))
            time.sleep((30, 120, 0)[k])
    else:
        state, ev = "UNVERIFIABLE", {"errors": errs}
    if errs and state != "UNVERIFIABLE":
        ev["transient_errors"] = errs
    return dict(repo=t["repo"], form=t["form"], target=t["target"], key_sha=t["key_sha"], state=state,
                evidence={k: C.redact(v, t["key"]) if isinstance(v, str) else v for k, v in ev.items()},
                checked_at=time.strftime("%Y-%m-%dT%H:%M:%S%z"))


def main():
    empty = set()
    for l in open(C.D / "checks" / "figshare_s.jsonl"):
        x = json.loads(l)
        if x["state"] == "FAIL_EMPTY":
            empty.add((x["target"], x["key_sha"]))
    done = set()
    if out.exists():
        for l in open(out):
            x = json.loads(l)
            done.add((x["target"], x["key_sha"]))
    ts = [t for t in C.targets_for("figshare_s", "main") if (t["target"], t["key_sha"]) in empty
          and (t["target"], t["key_sha"]) not in done]
    print(f"E1: {len(empty)} FAIL_EMPTY figshare /s/ pointers; {len(ts)} to re-check ({len(done)} done)", flush=True)
    q = queue.Queue()
    for t in ts:
        q.put(t)
    lock, cnt, t0 = threading.Lock(), [0], time.time()

    def worker():
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            pg = b.new_page(user_agent="Mozilla/5.0 (X11; Linux x86_64) research-lab (open-data study)")
            while True:
                try:
                    t = q.get_nowait()
                except queue.Empty:
                    break
                rec = one(pg, t)
                with lock:
                    C.write(out, rec)
                    cnt[0] += 1
                    if cnt[0] % 50 == 0:
                        print(f"E1 {cnt[0]}/{len(ts)} {time.time() - t0:.0f}s", flush=True)
            b.close()
    ths = [threading.Thread(target=worker) for _ in range(3)]
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    print(f"E1 DONE {cnt[0]} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
