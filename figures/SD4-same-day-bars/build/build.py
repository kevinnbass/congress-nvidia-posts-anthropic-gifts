"""Draws the picture from record/strings.tsv (the frames of the drawn texts), record/bars.tsv and record/cells.tsv: writes figure.html (the
page the picture is rendered from; the fonts written into it) and elements.tsv (every drawn text, filled from the record). The picture:
two upright bars from an axis line at 0, a grey bar at 1.0 (the average shuffle's count over itself) and a red bar at the real calendar's
count over the average shuffle's count, each with its value over it and its count under it.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: every drawn
text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two texts' boxes overlapping,
and no text's box over a bar; nothing outside the page or inside its bottom margin; no number, and no "454 of the 1,317", broken across
two lines; the headline at most 3 lines, the sub-head at most 2, the foot at most 4; the chart at least 60% of the page's height; the
axis begins at 0 (the label 0 at the axis line); and each bar, read back from the page, stands on the axis line at 0 with its height equal to
its ratio on the axis's scale. It writes layout.tsv and bars_drawn.tsv. With --render it makes the same tests and then renders
figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>]
Writes only new files in --outdir (refuses a file that exists) and removes nothing; --measure and --render also make a folder
browser_home there. Exit codes: 0 done; 1 a layout test failed; 3 no browser.
"""
import argparse
import datetime
import os
import re
import struct
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
INK, MUTED, RULE, RED, GREY, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#a9aca6', '#f7f4ee'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
MIN_AT_560 = 8.5
SIDE = 56
BOTTOM_MARGIN = 22
CH_W = 1388
MAX_LINES = {'h1': 3, 'sub': 2}
FOOT_LINES = 4
CHART_SHARE = 0.60
# the chart: upright bars
A_H = 930                  # the chart's box
A_BASE = 770               # the axis line at 0, from the top of the chart box
A_TOP = 200                # the height of A_YMAX
A_YMAX = 2.0
A_BAR_W = 330
A_CX = (430, 960)          # the centres of the grey and the red bar
NUM = re.compile(r'[0-9][0-9,]* of (?:the )?[0-9][0-9,]*|\$?[0-9][0-9,]*(?:\.[0-9]+)?')
MONTHS = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def cells(folder):
    out = {}
    for r in tsv(folder / 'record' / 'bars.tsv'):
        for k, v in r.items():
            out[f'{r["bar"]}.{k}'] = v
    for r in tsv(folder / 'record' / 'cells.tsv'):
        out[r['id']] = r['value']
    return out


def printed(key, v):
    if key == 'last_date':
        d = datetime.date.fromisoformat(v)
        return f'{MONTHS[d.month - 1]} {d.day}, {d.year}'
    if re.fullmatch(r'[0-9]+', v):
        return f'{int(v):,}'
    return v


def fill(frame, C):
    return re.sub(r'\{([a-z0-9_.]+)\}', lambda m: printed(m.group(1).split('.')[-1], C[m.group(1)]), frame)


