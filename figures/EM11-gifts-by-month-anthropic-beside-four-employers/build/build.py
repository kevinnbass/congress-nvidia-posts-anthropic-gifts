"""Draws the picture from record/strings.tsv (the frames of the drawn texts), record/cells.tsv and record/months.tsv (basis drawn):
writes figure.html (the page the picture is rendered from; the fonts written into it) and elements.tsv (every drawn text, filled from
the record). The picture: one pair of bars a month, January 2025 to November 2026, on one dollar axis that begins at 0: a red bar for
the people who list Anthropic as their employer and, to its left, a grey bar for the people who list Google, Microsoft, Goldman Sachs or
Amazon as their employer, together; the two years apart; each month's name under its pair and each year under its months; the value of
the red bars over $500,000 printed above them; each year's Anthropic total printed once.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: every drawn
text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column, outside the page or in its
bottom margin; no two texts' boxes overlapping, and no text's box over a bar; no number broken across two lines; the headline at most
3 lines, the sub-head at most 3, the foot at most 4; the chart at least 60% of the page's height; each bar, read back from the page,
starts on the axis at 0 and is as tall as its record value on the axis's scale; each axis value stands at its height; the red bars are
Anthropic's and no other; each printed value stands above its own bar. It writes layout.tsv and bars_drawn.tsv. With --render it makes
the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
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
INK, MUTED, RULE, GRID, RED, GREY, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#e6e0d4', '#c8321f', '#b4b6b0', '#f7f4ee'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
MIN_AT_560 = 8.5
SIDE = 56
BOTTOM_MARGIN = 22
CH_W = 1388
MAX_LINES = {'h1': 3, 'sub': 3}
FOOT_LINES = 4
CHART_SHARE = 0.60
YL_R = 86                  # the axis values end here, right-aligned
X0 = 100                   # the plot's left edge
YEAR_GAP = 34              # the space between the two years
BASE = 836                 # the axis at $0, from the chart's top
SCALE = 262.0              # pixels per $1,000,000
TICKS = (0, 500000, 1000000, 1500000, 2000000)
GREY_W, RED_W, PAIR_GAP = 16, 26, 4
XLAB_DY, YEAR_DY = 10, 44
MARK_DY = 86               # the bracket under the October and November bars, below the axis
CH_H = BASE + 122
MARKED = ('2026-10', '2026-11')
NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?%?(?: million)?')
MONTHS = [f'{y}-{m:02d}' for y in (2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 11)]


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def record(folder):
    C = {r['id']: r['value'] for r in tsv(folder / 'record' / 'cells.tsv')}
    M = {}
    for r in tsv(folder / 'record' / 'months.tsv'):
        if r['basis'] == 'drawn' and r['employer'] in ('anthropic', 'the_four_together'):
            M[(r['employer'], r['month'])] = r['net_dollars']
    return C, M


def fill(frame, C):
    return re.sub(r'\{([a-z0-9_.]+)\}', lambda m: C[m.group(1)], frame)


def elements(folder):
    C, M = record(folder)
    return [dict(r, text=fill(r['frame'], C), rests_on='; '.join(re.findall(r'\{([a-z0-9_.]+)\}', r['frame'])))
            for r in tsv(folder / 'record' / 'strings.tsv')], C, M


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def nb(text):
    """Escapes the text and sets every number (with its dollar sign, per cent sign or 'million') in a span the style keeps on one line."""
    out, i = [], 0
    for m in NUM.finditer(text):
        out.append(escape(text[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(text[i:]))
    return ''.join(out)


def slot_w():
    return (CH_W - X0 - YEAR_GAP) / len(MONTHS)


def slot_left(i):
    return X0 + i * slot_w() + (YEAR_GAP if MONTHS[i] >= '2026-01' else 0)


def y(v):
    return BASE - v * SCALE / 1e6


def chart(E, M, t):
    svg, lab = [], []
    sw = slot_w()
    for v in TICKS:
        svg.append(f'<line data-grid="{v}" x1="{X0}" x2="{CH_W}" y1="{y(v):.2f}" y2="{y(v):.2f}" stroke="{GRID if v else INK}" stroke-width="{1.5 if v else 3}"/>')
        lab.append(t(f'y.{v}', 'tick', f'left:0;width:{YL_R}px;top:{y(v) - 16:.2f}px;line-height:32px;text-align:right'))
    gx = slot_left(12) - YEAR_GAP / 2
    svg.append(f'<line data-yeargap="1" x1="{gx:.2f}" x2="{gx:.2f}" y1="{y(TICKS[-1]) - 10:.2f}" y2="{BASE + 70}" stroke="{RULE}" stroke-width="2"/>')
    for i, mo in enumerate(MONTHS):
        left = slot_left(i)
        pair = GREY_W + PAIR_GAP + RED_W
        gl = left + (sw - pair) / 2
        rl = gl + GREY_W + PAIR_GAP
        for who, x_, w_, fill_ in (('the_four_together', gl, GREY_W, GREY), ('anthropic', rl, RED_W, RED)):
            v = float(M[(who, mo)])
            h = max(v, 0) * SCALE / 1e6
            svg.append(f'<rect data-bar="{who}.{mo}" data-value="{M[(who, mo)]}" x="{x_:.2f}" y="{BASE - h:.2f}" width="{w_}" height="{h:.2f}" fill="{fill_}"/>')
        lab.append(t(f'x.{mo}', 'month', f'left:{left:.2f}px;width:{sw:.2f}px;top:{BASE + XLAB_DY}px;text-align:center'))
        top_red = BASE - max(float(M[('anthropic', mo)]), 0) * SCALE / 1e6
        for k, cls in ((f'val.{mo}', 'val vert'), ('nov.part' if mo == '2026-11' else None, 'note vert')):
            if k and k in E:
                fs = float(E[k][1])
                lab.append(t(k, cls, f'left:{rl + RED_W / 2 - fs * 0.6:.2f}px;width:{fs * 1.2:.1f}px;bottom:{CH_H - top_red + 8:.2f}px;line-height:{fs * 1.2:.1f}px', vertical=True))
    for yr, first, last in (('2025', 0, 11), ('2026', 12, len(MONTHS) - 1)):
        a, b = slot_left(first), slot_left(last) + sw
        lab.append(t(f'x.year.{yr}', 'year', f'left:{a:.2f}px;width:{b - a:.2f}px;top:{BASE + YEAR_DY}px;text-align:center'))
    a, b = slot_left(0), slot_left(11) + sw
    lab.append(t('year.2025', 'ytot', f'left:{a:.2f}px;width:{b - a:.2f}px;top:{y(850000) - 20:.2f}px;text-align:center'))
    a, b = slot_left(MONTHS.index(MARKED[0])) + 2, slot_left(MONTHS.index(MARKED[-1])) + sw - 2
    my = BASE + MARK_DY
    svg.append(f'<path data-mark="{" ".join(MARKED)}" d="M{a:.2f} {my - 12} V{my} H{b:.2f} V{my - 12}" fill="none" stroke="{MUTED}" stroke-width="3"/>')
    lab.append(t('mark.octnov', 'note', f'left:{CH_W - 760}px;width:{760 - (CH_W - b)}px;top:{my + 6}px;text-align:right'))
    a = slot_left(12)
    lab.append(t('year.2026', 'ytot two', f'left:{a + 4:.2f}px;width:300px;top:{y(2000000) - 4:.2f}px'))
    return ''.join(svg), ''.join(lab)


def page(E, M):
    def t(k, cls, style='', vertical=False):
        inner = nb(E[k][0])
        return f'<div class="{cls}" style="font-size:{E[k][1]}px;{style}" data-el="{k}"><span class="t">{inner}</span></div>'
    svg, lab = chart(E, M, t)
    keys = (f'<div class="keys" data-col="0"><div class="keyrow"><i style="background:{RED}"></i>{t("key.a", "key")}</div>'
            f'<div class="keyrow"><i style="background:{GREY}"></i>{t("key.b", "key")}</div></div>')
    feet = ''.join(t(k, 'f1' if k == 'foot1' else 'fx') for k in ('foot1', 'foot2'))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:34px {SIDE}px {BOTTOM_MARGIN}px;display:flex;flex-direction:column}}
.nb{{white-space:nowrap}}
.big{{font-weight:800;color:{RED};line-height:1.16;letter-spacing:-2px;padding-bottom:6px}}
.h1{{text-wrap:balance;font-weight:800;line-height:1.14;letter-spacing:-0.5px;padding-bottom:8px}}
.sub{{font-weight:700;line-height:1.2;padding-bottom:8px}}
.keys{{display:flex;flex-direction:row;flex-wrap:nowrap;gap:34px}}
.keyrow{{display:flex;align-items:center;gap:12px}} .keyrow i{{display:inline-block;width:26px;height:26px;flex:0 0 26px}}
.key{{color:{INK};line-height:1.25;font-weight:400}}
.chart{{position:relative;width:{CH_W}px;height:{CH_H}px;margin-top:14px;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}}
.chart [data-el]{{position:absolute;white-space:nowrap;line-height:1.2}}
.tick{{font-weight:700;color:{MUTED}}} .month{{font-weight:700;color:{MUTED}}} .year{{font-weight:800;color:{INK}}}
.val{{font-weight:800;color:{INK}}} .note{{font-weight:700;color:{MUTED}}}
.vert{{writing-mode:vertical-rl;transform:rotate(180deg)}}
.ytot{{font-weight:800;color:{RED}}} .chart .two{{white-space:normal;line-height:1.2}}
.foot{{margin-top:auto;border-top:2px solid {RULE};padding-top:8px;line-height:1.28}}
.foot>div{{text-wrap:pretty}} .foot .f1{{color:{MUTED}}} .foot .fx{{color:{MUTED};font-weight:700}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('big', 'big')}{t('h1', 'h1')}{t('sub', 'sub')}{keys}</div>
<div class="chart" data-col="0"><svg class="marks" width="{CH_W}" height="{CH_H}" viewBox="0 0 {CH_W} {CH_H}">{svg}</svg>{lab}</div>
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
    const vert = e.classList.contains('vert');
    const lines = new Set(rs.map(q => Math.floor((vert ? q.left : q.top) + 0.5))).size;
    const tr = t.getBoundingClientRect();
    const whole = x => Math.floor(x + 0.5);
    out.push([e.dataset.el, fs, whole(tr.left), whole(tr.top), whole(tr.width), whole(tr.height), whole(col.width), e.scrollWidth, e.clientWidth, lines,
              getComputedStyle(t).color, rs.map(q => [q.left, q.top, q.width, q.height])]);
    if (!vert && (e.scrollWidth > e.clientWidth + 1) || tr.right > col.right + 1 || tr.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (tr.right > 1500 - %SIDE% + 1 || tr.left < %SIDE% - 1 || tr.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (tr.bottom > 1500 - %BM% + 1) bad.push('in the bottom margin: ' + e.dataset.el);
    for (const b of bars) {
      const q = b.getBoundingClientRect();
      if (q.height < 0.5) continue;
      for (const p of (e.closest('.chart') ? [tr] : rs)) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) { bad.push('a text over a bar: ' + e.dataset.el + ' and ' + b.dataset.bar); break; }
    }
  }
  const boxes = els.map(e => e.closest('.chart') ? [e.querySelector('.t').getBoundingClientRect()] : [...e.querySelector('.t').getClientRects()]);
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
  const grid = [...document.querySelectorAll('[data-grid]')].map(q => { const r = q.getBoundingClientRect(); return [q.dataset.grid, r.top + r.height / 2]; });
  const bd = bars.map(b => { const q = b.getBoundingClientRect(); return [b.dataset.bar, b.dataset.value, q.left, q.top, q.width, q.height, b.getAttribute('fill')]; });
  const mk = [...document.querySelectorAll('[data-mark]')].map(q => { const r = q.getBoundingClientRect(); return [q.dataset.mark, r.left, r.top, r.right, r.bottom]; });
  return [out, bad, [chart.top, chart.height], grid, bd, mk];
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


def layout_faults(rows, bad, chart_box, grid, bars, chart_top, mk):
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
        if (el.split('.')[0] in ('big', 'y', 'x', 'val', 'nov', 'key', 'mark') or el == 'year.2025') and r[9] > 1:
            bad.append(f'{el} breaks onto {r[9]} lines')
    g = dict(grid)
    base = chart_top + BASE
    for v in TICKS:
        if abs(g.get(str(v), -99) - (base - v * SCALE / 1e6)) > 1.5:
            bad.append(f'the axis line {v} is not at its height')
        tr = R[f'y.{v}']
        if abs(tr[3] + tr[5] / 2 - (base - v * SCALE / 1e6)) > 4:
            bad.append(f'the axis value {v} is not beside its line')
    tops = {}
    for bid, value, left, top, w, h, f in bars:
        v = max(float(value), 0.0)
        if abs(top + h - base) > 1:
            bad.append(f'the bar {bid} does not start on the axis at 0')
        if abs(h - v * SCALE / 1e6) > 1:
            bad.append(f'the bar {bid} is {h / SCALE * 1e6:.0f} high, not {value}')
        red = bid.startswith('anthropic.')
        if (f.lower() == RED) != red:
            bad.append(f'the bar {bid} is {"red" if f.lower() == RED else "not red"}')
        tops[bid] = (left, top, w)
    for el, r in R.items():
        if el.startswith('val.') or el == 'nov.part':
            mo = el[4:] if el.startswith('val.') else '2026-11'
            left, top, w = tops[f'anthropic.{mo}']
            if abs((r[2] + r[4] / 2) - (left + w / 2)) > 3 or not (0 <= top - (r[3] + r[5]) <= 14):
                bad.append(f'{el} does not stand above its bar')
    marked = [m for m in mk if m[0] == ' '.join(MARKED)]
    if len(mk) != 1 or len(marked) != 1:
        bad.append(f'the bracket of {MARKED} is drawn {len(marked)} times among {len(mk)} marks, not once')
    else:
        _, ml, mt, mr, mb = marked[0]
        for mo in MARKED:
            left, top, w = tops[f'anthropic.{mo}']
            gl = tops[f'the_four_together.{mo}'][0]
            if not (ml <= gl and left + w <= mr):
                bad.append(f'the bracket does not span both bars of {mo}')
        for mo in MONTHS:
            if mo not in MARKED:
                left, top, w = tops[f'anthropic.{mo}']
                if left < mr and ml < left + w:
                    bad.append(f'the bracket reaches the bar of {mo}')
        n = R['mark.octnov']
        if not (0 <= n[3] - mb <= 14) or abs((n[2] + n[4]) - mr) > 8:
            bad.append('mark.octnov does not stand under the bracket, ending at its right end')
        if mt < base + 1:
            bad.append('the bracket is not below the axis')
    if R['year.2026'][9] != 2:
        bad.append(f"year.2026 has {R['year.2026'][9]} lines, not 2")
    for el, fs, *_ in rows:
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f'too small at 560 pixels: {el} {fs * 560 / 1500:.2f} px')
    return bad


def make(folder):
    els, C, M = elements(folder)
    E = {r['element_id']: (r['text'], r['size_px_on_1500']) for r in els}
    return page(E, M), els


def measure(doc, chrome, home, render):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, chrome, home)
        version = b.version
        rows, bad, chart_box, grid, bars, mk = pg.evaluate(LAYOUT)
        bad = layout_faults(rows, bad, chart_box, grid, bars, chart_box[0], mk)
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
            f.write('\t'.join((r['element_id'], r['kind'], r['size_px_on_1500'], 'yes', r['text'], r['rests_on'] or 'typed'))
                    + '\n')
    line = f'build: wrote figure.html ({len(els)} texts)'
    if not (a.measure or a.render):
        print(line)
        return
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    version, rows, bad, chart_box, bars, png = measure(doc, a.chrome, home, a.render)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tfont_px_at_430\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\tink\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in [r[0], r[1], f'{r[1] * 560 / 1500:.2f}', f'{r[1] * 430 / 1500:.2f}'] + r[2:11]) + '\n')
    with open(out / 'bars_drawn.tsv', 'x') as f:
        f.write('bar\tvalue\tleft\ttop\twidth\theight\tfill\n')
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
