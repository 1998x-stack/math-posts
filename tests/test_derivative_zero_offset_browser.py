"""Chromium checks for the calculus micro-series at four responsive widths.

Uses local file URLs: no HTTP server, external CDN, or account data required.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parents[1] / "specials" / "derivative-zero-offset"
CHAPTERS = ("01-core.html", "02-product.html", "03-quadratic.html", "04-convex.html")
WIDTHS = (1440, 768, 390, 360)


def test_derivative_chapters_in_chromium():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
        try:
            for name in CHAPTERS:
                for width in WIDTHS:
                    page = browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=1)
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto((BASE/name).as_uri(), wait_until="load")
                    page.locator("[data-dynamic-plot] svg").wait_for(timeout=5000)
                    assert page.locator("h1").count() == 1
                    assert page.locator("[data-dynamic-plot] svg path").count() >= 1
                    assert page.locator("math").count() >= 11
                    geom = page.locator("math").first.evaluate(
                        "(el) => {const r=el.getBoundingClientRect();return [r.width,r.height]}"
                    )
                    assert geom[0] > 0 and geom[1] > 0, (name, width, geom)
                    widths = page.evaluate(
                        "() => [document.documentElement.scrollWidth,window.innerWidth]"
                    )
                    assert widths[0] <= widths[1] + 1, (name, width, widths)
                    before = page.locator("[data-sum]").inner_text()
                    slider = page.locator('[data-explorer] input[type="range"]')
                    slider.focus()
                    slider.press("ArrowRight")
                    after = page.locator("[data-sum]").inner_text()
                    assert before != after, (name, width, before, after)
                    assert not errors, (name, width, errors)
                    page.close()
        finally:
            browser.close()
