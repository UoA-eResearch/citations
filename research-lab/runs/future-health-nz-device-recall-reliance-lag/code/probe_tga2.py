"""Probe 2: Medical Device, one month window, submit; record the report page structure and export controls."""
import sys
from playwright.sync_api import sync_playwright

out = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(user_agent="research-lab (single session)")
    pg.goto("https://apps.tga.gov.au/PROD/DRAC/arn-entry.aspx", timeout=60000)
    pg.locator("input[value='I have read and understand the above']").click()
    pg.wait_for_timeout(1500)
    pg.select_option("#cmbProductType", "d")
    pg.wait_for_timeout(1500)
    for k, v in (("start-day-text", "1"), ("start-month-text", "1"), ("start-year", "2024"),
                 ("end-day-text", "31"), ("end-month-text", "1"), ("end-year", "2024")):
        ok = pg.evaluate("""([k, v]) => { const e = document.getElementById(k); if (!e) return false;
            e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true}));
            return true; }""", [k, v])
        print(k, "set" if ok else "missing")
    with pg.expect_navigation(timeout=120000):
        pg.locator("input[type=submit][value='Search']").click()
    pg.wait_for_load_state("networkidle")
    print("url:", pg.url, "| title:", pg.title())
    x = pg.content()
    open(out, "w").write(x)
    import re
    print("rows:", len(re.findall(r"<tr", x)), "| export:", re.findall(r"(?i)<(?:a|input|button)[^>]*(?:excel|export|csv|download)[^>]*>", x)[:5])
    b.close()
