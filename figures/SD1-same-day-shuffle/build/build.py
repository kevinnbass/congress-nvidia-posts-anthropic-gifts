"""Draws the picture from elements.tsv, record/shuffled_runs.tsv and record/count.tsv: writes figure.html (the page the picture is
rendered from; the fonts written into it). The 1,000 shuffled calendars are a histogram of thin grey bars (one bar for each count a
shuffled calendar gave, its height the number of calendars that gave it); the average and the highest are marked with thin lines; the
real calendar's count is one tall red bar at the right with its number large.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: every
drawn text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two texts' boxes
overlapping; nothing outside the page or inside its bottom margin; no number or dollar figure broken across two lines (every number is
set in a span the style keeps on one line: the class nb). It writes layout.tsv. With --render it makes the same tests and then
renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2). --wire draws every text as a grey bar of its own size.
The layout test also requires the axis to begin at 0: a label tick.0 centred on the axis line's left end.
Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--wire] [--chrome <path to the browser>]
Writes only new files in --outdir (refuses a file that exists) and removes nothing; --measure and --render also make a folder
browser_home there. Exit codes: 0 done; 1 a layout test failed; 3 no browser.
"""
import argparse
import os
import re
import struct
import sys
from base64 import b64encode
from collections import Counter
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
INK, MUTED, RULE, RED, GREY, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#a9aca6', '#f7f4ee'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
MIN_AT_560 = 8.5
NUM_LINE_HEIGHT = 1.2      # every large number: its line box 1.2 times its font size
SIDE = 56                  # page pixels left and right of every text
BOTTOM_MARGIN = 22         # page pixels at the foot of the page no text may enter
CH_W, CH_H = 1388, 830     # the chart's box
X0, X1 = 0, 480            # the axis runs from 0 to 480 gifts: it begins at 0
PLOT_L, PLOT_R = 80, 1368  # the axis inside the chart box (80: room for the label 0 under its left end)
BASE = 712                 # the axis line, from the top of the chart box
HIST_TOP = 380             # the tallest grey bar reaches this height
TICKS = (0, 100, 200, 300, 400)
TICK_LEN = 12              # a short tick stroke standing up from the axis line at each labelled value
REAL_NUM_PX = 230          # the real count's number
MARK2_TOP = 552            # the label of the highest, beside the dashed line
HIST_LAB_W = 440           # the label of the grey bars: from the axis's left end, this wide (two lines)
NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?')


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


