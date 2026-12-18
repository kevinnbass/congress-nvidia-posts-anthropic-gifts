"""Pictures from the six pages: python3 -I -B build/capture.py <folder with hearing-1..6.html>  (needs Python playwright and its Chromium;
fonts as build/config.json's style file names them). Writes hearing-1..6.png beside the pages; width 430 css px, scale 3, full height."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

d = Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for i in range(1, 7):
        p = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=3)
        p.goto((d / f"hearing-{i}.html").as_uri(), wait_until="networkidle")
        p.evaluate("document.fonts.ready")
        m = p.evaluate("({w: document.documentElement.scrollWidth, bh: Math.ceil(document.body.getBoundingClientRect().height)})")
        assert m["w"] <= 430, m
        p.set_viewport_size({"width": 430, "height": int(m["bh"])})
        p.screenshot(path=str(d / f"hearing-{i}.png"), clip={"x": 0, "y": 0, "width": 430, "height": int(m["bh"])})
        p.close()
    b.close()
print("pictures: 6")
