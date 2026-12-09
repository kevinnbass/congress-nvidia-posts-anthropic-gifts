"""Draws the card of one row per company from elements.tsv: writes figure.html (the page the picture is rendered from; the fonts
written into it): every text of elements.tsv marked drawn, one row for each company of the card's list (the Frontier Model Forum's
members). With --measure it opens that page in a Chrome browser through Playwright for Python and tests the layout without writing a
picture: every drawn text's font size at the 560-pixel scale (at least 8.5 pixels there, the foot lines included), no text
wider than its column, no two texts overlapping, nothing outside its block or the page, no bill number broken across lines; it writes
layout.tsv (one line per text). A bill number ("H.R. 9925") is set with a no-break space between the chamber's letters and the number.
With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).

Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>]
Writes only new files in --outdir (it refuses a file that exists) and removes nothing. Exit codes: 0 done; 1 a layout test failed;
3 no browser on this host.
"""
import argparse
import os
import re
import struct
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
INK, MUTED, RULE, RED, TINT, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#f8e1d8', '#f7f4ee'


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
SMALL_OK = ()   # no text is excepted from the 8.5-pixel floor at 560 wide, the foot lines included
ROW_PAD = 1      # page pixels above and below each company's row, all six alike (4 until the period line took a second line)
TITLE_FOOT = 10   # page pixels of space under the top line's box, so that its descenders stay clear of the rule under the head row
NUM_LINE_HEIGHT = 1.2   # the line height of any large number drawn (this card draws none larger than its row texts)
MIN_AT_560 = 8.5

LAYOUT = """() => {
  const nearest = x => Math.floor(x + 0.5);   // the nearest whole pixel
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  for (const r of document.querySelectorAll('.row, .rows, .under, .foot')) {
    if (r.scrollHeight > r.clientHeight + 1) bad.push('overflow down: ' + r.textContent.slice(0, 40));
  }
  const els = [...document.querySelectorAll('[data-el]')];
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    out.push([e.dataset.el, fs, nearest(r.left), nearest(r.top), nearest(r.width), nearest(r.height), nearest(col.width),
              e.scrollWidth, e.clientWidth, nearest(r.height / lh)]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (r.bottom > 1478 + 0.5) bad.push('in the bottom margin (below 1478 px): ' + e.dataset.el);
  }
  // no web address broken across two lines
  for (const sp of document.querySelectorAll('.addr')) {
    const tops = new Set([...sp.getClientRects()].map(q => nearest(q.top)));
    if (tops.size > 1) bad.push('a web address broken across lines: ' + sp.closest('[data-el]').dataset.el);
  }
  for (const e of els) {
    if (!/github\\.com\\//.test(e.textContent)) continue;
    const r = document.createRange(), tn = [...e.childNodes].flatMap(n => n.nodeType === 3 ? [n] : [...n.childNodes]).find(n => n.nodeType === 3 && n.textContent.includes('github.com/'));
    if (!tn) continue;
    r.setStart(tn, tn.textContent.indexOf('github.com/')); r.setEnd(tn, tn.textContent.length);
    if (new Set([...r.getClientRects()].map(q => nearest(q.top))).size > 1) bad.push('a web address broken across lines: ' + e.dataset.el);
  }
  // no bill number broken across lines: each bill number in a text ("H.R. 9925", "H.R.9925", "H.R. XX", "S. 5061") is read as a range
  // of the page and must stand on one line (its fragments all on one line top)
  for (const e of els) {
    const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      const re = /(?<![A-Za-z])(?<![A-Za-z]\\.)(?:H|S)\\.(?:R\\.|Res\\.|J\\.Res\\.|Con\\.Res\\.)?[ \\u00a0]?(?:\\d+|XX\\b)/g;
      for (const m of n.textContent.matchAll(re)) {
        const rg = document.createRange();
        rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
        if (new Set([...rg.getClientRects()].filter(q => q.width > 0).map(q => nearest(q.top))).size > 1) bad.push('a bill number broken across lines: ' + e.dataset.el + ' "' + m[0] + '"');
      }
    }
  }
  // no two rules stacked: a row's own rule may not stand within 12 px above the heavy rule that opens the lines under the rows
  const under = document.querySelector('.under'), rws = [...document.querySelectorAll('.row')];
  if (under && rws.length) {
    const last = rws[rws.length - 1], lr = last.getBoundingClientRect(), ur = under.getBoundingClientRect();
    if (parseFloat(getComputedStyle(last).borderBottomWidth) > 0 && ur.top - lr.bottom < 12) bad.push('two rules stacked under the last row');
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const x = els[a].getBoundingClientRect(), y = els[b].getBoundingClientRect();
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  return [out, bad];
}"""