def nb(text):
    """Escapes the text and sets every number in a span the style keeps on one line."""
    out, i = [], 0
    for m in NUM.finditer(text):
        out.append(escape(text[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(text[i:]))
    return ''.join(out)


def x(v):
    return PLOT_L + (v - X0) * (PLOT_R - PLOT_L) / (X1 - X0)


LAYOUT = """() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(e.dataset.size || getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    const whole = x => Math.floor(x + 0.5);
    out.push([e.dataset.el, fs, whole(r.left), whole(r.top), whole(r.width), whole(r.height), whole(col.width),
              e.scrollWidth, e.clientWidth, whole(r.height / lh)]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 - %SIDE% + 1 || r.left < %SIDE% - 1 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (r.bottom > 1500 - %BM% + 1) bad.push('in the bottom margin: ' + e.dataset.el);
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const p = els[a].getBoundingClientRect(), q = els[b].getBoundingClientRect();
    if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    if (rs.length > 1) bad.push('a number broken across lines: ' + s.textContent + ' in ' + s.closest('[data-el]').dataset.el);
  }
  return [out, bad];
}""".replace('%BM%', str(BOTTOM_MARGIN)).replace('%SIDE%', str(SIDE))


def real_html(text, size):
    """THE REAL CALENDAR: 454 is drawn as its words over its number: the words at the string's size, the number large."""
    head, _, num = text.rpartition(' ')
    return (f'<span class="rl" style="font-size:{size}px">{escape(head)}</span>'
            f'<span class="rn" style="font-size:{REAL_NUM_PX}px"><span class="nb">{escape(num)}</span></span>')


def page(E, sizes, runs, obs, mean, wire=False, extra_css=''):
    def t(k, cls, style=''):
        return f'<div class="{cls}" style="font-size:{sizes[k]}px;{style}" data-el="{k}">{nb(E[k])}</div>'
    freq = Counter(runs)
    top = max(freq.values())
    bw = (PLOT_R - PLOT_L) / (X1 - X0) * 0.72
    bars = ''.join(f'<rect x="{x(v) - bw / 2:.2f}" y="{BASE - (BASE - HIST_TOP) * n / top:.2f}" width="{bw:.2f}" '
                   f'height="{(BASE - HIST_TOP) * n / top:.2f}" fill="{GREY}"/>' for v, n in sorted(freq.items()))
    xm, xh, xr = x(mean), x(max(runs)), x(obs)
    # a short stroke at each labelled value, standing up from the axis line (a stroke under the line would stand between the
    # line and its label); each label is centred on its value under the line
    ticks = ''.join(f'<line x1="{x(v):.2f}" x2="{x(v):.2f}" y1="{BASE - TICK_LEN}" y2="{BASE}" stroke="{INK}" stroke-width="3"/>' for v in TICKS)
    tick_labels = ''.join(f'<div class="tick" style="font-size:24px;left:{x(v) - 60:.2f}px;top:{BASE + 16}px" data-el="tick.{v}">{nb(str(v))}</div>'
                          for v in TICKS)
    svg = f"""<svg class="marks" width="{CH_W}" height="{CH_H}" viewBox="0 0 {CH_W} {CH_H}">
{bars}
<line x1="{xm:.2f}" x2="{xm:.2f}" y1="{HIST_TOP - 100}" y2="{BASE}" stroke="{INK}" stroke-width="3"/>
<line x1="{xh:.2f}" x2="{xh:.2f}" y1="{MARK2_TOP - 4}" y2="{BASE}" stroke="{INK}" stroke-width="3" stroke-dasharray="8 6"/>
<rect x="{xr - 9:.2f}" y="30" width="18" height="{BASE - 30}" fill="{RED}"/>
<line x1="{PLOT_L}" x2="{PLOT_R}" y1="{BASE}" y2="{BASE}" stroke="{INK}" stroke-width="3"/>
{ticks}
</svg>"""
    lab = (t('hist', 'lab muted', f'left:{PLOT_L:.2f}px;width:{HIST_LAB_W}px;top:{HIST_TOP - 230}px')
           + t('mark1', 'lab', f'right:{CH_W - xm + 12:.2f}px;top:{HIST_TOP - 102}px;white-space:nowrap;text-align:right')
           + t('mark2', 'lab', f'left:{xh + 12:.2f}px;top:{MARK2_TOP}px;white-space:nowrap')
           + f'<div class="real" style="right:{CH_W - xr + 22:.2f}px;top:18px" data-el="real" data-size="{sizes["real"]}">{real_html(E["real"], sizes["real"])}</div>'
           + tick_labels
           + t('axis', 'lab muted', f'left:0;width:{CH_W}px;top:{BASE + 56}px;text-align:center'))
    wire_css = ('[data-el],[data-el] *{color:transparent !important}[data-el] .nb,[data-el] .rl,[data-el] .rn,'
                '[data-el]:not(.real){background:#b9bcb6}') if wire else ''
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:44px {SIDE}px {BOTTOM_MARGIN}px;display:flex;flex-direction:column}}
.nb{{white-space:nowrap}}
.h1{{text-wrap:balance;font-weight:800;line-height:1.1;letter-spacing:-1.2px;padding-bottom:14px}}
.sub{{text-wrap:balance;font-weight:700;line-height:1.25;padding-bottom:8px}}
.count{{font-weight:700;color:{MUTED};line-height:1.3}}
.chart{{position:relative;width:{CH_W}px;height:{CH_H}px;margin-top:16px;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}}
.chart [data-el]{{position:absolute}}
.lab{{font-weight:700;line-height:1.25}}
.muted{{color:{MUTED}}}
.tick{{width:120px;text-align:center;font-weight:700;color:{MUTED};line-height:1.2}}
.real{{text-align:right;color:{RED};font-weight:800}}
.real .rl{{display:block;letter-spacing:2px;line-height:1.25}}
.real .rn{{display:block;line-height:{NUM_LINE_HEIGHT};letter-spacing:-6px}}
.foot{{margin-top:auto;border-top:2px solid {RULE};padding-top:12px;line-height:1.3}}
.foot>div{{text-wrap:pretty}} .foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
{wire_css}
{extra_css}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}{t('sub', 'sub')}{t('count', 'count')}</div>
<div class="chart" data-col="0">{svg}{lab}</div>
<div class="foot" data-col="0">{t('foot1', 'f1')}{t('foot2', 'fx')}{t('foot3', 'fx')}</div>
</div></body></html>
"""


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data[16:24])


def browser(chrome):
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
    except Exception as e:
        print(NO_BROWSER + f' ({type(e).__name__})')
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
    ticks = {r[0]: r for r in rows if r[0].startswith('tick.')}
    if X0 != 0 or 'tick.0' not in ticks:
        bad.append(f'the axis does not begin at 0 (it begins at {X0}; tick labels {sorted(int(k[5:]) for k in ticks)})')
    else:
        c = ticks['tick.0'][2] + ticks['tick.0'][4] / 2
        if abs(c - (SIDE + PLOT_L)) > 1.5:
            bad.append(f'the label 0 is not at the axis line\'s left end ({c} against {SIDE + PLOT_L})')
    for el, fs, *_ in rows:
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {fs * 560 / 1500:.2f} px')
    return bad


def make(folder, wire=False, extra_css=''):
    els = tsv(folder / 'elements.tsv')
    E = {r['element_id']: r['text'] for r in els if r['drawn'] == 'yes'}
    sizes = {r['element_id']: r['size_px_on_1500'] for r in els}
    runs = [int(r['lines_sharing_member_and_day']) for r in tsv(folder / 'record' / 'shuffled_runs.tsv')]
    C = {r['id']: r['value'] for r in tsv(folder / 'record' / 'count.tsv')}
    return page(E, sizes, runs, int(C['observed']), float(C['shuffle_mean']), wire, extra_css), len(E)


def measure(doc, chrome, home, render):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, chrome, home)
        version = b.version
        rows, bad = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad)
        png = pg.screenshot(animations='disabled') if (render and not bad) else None
        b.close()
    return version, rows, bad, png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--wire', action='store_true')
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
    doc, n = make(FOLDER, a.wire)
    (out / 'figure.html').write_text(doc)
    line = f'build: wrote figure.html ({n} texts{", as grey bars" if a.wire else ""})'
    if not (a.measure or a.render):
        print(line)
        return
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    version, rows, bad, png = measure(doc, a.chrome, home, a.render)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}'] + r[2:]) + '\n')
    small = min(r[1] * 560 / 1500 for r in rows)
    line += f'; browser {version}; layout: {len(rows)} texts measured, smallest at 560 px {small:.2f} px, {len(bad)} faults'
    if bad:
        print(line)
        for v in bad:
            print('  LAYOUT', v)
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
