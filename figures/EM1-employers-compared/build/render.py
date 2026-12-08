#!/usr/bin/env python3
"""Renders each HTML page of a folder to a PNG beside it (1500 by 1500 css px at scale 2: 3000 by 3000 px) with Google Chrome through
Playwright, offline. Stops on a page whose embedded fonts did not load. Prints, per page, what overflows: the page past 1500 px,
any text box wider than its parent's right edge or the page, any plot label past the page's right padding.
Arguments: 1 the folder; 2 the browser program. Refuses to overwrite a PNG."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

D, CHROME = Path(sys.argv[1]), sys.argv[2]
JS = """async () => {
  const ws=[400,700,800];
  await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Chart Inter"'))); await document.fonts.ready;
  const fonts = getComputedStyle(document.body).fontFamily === '"Chart Inter"' && ws.every(w=>document.fonts.check(w+' 24px "Chart Inter"'));
  const bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > 1500) bad.push('page height ' + wrap.scrollHeight);
  const foot = document.querySelector('footer').getBoundingClientRect();
  if (foot.bottom > 1500 - 20) bad.push('footer bottom ' + foot.bottom.toFixed(0));
  for (const el of document.querySelectorAll('.val,.num,.name,.li,.who,.amt,.cols div,.legend span,h1,.sub,.cell')) {
    const r = el.getBoundingClientRect();
    if (r.right > 1500 - 50) bad.push('right edge ' + r.right.toFixed(0) + ': ' + el.textContent.slice(0, 40));
    if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).whiteSpace === 'nowrap' && !el.classList.contains('val')) bad.push('clipped: ' + el.textContent.slice(0, 40));
  }
  for (const row of document.querySelectorAll('.row')) {
    const kids = [...row.children].map(k => k.getBoundingClientRect());
    for (let i = 0; i + 1 < kids.length; i++) {
      const vals = [...row.children[i].querySelectorAll('.val')];
      for (const v of vals) { const r = v.getBoundingClientRect(); if (r.right > kids[i + 1].left - 4) bad.push('label into next column: ' + v.textContent.slice(0, 40)); }
    }
    const nm = row.querySelector('.name');
    if (nm && nm.scrollHeight > row.clientHeight + 1) bad.push('name taller than row: ' + nm.textContent.slice(0, 40));
  }
  const chart = document.querySelector('.chart').getBoundingClientRect();
  const rowsEl = document.querySelector('.rows');
  const rowH = rowsEl ? rowsEl.children[0].getBoundingClientRect().height : 0;
  return {fonts, bad, chartH: chart.height, rowH, footTop: foot.top};
}"""
bad_any = False
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--disable-crash-reporter"])
    print("browser", b.version)
    for page in sorted(D.glob("*.html")):
        png = page.with_suffix(".png")
        if png.exists():
            sys.exit(f"exists: {png}")
        ctx = b.new_context(viewport={"width": 1500, "height": 1500}, device_scale_factor=2, offline=True)
        pg = ctx.new_page()
        pg.route("**/*", lambda route: route.abort() if not route.request.url.startswith("data:") else route.continue_())
        pg.set_content(page.read_text(encoding="utf-8"))
        res = pg.evaluate(JS)
        if not res["fonts"]:
            sys.exit(f"{page.name}: the embedded fonts were not loaded")
        with open(png, "xb") as fh:
            fh.write(pg.screenshot(animations="disabled"))
        ctx.close()
        print(f"{page.name}: chart {res['chartH']:.0f}px rows {res['rowH']:.0f}px foot top {res['footTop']:.0f} | {'OK' if not res['bad'] else 'LAYOUT: ' + '; '.join(res['bad'][:8])}")
        bad_any = bad_any or bool(res["bad"])
    b.close()
sys.exit(1 if bad_any else 0)