def elements(folder):
    C = cells(folder)
    return [dict(r, text=fill(r['frame'], C), rests_on='; '.join(re.findall(r'\{([a-z0-9_.]+)\}', r['frame'])))
            for r in tsv(folder / 'record' / 'strings.tsv')], C


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def nb(text):
    """Escapes the text and sets every number, and every "N of the M", in a span the style keeps on one line."""
    out, i = [], 0
    for m in NUM.finditer(text):
        out.append(escape(text[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(text[i:]))
    return ''.join(out)


def bar_rect(bid, ratio, x, y, w, h, fill_):
    return (f'<rect data-bar="{bid}" data-ratio="{ratio}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill_}"/>')


def chart_a(E, C, t):
    ay = lambda v: A_BASE - v * (A_BASE - A_TOP) / A_YMAX
    r = float(C['main.ratio'])
    gx, rx = A_CX
    svg = (bar_rect('shuffle', '1.00', gx - A_BAR_W / 2, ay(1.0), A_BAR_W, A_BASE - ay(1.0), GREY)
           + bar_rect('main', C['main.ratio'], rx - A_BAR_W / 2, ay(r), A_BAR_W, A_BASE - ay(r), RED)
           + f'<line data-axis="base" x1="40" x2="{CH_W - 40}" y1="{A_BASE}" y2="{A_BASE}" stroke="{INK}" stroke-width="3"/>')
    lab = (t('a.val_shuffle', 'val muted', f'left:{gx - 250}px;width:500px;top:{ay(1.0) - 105}px;text-align:center')
           + t('a.val_real', 'val red', f'left:{rx - 300}px;width:600px;top:{ay(r) - 168}px;text-align:center')
           + t('a.lab_shuffle', 'lab', f'left:{gx - 260}px;width:520px;top:{A_BASE + 18}px;text-align:center')
           + t('a.lab_real', 'lab red', f'left:{rx - 260}px;width:520px;top:{A_BASE + 18}px;text-align:center')
           + t('tick.0', 'tick', f'left:0;width:34px;top:{A_BASE - 15}px;text-align:left')
           + t('a.scale', 'lab muted', f'left:0;width:{CH_W}px;top:{A_BASE + 84}px;text-align:center;font-weight:400'))
    return A_H, svg, lab


def page(E, sizes, C, extra_css=''):
    def t(k, cls, style=''):
        return f'<div class="{cls}" style="font-size:{sizes[k]}px;{style}" data-el="{k}"><span class="t">{nb(E[k])}</span></div>'
    h, svg, lab = chart_a(E, C, t)
    feet = ''.join(t(k, 'f1' if k == 'foot1' else 'fx') for k in ('foot1', 'foot2', 'foot3') if k in E)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:44px {SIDE}px {BOTTOM_MARGIN}px;display:flex;flex-direction:column}}
