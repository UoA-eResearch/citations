"""Fetch only the needed column chunks of DPLA monthly exports into sparse local copies.

The bucket is open (anonymous). Each part file is recreated locally at full size as a sparse file; the footer and
the byte ranges of the needed column chunks are written at their original offsets, so pyarrow can read the local
copy normally with the same column selection. Nothing outside those ranges is downloaded.

Usage: python -I code/fetch_dpla.py OUTDIR YYYY/MM [YYYY/MM ...] [--parts 0] [--set full|t1] [--workers 160]

Writes OUTDIR/YYYY-MM/<part>.parquet, OUTDIR/YYYY-MM/manifest.json (ETag, size, ranges, bytes fetched) and fails
loudly (non-zero exit) on any range that cannot be fetched after retries. A failed part is never left looking
complete: the manifest is written only after every range has been verified for length.
"""
import concurrent.futures as cf
import hashlib
import http.client
import json
import os
import re
import struct
import sys
import threading
import time
import urllib.request

HOST = "dpla-provider-export.s3.amazonaws.com"
UA = "research-lab (open-data study)"

FULL = [
    "doc.id", "doc.provider.name", "doc.dataProvider", "doc.object", "doc.sourceResource.type",
    "doc.sourceResource.subject.list.element.name", "doc.sourceResource.spatial.list.element.name",
    "doc.sourceResource.spatial.list.element.country", "doc.sourceResource.spatial.list.element.state",
    "doc.sourceResource.title", "doc.sourceResource.description",
    "doc.sourceResource.collection.list.element.title", "doc.sourceResource.identifier",
]
T1 = ["doc.id", "doc.provider.name", "doc.dataProvider", "doc.object", "doc.sourceResource.type",
      "doc.sourceResource.title", "doc.sourceResource.identifier"]

_local = threading.local()


def conn():
    c = getattr(_local, "c", None)
    if c is None:
        c = http.client.HTTPSConnection(HOST, timeout=120)
        _local.c = c
    return c


def get_range(key, a, b):
    """Return bytes a..b inclusive; verify length; retry on any failure."""
    want = b - a + 1
    last = None
    for attempt in range(6):
        try:
            c = conn()
            c.request("GET", "/" + key, headers={"Range": f"bytes={a}-{b}", "User-Agent": UA})
            r = c.getresponse()
            data = r.read()
            if r.status != 206 or len(data) != want:
                raise IOError(f"status {r.status} len {len(data)} want {want}")
            return data
        except Exception as e:  # noqa: BLE001 - every failure is retried, then raised
            last = e
            try:
                _local.c.close()
            except Exception:  # noqa: BLE001
                pass
            _local.c = None
            time.sleep(2 * (attempt + 1))
    raise IOError(f"range {a}-{b} of {key} failed: {last}")


def list_parts(month):
    url = f"https://{HOST}/?list-type=2&prefix={month}/all.parquet/"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    t = urllib.request.urlopen(req, timeout=60).read().decode()
    out = []
    for blk in re.findall(r"<Contents>(.*?)</Contents>", t, re.S):
        k = re.search(r"<Key>([^<]*)</Key>", blk).group(1)
        if k.endswith(".parquet"):
            out.append({"key": k, "size": int(re.search(r"<Size>(\d+)</Size>", blk).group(1)),
                        "etag": re.search(r"<ETag>([^<]*)</ETag>", blk).group(1).replace("&quot;", "").strip('"')})
    return sorted(out, key=lambda d: d["key"])


def footer(key, size):
    tail = get_range(key, size - 8, size - 1)
    flen = struct.unpack("<i", tail[:4])[0]
    assert tail[4:] == b"PAR1", "not a parquet file"
    start = size - 8 - flen
    return start, get_range(key, start, size - 1)


