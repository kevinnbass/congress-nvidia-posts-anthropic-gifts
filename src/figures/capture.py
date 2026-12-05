"""Chromium capture for the X member cards. Run with Playwright and Chromium installed.

One browser for every page. argv[1] is a JSON file: a list of
{"html": path, "png": path, "width": css px, "height": css px or null, "scale": device scale factor}.
A null height means: measure the page and capture all of it. A set height means: the page must fit.
A page wider than its width, or taller than a set height, stops the run.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main(argv: list[str]) -> int:
    manifest = Path(argv[0]).resolve()
    jobs = json.loads(manifest.read_text(encoding="utf-8"))
    out = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for job in jobs:
            width, height, scale = int(job["width"]), job.get("height"), float(job.get("scale", 3))
            page = browser.new_page(viewport={"width": width, "height": int(height or 900)}, device_scale_factor=scale)
            page.goto((manifest.parent / job["html"]).resolve().as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            m = page.evaluate(
                "({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight,"
                " bh: Math.ceil(document.body.getBoundingClientRect().height)})"
            )
            if m["w"] > width:
                raise RuntimeError(f"{job['html']}: sideways overflow {m} width={width}")
            if height:
                if m["h"] > int(height) and os.environ.get("X_OVERFLOW_LIST"):
                    # measuring pass: record the card that does not fit and go on, so one run finds every such card (the strict run still fails)
                    with open(os.environ["X_OVERFLOW_LIST"], "a", encoding="utf-8") as f:
                        f.write(f"{job['html']}\t{m['h']}\t{height}\n")
                    final_h = int(m["h"])
                elif m["h"] > int(height):
                    raise RuntimeError(f"{job['html']}: content {m} taller than fixed height {height}")
                else:
                    final_h = int(height)
            else:
                final_h = int(m["bh"])
            page.set_viewport_size({"width": width, "height": final_h})
            page.screenshot(path=str(manifest.parent / job["png"]), clip={"x": 0, "y": 0, "width": width, "height": final_h})
            page.close()
            out.append({"png": job["png"], "css_w": width, "css_h": final_h, "px_w": round(width * scale), "px_h": round(final_h * scale)})
        browser.close()
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
