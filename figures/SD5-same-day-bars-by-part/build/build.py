"""Draws the picture from record/strings.tsv (the frames of the drawn texts), record/bars.tsv and record/cells.tsv: writes figure.html (the
page the picture is rendered from; the fonts written into it) and elements.tsv (every drawn text, filled from the record). The picture:
the red bar at the real calendar's ratio on an axis from 0 with ticks at 0, 1, 2 and 3 and a dashed rule at 1.0, and under it, in one
grey, a bar for each kind of committee and, after a wider gap, for the count without some lines, each against its own shuffles.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: every drawn
text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two texts' boxes overlapping,
and no text's box over a bar; nothing outside the page or inside its bottom margin; no number, and no "454 of the 1,317", broken across
two lines; the headline at most 3 lines, the sub-head at most 2, the foot at most 4; the chart at least 60% of the page's height; the
axis begins at 0 (the label 0 at the axis line's left end) and each tick's label stands at its value; the dashed rule stands at 1.0;
each bar starts at 0 and its length, read back from the page, equals its ratio on the axis's scale; the bar of every line is the one
red mark and every other bar is grey. It writes layout.tsv and bars_drawn.tsv. With --render it makes the same tests and then renders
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
B_H = 930
B_L, B_R = 30, 1290        # the axis inside the chart box
B_XMAX = 3.0
B_TICKS = (0, 1, 2, 3)
B_RULE_TOP = 26            # the label of the rule
B_REAL_Y, B_REAL_H = 150, 120
B_CHECKS_Y = 330
B_ROW0, B_ROW_STEP, B_ROW_H = 390, 78, 30
B_GAP = 30                 # the wider gap before the two bars that leave lines out (the three kinds add to every line; these two overlap them)
B_GAP_AT = 3
B_BAR_DY = 37              # a grey bar's top under the top of its label
B_BASE = 820               # the axis line
B_ROWS = ('campaign', 'joint', 'leadership', 'no_shares', 'no_big6')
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


def chart(E, C, t):
    bx = lambda v: B_L + v * (B_R - B_L) / B_XMAX
    r = float(C['main.ratio'])
    svg = [bar_rect('main', C['main.ratio'], bx(0), B_REAL_Y, bx(r) - bx(0), B_REAL_H, RED)]
    spans = []
    lab = [t('b.lab_real', 'lab red pap', f'left:{B_L}px;width:{CH_W - B_L}px;top:{B_REAL_Y - 72}px;white-space:nowrap'),
           t('b.val_real', 'val red', f'left:{bx(r) + 24:.2f}px;top:{B_REAL_Y + B_REAL_H / 2 - 65:.2f}px;white-space:nowrap'),
           t('b.checks', 'lab pap', f'left:{B_L}px;width:{CH_W - B_L}px;top:{B_CHECKS_Y}px')]
    for j, k in enumerate(B_ROWS):
        y = B_ROW0 + j * B_ROW_STEP + (B_GAP if j >= B_GAP_AT else 0)
        v = float(C[f'{k}.ratio'])
        svg.append(bar_rect(k, C[f'{k}.ratio'], bx(0), y + B_BAR_DY, bx(v) - bx(0), B_ROW_H, GREY))
        lab.append(t(f'b.lab_{k}', 'lab muted pap', f'left:{B_L}px;top:{y}px;white-space:nowrap'))
        lab.append(t(f'b.val_{k}', 'lab', f'left:{bx(v) + 14:.2f}px;top:{y + B_BAR_DY - 3}px;white-space:nowrap'))
        spans.append((y + B_BAR_DY, y + B_BAR_DY + B_ROW_H))
    # the dashed rule at 1.0: under the red bar from its label down to the head of the grey bars; over each grey bar across its own
    # height (so that it never runs between a label and its bar); and from the last grey bar down to the axis
    seg = lambda y1, y2: (f'<line x1="{bx(1):.2f}" x2="{bx(1):.2f}" y1="{y1:.2f}" y2="{y2:.2f}" stroke="{INK}" stroke-width="3" '
                          f'stroke-dasharray="10 7"/>')
    rule_under = f'<g data-mark="rule">{seg(B_RULE_TOP + 44, B_CHECKS_Y)}</g>'
    rule_over = f'<g data-mark="rule">{"".join(seg(a, b) for a, b in spans)}{seg(spans[-1][1], B_BASE)}</g>'
    ticks = ''.join(f'<line x1="{bx(v):.2f}" x2="{bx(v):.2f}" y1="{B_BASE}" y2="{B_BASE + 12}" stroke="{INK}" stroke-width="3"/>' for v in B_TICKS)
    axis = f'<line data-axis="base" x1="{B_L}" x2="{B_R}" y1="{B_BASE}" y2="{B_BASE}" stroke="{INK}" stroke-width="3"/>'
    lab.append(t('b.rule', 'lab', f'left:{bx(1) - 300:.2f}px;width:600px;top:{B_RULE_TOP}px;text-align:center;white-space:nowrap'))
    for v in B_TICKS:
        lab.append(t(f'tick.{v}', 'tick', f'left:{bx(v) - (0 if v == 0 else 60):.2f}px;width:{60 if v == 0 else 120}px;top:{B_BASE + 18}px;'
                                          f'text-align:{"left" if v == 0 else "center"}'))
    lab.append(t('b.scale', 'lab muted', f'left:0;width:{CH_W}px;top:{B_BASE + 58}px;text-align:center;font-weight:400'))
    return B_H, rule_under + ''.join(svg) + rule_over + axis + ticks, ''.join(lab)


def page(E, sizes, C, extra_css=''):
    def t(k, cls, style=''):
        return f'<div class="{cls}" style="font-size:{sizes[k]}px;{style}" data-el="{k}"><span class="t">{nb(E[k])}</span></div>'
    h, svg, lab = chart(E, C, t)
    feet = ''.join(t(k, 'f1' if k == 'foot1' else 'fx') for k in ('foot1', 'foot2'))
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
.pap .t{{background:{PAPER};padding-right:8px}}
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
  const rls = [...document.querySelectorAll('[data-mark="rule"]')].map(g => g.getBoundingClientRect());
  const rl = {left: Math.min(...rls.map(q => q.left)), width: Math.max(...rls.map(q => q.right)) - Math.min(...rls.map(q => q.left))};
  return [out, bad, [chart.top, chart.height], [base.left, base.top, base.width, base.height], bd, [rl.left, rl.width]];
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


def layout_faults(rows, bad, chart, base, bars, rule):
    R = {r[0]: r for r in rows}
    for el, n in MAX_LINES.items():
        if R[el][9] > n:
            bad.append(f'{el} has {R[el][9]} lines, more than {n}')
    feet = sum(R[k][9] for k in ('foot1', 'foot2') if k in R)
    if feet > FOOT_LINES:
        bad.append(f'the foot has {feet} lines, more than {FOOT_LINES}')
    if chart[1] < CHART_SHARE * 1500:
        bad.append(f'the chart is {chart[1]:.0f} px high, under {CHART_SHARE:.0%} of the page')
    unit = (B_R - B_L) / B_XMAX
    # the axis begins at 0: the label 0 at the axis line's left end; every tick's label at its value
    if 'tick.0' not in R:
        bad.append('the axis does not begin at 0 (no label 0)')
    elif abs(R['tick.0'][2] - base[0]) > 3:
        bad.append('the axis does not begin at 0 (the label 0 is not at the axis line\'s left end)')
    for v in B_TICKS[1:]:
        r = R.get(f'tick.{v}')
        if r is None or abs(r[2] + r[4] / 2 - (base[0] + v * unit)) > 3:
            bad.append(f'the label {v} does not stand at {v} on the axis')
    # the dashed rule at 1.0
    if abs(rule[0] + rule[1] / 2 - (base[0] + 1.0 * unit)) > 1:
        bad.append(f'the rule stands at {(rule[0] + rule[1] / 2 - base[0]) / unit:.3f}, not at 1.0')
    # each bar's length, read back from the page, against its ratio on the axis's scale; the one red mark
    for bid, ratio, left, top, w, h, f in bars:
        if abs(left - base[0]) > 1:
            bad.append(f'the bar {bid} does not start at 0')
        if abs(w - float(ratio) * unit) > 1:
            bad.append(f'the bar {bid} is {w / unit:.3f} long, not {ratio}')
        if f != (RED if bid == 'main' else GREY):
            bad.append(f'the bar {bid} is drawn in {f}, not {"the red" if bid == "main" else "the grey"}')
    # each grey bar's label stands nearer its own bar than the bar above it
    B = {b[0]: b for b in bars}
    above = 'main'
    for k in B_ROWS:
        lab, bar, up = R.get(f'b.lab_{k}'), B.get(k), B.get(above)
        if lab and bar and up:
            own, prev = bar[3] - (lab[3] + lab[5]), lab[3] - (up[3] + up[5])
            if own >= prev:
                bad.append(f'the label of {k} stands {own:.0f} px over its own bar and {prev:.0f} px under the bar above')
        above = k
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
        rows, bad, chart, base, bars, rule = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad, chart, base, bars, rule)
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
