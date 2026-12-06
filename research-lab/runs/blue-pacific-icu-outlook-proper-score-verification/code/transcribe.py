"""Pass A transcription of image-only ICU tables with the lab's multimodal vLLM model (plan section 2).

  venv/bin/python -I code/transcribe.py render            -> data/pages/<issue>.png (200 dpi, table page only)
  venv/bin/python -I code/transcribe.py passA [--limit N] -> data/transcription_A.csv
  venv/bin/python -I code/transcribe.py test <png>        -> prints pass-A rows for one page
  venv/bin/python -I code/transcribe.py crops             -> data/pages_B/<issue>_{top,bottom}.png for pass B (the
                                                             issues with role "transcribe"; two overlapping halves of
                                                             the 200 dpi page, so the table is legible when viewed)

The prompt is fixed here and never changed after the first full pass. Temperature 0. Each page is sent once; a
failed or unparseable reply is recorded with status != ok and is never treated as an empty table.
"""
import base64
import csv
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
PAGES = DATA / "pages"
URL = "http://localhost:8000/v1/chat/completions"
MODEL = "nemotron_3_nano_omni"
CAP_S = 4 * 3600
PROMPT = (
    "This image is a page of the Island Climate Update bulletin. It contains a table of three-month RAINFALL "
    "outlooks for Pacific island groups. Depending on the year, each row gives three tercile probabilities either in "
    "three separate columns headed Below, Normal and Above, or in one cell written like '20:30:50 (Above)', where the "
    "three numbers are the below:normal:above probabilities and the words in brackets are the outlook. Some pages also "
    "have a separate sea surface temperature (SST) outlook table, often beside the rainfall table: ignore it and "
    "transcribe only the rainfall table.\n"
    "Transcribe EVERY row of the rainfall table exactly as printed, top to bottom, one row per line, in this format:\n"
    "ISLAND|BELOW|NORMAL|ABOVE|OUTLOOK|CONFIDENCE\n"
    "ISLAND is the island group name as printed (keep parentheses). BELOW, NORMAL and ABOVE are the three integer "
    "probabilities. OUTLOOK is the outlook words (e.g. Above, Near or above). CONFIDENCE is the confidence column. "
    "Output only the table rows in that format, with no header, no commentary and no markdown. If no rainfall outlook "
    "table is visible, output exactly NO_TABLE."
)


def render():
    PAGES.mkdir(parents=True, exist_ok=True)
    q = list(csv.DictReader(open(DATA / "image_tables.csv")))
    for r in q:
        out = PAGES / f"{r['issue']}.png"
        if out.exists():
            continue
        src = DATA / "archive" / r["issue"] / r["file"]
        if not r["page"]:
            continue
        subprocess.run(["pdftoppm", "-f", r["page"], "-l", r["page"], "-r", "200", "-png", "-singlefile",
                        str(src), str(PAGES / r["issue"])], check=True, timeout=120, stderr=subprocess.DEVNULL)
    print("rendered", len(q))


def crops():
    out = DATA / "pages_B"
    out.mkdir(parents=True, exist_ok=True)
    q = [r for r in csv.DictReader(open(DATA / "image_tables.csv")) if r["role"] == "transcribe" and r["page"]]
    for r in q:
        head = (PAGES / f"{r['issue']}.png").read_bytes()[16:24]
        w, h = int.from_bytes(head[:4], "big"), int.from_bytes(head[4:], "big")
        src = DATA / "archive" / r["issue"] / r["file"]
        for name, y0, y1 in (("top", 0, int(h * 0.58)), ("bottom", int(h * 0.42), h)):
            subprocess.run(["pdftoppm", "-f", r["page"], "-l", r["page"], "-r", "200", "-png", "-singlefile",
                            "-x", "0", "-y", str(y0), "-W", str(w), "-H", str(y1 - y0), str(src),
                            str(out / f"{r['issue']}_{name}")], check=True, timeout=120, stderr=subprocess.DEVNULL)
    print("cropped", len(q))


def ask(png):
    b64 = base64.b64encode(Path(png).read_bytes()).decode()
    body = dict(model=MODEL, temperature=0, max_tokens=16000,
                messages=[dict(role="user", content=[
                    dict(type="image_url", image_url=dict(url=f"data:image/png;base64,{b64}")),
                    dict(type="text", text=PROMPT)])])
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        js = json.loads(r.read())
    ch = js["choices"][0]
    txt = ch["message"].get("content") or ""
    if not txt and ch.get("finish_reason") == "length":
        return "__LENGTH__"
    return txt


def parse(text):
    rows = []
    for line in text.splitlines():
        f = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(f) >= 4 and all(re.fullmatch(r"\d{1,3}", x) for x in f[1:4]):
            rows.append(dict(group_raw=f[0], b=f[1], n=f[2], a=f[3], label=f[4] if len(f) > 4 else "",
                             conf=f[5] if len(f) > 5 else ""))
    return rows


def passA():
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    out = DATA / "transcription_A.csv"
    done = set()
    if out.exists():
        done = {r["issue"] for r in csv.DictReader(open(out))}
    new = not out.exists()
    f = out.open("a", newline="")
    w = csv.DictWriter(f, fieldnames=["issue", "status", "row", "group_raw", "b", "n", "a", "label", "conf"])
    if new:
        w.writeheader()
    t0 = time.time()
    pngs = sorted(PAGES.glob("*.png"), key=lambda p: int(p.stem) if p.stem.isdigit() else 10 ** 9)
    pngs = [p for p in pngs if p.stem.isdigit() and p.stem not in done][:limit]
    for p in pngs:
        if time.time() - t0 > CAP_S:
            print("cap reached", flush=True)
            break
        try:
            txt = ask(p)
            rows = parse(txt)
            status = "ok" if rows else ("no_table" if "NO_TABLE" in txt else
                                        ("length" if txt == "__LENGTH__" else "unparsed"))
        except Exception as e:  # noqa: BLE001
            rows, status = [], f"error:{type(e).__name__}"
        if not rows:
            w.writerow(dict(issue=p.stem, status=status, row=0))
        for i, r in enumerate(rows, 1):
            w.writerow(dict(issue=p.stem, status=status, row=i, **r))
        f.flush()
        print(p.stem, status, len(rows), f"{int(time.time() - t0)}s", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render()
    elif cmd == "crops":
        crops()
    elif cmd == "passA":
        passA()
    elif cmd == "test":
        t = ask(sys.argv[2])
        rows = parse(t)
        print(len(rows))
        for r in rows:
            print(r)
        if not rows:
            print(t[:2000])
