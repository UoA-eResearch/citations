"""Prepare the G4 audit material (plan section 2) from data/audit_sample.csv.

  python3 -I code/audit_strips.py   -> data/audit/strips_NN.png (PDF-text rows: the printed row, cut from the page
                                       at 200 dpi using pdftotext word boxes, 12 strips per sheet, each labelled with
                                       its audit id), data/audit/html_rows.txt (HTML rows: the raw table-row text
                                       from the issue's HTML page), data/audit/image_rows.csv (image-table rows: the
                                       crop files in data/pages_B to read), data/audit/key.csv (audit id -> row)

The sheets show only the printed row; the auditor compares it with the value in data/audit_sample.csv. Rows whose
strip cannot be located are listed in key.csv with method "page" and are checked on the full page instead.
"""
import csv
import html
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import key  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
OUT = DATA / "audit"
DPI = 200


def lines_with_boxes(pdf, page):
    xml = subprocess.run(["pdftotext", "-bbox-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         capture_output=True, text=True, timeout=120).stdout
    out = []
    for ln in re.finditer(r"<line xMin=\"([\d.]+)\" yMin=\"([\d.]+)\" xMax=\"([\d.]+)\" yMax=\"([\d.]+)\">(.*?)</line>",
                          xml, re.S):
        words = re.findall(r">([^<]*)</word>", ln.group(5))
        out.append((float(ln.group(1)), float(ln.group(2)), float(ln.group(3)), float(ln.group(4)),
                    html.unescape(" ".join(words))))
    return out


def locate(pdf, page, group_raw):
    """The group-name line in the rainfall table: below the first 'Island Group' header on the page, starting within
    40 pt of the header's left edge (so neither prose nor the SST table beside it), topmost."""
    k = key(group_raw)
    lines = lines_with_boxes(pdf, page)
    hdr = [ln for ln in lines if key(ln[4]).startswith("islandgroup")]
    tol = 40
    if not hdr:  # 2016-2022 column tables: anchor on the "Rainfall outlook table ..." heading, no x constraint
        hdr = [ln for ln in lines if "rainfalloutlooktable" in key(ln[4])]
        tol = 10 ** 6
    if not hdr:
        return None
    hx, hy = min(hdr, key=lambda ln: (ln[1], ln[0]))[:2]
    best = None
    for x0, y0, x1, y1, text in lines:
        if y0 > hy and abs(x0 - hx) <= tol and key(text).startswith(k):
            if best is None or y0 < best[1]:
                best = (x0, y0, x1, y1)
    return best


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    census = json.loads((RUN / "results" / "tables" / "format_census.json").read_text())["issues"]
    sample = list(csv.DictReader(open(DATA / "audit_sample.csv")))
    keyrows, strips, html_lines, img_rows = [], [], [], []
    for i, r in enumerate(sample, 1):
        aid = f"G{i:03d}"
        c = census[str(int(r["issue"]))]
        src = DATA / "archive" / str(int(r["issue"])) / c["source"]
        method = ""
        if r["fmt"] in ("pdf_triple", "pdf_text"):
            box = locate(src, c["page"], r["group_raw"])
            if box:
                page_png = DATA / "pages" / f"{int(r['issue'])}.png"
                im = Image.open(page_png)
                s = DPI / 72
                y0, y1 = max(0, int((box[1] - 3) * s)), min(im.height, int((box[3] + 3) * s))
                # from the name to the right edge of the page (side-by-side SST tables included; the rainfall
                # value is the first one after the name)
                x0 = max(0, int((box[0] - 4) * s))
                strips.append((aid, im.crop((x0, y0, im.width, y1))))
                method = "strip"
            else:
                method = "page"
        elif r["fmt"] == "html":
            t = src.read_text(encoding="utf-8", errors="replace")
            rows = re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I)
            hit = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " | ", x))).strip(" |") for x in rows
                   if key(html.unescape(re.sub(r"<[^>]+>", " ", x))).startswith(key(r["group_raw"]))]
            html_lines.append(f"{aid}\tissue {int(r['issue'])}\t" + (hit[0] if hit else "NOT FOUND"))
            method = "html" if hit else "page"
        else:
            img_rows.append(dict(aid=aid, issue=int(r["issue"]), group_raw=r["group_raw"],
                                 crops=f"data/pages_B/{int(r['issue'])}_top.png data/pages_B/{int(r['issue'])}_bottom.png"))
            method = "image"
        keyrows.append(dict(aid=aid, issue=int(r["issue"]), group=r["group"], group_raw=r["group_raw"], fmt=r["fmt"],
                            method=method, p_below=r["p_below"], p_normal=r["p_normal"], p_above=r["p_above"],
                            sum_raw=r["sum_raw"]))
    # sheets of 12 labelled strips
    for n in range(0, len(strips), 12):
        chunk = strips[n:n + 12]
        w = max(im.width for _, im in chunk) + 170
        h = sum(im.height + 10 for _, im in chunk) + 10
        sheet = Image.new("RGB", (w, h), "white")
        d = ImageDraw.Draw(sheet)
        y = 10
        for aid, im in chunk:
            d.text((10, y + im.height // 2 - 6), aid, fill="red")
            sheet.paste(im, (160, y))
            y += im.height + 10
        sheet.save(OUT / f"strips_{n // 12 + 1:02d}.png")
    (OUT / "html_rows.txt").write_text("\n".join(html_lines) + "\n")
    with (OUT / "image_rows.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["aid", "issue", "group_raw", "crops"])
        w.writeheader()
        w.writerows(img_rows)
    with (OUT / "key.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(keyrows[0]))
        w.writeheader()
        w.writerows(keyrows)
    from collections import Counter
    print(Counter(k["method"] for k in keyrows), "sheets", (len(strips) + 11) // 12)


if __name__ == "__main__":
    main()
