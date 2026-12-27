"""Smoke-test the static page locally using Playwright."""
from pathlib import Path

from playwright.sync_api import sync_playwright

web = Path(__file__).resolve().parent / "web"
url = (web / "index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390, 1440, 320):
        errors = []
        page = browser.new_page(viewport={"width": width, "height": 880}, offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        print(width, page.inner_text("#count"), errors)
        assert page.locator("article").count() == 142
        assert page.locator("article img").count() == 140
        assert page.locator("article a[href$='.STEP' i]").count() == 140
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        if width == 390:
            page.evaluate("""Promise.all([...document.images].map(i => {
                i.loading = 'eager';
                return i.decode();
            }))""")
            for href in page.locator("a").evaluate_all("a => a.map(x => x.getAttribute('href'))"):
                if not href.startswith(("https:", "#")):
                    assert (web / href.split("#")[0]).is_file(), href
        page.locator("#q").fill("AL6061 髋")
        assert page.locator("article").count() > 0
        page.locator("#reset").click()
        page.locator("#group").select_option(label="3D 打印")
        assert page.locator("article").count() == 37
        page.goto(url+"#held")
        page.wait_for_function("document.querySelectorAll('article').length === 24")
        page.goto(url+"#M000663")
        page.wait_for_selector("article details[open]")
        assert "原 STEP 不可读" in page.inner_text("article")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        page.locator("#reset").click()
        assert page.locator("article").count() == 142
        assert not errors, errors
        page.close()
    browser.close()
