"""Draws the card of three rows from elements.tsv: writes figure.html (the page the picture is rendered from; the fonts written into
it). With --measure it opens that page in a Chrome browser through Playwright for Python and tests the layout without writing a
picture: every drawn text's font size at the 560-pixel scale (at least 8.5 pixels there, the four foot lines included),
no text wider than its column, no two texts' boxes overlapping (the test compares boxes, not ink: a glyph may hang out of its box), nothing
outside its row or the page; it writes layout.tsv (one line per text). The large amount is drawn with a line height of 1.2 times its
font size (NUM_LINE_HEIGHT), so that the foot of its comma stays inside its line box. The top line has a space of TITLE_FOOT pixels under its box, so that its
descenders stay off the rule under it.
With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).

Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>]
Writes only new files in --outdir (it refuses a file that exists) and removes nothing; with --measure or --render it also makes a folder
browser_home in --outdir (the browser's own settings). Exit codes: 0 done; 1 a layout test failed; 3 no browser.
"""
import argparse
import os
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
MIN_AT_560 = 8.5
# The large amount: its line box is 1.2 times its font size, so that the foot of its comma stays inside it (at 1 the comma ran into the
# line below). Every class that draws a large number takes this line height.
NUM_LINE_HEIGHT = 1.2
# The top line: a space of 10 page pixels under its box, so that its descenders (the "p" of "developers") stay off the rule that
# opens row 1 (with none, the descender ran onto it: line-height 1.1 lets a descender hang out of its box).
TITLE_FOOT = 10

LAYOUT = """() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  for (const r of document.querySelectorAll('.row, .foot')) {
    if (r.scrollHeight > r.clientHeight + 1) bad.push('overflow down: ' + r.textContent.slice(0, 40));
  }
  const els = [...document.querySelectorAll('[data-el]')];
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    const whole = x => Math.floor(x + 0.5);
    out.push([e.dataset.el, fs, whole(r.left), whole(r.top), whole(r.width), whole(r.height), whole(col.width),
              e.scrollWidth, e.clientWidth, whole(r.height / lh)]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const x = els[a].getBoundingClientRect(), y = els[b].getBoundingClientRect();
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  return [out, bad];
}"""


def page(E, sizes):
    def t(k, cls):
        if k not in E:
            return ''
        return f'<div class="{cls}" style="font-size:{sizes[k]}px" data-el="{k}">{escape(E[k])}</div>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:40px 56px 22px;display:flex;flex-direction:column}}
.h1{{font-weight:800;line-height:1.1;letter-spacing:-1.2px;padding-bottom:{TITLE_FOOT}px}}
.row{{flex:1 1 auto;display:grid;grid-template-columns:260px minmax(0,1fr);border-top:5px solid {INK};padding:14px 0;gap:24px}}
.lab{{font-weight:800;letter-spacing:2px;color:{RED}}}
.big{{font-weight:800;line-height:1.08}}
.q{{font-weight:800;line-height:1.12;letter-spacing:-.6px}}
.qbar{{border-left:10px solid {RED};padding-left:18px;margin:6px 0}}
.sm{{font-weight:700;color:{MUTED};line-height:1.25}}
.num{{font-weight:800;color:{RED};line-height:{NUM_LINE_HEIGHT};letter-spacing:-3px}}
.mid{{font-weight:800;line-height:1.15}}
.r3{{background:{TINT}}}
.foot{{border-top:2px solid {RULE};padding-top:10px;line-height:1.3}}
.foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}</div>
<section class="row"><div data-col="1">{t('r1.label', 'lab')}{t('r1.name', 'big')}</div>
<div data-col="2">{t('r1.qlabel', 'lab')}<div class="qbar">{t('r1.quote', 'q')}</div>{t('r1.areas', 'lab')}{t('r1.a1', 'sm')}{t('r1.a2', 'sm')}{t('r1.a3', 'sm')}
{t('r1.title', 'sm')}{t('r1.ref', 'sm')}{t('r1.status', 'sm')}</div></section>
<section class="row"><div data-col="1">{t('r2.label', 'lab')}</div><div data-col="2">{t('r2.meta', 'mid')}<div class="qbar">{t('r2.quote', 'q')}</div>{t('r2.where', 'sm')}</div></section>
<section class="row r3"><div data-col="1">{t('r3.label', 'lab')}{t('r3.name', 'big')}</div><div data-col="2">{t('r3.num', 'num')}{t('r3.unit', 'mid')}{t('r3.rank', 'mid')}{t('r3.base', 'sm')}</div></section>
<div class="foot" data-col="0">{t('foot1', 'f1')}{t('foot2', 'fx')}{t('foot3', 'fx')}{t('foot4', 'fx')}</div>
</div></body></html>
"""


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
        if at560 < MIN_AT_560 - 1e-9:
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
    E = {r['element_id']: r['text'] for r in els if r['drawn'] == 'yes'}
    sizes = {r['element_id']: r['size_px_on_1500'] for r in els}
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
    small = min(r[1] * 560 / 1500 for r in rows)
    line += f'; browser {version}; layout: {len(rows)} texts measured, smallest read at 560 px {small:.2f} px, {len(bad)} faults'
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
