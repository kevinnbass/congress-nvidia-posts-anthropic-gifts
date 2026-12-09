"""Draws the picture from record/strings.tsv (the frames of the drawn texts), record/bars.tsv and record/cells.tsv: writes figure.html
(the page the picture is rendered from; the fonts written into it) and elements.tsv (every drawn text, filled from the record). The
picture: one horizontal bar per employer on a ratio axis that begins at 0, a dashed rule at 1.0, the bars in order of their ratio, the
bars of Anthropic's and OpenAI's employees red and every other bar one grey, each bar's ratio printed at its end, the employer's name
at its start and the bar's counts beside it.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: every drawn
text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two texts' boxes overlapping,
and no text's box over a bar; nothing outside the page or inside its bottom margin; no number, and no "N of M", broken across two
lines; the headline at most 3 lines, the sub-head at most 3, the foot at most 4; the chart at least 60% of the page's height; the axis
begins at 0 (the label 0 under the bars' common start); the rule stands at 1.0; each bar, read back from the page, starts at 0 and is
as long as its ratio on the axis's scale; the red bars are Anthropic's and OpenAI's and no other. It writes layout.tsv and
bars_drawn.tsv. With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at
scale 2).
Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>]
Writes only new files in --outdir (refuses a file that exists) and removes nothing; --measure and --render also make a folder
browser_home there. Exit codes: 0 done; 1 a layout test failed; 3 no browser.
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
INK, MUTED, RULE, RED, GREY, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#a9aca6', '#f7f4ee'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
MIN_AT_560 = 8.5
SIDE = 56
BOTTOM_MARGIN = 22
CH_W = 1388
MAX_LINES = {'h1': 3, 'sub': 3}
FOOT_LINES = 4
CHART_SHARE = 0.60
RED_EMPLOYERS = ('anthropic', 'openai')
NAME_R = 226               # the names end here, right-aligned
X0 = 242                   # the axis at 0
XMAX = 2.2                 # the axis's end
X_END = 780
TICKS = (0, 1, 2)
PITCH, PITCH_RED = 40, 50  # a row's height; a red row's
BAR_H, BAR_H_RED = 24, 34
VAL_DX = 9
TXT_L = 835                # the bar's counts, left-aligned from here
TEST_R = 1388              # the test column, right-aligned to here
TEST_W = 60
HEAD_H = 34
NUM = re.compile(r'[0-9][0-9,]* of (?:the )?[0-9][0-9,]*|\$?[0-9][0-9,]*(?:\.[0-9]+)?')


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def cells(folder):
    out = {}
    bars = tsv(folder / 'record' / 'bars.tsv')
    for r in bars:
        for k, v in r.items():
            out[f'{r["bar"]}.{k}'] = v
    for r in tsv(folder / 'record' / 'cells.tsv'):
        out[r['id']] = r['value']
    return out, bars


def printed(v):
    return f'{int(v):,}' if re.fullmatch(r'[0-9]+', v) else v


def fill(frame, C):
    return re.sub(r'\{([a-z0-9_.]+)\}', lambda m: printed(C[m.group(1)]), frame)


def elements(folder):
    C, bars = cells(folder)
    return [dict(r, text=fill(r['frame'], C), rests_on='; '.join(re.findall(r'\{([a-z0-9_.]+)\}', r['frame'])))
            for r in tsv(folder / 'record' / 'strings.tsv')], C, bars


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def nb(text):
    """Escapes the text and sets every number, and every "N of M", in a span the style keeps on one line."""
    out, i = [], 0
    for m in NUM.finditer(text):
        out.append(escape(text[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(text[i:]))
    return ''.join(out)


def x(v):
    return X0 + v * (X_END - X0) / XMAX


def chart(E, bars, t):
    svg, lab = [], []
    lab.append(t('head.all', 'lab', 'left:0;top:0'))
    lab.append(t('col.test', 'lab', f'left:{TEST_R - 640}px;width:640px;top:0;text-align:right'))
    y = HEAD_H
    rule_top = y - 4
    for b in bars:
        k = b['bar']
        red = b['red'] == 'yes'
        pitch, bh = (PITCH_RED, BAR_H_RED) if red else (PITCH, BAR_H)
        cy = y + pitch / 2
        svg.append(f'<rect data-bar="{k}" data-ratio="{b["ratio"]}" x="{X0}" y="{cy - bh / 2:.2f}" '
                   f'width="{float(b["ratio"]) * (X_END - X0) / XMAX:.2f}" height="{bh}" fill="{RED if red else GREY}"/>')
        ns = float(E[f'{k}.name'][1])
        lab.append(t(f'{k}.name', 'lab', f'left:0;width:{NAME_R}px;top:{cy - ns * 0.6:.2f}px;line-height:{ns * 1.2:.1f}px;text-align:right'))
        vs = float(E[f'{k}.val'][1])
        lab.append(t(f'{k}.val', 'val red' if red else 'val', f'left:{x(float(b["ratio"])) + VAL_DX:.2f}px;top:{cy - vs * 0.5:.2f}px;line-height:{vs:.1f}px'))
        cs = float(E[f'{k}.counts'][1])
        lab.append(t(f'{k}.counts', 'cell', f'left:{TXT_L}px;width:{TEST_R - TEST_W - 10 - TXT_L}px;top:{cy - cs * 0.6:.2f}px;line-height:{cs * 1.2:.1f}px'))
        lab.append(t(f'{k}.test', 'cell', f'left:{TEST_R - TEST_W}px;width:{TEST_W}px;top:{cy - cs * 0.6:.2f}px;line-height:{cs * 1.2:.1f}px;text-align:right'))
        svg.append(f'<line x1="0" x2="{CH_W}" y1="{y + pitch - 0.75:.2f}" y2="{y + pitch - 0.75:.2f}" stroke="#ebe6dc" stroke-width="1.5"/>')
        y += pitch
    ax = y + 4
    svg.insert(0, f'<line data-rule="1" x1="{x(1):.2f}" x2="{x(1):.2f}" y1="{rule_top}" y2="{ax}" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 6"/>')
    svg.append(f'<line data-axis="base" x1="{X0}" x2="{X_END}" y1="{ax}" y2="{ax}" stroke="{INK}" stroke-width="3"/>')
    for v in TICKS:
        svg.append(f'<line data-tick="{v}" x1="{x(v):.2f}" x2="{x(v):.2f}" y1="{ax - 10}" y2="{ax}" stroke="{INK}" stroke-width="3"/>')
        lab.append(t(f'tick.{v}', 'tick', f'left:{x(v) - 30:.2f}px;width:60px;top:{ax + 12}px;text-align:center'))
    lab.append(t('rule', 'lab', f'left:{x(1) - 220:.2f}px;width:440px;top:{ax + 44}px;text-align:center'))
    lab.append(t('axis', 'lab muted', f'left:{x(1) + 240:.2f}px;top:{ax + 44}px;font-weight:400'))
    return ax + 76, ''.join(svg), ''.join(lab)


def page(E, sizes, bars, extra_css=''):
    def t(k, cls, style=''):
        return f'<div class="{cls}" style="font-size:{sizes[k]}px;{style}" data-el="{k}"><span class="t">{nb(E[k][0])}</span></div>'
    h, svg, lab = chart(E, bars, t)
    keys = t('key', 'key')
    feet = ''.join(t(k, 'f1' if k == 'foot1' else 'fx') for k in ('foot1', 'foot2') if k in E)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:40px {SIDE}px {BOTTOM_MARGIN}px;display:flex;flex-direction:column}}
.nb{{white-space:nowrap}}
.h1{{text-wrap:balance;font-weight:800;line-height:1.1;letter-spacing:-1px;padding-bottom:10px}}
.sub{{text-wrap:balance;font-weight:700;line-height:1.22;padding-bottom:6px}}
.key{{color:{MUTED};line-height:1.25;font-weight:400;text-wrap:pretty}}
.chart{{position:relative;width:{CH_W}px;height:{h}px;margin-top:12px;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}}
.chart [data-el]{{position:absolute;white-space:nowrap;line-height:1.2}}
.lab{{font-weight:700}} .name{{font-weight:700}}
.val{{font-weight:800;color:{INK};letter-spacing:-0.5px}} .cell{{font-weight:400}}
.muted{{color:{MUTED}}} .red{{color:{RED}}}
.tick{{font-weight:700;color:{MUTED}}}
.foot{{margin-top:auto;border-top:2px solid {RULE};padding-top:8px;line-height:1.28}}
.foot>div{{text-wrap:pretty}} .foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
{extra_css}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}{t('sub', 'sub')}{keys}</div>
<div class="chart" data-col="0"><svg class="marks" width="{CH_W}" height="{h}" viewBox="0 0 {CH_W} {h}">{svg}</svg>{lab}</div>
<div class="foot" data-col="0">{feet}</div>
</div></body></html>
"""