def needed_ranges(local_path, cols):
    import pyarrow.parquet as pq  # only parses the footer we already wrote
    m = pq.ParquetFile(local_path).metadata
    rngs = []
    for r in range(m.num_row_groups):
        rg = m.row_group(r)
        for j in range(rg.num_columns):
            c = rg.column(j)
            if any(c.path_in_schema == x or c.path_in_schema.startswith(x + ".") for x in cols):
                start = c.dictionary_page_offset if c.has_dictionary_page and c.dictionary_page_offset else c.data_page_offset
                start = min(start, c.data_page_offset)
                rngs.append((start, start + c.total_compressed_size - 1))
    found = {m.row_group(0).column(j).path_in_schema for j in range(m.row_group(0).num_columns)}
    missing = [x for x in cols if not any(f == x or f.startswith(x + ".") for f in found)]
    if missing:
        raise SystemExit(f"columns not in schema: {missing}")
    return sorted(rngs)


def split(rngs, piece=4 << 20):
    out = []
    for a, b in rngs:
        x = a
        while x <= b:
            y = min(b, x + piece - 1)
            out.append((x, y))
            x = y + 1
    return out


def fetch_part(p, outdir, cols, workers):
    name = os.path.basename(p["key"]).split("-")[0] + "-" + os.path.basename(p["key"]).split("-")[1] + ".parquet"
    path = os.path.join(outdir, name)
    with open(path, "wb") as f:
        f.truncate(p["size"])
    fstart, fbytes = footer(p["key"], p["size"])
    fd = os.open(path, os.O_WRONLY)
    os.pwrite(fd, fbytes, fstart)
    os.pwrite(fd, b"PAR1", 0)
    rngs = needed_ranges(path, set(cols))
    pieces = split(rngs)
    total = sum(b - a + 1 for a, b in pieces)
    done = [0]
    lock = threading.Lock()
    t0 = time.time()

    def work(ab):
        a, b = ab
        data = get_range(p["key"], a, b)
        os.pwrite(fd, data, a)
        with lock:
            done[0] += len(data)
        return a, b, hashlib.sha256(data).hexdigest()[:16]

    hashes = []
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(work, ab) for ab in pieces]
        last = time.time()
        for fu in cf.as_completed(futs):
            hashes.append(fu.result())  # raises on failure -> non-zero exit
            if time.time() - last > 60:
                last = time.time()
                print(f"  {name}: {done[0]/1e9:.2f}/{total/1e9:.2f} GB, {done[0]/1e6/(time.time()-t0):.1f} MB/s", flush=True)
    os.fsync(fd)
    os.close(fd)
    # spot re-fetch: 3 ranges re-downloaded and compared
    hashes.sort()
    for a, b, h in hashes[:: max(1, len(hashes) // 3)][:3]:
        if hashlib.sha256(get_range(p["key"], a, b)).hexdigest()[:16] != h:
            raise IOError(f"re-fetch mismatch {name} {a}-{b}")
    return {"key": p["key"], "etag": p["etag"], "size": p["size"], "local": name, "columns": cols,
            "n_ranges": len(rngs), "bytes_fetched": total + len(fbytes), "seconds": round(time.time() - t0)}


def main():
    a = sys.argv[1:]
    outroot = a.pop(0)
    parts_sel, colset, workers, months = None, "full", 160, []
    while a:
        x = a.pop(0)
        if x == "--parts":
            parts_sel = [int(v) for v in a.pop(0).split(",")]
        elif x == "--set":
            colset = a.pop(0)
        elif x == "--workers":
            workers = int(a.pop(0))
        else:
            months.append(x)
    cols = FULL if colset == "full" else T1
    for month in months:
        outdir = os.path.join(outroot, month.replace("/", "-"))
        os.makedirs(outdir, exist_ok=True)
        man_path = os.path.join(outdir, "manifest.json")
        parts = list_parts(month)
        if not parts:
            raise SystemExit(f"no parts for {month}")
        if parts_sel is not None:
            parts = [parts[i] for i in parts_sel]
        print(f"{month}: {len(parts)} parts, column set {colset}", flush=True)
        res = []
        for p in parts:
            r = fetch_part(p, outdir, cols, workers)
            print(f"  done {r['local']}: {r['bytes_fetched']/1e9:.2f} GB in {r['seconds']} s", flush=True)
            res.append(r)
        json.dump({"month": month, "column_set": colset, "parts": res,
                   "complete": parts_sel is None}, open(man_path, "w"), indent=1)
        print(f"{month}: manifest written", flush=True)


if __name__ == "__main__":
    main()
