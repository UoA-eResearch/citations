"""Parse the issued ICU three-month rainfall outlook tables from the frozen archive, and census the formats.

  python3 -I code/parse_outlooks.py            -> data/outlooks_parsed.csv, results/tables/format_census.json,
                                                 data/image_tables.csv (PDF pages whose table is an image)

Reads only data/archive (forecasts). No precipitation (truth) data are read, and the archive's forecast-validation,
monthly-climate and water-watch pages (observed rainfall) are skipped by name and never opened.
Formats:
  html      a <table> whose header names "Rainfall outlook", rows "group | 20:30:50 (Above) | confidence"
  pdf_text  pdftotext -layout finds "Rainfall outlook table" and rows "group  below normal above  OUTLOOK  CONF"
  pdf_image the heading is text but the rows are not (table embedded as an image) -> transcription queue
  none      no island-group tercile table found (e.g. the 2025-26 map-only bulletin)
Probabilities are kept as printed (below:normal:above). Rows whose three numbers do not sum to 100 are kept and
flagged (sum_ok = 0); the plan decides how they are scored.
"""
import csv
import html
import json
import re
import subprocess
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
ARC = RUN / "data" / "archive"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import ALIASES, key  # noqa: E402
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
MON3 = {m[:3]: i + 1 for i, m in enumerate(MONTHS)}
LIG = {"K": "ti", "4": "ti", "ﬁ": "fi", "ﬂ": "fl", "`": "tt"}
TRIPLE = re.compile(r"(\d{1,2})\s*:\s*(\d{1,2})\s*:\s*(\d{1,2})")
CONF = r"(?:Very\s+)?(?:Low|Moderate|High|Mod)(?:\s*[-–]\s*(?:Low|Moderate|High|Mod))?|Hi\s*gh"
LABELS = r"(?:ABOVE|BELOW|NEAR\s+NORMAL|NORMAL|CLIMATOLOGY|AVG\s*[-–]\s*ABOVE|AVG\s*[-–]\s*BELOW|NEAR\s+OR\s+ABOVE|NEAR\s+OR\s+BELOW|[A-Z][A-Z \-–/]+?)"
PDF_ROW = re.compile(r"^\s*(?P<name>[A-Za-z][^\d]*?)\s{2,}(?P<b>\d{1,3})\s+(?P<n>\d{1,3})\s+(?P<a>\d{1,3})\s+"
                     r"(?P<label>[A-Za-z][A-Za-z \-–/]*?)(?:\s{2,}(?P<conf>[A-Za-z][A-Za-z \-–]*?))?\s*$")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def fix_lig(name):
    # pdftotext renders the "ti" ligature as K or 4 inside words (KiribaK, es4mates)
    name = re.sub(r"(?<=[a-z])K(?=[a-z]|\b)", "ti", name)
    name = re.sub(r"(?<=[a-z])4(?=[a-z])", "ti", name)
    return name.replace("ﬁ", "fi").replace("ﬂ", "fl")


def issue_meta():
    meta = {}
    for u in (RUN / "data" / "raw" / "issue_urls.txt").read_text().split():
        m = re.search(r"island-climate-update-(\d+)-([a-z]+)-(\d{4})", u)
        if m and m.group(2) in MONTHS:
            meta[int(m.group(1))] = (int(m.group(3)), MONTHS.index(m.group(2)) + 1)
    return meta


def season_from_text(t):
    m = re.search(r"(?:outlook|forecast)[^.\n]{0,40}?\bfor\s+([A-Z][a-z]+)\s*(?:\d{4})?\s*(?:–|-|to)\s*([A-Z][a-z]+)\s+(\d{4})", t)
    if m and m.group(1)[:3].lower() in MON3 and m.group(2)[:3].lower() in MON3:
        return MON3[m.group(1)[:3].lower()], MON3[m.group(2)[:3].lower()], int(m.group(3))
    return None


def model_note(text):
    """1 if the page says the probabilities are derived from (the averages of) several global climate models."""
    t = re.sub(r"\s+", " ", fix_lig(text)).lower()
    return int(bool(re.search(r"derived from (the )?(averages? of )?(several|a number of|multiple) (global )?climate models", t)))


