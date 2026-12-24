#!/usr/bin/env python3
"""build/calendar.html -> the-days-of-the-tv-ads.png and build/twelve.html -> the-12-tv-ads-and-the-60-days.png (needs Playwright with Chromium; Inter and Newsreader as woff2 in FONTS, else Arial and Georgia).   python3 build/photo.py [FONTS]"""
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else ''
with sync_playwright() as p:
    b = p.chromium.launch(); q = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=2)
    for page, png in (('calendar.html', 'the-days-of-the-tv-ads.png'), ('twelve.html', 'the-12-tv-ads-and-the-60-days.png')):
      q.goto('file://' + os.path.join(HERE, page))
      if F:
        import base64
        q.add_style_tag(content=''.join("@font-face{font-family:%s;src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}" % (n, base64.b64encode(open(os.path.join(F, n.lower() + '.woff2'), 'rb').read()).decode()) for n in ('Inter', 'Newsreader')))
      q.evaluate('document.fonts.ready'); q.wait_for_timeout(400); e = q.locator('#card'); print(e.bounding_box())
      e.screenshot(path=os.path.join(HERE, '..', png))
    b.close()
