"""Probe the TGA DRAC search UI (one session): accept the disclaimer, record the form fields. No data saved yet."""
import sys
from playwright.sync_api import sync_playwright

out = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(user_agent="research-lab (single session)")
    pg.goto("https://apps.tga.gov.au/PROD/DRAC/arn-entry.aspx", timeout=60000)
    print("title:", pg.title())
    btns = pg.locator("input[type=submit], button")
    print("buttons:", [btns.nth(i).get_attribute("value") or btns.nth(i).inner_text() for i in range(btns.count())][:10])
    for sel in ["input[value*='Accept' i]", "input[value*='agree' i]", "text=Accept", "text=I agree"]:
        if pg.locator(sel).count():
            pg.locator(sel).first.click(); pg.wait_for_load_state("networkidle"); print("clicked", sel); break
    print("url after:", pg.url, "| title:", pg.title())
    for el in pg.locator("select").all():
        name = el.get_attribute("name"); opts = el.locator("option").all_inner_texts()
        print("SELECT", name, opts[:15])
    for el in pg.locator("input").all():
        t = el.get_attribute("type"); n = el.get_attribute("name"); v = el.get_attribute("value")
        if t not in ("hidden",):
            print("INPUT", t, n, v)
    open(out, "w").write(pg.content())
    b.close()
