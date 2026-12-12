"""Draws the card of the five acts (the nine bills) from elements.tsv and record/: writes figure.html (the page the picture is rendered from;
the fonts written into it). One row per act, in the order elements.tsv gives (Chip Security Act, AI OVERWATCH Act, MATCH Act,
the BLADE Act, GAIN AI). Left: the act and one line a bill (the reports filed for Anthropic that name it, by filer and quarter); right: how it is
in the defense bill text of Dec. 8, 2026, in a word and a section, and the comparison's words. Red rests on record/acts.tsv, column red.
With --measure it opens that page in a Chrome browser through Playwright for Python and tests the layout without writing a picture:
every drawn text's font size at the 560-pixel scale (at least 8.5 pixels there), no text wider than its column, no two texts' line boxes
overlapping each other or a mark, nothing outside the page, no line break inside a bill number, a section number, a dollar amount, a date or
"X of Y", and the page's limits (page_limits); it writes layout.tsv (one line per text).
With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
--plant-break (a control) draws those places with ordinary spaces; a line then breaks inside one of them and the build must refuse.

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
INK, MUTED, RULE, RED, TINT, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#f8e1d8', '#f7f4ee'
BODY_PX = 23
LW, GAP = 880, 30   # the left column (the act, its bills and their reports) and the gap before the right column (the text of Dec. 8)
NO_BROWSER = 'no browser on this host'
MIN_AT_560 = 8.5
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


def chosen():
    E, sizes = {}, {}
    for r in tsv(FOLDER / 'elements.tsv'):
        if r['drawn'] != 'yes':
            continue
        E[r['element_id']] = r['text']
        sizes[r['element_id']] = r['size_px_on_1500']
    return E, sizes


# What no line may break inside: a bill number, a section number, a dollar amount, a date (with or without its year), a quarter, "X of Y". The
# same pattern serves the drawing (its spaces are drawn as no-break spaces) and the browser's test; --plant-break draws ordinary spaces, and the
# test must then refuse.
KEEP_SOURCE = (r'(H\.R\.|S\.|Secs?\.)[ \u00a0]\d+|\$[\d,]+|(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)[ \u00a0]'
               r'\d{1,2}(,[ \u00a0]\d{4})?|\d{4}[ \u00a0]Q\d|\d+[ \u00a0]of[ \u00a0](the[ \u00a0])?\d+|\d+[ \u00a0]to[ \u00a0]\d+')
KEEP_WHOLE = [True]


def keep_whole(text):
    if not KEEP_WHOLE[0]:
        return text
    return re.sub(KEEP_SOURCE, lambda m: m.group(0).replace(' ', '\u00a0'), text)


def t(E, sizes, k, cls, extra='', tag='div'):
    if k not in E:
        return ''
    return f'<{tag} class="{cls}" style="font-size:{sizes[k]}px{extra}" data-el="{k}">{escape(keep_whole(E[k]))}</{tag}>'


def rows_drawn(E):
    return sorted({int(k.split('.')[0][1:]) for k in E if re.fullmatch(r'a\d+\.name', k)})


def red_of(name):
    """record/acts.tsv, column red, joined by the act's name"""
    ds = {r['act_name']: r['red'] for r in tsv(FOLDER / 'record' / 'acts.tsv')}
    return ds[name] == 'yes'


def page1(E, sizes):
    """The square: the headline with its number large once; the sentence under it; two column heads; five rows (four red); the foot."""
    rows = ''
    for i in rows_drawn(E):
        red = red_of(E[f'a{i}.name'])
        cls = 'row red' if red else 'row'
        bills = ''.join(t(E, sizes, f'a{i}.b{j}', 'bl') for j in range(1, 4))
        rows += (f'<div class="{cls}" data-row="{i}" data-red="{'yes' if red else 'no'}">'
                 f'<div class="lc" data-col="a{i}l">{t(E, sizes, f"a{i}.name", "nm")}{t(E, sizes, f"a{i}.title", "tl")}{bills}</div>'
                 f'<div class="rc" data-col="a{i}r">{t(E, sizes, f"a{i}.kind", "d8")}{t(E, sizes, f"a{i}.words", "mo")}</div></div>')
    h1 = E['h1']
    m = re.match(r'(\d+) ', h1)
    head = (f'<div class="h1" style="font-size:{sizes["h1"]}px" data-el="h1"><span class="big">{m.group(1)}</span>'
            f'{escape(keep_whole(h1[len(m.group(1)):]))}</div>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:22px 46px 14px;display:flex;flex-direction:column;overflow:hidden}}
.h1{{font-weight:800;line-height:1.06;letter-spacing:-1.1px}}
.h1 .big{{float:left;font-size:196px;line-height:0.80;color:{RED};letter-spacing:-6px;margin:4px 22px 0 -4px}}
.sub{{font-weight:400;color:{INK};line-height:1.22;margin-top:12px;clear:both}}
.heads{{display:grid;grid-template-columns:{LW}px minmax(0,1fr);column-gap:{GAP}px;border-bottom:4px solid {INK};padding:0 0 4px;margin-top:12px}}
.hd{{font-weight:800;letter-spacing:1.0px;color:{MUTED};line-height:1.15}}
.hd.r{{color:{RED}}}
.rows{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between;padding:6px 0 6px}}
.row{{display:grid;grid-template-columns:{LW}px minmax(0,1fr);column-gap:{GAP}px;padding:6px 0 6px 16px;border-left:8px solid transparent}}
.row.red{{border-left-color:{RED};background:{TINT}}}
.nm{{font-weight:800;line-height:1.12}}
.tl{{font-weight:400;line-height:1.2;color:{MUTED}}}
.bl{{font-weight:400;line-height:1.22;color:{INK};margin-top:3px}}
.d8{{font-weight:800;line-height:1.12;color:{INK}}}
.mo{{font-weight:700;line-height:1.2;color:{MUTED};margin-top:3px}}
.row.red .d8{{color:{RED}}}
.row.red .mo{{color:{RED}}}
.rc{{align-self:center}}
.foot{{border-top:4px solid {INK};padding-top:5px;margin-top:2px}}
.fx{{font-weight:400;color:{MUTED};line-height:1.2}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0" data-zone="top">{head}{t(E, sizes, 'sub', 'sub')}</div>
<div class="heads" data-zone="heads"><div data-col="hl">{t(E, sizes, 'head.left', 'hd')}</div><div data-col="hr">{t(E, sizes, 'head.right', 'hd r')}</div></div>
<div class="rows" data-zone="marks">{rows}</div>
<div class="foot" data-col="0" data-zone="feet">{t(E, sizes, 'foot.status', 'fx')}{t(E, sizes, 'foot.reports', 'fx')}{t(E, sizes, 'foot.sources', 'fx')}{t(E, sizes, 'foot.notice', 'fx')}</div>
</div></body></html>
"""


def page():
    E, sizes = chosen()
    return page1(E, sizes), E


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


LIMITS = {'h1': 4, 'sub': 5, 'head.left': 2, 'head.right': 2}
KEY_LINES, FEET_LINES, MARKS_SHARE, HEADLINE_RATIO = 0, 7, 0.45, 2.2


def page_limits(rows):
    """The page's hard limits: 1500 by 1500 exactly; the headline at most 4 lines and at least 2.2 times the body's type; the
    sentence under it at most 5 lines; each column head at most 2 lines; no key; the foot at most 7 lines; the rows at least 45% of the page's height.
    Returns (faults, measures)."""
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
