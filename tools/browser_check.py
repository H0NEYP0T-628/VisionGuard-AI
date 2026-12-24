"""Run against a local VisionGuard server with Playwright and Chromium."""
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

screens = Path("screenshots")
screens.mkdir(exist_ok=True)
expect.set_options(timeout=60000)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("VISIONGUARD_CHROMIUM"))
    page = browser.new_page(viewport={"width": 1450, "height": 1050})
    page.set_default_timeout(60000)

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def check(name):
        height = {"image": 1950, "analytics": 1200, "video": 2800}.get(name, 1050)
        page.set_viewport_size({"width": 1450, "height": height})
        page.wait_for_timeout(900)
        errors = page.locator('[data-testid="stException"],[data-testid="stAlertContainer"]')
        assert not errors.count(), errors.all_text_contents()
        page.screenshot(path=screens / (name + ".png"), full_page=True)
        print(name, "OK", flush=True)

    def navigate(name):
        page.get_by_text(name, exact=True).first.click()
        page.get_by_role("heading", name=name, exact=True).wait_for()

    def download(label, signature):
        with page.expect_download() as event:
            page.get_by_text(label, exact=True).click()
        data = event.value.path().read_bytes()
        assert data.startswith(signature)
        return data

    def sample(name):
        page.locator('[data-testid="stSelectbox"]').last.click()
        page.get_by_role("option", name=name, exact=True).click()

    try:
        page.goto("http://localhost:8501")
        button("Open Image Detection").wait_for()
        check("home")
        button("Open Image Detection").click()
        slider = page.get_by_role("slider").first
        slider.press("ArrowRight")
        expect(slider).to_have_attribute("aria-valuenow", "0.4")
        button("Reset settings").click()
        expect(slider).to_have_attribute("aria-valuenow", "0.35")
        page.locator('input[type="file"]').set_input_files("samples/animals.jpg")
        button("Detect objects").click()
        page.locator(".js-plotly-plot").nth(1).wait_for()
        expect(page.locator(".results tbody tr")).to_have_count(2)
        check("image")
        download("Download PNG", bytes.fromhex("89504e47"))
        assert download("Download CSV", b"category,confidence").count(b"dog,") == 2
        page.get_by_text("Try Sample Image", exact=True).click()
        sample("Office equipment")
        button("Detect objects").click()
        # Streamlit can briefly show old and new results during a rerun.
        # A list assertion retries until exactly one matching panel remains.
        results = page.locator(".results")
        expect(results).to_have_text([re.compile("laptop")])
        navigate("Analytics")
        expect(results).to_have_text([re.compile("laptop")])
        check("analytics")
        navigate("Video Detection")
        page.get_by_text("Try Sample Video", exact=True).click()
        button("Process video").click()
        page.get_by_text("Final frame (25)", exact=False).wait_for()
        assert download("Download MP4", b"")[4:8] == b"ftyp"
        check("video")
        navigate("Live Webcam")
        button("Start").wait_for()
        check("webcam")
        if os.getenv("VISIONGUARD_CAMERA"):
            button("Start").click()
            page.get_by_text("FPS", exact=False).first.wait_for()
            page.get_by_test_id("stMainBlockContainer").get_by_role(
                "button", name="Stop", exact=True).click()
            expect(button("Start")).to_be_enabled()
        navigate("About Project")
        check("about")
    except Exception:
        print(ascii(page.locator("body").inner_text()[-1200:]))
        raise
    finally:
        browser.close()
