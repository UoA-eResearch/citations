"""Reviewer's independent reader: openpyxl read-only -> tidy CSV cache. Does not import the study's code."""
import csv, sys
from pathlib import Path
import openpyxl

src, sheet, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
print(wb.sheetnames, file=sys.stderr)
ws = wb[sheet]
rows = ws.iter_rows(values_only=True)
hdr = None
with out.open("w", newline="") as fh:
    w = csv.writer(fh)
    for r in rows:
        if hdr is None:
            if r and any(isinstance(x, str) and "Month End" in x for x in r if x):
                hdr = [str(x).strip() if x is not None else "" for x in r]
                w.writerow(hdr)
            continue
        if all(x is None for x in r):
            continue
        w.writerow(["" if x is None else (x.isoformat() if hasattr(x, "isoformat") else str(x).strip()) for x in r])
print("header", hdr, file=sys.stderr)