def parse_html(fp):
    s = fp.read_text(encoding="utf-8", errors="replace")
    rows = []
    for t in re.findall(r"<table.*?</table>", s, flags=re.S):
        trs = re.findall(r"<tr.*?</tr>", t, flags=re.S)
        if not trs:
            continue
        head = clean(trs[0]).lower()
        if "rainfall" not in head or "sst" in head:
            continue
        for tr in trs[1:]:
            cells = [clean(c) for c in re.findall(r"<t[dh].*?</t[dh]>", tr, flags=re.S)]
            if len(cells) < 2:
                continue
            m = TRIPLE.search(cells[1])
            if not m:
                rows.append(dict(group_raw=cells[0], b="", n="", a="", label=cells[1], conf=cells[2] if len(cells) > 2 else "", note="no triple"))
                continue
            lab = re.search(r"\(([^)]*)\)", cells[1])
            rows.append(dict(group_raw=cells[0], b=m.group(1), n=m.group(2), a=m.group(3),
                             label=lab.group(1) if lab else "", conf=cells[2] if len(cells) > 2 else "", note=""))
    text = clean(re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S))
    return rows, season_from_text(text), model_note(text)


def parse_pdf(fp):
    try:
        txt = subprocess.run(["pdftotext", "-layout", str(fp), "-"], capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None, None, None, 0
    pages = txt.split("\f")
    for pi, pg in enumerate(pages, start=1):
        i = pg.lower().find("rainfall outlook table")
        if i < 0:
            continue
        rows, last = [], None
        for line in pg[i:].splitlines()[1:]:
            if line.strip().lower().startswith("note"):
                break
            m = PDF_ROW.match(line)
            if m:
                last = dict(group_raw=fix_lig(m.group("name").strip()), b=m.group("b"), n=m.group("n"), a=m.group("a"),
                            label=m.group("label").strip(), conf=(m.group("conf") or "").strip(), note="")
                rows.append(last)
            elif last is not None and re.fullmatch(r"\s*\([A-Za-z &]+\)\s*", line):  # wrapped "(Northern)"
                last["group_raw"] += " " + line.strip()
        return rows, season_from_text(pg[max(0, i - 50): i + 200]) or season_from_text(txt), pi, model_note(txt)
    return [], season_from_text(txt), None, model_note(txt)


TRIPLE_ROW = re.compile(r"(?P<name>[A-Z][A-Za-z&'’().,/ \-]*?[A-Za-z)])\s*?(?:\s{2,}|(?<=\))\s|\s)(?P<b>\d{1,2})\s*:\s*(?P<n>\d{1,2})\s*:\s*(?P<a>\d{1,2})"
                        r"\s*(?:\((?P<label>[^)]*)\))?(?P<rest>.*)$")
CONF_RE = re.compile(r"^\s*((?:Very\s+)?(?:Low|Moderate|High|Mod)(?:\s*[-–]\s*(?:to\s+)?(?:Low|Moderate|High|high|low|moderate))?|Moderate\s*[-–]\s*high)", re.I)


def parse_pdf_triple(fp):
    """2001-2016 PDFs: 'Island Group | Rainfall Outlook | Confidence' with '20:30:50 (Above)' cells, sometimes
    beside an SST table on the same lines, sometimes to the right of prose. Returns (rows, season, page, note)."""
    try:
        txt = subprocess.run(["pdftotext", "-layout", str(fp), "-"], capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None, None, None, 0
    note = model_note(txt)
    season = season_from_text(txt)
    m = re.search(r"(?:rainfall|rainfall and SST)\s+outlook:\s*([A-Z][a-z]+)\s*(?:\d{4})?\s*(?:–|-|to)\s*([A-Z][a-z]+)\s+(\d{4})", txt, re.I)
    if m and m.group(1)[:3].lower() in MON3 and m.group(2)[:3].lower() in MON3:
        season = (MON3[m.group(1)[:3].lower()], MON3[m.group(2)[:3].lower()], int(m.group(3)))
    for pi, pg in enumerate(txt.split("\f"), start=1):
        lines = pg.splitlines()
        for h, line in enumerate(lines):
            low = line.lower()
            if "island group" not in low:
                continue
            # the header may be one line, or stacked over up to four lines (issue 55)
            hdr = [x.lower() for x in lines[h:h + 5]]
            if "rainfall" in low and "outlook" in low:
                hx = low
            else:
                cand = [x for x in hdr[1:] if "rainfall outlook" in x and not TRIPLE.search(x)]
                if not cand:
                    continue
                hx = cand[0]
            rx = hx.find("rainfall")
            sx = hx.find("sst") if "sst" in hx else (hx.find("sea surface") if "sea surface" in hx else -1)
            limit = (rx + sx) / 2 if sx > rx else 10 ** 6
            gx = low.find("island group")
            rows, last, misses, pending = [], None, 0, ""
            for ln in lines[h + 1:h + 60]:
                lw = ln.lower()
                tw = lw[max(0, gx - 2):] if gx >= 0 else lw  # the table's own columns, not prose to its left
                if rows and (("island group" in tw) or re.search(r"\b(sst|sea surface)\b.*outlook", tw) and not TRIPLE.search(ln)):
                    break
                cands = []
                for mm in re.finditer(r"(\d{1,2})\s*:\s*(\d{1,2})\s*:\s*(\d{1,2})", ln):
                    if re.search(r"e\.g\.?,?\s*$", ln[max(0, mm.start() - 8):mm.start()]):
                        continue  # the note's "(e.g., 20:30:50)" example, not a row
                    if mm.start() < limit and (gx < 0 or mm.start() > gx):
                        cands.append(mm)
                if not cands and (tw.strip().startswith("note") or lw.strip().startswith("note:")):
                    break
                if not cands:
                    seg = ln[max(0, gx - 2):max(gx + 40, 0)].strip() if gx >= 0 else ""
                    hdr_words = ("rainfall", "outlook", "confidence", "island group", "sst")
                    if not pending and seg and len(seg) >= 3 and re.fullmatch(r"[A-Z][A-Za-z&'’().,/ \-]+", seg) \
                            and not any(w.startswith(seg.lower()[:3]) or w in seg.lower() for w in hdr_words):
                        pending = seg
                    if rows:
                        misses += 1
                        if re.fullmatch(r"\s*\([A-Za-z &]+\)\s*", ln) and last is not None:
                            last["group_raw"] += " " + ln.strip()
                        if misses > 8:  # prose beside the table can span gaps between rows (issue 54)
                            break
                    continue
                misses = 0
                mm = min(cands, key=lambda c: abs(c.start() - rx))
                left = ln[:mm.start()].rstrip()
                parts = re.split(r"\s{2,}", left.strip())
                name = parts[-1] if parts else ""
                if gx >= 0 and len(left) < gx - 2:  # nothing in the island-group column: use the pending name
                    name = pending
                pending = ""
                after = ln[mm.end():]
                lab = re.match(r"\s*\(([^)]*)\)", after)
                label = lab.group(1).strip() if lab else ""
                after2 = after[lab.end():] if lab else after
                cm = CONF_RE.match(after2)
                conf = cm.group(1).strip() if cm else ""
                if not re.match(r"[A-Za-z]", name):
                    continue
                last = dict(group_raw=fix_lig(name.strip()), b=mm.group(1), n=mm.group(2), a=mm.group(3),
                            label=label, conf=conf, note="")
                rows.append(last)
            if len(rows) >= 10:
                return rows, season, pi, note
    return [], season, None, note


def vector_table_page(fp):
    """Page with the 'Tropical rainfall (and SST) outlook:' heading whose table has no extractable text (issues
    177-178 draw the table as vector shapes). Only used when no text or image table was found in the file."""
    try:
        txt = subprocess.run(["pdftotext", "-layout", str(fp), "-"], capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None
    for pi, pg in enumerate(txt.split("\f"), start=1):
        rows = [m for m in TRIPLE.finditer(pg) if not re.search(r"e\.g\.?,?\s*$", pg[max(0, m.start() - 8):m.start()])]
        if re.search(r"tropical rainfall (and SST )?outlook:", pg, re.I) and "island group" not in pg.lower() \
                and not rows:
            return pi
    return None


def main():
    meta = issue_meta()
    out, census, image_q = [], {}, []
    for d in sorted((p for p in ARC.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name)):
        issue = int(d.name)
        fmt, rows, season, src, page, note = "none", [], None, "", None, 0
        # Outlook pages first; forecast-validation pages (NIWA's own scoring of past outlooks against observed
        # rainfall, i.e. truth-like information) and monthly-climate pages are never opened.
        htmls = [fp for fp in d.glob("*.html") if not re.search(r"validation|monthly-climate|water-watch", fp.name)]
        htmls.sort(key=lambda fp: (0 if "outlook" in fp.name else 1, fp.name))
        for fp in htmls:
            r, s, nt = parse_html(fp)
            if r and sum(1 for x in r if x["b"]) < 0.5 * len(r):
                r = []  # not a probability table
            if r:
                fmt, rows, season, src, note = "html", r, s, fp.name, nt
                break
            season = season or s
        if fmt == "none":
            for fp in sorted(d.glob("*.pdf")):
                r, s, pg, nt = parse_pdf(fp)
                if r is None:
                    continue
                if r:
                    fmt, rows, season, src, page, note = "pdf_text", r, s, fp.name, pg, nt
                    break
                r3, s3, pg3, nt3 = parse_pdf_triple(fp)
                if r3:
                    fmt, rows, season, src, page, note = "pdf_triple", r3, s3, fp.name, pg3, nt3
                    break
                if pg is not None:
                    fmt, season, src, page, note = "pdf_image", s, fp.name, pg, nt
                    image_q.append(dict(issue=issue, file=fp.name, page=pg, role="transcribe", reason="image"))
                    break
                vp = vector_table_page(fp)
                if vp is not None:
                    fmt, season, src, page, note = "pdf_image", s3, fp.name, vp, nt3
                    image_q.append(dict(issue=issue, file=fp.name, page=vp, role="transcribe",
                                        reason="table drawn as vector shapes (no text)"))
                    break
        # A text parse is accepted only if every parsed name maps to a known group; otherwise the whole issue is
        # transcribed from the page image like the image-only tables (plan section 2).
        reason = ""
        if fmt in ("pdf_triple", "pdf_text") and any(ALIASES.get(key(r["group_raw"])) is None for r in rows):
            reason = "layout: unmapped names " + "; ".join(sorted({r["group_raw"] for r in rows
                                                                  if ALIASES.get(key(r["group_raw"])) is None}))[:200]
            image_q.append(dict(issue=issue, file=src, page=page, role="transcribe", reason=reason))
            fmt, rows = "pdf_image", []
        elif fmt in ("pdf_triple", "pdf_text"):
            image_q.append(dict(issue=issue, file=src, page=page, role="crosscheck", reason=""))
        y, mth = meta.get(issue, (None, None))
        census[issue] = dict(reason=reason, year=y, month=mth, format=fmt, rows=len(rows), source=src, page=page,
                             season=list(season) if season else None, model_note=note)
        for r in rows:
            vals = [r["b"], r["n"], r["a"]]
            ok = int(all(v.isdigit() for v in vals) and sum(int(v) for v in vals) == 100)
            out.append(dict(issue=issue, year=y, month=mth, fmt=fmt, source=src,
                            season_start=season[0] if season else "", season_end=season[1] if season else "",
                            season_year=season[2] if season else "", sum_ok=ok, model_note=note, **r))
    (RUN / "data").mkdir(exist_ok=True)
    with (RUN / "data" / "outlooks_parsed.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["issue"])
        w.writeheader()
        w.writerows(out)
    with (RUN / "data" / "image_tables.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "file", "page", "role", "reason"])
        w.writeheader()
        w.writerows(image_q)
    summ = {}
    for v in census.values():
        summ[v["format"]] = summ.get(v["format"], 0) + 1
    (RUN / "results" / "tables").mkdir(parents=True, exist_ok=True)
    (RUN / "results" / "tables" / "format_census.json").write_text(json.dumps(dict(summary=summ, issues=census), indent=1))
    print(summ, "rows", len(out), "image tables", len(image_q))


if __name__ == "__main__":
    main()
