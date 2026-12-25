"""Render cover.html, the Devpost thumbnail, to a 2400x1600 PNG. Needs `pip install playwright` and the web app's node_modules."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=2)
    page.goto(Path(__file__).with_name("cover.html").resolve().as_uri())
    page.evaluate("document.fonts.ready")
    page.screenshot(path=sys.argv[1])
    browser.close()
