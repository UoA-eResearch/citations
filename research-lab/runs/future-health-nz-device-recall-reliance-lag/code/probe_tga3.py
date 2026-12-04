"""Probe 3: visibility of the date controls after the disclaimer and product type; try the year widget."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent="research-lab (single session)")
    pg.goto("https://apps.tga.gov.au/PROD/DRAC/arn-entry.aspx", timeout=60000)
    pg.locator("input[value='I have read and understand the above']").click(); pg.wait_for_timeout(1500)
    pg.select_option("#cmbProductType", "d"); pg.wait_for_timeout(1000)
    for k in ["start-year", "start-month", "start-day", "end-year", "end-month", "end-day"]:
        e = pg.locator(f"#{k}"); print(k, "visible", e.is_visible(), "enabled", e.is_enabled(), "value", e.input_value())
    pg.locator("#start-year").click(force=True); pg.wait_for_timeout(500)
    w = pg.locator(".year-widget").first; print("widget visible", w.is_visible())
    cell = pg.locator(".year-widget td", has_text="2013").first; print("2013 cell visible", cell.is_visible())
    if cell.is_visible():
        cell.click(); pg.wait_for_timeout(500)
    print("after widget:", [pg.locator(f"#{k}").input_value() for k in ["start-year", "start-month", "start-day"]])
    print("month options:", pg.locator("#start-month option").all_inner_texts()[:3], "visible", pg.locator("#start-month").is_visible())
    b.close()
