"""Draws the map of the nine bills from elements.tsv and record/: writes figure.html (the page the picture is rendered from; the fonts
written into it). One row per short title, the House bill left, the Senate bill right.
With --measure it opens that page in a Chrome browser through Playwright for Python and tests the layout without writing a picture:
every drawn text's font size at the 560-pixel scale (at least 8.5 pixels there), no text wider than its column, no two texts' line boxes
overlapping each other or a mark, nothing outside the page, no line break inside a bill number, a dollar amount, a date or "X of Y",
and the page's limits (page_limits); it writes layout.tsv (one line per text).
With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
--plant-break (a control) draws those places with ordinary spaces; the sub-head then breaks inside "19 of the 23" and the build must refuse.

Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>] [--plant-break]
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
INK, MUTED, RULE, RED, TINT, PAPER, BAND = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#f8e1d8', '#f7f4ee', '#ebe4d6'
NO_BROWSER = 'no browser on this host'
MIN_AT_560 = 8.5
PAIRS = [('H.R. 3447', 'S. 1705'), ('H.R. 5885', 'S. 3150'), ('H.R. 6875', 'S. 4456'), ('H.R. 8170', 'S. 4281'), (None, 'S. 5252')]
FILERS = ['ANTHROPIC', 'AQUIA GROUP INC.', 'FIERCE GOVERNMENT RELATIONS']
QS = ['2025 Q2', '2025 Q3', '2025 Q4', '2026 Q1', '2026 Q2', '2026 Q3']
STATIONS = ['introduced', 'referred', 'markup', 'ordered', 'reported', 'passed']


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


def data():
    R = FOLDER / 'record'
    bills = {r['bill']: r for r in tsv(R / 'bills.tsv')}
    grid = {(r['bill'], r['filer_as_filed'], r['quarter']): r['named_by_number'] == 'yes' for r in tsv(R / 'grid.tsv')}
    sponsors = {r['bioguide']: r for r in tsv(R / 'sponsors.tsv')}
    return bills, grid, sponsors


def chosen():
    E, sizes = {}, {}
    for r in tsv(FOLDER / 'elements.tsv'):
        if r['drawn'] != 'yes':
            continue
        E[r['element_id']] = r['text']
        sizes[r['element_id']] = r['size_px_on_1500']
    return E, sizes


def track_svg(bill):
    reached = [x.split(' ')[0] for x in bill['stations_reached'].split('; ')]
    n = max(STATIONS.index(x) for x in reached)
    step, r = 34, 12
    w = step * 5 + 2 * r + 6
    parts = [f'<svg width="{w}" height="34" viewBox="0 0 {w} 34" data-mark="track">',
             f'<line x1="{r + 3}" y1="17" x2="{r + 3 + step * 5}" y2="17" stroke="{RULE}" stroke-width="5"/>',
             f'<line x1="{r + 3}" y1="17" x2="{r + 3 + step * n}" y2="17" stroke="{RED}" stroke-width="7"/>']
    for i in range(6):
        cx = r + 3 + step * i
        if i <= n:
            parts.append(f'<circle cx="{cx}" cy="17" r="{r}" fill="{RED}"/>')
        else:
            parts.append(f'<circle cx="{cx}" cy="17" r="{r - 2}" fill="{PAPER}" stroke="{RULE}" stroke-width="4"/>')
    return ''.join(parts) + '</svg>'


def grid_svg(bill, grid, c=19, g=4):
    """Who named the bill by number, by quarter: one row per filer, one column per quarter. The naming by title alone is not drawn
    (LIMITS.md)."""
    w, h = 6 * (c + g) - g, 3 * (c + g) - g
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" data-mark="grid">']
    for i, f in enumerate(FILERS):
        for j, q in enumerate(QS):
            x, y = j * (c + g), i * (c + g)
            if grid.get((bill, f, q)):
                parts.append(f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{INK}"/>')
            else:
                parts.append(f'<rect x="{x + 1}" y="{y + 1}" width="{c - 2}" height="{c - 2}" fill="none" stroke="{RULE}" stroke-width="2"/>')
    return ''.join(parts) + '</svg>'


# What no line may break inside: a bill number, a dollar amount, a date, a quarter, "X of Y". The same pattern serves the drawing (its
# spaces are drawn as no-break spaces) and the browser's test; --plant-break draws ordinary spaces, and the test must then refuse.
KEEP_SOURCE = (r'(H\.R\.|S\.|S\.Res\.)[ \u00a0]\d+|\$[\d,]+|(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)[ \u00a0]'
               r'\d{1,2},[ \u00a0]\d{4}|\d{4}[ \u00a0]Q\d|\d+[ \u00a0]of[ \u00a0](the[ \u00a0])?\d+')
KEEP_WHOLE = [True]


def keep_whole(text):
    if not KEEP_WHOLE[0]:
        return text
    return re.sub(KEEP_SOURCE, lambda m: m.group(0).replace(' ', '\u00a0'), text)


def t(E, sizes, k, cls, extra='', tag='div'):
    if k not in E:
        return ''
    return f'<{tag} class="{cls}" style="font-size:{sizes[k]}px{extra}" data-el="{k}">{escape(keep_whole(E[k]))}</{tag}>'


CSS = """*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:30px 46px 16px;display:flex;flex-direction:column;overflow:hidden}}
.h1{{font-weight:800;line-height:1.08;letter-spacing:-1px}}
.sub{{font-weight:700;color:{MUTED};line-height:1.12;margin-top:3px}}
.hd{{font-weight:800;letter-spacing:1.5px;color:{RED};line-height:1.15}}
.hs{{font-weight:700;color:{MUTED};line-height:1.15}}
.hm{{font-weight:700;color:{INK};line-height:1.12}}
.num{{font-weight:800;line-height:1.1;white-space:nowrap}}
.sp{{font-weight:700;line-height:1.15}}
.tile{{display:inline-block;font-weight:800;line-height:1.15;color:{RED};background:{TINT};padding:1px 10px;margin-top:3px}}
.tile0{{display:inline-block;font-weight:700;line-height:1.2;color:{INK};background:#fff;border:2px solid {INK};padding:2px 10px;margin-top:3px}}
.st{{font-weight:700;line-height:1.15;color:{INK}}}
.ct{{font-weight:400;line-height:1.15;color:{MUTED}}}
.ti{{font-weight:800;line-height:1.15}}
.of{{font-weight:400;line-height:1.15;color:{INK}}}
.un{{font-weight:700;line-height:1.15;color:{MUTED}}}
.k{{font-weight:400;line-height:1.15;color:{INK}}}
.u{{font-weight:700;line-height:1.15}}
.f1{{font-weight:700;line-height:1.15}}
.fx{{font-weight:400;color:{MUTED};line-height:1.15}}
"""


def page1(E, sizes, d):
    """The square: headline, one sub-head, two committee heads; five bands of rows (the marks); a key of three lines; four feet."""
    bills, grid, sponsors = d

    def half(bn, i, side):
        if bn is None:
            return f'<div class="half none" data-col="r{i}{side}">{t(E, sizes, f"r{i}.h.none", "un")}</div>'
        b = bills[bn]
        sp = sponsors[b['sponsor_bioguide']]
        tile = 'tile' if sp['any_gift'] == 'yes' else 'tile0'
        # Each half is a grid of three columns: the sponsor's block; the grid of namings; the count of clients. The bill's number and tile
        # keep a line 330 px wide over the first two columns, and the track keeps its place to the right of that line.
        return (f'<div class="half" data-col="r{i}{side}"><div class="l" data-col="r{i}{side}l"><div class="bl" data-col="r{i}{side}n">{t(E, sizes, f"r{i}.{side}.num", "num")}'
                f'{t(E, sizes, f"r{i}.{side}.tile", tile)}</div>{t(E, sizes, f"r{i}.{side}.sponsor", "sp")}{t(E, sizes, f"r{i}.{side}.rank", "ct")}</div>'
                f'<div class="ln tk" data-col="r{i}{side}r">{track_svg(b)}<div data-col="r{i}{side}t">{t(E, sizes, f"r{i}.{side}.step", "st")}</div></div>'
                f'{grid_svg(bn, grid)}<div class="cc" data-col="r{i}{side}c">{t(E, sizes, f"r{i}.{side}.count", "ct")}</div></div>')
    rows = ''
    for i, (h, s) in enumerate(PAIRS, 1):
        band_cls = 'band' if h else 'band solo'
        rows += (f'<div class="row"><div class="{band_cls}" data-col="b{i}">{t(E, sizes, f"r{i}.title", "ti")}'
                 f'<div data-col="b{i}o">{t(E, sizes, f"r{i}.pair", "un")}</div></div>'
                 f'<div class="halves">{half(h, i, "h")}{half(s, i, "s")}</div></div>')
    gk = (f'<svg width="40" height="17" data-mark="key"><rect x="0" y="0" width="17" height="17" fill="{INK}"/>'
          f'<rect x="22" y="1" width="15" height="15" fill="none" stroke="{RULE}" stroke-width="2"/></svg>')
    tk = f'<svg width="40" height="22" data-mark="key"><rect x="0" y="0" width="40" height="22" fill="{TINT}"/></svg>'
    # the key of the six dots of each track: a small track, the first two stations reached (red), the other four not
    dk = ('<svg width="40" height="12" data-mark="key">' + ''.join(
        f'<circle cx="{3.5 + 6.6 * i:.1f}" cy="6" r="3" fill="{RED if i < 2 else PAPER}" stroke="{RED if i < 2 else RULE}" stroke-width="1"/>' for i in range(6)) + '</svg>')
    # column widths: the sponsor's block 262 px (its widest line, a place line, is 261 px; the test "wider than its column" guards it); the
    # grid as wide as grid_svg draws it; the track 66 px in, so that it starts 338 px into the half, to the right of the number and tile
    LW, GW = 262, 6 * (19 + 4) - 4
    TK = 330 + 8 - (LW + 10)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
{CSS.format(INK=INK, MUTED=MUTED, RULE=RULE, RED=RED, TINT=TINT, PAPER=PAPER)}
.wrap{{padding:14px 46px 10px}}
.h1{{line-height:1.04;letter-spacing:-1.2px}}
.sub{{line-height:1.14;margin-top:8px;color:{INK}}}
.heads{{display:grid;grid-template-columns:1fr 1fr;gap:34px;border-bottom:4px solid {INK};padding:0 0 5px;margin-top:6px}}
.rows{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between;padding:8px 0 6px}}
.row{{display:flex;flex-direction:column}}
.band{{display:flex;column-gap:18px;align-items:baseline;background:{BAND};padding:2px 12px;border-left:6px solid {INK};border-right:6px solid {INK}}}
.band.solo{{border-left:6px solid {BAND}}}
.halves{{display:grid;grid-template-columns:1fr 1fr;gap:34px;padding-top:6px}}
.half{{display:grid;grid-template-columns:{LW}px {GW}px minmax(0,1fr);column-gap:10px;row-gap:8px;grid-template-rows:auto auto}}
.l{{grid-column:1;grid-row:1 / 3}}
.bl{{display:flex;gap:12px;align-items:center;width:330px}}
.bl .tile,.bl .tile0{{margin-top:0}}
.half > .tk{{grid-column:2 / 4;grid-row:1;margin-left:{TK}px}}
.half > svg[data-mark=grid]{{grid-column:2;grid-row:2;align-self:center}}
.half > .cc{{grid-column:3;grid-row:2;align-self:center;min-width:0}}
.tk > div{{flex:1 1 auto;min-width:0}}
.tk > svg, .kc > svg{{flex:0 0 auto}}
.half.none{{display:block;padding-top:10px}}
.tk{{display:flex;align-items:center;gap:12px;min-height:34px}}
.key{{border-top:2px solid {RULE};padding-top:2px}}
.kc{{display:flex;align-items:center;gap:10px}}
.kc > div{{flex:1 1 auto;min-width:0}}
.hm{{font-weight:400;letter-spacing:-0.3px}}
.foot{{border-top:4px solid {INK};padding-top:3px;margin-top:3px}}
.fl{{line-height:1.2}}
.fl .fx{{line-height:1.2}}
.sp + .ct{{margin-top:4px}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0" data-zone="top">{t(E, sizes, 'h1', 'h1')}{t(E, sizes, 'sub', 'sub')}</div>
<div class="heads" data-zone="heads"><div data-col="hh">{t(E, sizes, 'head.house', 'hd')}{t(E, sizes, 'head.house.measure', 'hm')}</div><div data-col="hs">{t(E, sizes, 'head.senate', 'hd')}{t(E, sizes, 'head.senate.measure', 'hm')}</div></div>
<div class="rows" data-zone="marks">{rows}</div>
<div class="key" data-col="0" data-zone="key"><div class="kc" data-col="0">{tk}<div data-col="kt">{t(E, sizes, 'key.tile', 'k')}</div></div><div class="kc" data-col="0">{gk}<div data-col="kg">{t(E, sizes, 'key.grid', 'k')}</div></div><div class="kc" data-col="0">{dk}<div data-col="kd">{t(E, sizes, 'key.dots', 'k')}</div></div></div>
<div class="foot" data-col="0" data-zone="feet">{t(E, sizes, 'foot1', 'f1')}<div class="fl" data-col="0">{t(E, sizes, 'foot2', 'fx', tag='span')} {t(E, sizes, 'foot3', 'fx', ';margin-left:14px', tag='span')}</div>{t(E, sizes, 'foot4', 'fx')}</div>
</div></body></html>
"""


def page():
    E, sizes = chosen()
    return page1(E, sizes, data()), E


LAYOUT = r"""() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  const whole = x => Math.trunc(x + 0.5);
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    out.push([e.dataset.el, fs, whole(r.left), whole(r.top), whole(r.width), whole(r.height), whole(col.width),
              e.scrollWidth, e.clientWidth, whole(r.height / lh)]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
  }
  const KEEP = new RegExp(KEEP_SOURCE, 'g');
  for (const e of els) {
    const node = [...e.childNodes].find(n => n.nodeType === 3);
    if (!node) continue;
    for (const m of node.textContent.matchAll(KEEP)) {
      const rg = document.createRange(); rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      const tops = new Set([...rg.getClientRects()].filter(q => q.width > 0.5).map(q => whole(q.top)));
      if (tops.size > 1) bad.push('a line breaks inside "' + m[0] + '": ' + e.dataset.el);
    }
  }
  const marks = [...document.querySelectorAll('svg[data-mark]')];
  const lineBox = (e, r) => {
    if (getComputedStyle(e).display !== 'inline') return r;
    const lh = parseFloat(getComputedStyle(e).lineHeight), pad = Math.max(0, (r.height - lh) / 2);
    return {left: r.left, right: r.right, top: r.top + pad, bottom: r.bottom - pad};
  };
  const boxes = els.flatMap(e => [...e.getClientRects()].map(r => [e.dataset.el, lineBox(e, r)])).concat(marks.map((m, i) => ['mark' + i + ':' + m.dataset.mark, m.getBoundingClientRect()]));
  for (let a = 0; a < boxes.length; a++) for (let b = a + 1; b < boxes.length; b++) {
    if (boxes[a][0] === boxes[b][0]) continue;
    const x = boxes[a][1], y = boxes[b][1];
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + boxes[a][0] + ' and ' + boxes[b][0]);
  }
  const zones = {};
  for (const z of document.querySelectorAll('[data-zone]')) { const r = z.getBoundingClientRect(); zones[z.dataset.zone] = [whole(r.top), whole(r.height)]; }
  out.push(['__page__', 0, 0, 0, document.documentElement.scrollWidth, document.documentElement.scrollHeight, 0, 0, 0, 0]);
  const tops = new Set();
  for (const e of document.querySelectorAll('[data-zone=feet] [data-el]')) for (const r of e.getClientRects()) {
    const lh = parseFloat(getComputedStyle(e).lineHeight);
    for (let y = r.top; y < r.bottom - 2; y += lh) tops.add(whole(y / 4));
  }
  out.push(['__feetlines__', 0, 0, 0, 0, tops.size, 0, 0, 0, 0]);
  for (const [k, v] of Object.entries(zones)) out.push(['__zone__' + k, 0, 0, v[0], 0, v[1], 0, 0, 0, 0]);
  return [out, bad];
}"""


def png_size(data_):
    if data_[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data_[16:24])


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
    except Exception as x:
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


BODY_PX = 23
LIMITS = {'h1': 3, 'sub': 3, 'head.house.measure': 2, 'head.senate.measure': 2}
KEY_LINES, FEET_LINES, MARKS_SHARE, HEADLINE_RATIO = 3, 4, 0.60, 2.4


def page_limits(rows):
    """The page's hard limits: 1500 by 1500 exactly; the headline at most 3 lines and at least 2.4 times the body's type; the
    sub-head at most 3 lines; each committee head's measure at most 2 lines; the key at most 3 lines; the feet at most 4 lines; the marks at
    least 60% of the page's height. Returns (faults, measures)."""
    bad, m = [], {}
    txt = {r[0]: r for r in rows if not r[0].startswith('__')}
    pg = next(r for r in rows if r[0] == '__page__')
    m['page'] = (pg[4], pg[5])
    if (pg[4], pg[5]) != (1500, 1500):
        bad.append(f'page is {pg[4]} by {pg[5]}, not 1500 by 1500')
    zones = {r[0][8:]: (r[3], r[5]) for r in rows if r[0].startswith('__zone__')}
    m['zones'] = zones
    for k, n in LIMITS.items():
        if k in txt and txt[k][9] > n:
            bad.append(f'{k} takes {txt[k][9]} lines, more than {n}')
    m['lines'] = {k: txt[k][9] for k in txt}
    key = sum(txt[k][9] for k in txt if k.startswith('key.'))
    fl = [r for r in rows if r[0] == '__feetlines__']
    feet = fl[0][5] if fl else sum(txt[k][9] for k in txt if k.startswith('foot'))
    m['key_lines'], m['feet_lines'] = key, feet
    if key > KEY_LINES:
        bad.append(f'the key takes {key} lines, more than {KEY_LINES}')
    if feet > FEET_LINES:
        bad.append(f'the feet take {feet} lines, more than {FEET_LINES}')
    if 'h1' in txt and txt['h1'][1] < HEADLINE_RATIO * BODY_PX:
        bad.append(f"the headline's type {txt['h1'][1]} px is under {HEADLINE_RATIO} times the body's {BODY_PX} px")
    if 'marks' in zones:
        share = zones['marks'][1] / 1500
        m['marks_share'] = share
        if share < MARKS_SHARE:
            bad.append(f'the marks take {share:.1%} of the height, under {MARKS_SHARE:.0%}')
    else:
        bad.append('no marks zone')
    return bad, m


def layout_faults(rows, bad):
    for el, fs, *_ in rows:
        if el.startswith('__'):
            continue
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {fs * 560 / 1500:.2f} px')
    if any(r[0] == '__page__' for r in rows):
        bad += page_limits(rows)[0]
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    ap.add_argument('--plant-break', action='store_true')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made = [out / 'figure.html'] + ([out / 'layout.tsv'] if a.measure or a.render else []) + ([out / 'figure.png'] if a.render else [])
    for p in made:
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    if a.measure or a.render:
        browser(a.chrome)
    KEEP_WHOLE[0] = not a.plant_break
    doc, E = page()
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
        rows, bad = pg.evaluate(LAYOUT.replace('KEEP_SOURCE', repr(KEEP_SOURCE)))
        bad = layout_faults(rows, bad)
        png = pg.screenshot(animations='disabled') if (a.render and not bad) else None
        b.close()
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\n')
        for r in rows:
            if not r[0].startswith('__'):
                f.write('\t'.join(str(x) for x in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}'] + r[2:]) + '\n')
    small = min(r[1] * 560 / 1500 for r in rows if not r[0].startswith('__'))
    line += f'; browser {version}; layout: {len(rows)} texts measured, smallest at 560 px {small:.2f} px, {len(bad)} faults'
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
