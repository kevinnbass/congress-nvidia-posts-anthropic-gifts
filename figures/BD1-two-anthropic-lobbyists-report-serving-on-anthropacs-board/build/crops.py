"""Renders the four crops of the card from the two saved print views in record/originals/, as served by lda.gov, in Chrome with the network off
(the page's own style sheet applies; its one picture, a seal, is not fetched and lies outside every crop). Nothing is retyped: each crop is a
screenshot of a rectangle of the page, found by the text it must hold; each highlight is a rectangle of a line of the sentence, measured in the page.
The filer crop is taken from the page at the width of a desktop window (1000 pixels); the comments crop from the same page in a narrow window, so
that the page's own style sheet wraps the comment into short lines that can be read on a phone. Neither crop reaches the page's head, which prints the
addresses of the House and Senate offices; the reports print no other address.
Writes into a new folder: crops/<id>.png and crops/crops.tsv (the original and its sha256, the window width, the rectangle in page pixels, the
render scale, the smallest font in the rectangle, the png's sha256, the highlights in page pixels from the crop's top left corner, the page's head
box, and every text that lies in the rectangle).
Usage: python3 -I -B build/crops.py --out <new folder> [--chrome <path>] [--plant address]. Refuses a folder that exists; removes nothing."""
import argparse
import hashlib
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
SENTENCE = 'Filer serves as Board Member for Anthropic PBC Political Action Committee (AnthroPAC).'
DOCS = [('r1', 'record/originals/lda_ld203_powell_4929fffa_print.html'), ('r2', 'record/originals/lda_ld203_peters_d76c79be_print.html')]
# id suffix, window width, first text, last text, texts to highlight, render scale (device pixels per page pixel), right edge and left edge (page px) or None
SPECS = [('filer', 1000, ('Lobbyist Name:', 0), ('Mid-Year (January 1 - June 30)', 0), [], 6.8, 218, 26),
         ('comment', 270, ('Comments', 0), ("LD-203 report.", 0), [(SENTENCE, 0)], 6.6, None, None)]

JS = r"""([first, last, marks, right, left]) => {
  const W = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nodes = []; while (W.nextNode()) nodes.push(W.currentNode);
  function find(text, nth) {
    let k = 0;
    for (const n of nodes) { const i = n.textContent.indexOf(text); if (i >= 0) { if (k === nth) return [n, i]; k++; } }
    return null;
  }
  function rects(text, nth) {
    const f = find(text, nth); if (!f) return null;
    const r = document.createRange(); r.setStart(f[0], f[1]); r.setEnd(f[0], f[1] + text.length);
    return [...r.getClientRects()].filter(q => q.width > 0.5).map(q => ({x0: q.left + scrollX, y0: q.top + scrollY, x1: q.right + scrollX, y1: q.bottom + scrollY}));
  }
  const a = rects(...first), b = rects(...last);
  if (!a || !b) return {error: 'not found ' + JSON.stringify([first, last])};
  const y0 = Math.floor(a[0].y0) - 4, y1 = Math.ceil(b[b.length - 1].y1) + 1;
  const x0 = left === null ? Math.floor(a[0].x0) - 8 : left;
  let x1 = 0, fmin = 1e9; const inside = [];
  for (const n of nodes) {
    if (!n.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) {
      const top = q.top + scrollY, bot = q.bottom + scrollY, l = q.left + scrollX, rr = q.right + scrollX;
      if (bot > y0 && top < y1 && rr > x0 && (right === null || l < right) && q.width > 0) {
        if (right === null || rr <= right) x1 = Math.max(x1, rr);
        fmin = Math.min(fmin, parseFloat(getComputedStyle(n.parentElement).fontSize));
        if (!inside.includes(n.textContent.trim().replace(/\s+/g, ' '))) inside.push(n.textContent.trim().replace(/\s+/g, ' '));
      }
    }
  }
  if (right !== null) x1 = right;
  const hs = [];
  for (const [t, nth] of marks) { const L = rects(t, nth); if (!L) return {error: 'no highlight ' + t}; for (const q of L) hs.push([q.x0 - 3 - x0, q.y0 - 1 - y0, q.x1 - q.x0 + 6, q.y1 - q.y0 + 2]); }
  const h = document.getElementById('congInfo').getBoundingClientRect();
  const w = Math.ceil(x1) + 8 - x0;
  return {clip: [x0, y0, w, y1 - y0], font: fmin, highlights: hs, head: [h.left + scrollX, h.top + scrollY, h.width, h.height], inside: inside};
}"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=['', 'address'], help='address: the first filer crop starts at the head of its page (a test that must be refused)')
    a = ap.parse_args()
    specs = SPECS if a.plant != 'address' else [(SPECS[0][0], SPECS[0][1], ('Clerk of the House', 0)) + SPECS[0][3:]] + SPECS[1:]
    out = Path(a.out)
    if out.exists():
        sys.exit(f'crops: {out} exists')
    (out / 'crops').mkdir(parents=True)
    from playwright.sync_api import sync_playwright
    rows = ['crop\toriginal\toriginal_sha256\twindow_px\tclip_x_y_w_h_page_px\trender_scale\tsmallest_font_page_px\tpng\tpng_sha256\thighlights_x_y_w_h_page_px\thead_x_y_w_h_page_px\ttexts_in_crop']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=a.chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        for doc, orig in DOCS:
            for part, win, first, last, marks, scale, right, left in (specs if doc == 'r1' else SPECS):
                cid = f'{doc}_{part}'
                c = b.new_context(viewport={'width': win, 'height': 1400}, device_scale_factor=scale, offline=True, java_script_enabled=True)
                p = c.new_page()
                p.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
                p.goto((E / orig).resolve().as_uri())
                m = p.evaluate(JS, [list(first), list(last), [list(x) for x in marks], right, left])
                if 'error' in m:
                    sys.exit(f'crops: {cid}: {m}')
                x, y, w, h = m['clip']
                png = out / 'crops' / f'{cid}.png'
                p.screenshot(path=str(png), clip={'x': x, 'y': y, 'width': w, 'height': h}, full_page=True)
                hs = ';'.join(','.join(f'{v:.1f}' for v in q) for q in m['highlights']) or '-'
                rows.append(f'{cid}\t{orig}\t{sha(E / orig)}\t{win}\t{x},{y},{w},{h}\t{scale}\t{m["font"]:g}\tcrops/{cid}.png\t{sha(png)}\t{hs}\t'
                            + ','.join(f'{v:.1f}' for v in m['head']) + '\t' + ' | '.join(m['inside']))
                c.close()
        b.close()
    (out / 'crops' / 'crops.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(f'crops: {len(rows) - 1} crops rendered from {len(DOCS)} saved originals')
    return 0


if __name__ == '__main__':
    sys.exit(main())
