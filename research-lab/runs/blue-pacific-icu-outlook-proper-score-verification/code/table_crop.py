"""Crop an issue's rainfall outlook table for adjudication (plan section 2). Forecast pages only.

  python3 -I code/table_crop.py ISSUE [ISSUE ...]   -> data/adjudication/<issue>.png

From pdftotext word boxes: the first "Island Group" header on the table page; the crop runs from just above it to
the "NOTE" line below (or 40 rows down), and from its left edge to just before a second "Island Group" header on the
same line (the SST table) or the page edge. Column tables of 2016-2022 have no such header; their crop starts at the
"Rainfall outlook table" heading instead. Falls back to the whole page if neither is found.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_strips import lines_with_boxes  # noqa: E402
from geometry import key  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
DPI = 200


def table_box(issue, page_width_pt=None):
    """(lines, (xl, y0, x1, y1)) in PDF points, or (lines, None) if no table header is found."""
    c = json.loads((RUN / "results" / "tables" / "format_census.json").read_text())["issues"][str(issue)]
    lines = lines_with_boxes(DATA / "archive" / str(issue) / c["source"], c["page"])
    vals = [ln for ln in lines if re.search(r"\d{1,2}\s*:\s*\d{1,2}\s*:\s*\d{1,2}", ln[4])]
    # a header, not prose such as "island groups in the western Pacific": probability triples within 40 pt below it
    hdr = sorted([ln for ln in lines if key(ln[4]).startswith("islandgroup")
                  and any(0 < v[1] - ln[1] < 40 for v in vals)], key=lambda ln: (ln[1], ln[0]))
    if not hdr:
        hdr = [ln for ln in lines if "rainfalloutlooktable" in key(ln[4])]
    if not hdr:
        return lines, None
    x0, y0 = hdr[0][0], hdr[0][1]
    right = [ln[0] for ln in hdr[1:] if abs(ln[1] - y0) < 4 and ln[0] > x0 + 50]
    x1 = (min(right) - 4) if right else (page_width_pt or max(ln[2] for ln in lines) + 1)
    notes = [ln[1] for ln in lines if ln[1] > y0 + 10 and ln[0] >= x0 - 20 and key(ln[4]).startswith("note")]
    y1 = min(notes) if notes else y0 + 40 * 14
    left = [ln[0] for ln in lines if y0 + 8 < ln[1] < y1 and x0 - 140 < ln[0] < x0]  # names left of a centred header
    xl = min(left + [x0])
    return lines, (xl, y0, x1, y1)


def crop(issue):
    im = Image.open(DATA / "pages" / f"{issue}.png")
    s = DPI / 72
    _, bx = table_box(issue, im.width / s)
    if bx is None:
        return im, "page"
    xl, y0, x1, y1 = bx
    box = (max(0, int((xl - 6) * s)), max(0, int((y0 - 6) * s)), min(im.width, int(x1 * s)), min(im.height, int(y1 * s)))
    return im.crop(box), "table"


def main():
    out = DATA / "adjudication"
    out.mkdir(parents=True, exist_ok=True)
    for a in sys.argv[1:]:
        img, how = crop(int(a))
        img.save(out / f"{int(a)}.png")
        print(a, how, img.size)


if __name__ == "__main__":
    main()
