"""Raw collection: TGA DRAC medical-device actions, one Excel export per calendar month, Jul 2012 - Nov 2026.
One browser session, a pause between months, 3-hour cap. Links nothing; computes nothing.

  env -u DISPLAY <impact venv>/bin/python -I code/extract_tga.py   -> data/raw/tga/YYYY-MM.xls*, results/tables/coverage_tga.json
"""
import calendar
import re
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "data" / "raw" / "tga"
OUT.mkdir(parents=True, exist_ok=True)
months = [(y, m) for y in range(2012, 2027) for m in range(1, 13) if (2012, 7) <= (y, m) <= (2026, 11)]
ONE = len(sys.argv) > 1 and sys.argv[1] == "--one"
if ONE:
    months = [(2013, 5)]
log = {"attempted": 0, "ok": 0, "empty": 0, "failed": {}}
T0, CAP = time.time(), 3 * 3600
SET = """([k, v]) => { const e = document.getElementById(k); if (!e) return false; e.value = v;
  e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); return true; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(user_agent="research-lab (single session)", accept_downloads=True)
    pg = ctx.new_page()
    first = True
    for y, m in months:
        tag = f"{y}-{m:02d}"
        if list(OUT.glob(f"{tag}.*")):
            log["attempted"] += 1; log["ok"] += 1
            continue
        if time.time() - T0 > CAP:
            log["failed"][tag] = "time cap"; continue
        log["attempted"] += 1
        try:
            pg.goto("https://apps.tga.gov.au/PROD/DRAC/arn-entry.aspx", timeout=90000)
            btn = pg.locator("input[value='I have read and understand the above']")
            if btn.count() and btn.first.is_visible():
                pg.wait_for_timeout(1500)  # the accept handler is bound after the modal opens; an early click is lost
                btn.first.click(); pg.wait_for_timeout(1000)
            # If the disclaimer modal is still open (early click), close it through the page's own code and record
            # the acceptance the way the page's accept handler does.
            if pg.locator("#fancybox-overlay").is_visible():
                pg.evaluate("""() => { jQuery.fancybox.close(); jQuery.ajax({type: "POST", url: "arn-entry.aspx/AgreedToDisclaimer",
                    data: "{}", contentType: "application/json; charset=utf-8", dataType: "json"}); }""")
                pg.wait_for_selector("#fancybox-overlay", state="hidden", timeout=15000)
            pg.select_option("#cmbProductType", "d"); pg.wait_for_timeout(800)
            last = calendar.monthrange(y, m)[1]
            # The server reads the year text box and the month/day SELECTs (month values 0-11). The page rebuilds the
            # month options on the year box's keyup and the day options on month change, so: year + keyup, then the
            # selects. The first version set only the hidden *-text inputs, and month and day stayed at their
            # defaults (see SCOPING.md).
            for side, d in (("start", 1), ("end", last)):
                pg.evaluate("""([k, v]) => { const e = document.getElementById(k); e.value = v;
                    e.dispatchEvent(new KeyboardEvent('keyup', {bubbles: true})); }""", [f"{side}-year", str(y)])
                pg.wait_for_timeout(500)
                pg.select_option(f"#{side}-month", str(m - 1)); pg.wait_for_timeout(400)
                pg.select_option(f"#{side}-day", str(d)); pg.wait_for_timeout(200)
            got = pg.evaluate("""() => ['start-year','start-month','start-day','end-year','end-month','end-day']
                                 .map(k => document.getElementById(k).value)""")
            assert got == [str(y), str(m - 1), "1", str(y), str(m - 1), str(last)], got
            with pg.expect_navigation(timeout=180000):
                pg.locator("input[type=submit][value='Search']").click()
            pg.wait_for_load_state("networkidle")
            link = pg.locator("#excel-print-list")
            if not link.count():
                (OUT / f"{tag}.empty").write_text(pg.content()[:20000]); log["empty"] += 1
                continue
            with pg.expect_download(timeout=180000) as dl:
                link.click()
            d = dl.value
            suffix = Path(d.suggested_filename).suffix or ".xls"
            d.save_as(OUT / f"{tag}{suffix}")
            log["ok"] += 1
            if ONE:
                break
        except Exception as e:  # noqa: BLE001
            log["failed"][tag] = f"{type(e).__name__}: {str(e)[:120]}"
        time.sleep(3)
    b.close()
(RUN / "results" / "tables" / "coverage_tga.json").write_text(json.dumps(log, indent=1))
print(json.dumps({k: (v if k != "failed" else len(v)) for k, v in log.items()}))
