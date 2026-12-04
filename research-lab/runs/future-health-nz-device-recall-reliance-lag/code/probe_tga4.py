"""Probe 4: mirror the extractor's steps for one month and report each control's state."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent="research-lab (single session)")
    pg.goto("https://apps.tga.gov.au/PROD/DRAC/arn-entry.aspx", timeout=90000)
    btn = pg.locator("input[value='I have read and understand the above']")
    print("disclaimer count", btn.count(), "visible", btn.first.is_visible() if btn.count() else None)
    if btn.count() and btn.first.is_visible():
        btn.first.click(); pg.wait_for_timeout(1000)
    pg.select_option("#cmbProductType", "d"); pg.wait_for_timeout(800)
    ws = pg.locator(".year-widget")
    for how in ("click", "focus", "click-after-wait"):
        if how == "click": pg.locator("#start-year").click(force=True)
        if how == "focus": pg.locator("#start-year").focus()
        if how == "click-after-wait": pg.wait_for_timeout(2000); pg.locator("body").click(position={"x": 5, "y": 5}); pg.wait_for_timeout(300); pg.locator("#start-year").click()
        pg.wait_for_timeout(800)
        print(how, "widgets", [ws.nth(i).is_visible() for i in range(ws.count())])
    cells = ws.nth(0).locator("td"); print("cells", cells.count(), cells.all_inner_texts()[:8])
    c = ws.nth(0).locator("td", has_text="2013"); print("2013 cells", c.count(), [c.nth(i).is_visible() for i in range(c.count())])
    b.close()