.nb{{white-space:nowrap}}
.h1{{text-wrap:balance;font-weight:800;line-height:1.1;letter-spacing:-1.2px;padding-bottom:14px}}
.sub{{text-wrap:balance;font-weight:700;line-height:1.25;padding-bottom:8px}}
.count{{font-weight:700;color:{MUTED};line-height:1.3}}
.chart{{position:relative;width:{CH_W}px;height:{h}px;margin-top:12px;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}}
.chart [data-el]{{position:absolute}}
.lab{{font-weight:700;line-height:1.25}}
.val{{font-weight:800;line-height:1.0;letter-spacing:-3px}}
.muted{{color:{MUTED}}} .red{{color:{RED}}}
.tick{{font-weight:700;color:{MUTED};line-height:1.2}}
.foot{{margin-top:auto;border-top:2px solid {RULE};padding-top:10px;line-height:1.3}}
.foot>div{{text-wrap:pretty}} .foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
{extra_css}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}{t('sub', 'sub')}{t('count', 'count')}</div>
<div class="chart" data-col="0"><svg class="marks" width="{CH_W}" height="{h}" viewBox="0 0 {CH_W} {h}">{svg}</svg>{lab}</div>
<div class="foot" data-col="0">{feet}</div>
</div></body></html>
"""


LAYOUT = """() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  const bars = [...document.querySelectorAll('[data-bar]')];
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    const t = e.querySelector('.t'), lines = new Set([...t.getClientRects()].filter(q => q.width > 0.5).map(q => Math.floor(q.top + 0.5))).size;
    const whole = x => Math.floor(x + 0.5);
    const ink = getComputedStyle(t).color;
    out.push([e.dataset.el, fs, whole(r.left), whole(r.top), whole(r.width), whole(r.height), whole(col.width), e.scrollWidth, e.clientWidth, lines, ink]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 - %SIDE% + 1 || r.left < %SIDE% - 1 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (r.bottom > 1500 - %BM% + 1) bad.push('in the bottom margin: ' + e.dataset.el);
    for (const b of bars) {
      const q = b.getBoundingClientRect();
      for (const p of t.getClientRects()) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) { bad.push('a text over a bar: ' + e.dataset.el + ' and ' + b.dataset.bar); break; }
    }
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const ra = [...els[a].querySelector('.t').getClientRects()], rb = [...els[b].querySelector('.t').getClientRects()];
    let hit = false;
    for (const p of ra) for (const q of rb) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit = true;
    if (hit) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    if (rs.length > 1) bad.push('a number broken across lines: ' + s.textContent + ' in ' + s.closest('[data-el]').dataset.el);
  }
  const chart = document.querySelector('.chart').getBoundingClientRect();
  const base = document.querySelector('[data-axis="base"]').getBoundingClientRect();
  const bd = bars.map(b => { const q = b.getBoundingClientRect(); return [b.dataset.bar, b.dataset.ratio, q.left, q.top, q.width, q.height, b.getAttribute('fill')]; });
  return [out, bad, [chart.top, chart.height], [base.left, base.top, base.width, base.height], bd];
}""".replace('%BM%', str(BOTTOM_MARGIN)).replace('%SIDE%', str(SIDE))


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


def layout_faults(rows, bad, chart, base, bars):
    R = {r[0]: r for r in rows}
    for el, n in MAX_LINES.items():
        if R[el][9] > n:
            bad.append(f'{el} has {R[el][9]} lines, more than {n}')
    feet = sum(R[k][9] for k in ('foot1', 'foot2', 'foot3') if k in R)
    if feet > FOOT_LINES:
        bad.append(f'the foot has {feet} lines, more than {FOOT_LINES}')
    if chart[1] < CHART_SHARE * 1500:
        bad.append(f'the chart is {chart[1]:.0f} px high, under {CHART_SHARE:.0%} of the page')
    if 'tick.0' not in R:
        bad.append('the axis does not begin at 0 (no label 0)')
    else:
        r0 = R['tick.0']
        if abs(r0[3] + r0[5] / 2 - (base[1] + base[3] / 2)) > 3:
            bad.append('the axis does not begin at 0 (the label 0 is not at the axis line at 0)')
    # each bar's length, read back from the page, against its ratio on the axis's scale
    unit = (A_BASE - A_TOP) / A_YMAX
    for bid, ratio, left, top, w, h, f in bars:
        if abs(top + h - (base[1] + base[3] / 2)) > 2:
            bad.append(f'the bar {bid} does not stand on the axis line at 0')
        if abs(h - float(ratio) * unit) > 1:
            bad.append(f'the bar {bid} is {h / unit:.3f} long, not {ratio}')
    for el, fs, *_ in rows:
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {fs * 560 / 1500:.2f} px')
    return bad


def make(folder, extra_css=''):
    els, C = elements(folder)
    E = {r['element_id']: r['text'] for r in els}
    sizes = {r['element_id']: r['size_px_on_1500'] for r in els}
    return page(E, sizes, C, extra_css), els


def measure(doc, chrome, home, render):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, chrome, home)
        version = b.version
        rows, bad, chart, base, bars = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad, chart, base, bars)
        png = pg.screenshot(animations='disabled') if (render and not bad) else None
        b.close()
    return version, rows, bad, chart, bars, png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made = [out / 'figure.html', out / 'elements.tsv'] + ([out / 'layout.tsv', out / 'bars_drawn.tsv'] if a.measure or a.render else []) \
        + ([out / 'figure.png'] if a.render else [])
    for p in made:
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    if a.measure or a.render:
        browser(a.chrome)
    doc, els = make(FOLDER)
    (out / 'figure.html').write_text(doc)
    with open(out / 'elements.tsv', 'x') as f:
        f.write('element_id\tkind\tsize_px_on_1500\tdrawn\ttext\trests_on\n')
        for r in els:
            f.write('\t'.join((r['element_id'], r['kind'], r['size_px_on_1500'], 'yes', r['text'], r['rests_on'])) + '\n')
    line = f'build: wrote figure.html ({len(els)} texts)'
    if not (a.measure or a.render):
        print(line)
        return
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    version, rows, bad, chart, bars, png = measure(doc, a.chrome, home, a.render)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\tink\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}'] + r[2:]) + '\n')
    with open(out / 'bars_drawn.tsv', 'x') as f:
        f.write('bar\tratio\tleft\ttop\twidth\theight\tfill\n')
        for r in bars:
            f.write('\t'.join((f"{v:.2f}" if isinstance(v, float) else str(v)) for v in r) + '\n')
    small = min(r[1] * 560 / 1500 for r in rows)
    line += (f'; browser {version}; layout: {len(rows)} texts measured, smallest at 560 px {small:.2f} px, chart {chart[1]:.0f} px high '
             f'({chart[1] / 1500:.1%}), {len(bars)} bars read back, {len(bad)} faults')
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
