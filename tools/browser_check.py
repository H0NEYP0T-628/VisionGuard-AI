"""Run against a local VisionGuard server after installing Playwright and Chromium."""
from pathlib import Path

import ultralytics
from playwright.sync_api import sync_playwright

sample = Path(ultralytics.__file__).parent / "assets" / "bus.jpg"
screens = Path("screenshots")
screens.mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1450, "height": 1000})
    page.set_default_timeout(120000)
    page.goto("http://localhost:8501")
    page.get_by_role("button", name="Open Image Detection").wait_for()
    page.screenshot(path=screens / "home.png", full_page=True)
    page.get_by_role("button", name="Open Image Detection").click()
    page.get_by_role("slider").first.press("ArrowRight")
    page.get_by_role("button", name="Reset settings").click()
    page.locator('input[type="file"]').set_input_files(sample)
    page.get_by_role("button", name="Detect objects").click()
    page.locator(".js-plotly-plot").nth(1).wait_for()
    page.screenshot(path=screens / "detection.png", full_page=True)
    for label, signature in [("Download PNG", b"\\x89PNG"), ("Download CSV", b"category,confidence")]:
        with page.expect_download() as event:
            page.get_by_text(label, exact=True).click()
        data = event.value.path().read_bytes()
        assert data.startswith(signature)
        if label.endswith("CSV"):
            assert b"bus," in data
    browser.close()
