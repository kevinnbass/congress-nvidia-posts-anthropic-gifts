"""Renders the crops of card 4 from the saved original pages in record/originals/, as served by the publishers, in Chrome with the network off
(the pages' own style sheets inside the file apply; linked style sheets and images of the FEC page are not fetched). Nothing is retyped: each crop is
a screenshot of a rectangle of the page, found by the text it must hold, and each highlight is a rectangle of the lines it covers, measured in the page.
Writes into a new folder: crops/<id>.png and crops/crops.tsv (the original file and its sha256, the rectangle in page pixels, the scale of the render,
the smallest font in the rectangle, the png's sha256, the highlights in page pixels from the crop's top left corner).
Usage: python3 -I -B build/crops.py --out <new folder> [--chrome <path>]. Refuses a folder that exists; removes nothing."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import runpy
read_pages = runpy.run_path(str(Path(__file__).with_name('source_pages.py')))['read_pages']

E = Path(__file__).resolve().parent.parent
# id, original, the text of the first line, the text of the last line, the texts to highlight (each: text, which occurrence), render scale, pad
SPECS = [
    ('form1_officers', 'record/originals/fec_form1_1957481.html', ('Treasurer:', 0), ('Title: Assistant Treasurer', 0),
     [('Allison Rossi', 1), ('Jared Powell', 0), ('Title: Assistant Treasurer', 0)], 4.34),
    ('lda_registrant', 'record/originals/lda_report_2026q1_print.html', ('1. Registrant Name', 0), ('Anthropic', 0), [('Anthropic', 0)], 6.0),
    ('lda_period', 'record/originals/lda_report_2026q1_print.html', ('8. Year', 0), ('Q1 (1/1 - 3/31)', 0), [('Q1 (1/1 - 3/31)', 0)], 6.0),
    ('lda_lobbyists', 'record/originals/lda_report_2026q1_print.html', ('First Name', 0), ('Powell', 0),
     [('Jared', 0), ('Powell', 0)], 5.8),
]
# for the lines of a crop: the right edge is the widest of the lines between the first and the last, cut at RIGHT when given
RIGHT = {'lda_registrant': 118, 'lda_lobbyists': 292, 'form1_officers': None, 'lda_period': None}
FROM_FIRST = {'lda_period'}   # these start at the left edge of the first text, not at the page's

JS = r"""([first, last, marks, right, fromFirst]) => {
  const W = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nodes = []; while (W.nextNode()) nodes.push(W.currentNode);
  function rect(text, nth) {
    let k = 0;
    for (const n of nodes) {
      let i = n.textContent.indexOf(text);
      while (i >= 0) {
        if (k === nth) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + text.length);
          const q = r.getBoundingClientRect(); return {x0: q.left + scrollX, y0: q.top + scrollY, x1: q.right + scrollX, y1: q.bottom + scrollY}; }
        k++; i = n.textContent.indexOf(text, i + 1);
      }
    }
    return null;
  }
  const a = rect(...first), b = rect(...last);
  if (!a || !b) return {error: 'not found ' + JSON.stringify([first, last])};
  const y0 = Math.floor(a.y0) - 4, y1 = Math.ceil(b.y1) + 2;
  let x1 = 0, fmin = 1e9;
  for (const n of nodes) {
    if (!n.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) {
      const top = q.top + scrollY, bot = q.bottom + scrollY;
      if (top >= y0 - 1 && bot <= y1 + 1 && q.width > 0) { x1 = Math.max(x1, q.right + scrollX); fmin = Math.min(fmin, parseFloat(getComputedStyle(n.parentElement).fontSize)); }
    }
  }
  if (right) x1 = right;
  const x0 = fromFirst ? Math.floor(a.x0) - 6 : 0;
  if (fromFirst) x1 = Math.max(b.x1 + 26, a.x1);
  const hs = marks.map(([t, nth]) => { const q = rect(t, nth); return q && [q.x0 - 3 - x0, q.y0 - 2 - y0, q.x1 - q.x0 + 6, q.y1 - q.y0 + 4]; });
  return {clip: [x0, y0, Math.ceil(x1) + 8 - x0, y1 - y0], font: fmin, highlights: hs};
}"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'crops: {out} exists')
    (out / 'crops').mkdir(parents=True)
    original = out / 'record/originals'
    original.mkdir(parents=True)
    for name, data in read_pages().items():
        (original / name).write_bytes(data)
    from playwright.sync_api import sync_playwright
    rows = ['crop\toriginal\toriginal_sha256\tclip_x_y_w_h_page_px\trender_scale\tsmallest_font_page_px\tpng\tpng_sha256\thighlights_x_y_w_h_page_px']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=a.chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        for cid, orig, first, last, marks, scale in SPECS:
            c = b.new_context(viewport={'width': 1000, 'height': 1400}, device_scale_factor=scale, offline=True, java_script_enabled=True)
            p = c.new_page()
            p.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
            p.goto((out / orig).resolve().as_uri())
            m = p.evaluate(JS, [list(first), list(last), [list(x) for x in marks], RIGHT[cid], cid in FROM_FIRST])
            if 'error' in m or any(h is None for h in m['highlights']):
                sys.exit(f'crops: {cid}: {m}')
            x, y, w, h = m['clip']
            png = out / 'crops' / f'{cid}.png'
            p.screenshot(path=str(png), clip={'x': x, 'y': y, 'width': w, 'height': h}, full_page=True)
            hs = ';'.join(','.join(f'{v:.1f}' for v in q) for q in m['highlights'])
            rows.append(f'{cid}\t{orig}\t{sha(out / orig)}\t{x},{y},{w},{h}\t{scale}\t{m["font"]:g}\tcrops/{cid}.png\t{sha(png)}\t{hs}')
            c.close()
        b.close()
    (out / 'crops' / 'crops.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(f'crops: {len(SPECS)} crops rendered from {len({s[1] for s in SPECS})} saved originals')
    return 0


if __name__ == '__main__':
    sys.exit(main())
