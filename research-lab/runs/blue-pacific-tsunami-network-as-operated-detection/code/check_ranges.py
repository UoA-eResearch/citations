"""Integrity check for a range-assembled download: total length, and spot windows re-fetched over one connection.

  python3 -I code/check_ranges.py URL FILE SIZE [N_WINDOWS]
Windows of 64 KiB at evenly spaced offsets, including each part boundary of a 16-way split. Exits non-zero on any
mismatch.
"""
import sys
import urllib.request

url, path, size = sys.argv[1], sys.argv[2], int(sys.argv[3])
n = int(sys.argv[4]) if len(sys.argv) > 4 else 8
data_len = __import__("os").path.getsize(path)
assert data_len == size, f"length {data_len} != {size}"
ch = (size + 15) // 16
offs = sorted({min(size - 65536, max(0, i * ch - 32768)) for i in range(1, 16)} |
              {int(size * k / (n + 1)) for k in range(1, n + 1)})
bad = 0
with open(path, "rb") as fh:
    for o in offs:
        req = urllib.request.Request(url, headers={"User-Agent": "research-lab (open-data study)",
                                                   "Range": f"bytes={o}-{o + 65535}"})
        remote = urllib.request.urlopen(req, timeout=120).read()
        fh.seek(o)
        local = fh.read(65536)
        if remote != local:
            bad += 1
            print("MISMATCH at", o)
print(f"checked {len(offs)} windows; mismatches {bad}")
sys.exit(1 if bad else 0)