# A bill number is one unit that never breaks across lines ("H.R. 9925", "H.R. XX", "S. 5061"): the space between the chamber's
# letters and the number is set as a no-break space when the page is set. The strings of elements.tsv keep their plain space, and a
# quotation keeps the filing's own characters there; this is typesetting only.
BILL_SPACE = re.compile(r'(?<![A-Za-z])(?<![A-Za-z]\.)((?:H|S)\.(?:R\.|Res\.|J\.Res\.|Con\.Res\.)?) (?=\d|XX\b)')


def nobreak(s):
    return BILL_SPACE.sub(r'\1&nbsp;', s)


KEYS = ['ant', 'oai', 'goo', 'msf', 'met', 'amz']


def page(E, sizes):
    def t(k, cls):
        if k not in E:
            return ''
        # a web address is never broken across two lines (it would break at a hyphen): it stands in a span that does not wrap
        body = re.sub(r'(github\.com/\S+)', r'<span class="addr">\1</span>', nobreak(escape(E[k])))
        return f'<div class="{cls}" style="font-size:{sizes[k]}px" data-el="{k}">{body}</div>'
    rows = ''.join(f"""<div class="row" data-col="r{k}"><div data-col="{k}1">{t(k + '.name', 'co')}</div><div data-col="{k}2">{t(k + '.bill', 'yes' if k == 'ant' else 'no')}</div>
<div data-col="{k}3">{t(k + '.read', 'sm')}{t(k + '.filer', 'fi')}</div><div data-col="{k}4">{t(k + '.ai', 'sm')}{t(k + '.ai2', 'sm ai2')}</div></div>""" for k in KEYS if k + '.name' in E)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:30px 56px 22px;display:flex;flex-direction:column}}
.h1{{font-weight:800;line-height:1.1;letter-spacing:-1.2px;padding-bottom:{TITLE_FOOT}px}}
.sub{{font-weight:700;color:{MUTED};line-height:1.25;margin-top:8px}}
.heads,.row{{display:grid;grid-template-columns:170px 280px 320px minmax(0,1fr);gap:16px}}
.heads{{border-bottom:5px solid {INK};padding:16px 0 6px;margin-top:10px}}
.hd{{font-weight:800;letter-spacing:1.5px;color:{RED}}}
.rows{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-evenly}}
.row{{border-bottom:2px solid {RULE};padding:{ROW_PAD}px 0;align-items:baseline}}
.row:last-child{{border-bottom:none}}
.addr{{white-space:nowrap}}
.co{{font-weight:800;line-height:1.1}}
.yes{{font-weight:800;color:{RED};line-height:1.15}}
.no{{font-weight:700;line-height:1.15}}
.sm{{font-weight:700;color:{MUTED};line-height:1.2}}
.fi{{font-weight:400;color:{MUTED};line-height:1.2}}
.ai2{{margin-top:6px}}
.under{{border-top:5px solid {INK};padding-top:8px}}
.u{{font-weight:700;line-height:1.22}}
.pair{{display:flex;gap:14px}}
.foot{{border-top:2px solid {RULE};padding-top:8px;margin-top:8px;line-height:1.3}}
.foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}{t('sub.rule', 'sub')}</div>
<div class="heads"><div data-col="h1">{t('head.co', 'hd')}</div><div data-col="h2">{t('head.bill', 'hd')}</div><div data-col="h3">{t('head.read', 'hd')}</div><div data-col="h4">{t('head.ai', 'hd')}</div></div>
<div class="rows">{rows}</div>
<div class="under" data-col="0">{t('u.google', 'u')}{t('u.forum', 'u')}{t('u.period', 'u')}{t('u.all', 'u')}{t('u.member', 'u')}<div class="pair" data-col="0">{t('u.general', 'u')}{t('u.assoc', 'u')}</div>{t('u.pos', 'u')}</div>
<div class="foot" data-col="0"><div class="pair" data-col="0">{t('foot1', 'f1')}{t('foot2', 'fx')}</div>{t('foot3', 'fx')}</div>
</div></body></html>
"""


def chosen(els):
    """The texts drawn: every row of elements.tsv marked drawn yes, under its element id."""
    E, sizes = {}, {}
    for r in els:
        if r['drawn'] != 'yes':
            continue
        E[r['element_id']] = r['text']
        sizes[r['element_id']] = r['size_px_on_1500']
    return E, sizes


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data[16:24])


def browser(chrome):
    """The browser this build needs, or the sentence that says it is not here (exit code 3)."""
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        print(NO_BROWSER + ' (Playwright for Python is not installed)')
        sys.exit(3)
    if chrome and not (os.path.isfile(chrome) and os.access(chrome, os.X_OK)):
        print(NO_BROWSER + f' ({chrome} is not there)')
        sys.exit(3)


def open_page(pw, html_text, chrome, home):
    kw = {'args': ['--headless=new', '--disable-crash-reporter'],
          'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if chrome:
        kw['executable_path'] = chrome
    try:
        b = pw.chromium.launch(**kw)
    except Exception as x:  # the browser would not start here
        print(NO_BROWSER + f' ({type(x).__name__})')
        sys.exit(3)
    pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
    pg.set_content(html_text)
    ok = pg.evaluate("""async () => { const ws=[400,700,800];
      await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Card Inter"'))); await document.fonts.ready;
      return ws.every(w=>document.fonts.check(w+' 24px "Card Inter"')); }""")
    if not ok:
        print('build: the fonts of build/fonts/ were not applied')
        sys.exit(1)
    return b, pg


def layout_faults(rows, bad):
    for el, fs, *_ in rows:
        at560 = fs * 560 / 1500
        if el not in SMALL_OK and at560 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {at560:.2f} px')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made = [out / 'figure.html'] + ([out / 'layout.tsv'] if a.measure or a.render else []) + ([out / 'figure.png'] if a.render else [])
    for p in made:
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    if a.measure or a.render:
        browser(a.chrome)
    els = tsv(FOLDER / 'elements.tsv')
    E, sizes = chosen(els)
    doc = page(E, sizes)
    (out / 'figure.html').write_text(doc)
    line = f'build: wrote figure.html ({len(E)} texts)'
    if not (a.measure or a.render):
        print(line)
        return
    from playwright.sync_api import sync_playwright
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, a.chrome, home)
        version = b.version
        rows, bad = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad)
        png = pg.screenshot(animations='disabled') if (a.render and not bad) else None
        b.close()
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}'] + r[2:]) + '\n')
    small = min(r[1] * 560 / 1500 for r in rows if r[0] not in SMALL_OK)
    line += f'; browser {version}; layout: {len(rows)} texts measured, smallest read at 560 px {small:.2f} px (every text, the foot lines included), {len(bad)} faults'
    if bad:
        print(line)
        for x in bad:
            print('  LAYOUT', x)
        print('build: FAIL')
        sys.exit(1)
    if png is not None:
        w, h = png_size(png)
        if (w, h) != (3000, 3000):
            print(f'build: picture is {w}x{h}, not 3000x3000')
            sys.exit(1)
        with open(out / 'figure.png', 'xb') as f:
            f.write(png)
        line += f'; picture {w}x{h}'
    print(line)
    print('build: PASS')


if __name__ == '__main__':
    main()