LAYOUT = """() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows: ' + wrap.scrollHeight);
  const els = [...document.querySelectorAll('[data-el]')];
  const bars = [...document.querySelectorAll('[data-bar]')];
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize);
    const t = e.querySelector('.t'), rs = [...t.getClientRects()].filter(q => q.width > 0.5);
    const lines = new Set(rs.map(q => Math.floor(q.top + 0.5))).size;
    const tr = t.getBoundingClientRect();
    const whole = x => Math.floor(x + 0.5);
    out.push([e.dataset.el, fs, whole(tr.left), whole(tr.top), whole(tr.width), whole(tr.height), whole(col.width), e.scrollWidth, e.clientWidth, lines,
              getComputedStyle(t).color, rs.map(q => [q.left, q.top, q.width, q.height])]);
    if (e.scrollWidth > e.clientWidth + 1 || tr.right > col.right + 1 || tr.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (tr.right > 1500 - %SIDE% + 1 || tr.left < %SIDE% - 1 || tr.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (tr.bottom > 1500 - %BM% + 1) bad.push('in the bottom margin: ' + e.dataset.el);
    for (const b of bars) {
      const q = b.getBoundingClientRect();
      for (const p of (e.closest('.chart') ? [tr] : rs)) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) { bad.push('a text over a bar: ' + e.dataset.el + ' and ' + b.dataset.bar); break; }
    }
  }
  // a text placed in the chart is one line: its box is its line box (the line height); other texts: the boxes of their lines
  const boxes = els.map(e => e.closest('.chart') ? [e.getBoundingClientRect()] : [...e.querySelector('.t').getClientRects()]);
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    let hit = false;
    for (const p of boxes[a]) for (const q of boxes[b]) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit = true;
    if (hit) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    if (rs.length > 1) bad.push('a number broken across lines: ' + s.textContent + ' in ' + s.closest('[data-el]').dataset.el);
  }
  const chart = document.querySelector('.chart').getBoundingClientRect();
  const base = document.querySelector('[data-axis="base"]').getBoundingClientRect();
  const rule = document.querySelector('[data-rule]').getBoundingClientRect();
  const ticks = [...document.querySelectorAll('[data-tick]')].map(q => { const r = q.getBoundingClientRect(); return [q.dataset.tick, r.left + r.width / 2]; });
  const bd = bars.map(b => { const q = b.getBoundingClientRect(); return [b.dataset.bar, b.dataset.ratio, q.left, q.top, q.width, q.height, b.getAttribute('fill')]; });
  return [out, bad, [chart.top, chart.height], [base.left, base.top, base.width, base.height], bd, [rule.left + rule.width / 2], ticks];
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


def layout_faults(rows, bad, chart_box, base, bars, rule, ticks):
    R = {r[0]: r for r in rows}
    for el, n in MAX_LINES.items():
        if R[el][9] > n:
            bad.append(f'{el} has {R[el][9]} lines, more than {n}')
    feet = sum(R[k][9] for k in ('foot1', 'foot2') if k in R)
    if feet > FOOT_LINES:
        bad.append(f'the foot has {feet} lines, more than {FOOT_LINES}')
    if chart_box[1] < CHART_SHARE * 1500:
        bad.append(f'the chart is {chart_box[1]:.0f} px high, under {CHART_SHARE:.0%} of the page')
    for el, r in R.items():
        if el.startswith(('all.', 'big.', 'tick.', 'head.', 'col.', 'rule', 'axis')) and r[9] > 1:
            bad.append(f'{el} breaks onto {r[9]} lines')
    unit = (X_END - X0) / XMAX
    left0 = base[0]
    if 'tick.0' not in R or abs(R['tick.0'][2] + R['tick.0'][4] / 2 - left0) > 3:
        bad.append('the axis does not begin at 0 (the label 0 is not under the bars\' common start)')
    t = dict(ticks)
    if abs(t.get('0', -99) - left0) > 1.5:
        bad.append('the tick at 0 is not at the axis\'s start')
    if abs(rule[0] - (left0 + unit)) > 1.5 or abs(t.get('1', -99) - rule[0]) > 1.5:
        bad.append(f'the rule is not at 1.0 ({(rule[0] - left0) / unit:.3f})')
    for bid, ratio, left, top, w, h, f in bars:
        if abs(left - left0) > 1:
            bad.append(f'the bar {bid} does not start at 0')
        if abs(w - float(ratio) * unit) > 1:
            bad.append(f'the bar {bid} is {w / unit:.3f} long, not {ratio}')
        red = bid.split('.')[1] in RED_EMPLOYERS
        if (f.lower() == RED) != red:
            bad.append(f'the bar {bid} is {"red" if f.lower() == RED else "not red"}')
    for el, fs, *_ in rows:
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {fs * 560 / 1500:.2f} px')
    return bad


def make(folder, extra_css=''):
    els, C, bars = elements(folder)
    E = {r['element_id']: (r['text'], r['size_px_on_1500']) for r in els}
    sizes = {r['element_id']: r['size_px_on_1500'] for r in els}
    return page(E, sizes, bars, extra_css), els


def measure(doc, chrome, home, render):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, chrome, home)
        version = b.version
        rows, bad, chart_box, base, bars, rule, ticks = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad, chart_box, base, bars, rule, ticks)
        png = pg.screenshot(animations='disabled') if (render and not bad) else None
        b.close()
    return version, rows, bad, chart_box, bars, png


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
    version, rows, bad, chart_box, bars, png = measure(doc, a.chrome, home, a.render)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\tink\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}'] + r[2:11]) + '\n')
    with open(out / 'bars_drawn.tsv', 'x') as f:
        f.write('bar\tratio\tleft\ttop\twidth\theight\tfill\n')
        for r in bars:
            f.write('\t'.join((f"{v:.2f}" if isinstance(v, float) else str(v)) for v in r) + '\n')
    small = min(r[1] * 560 / 1500 for r in rows)
    line += (f'; browser {version}; layout: {len(rows)} texts measured, smallest at 560 px {small:.2f} px, chart {chart_box[1]:.0f} px high '
             f'({chart_box[1] / 1500:.1%}), {len(bars)} bars read back, {len(bad)} faults')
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
