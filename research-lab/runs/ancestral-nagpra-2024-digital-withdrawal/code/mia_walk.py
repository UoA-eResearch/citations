"""MIA object states at boundary commits (plan sections 0, 2.1).

Usage: python -I code/mia_walk.py REPO.git OUTDIR DATE [DATE ...] [--monthly 2022-01 2025-12]

For each DATE (YYYY-MM-DD) the boundary commit is the last commit on branch main on or before that date at 00:00
(UTC) on that date, i.e. on or before the 1st of the month for month boundaries. For every object file under objects/: present (JSON parses and has a non-empty id),
image_valid (image == "valid"), restricted (== 1), on_view (room is a gallery code), department, classification,
cls and sig (lexicon, from this state's own text). Blobs are parsed once and cached by SHA. Writes
OUTDIR/mia_DATE.parquet and OUTDIR/mia_boundaries.json (date -> commit SHA, commit date, object count).
"""
import json
import os
import re
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexicon  # noqa: E402

OUT_OF_SCOPE_DEPT = re.compile(r"photograph|prints?\s*(?:and|&)\s*drawings", re.I)
OUT_OF_SCOPE_CLASS = re.compile(r"photograph|\bprints?\b|\bbooks?\b", re.I)


def git(repo, *args, inp=None):
    return subprocess.run(["git", "--git-dir", repo, *args], input=inp, capture_output=True, check=True).stdout


def boundary(repo, date):
    """Last commit on main committed on or before DATE (up to 23:59:59 UTC)."""
    out = git(repo, "rev-list", "-1", f"--before={date}T23:59:59Z", "main").decode().strip()
    if not out:
        raise SystemExit(f"no commit before {date}")
    cdate = git(repo, "show", "-s", "--format=%cI", out).decode().strip()
    return out, cdate


def tree(repo, sha):
    rows = git(repo, "ls-tree", "-r", sha, "objects/").decode().splitlines()
    out = {}
    for r in rows:
        meta, path = r.split("\t", 1)
        _, typ, blob = meta.split()
        if typ == "blob" and path.endswith(".json"):
            out[path] = blob
    return out


def read_blobs(repo, shas):
    """git cat-file --batch for many blobs; returns {sha: bytes}."""
    if not shas:
        return {}
    p = subprocess.Popen(["git", "--git-dir", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE)
    out = {}
    inp = ("\n".join(shas) + "\n").encode()
    import threading
    th = threading.Thread(target=lambda: (p.stdin.write(inp), p.stdin.close()))
    th.start()
    for _ in shas:
        header = p.stdout.readline().decode().split()
        if len(header) < 3 or header[1] == "missing":
            raise IOError(f"blob missing: {header}")
        size = int(header[2])
        data = p.stdout.read(size)
        p.stdout.read(1)
        out[header[0]] = data
    th.join()
    p.wait()
    return out


def parse(data):
    try:
        d = json.loads(data.decode("utf-8", "replace")) if data.strip() else None
    except ValueError:
        d = None
    if not isinstance(d, dict) or not d.get("id"):
        return {"present": False}
    s = lambda k: ("" if d.get(k) is None else str(d.get(k))).strip()  # noqa: E731
    culture = " | ".join(x for x in (s("culture"), s("nationality"), s("artist")) if x)
    place = " | ".join(x for x in (s("country"), s("continent")) if x)
    text = " | ".join(x for x in (s("title"), s("object_name"), s("classification"), s("description")[:2000],
                                   s("style")) if x)
    dept = s("department")
    cls, sig = lexicon.classify(culture, "", place, text, dept)
    room = s("room")
    return {"present": True, "image_valid": s("image").lower() == "valid", "restricted": s("restricted") == "1",
            "on_view": bool(re.match(r"^G\d", room)), "department": dept, "classification": s("classification"),
            "in_scope": not OUT_OF_SCOPE_DEPT.search(dept) and not OUT_OF_SCOPE_CLASS.search(s("classification")),
            "cls": cls, "sig": sig, "rights_type": s("rights_type")}


def main():
    a = sys.argv[1:]
    repo, outdir = a[0], a[1]
    dates = [x for x in a[2:] if re.match(r"^\d{4}-\d{2}-\d{2}$", x)]
    if "--monthly" in a:
        i = a.index("--monthly")
        y0, m0 = map(int, a[i + 1].split("-")); y1, m1 = map(int, a[i + 2].split("-"))
        y, m = y0, m0
        while (y, m) <= (y1, m1):
            dates.append(f"{y:04d}-{m:02d}-01")
            m += 1
            if m == 13:
                y, m = y + 1, 1
    dates = sorted(set(dates))
    os.makedirs(outdir, exist_ok=True)
    cache = {}
    bounds = {}
    for date in dates:
        sha, cdate = boundary(repo, date)
        tr = tree(repo, sha)
        need = sorted({b for b in tr.values() if b not in cache})
        for i in range(0, len(need), 20000):
            for k, v in read_blobs(repo, need[i:i + 20000]).items():
                cache[k] = parse(v)
        rows = []
        for path, b in tr.items():
            r = dict(cache[b]); r["oid"] = os.path.basename(path)[:-5]; rows.append(r)
        cols = ["oid", "present", "image_valid", "restricted", "on_view", "department", "classification",
                "in_scope", "cls", "sig", "rights_type"]
        tb = pa.table({c: [r.get(c) for r in rows] for c in cols})
        pq.write_table(tb, os.path.join(outdir, f"mia_{date}.parquet"), compression="zstd")
        bounds[date] = {"commit": sha, "commit_date": cdate, "files": len(tr),
                        "present": sum(1 for r in rows if r["present"])}
        print(date, bounds[date], f"parsed {len(need)} new blobs", flush=True)
    json.dump(bounds, open(os.path.join(outdir, "mia_boundaries.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
