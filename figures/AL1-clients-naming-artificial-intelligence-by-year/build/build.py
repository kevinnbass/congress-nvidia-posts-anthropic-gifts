"""Draws the picture from record/strings.tsv (the frames of the drawn texts) and record/cells.tsv: writes figure.html (the page the picture
is rendered from, its fonts written into it) and elements.tsv (every drawn text, filled from the record). The picture: one bar a year,
2016 to 2025, from an axis at 0, its number above it and its year under it; the bar of 2025 red, the others grey; one dashed line at the
start of 2023 with the date of the first report of a client named Anthropic.
With --measure it opens the page in Chrome through Playwright for Python and tests the layout: every text at least 8.5 pixels high when
the picture is 560 pixels wide; no text outside the page or over a bar or another text; no number broken across lines; the headline at
most 3 lines, the foot one line; the chart at least 60% of the page; each bar, read back from the page, as tall as its value on one
scale from 0; each number above its own bar; the line between the bars of 2022 and 2023. With --render it makes the same tests and then
writes figure.png, 3000 by 3000 pixels (a 1500 by 1500 page at scale 2).
Usage: python3 -I -B build/build.py --outdir <new folder> [--measure | --render] [--chrome <path to the browser>]
It writes only new files in --outdir (it refuses a file that exists) and removes nothing; --measure and --render also write layout.tsv and
bars_drawn.tsv and make a folder browser_home there. Exit codes: 0 done; 1 a layout test failed; 3 no browser.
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
INK, MUTED, RULE, RED, GREY, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#a9aca5', '#f7f4ee'
YEARS = [str(y) for y in range(2016, 2026)]
SIDE, CH_W, CH_H, BASE = 56, 1388, 980, 918
SCALE = 0.855              # pixels for one client
SLOT = CH_W / len(YEARS)
BAR_W = 104
MIN_AT_560 = 8.5
MARK_AFTER = '2022'        # the dashed line stands between this bar and the next


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def elements(folder):
    C = {r['id']: r['value'] for r in tsv(folder / 'record' / 'cells.tsv')}
    return [dict(r, text=re.sub(r'\{([a-z0-9_]+)\}', lambda m: C[m.group(1)], r['frame']), rests_on='; '.join(re.findall(r'\{([a-z0-9_]+)\}', r['frame'])))
            for r in tsv(folder / 'record' / 'strings.tsv')], C


def fonts():
    return '\n'.join(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b64encode((HERE / "fonts" / n).read_bytes()).decode()}) format("opentype");font-display:block}}'
                     for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')))


def nb(text):
    return re.sub(r'[0-9][0-9,]*', lambda m: f'<span class="nb">{m.group(0)}</span>', escape(text))


def page(els, C):
    E = {r['element_id']: r for r in els}

    def t(k, cls, style=''):
        return f'<div class="{cls}" style="font-size:{E[k]["size_px_on_1500"]}px;{style}" data-el="{k}"><span class="t">{nb(E[k]["text"])}</span></div>'
    svg, lab = [], []
    for i, y in enumerate(YEARS):
        h = int(C[f'clients_{y}']) * SCALE
        left = i * SLOT
        svg.append(f'<rect data-bar="{y}" data-value="{C[f"clients_{y}"]}" x="{left + (SLOT - BAR_W) / 2:.2f}" y="{BASE - h:.2f}" width="{BAR_W}" height="{h:.2f}" fill="{RED if y == "2025" else GREY}"/>')
        lab.append(t(f'val.{y}', 'val' + (' hot' if y == '2025' else ''), f'left:{left:.2f}px;width:{SLOT:.2f}px;bottom:{CH_H - BASE + h + 6:.2f}px'))
        lab.append(t(f'x.{y}', 'yr', f'left:{left:.2f}px;width:{SLOT:.2f}px;top:{BASE + 10}px'))
    mx = (YEARS.index(MARK_AFTER) + 1) * SLOT
    svg.append(f'<line data-axis="0" x1="0" x2="{CH_W}" y1="{BASE}" y2="{BASE}" stroke="{INK}" stroke-width="3"/>')
    svg.append(f'<line data-mark="{MARK_AFTER}" x1="{mx:.2f}" x2="{mx:.2f}" y1="270" y2="{BASE}" stroke="{INK}" stroke-width="3" stroke-dasharray="10 9"/>')
    lab.append(t('mark', 'mark', f'left:{mx - 415:.2f}px;width:395px;top:268px'))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:30px {SIDE}px 22px;display:flex;flex-direction:column}}
.nb{{white-space:nowrap}}
.big{{font-weight:800;color:{RED};line-height:1.22;letter-spacing:-4px}}
.h1{{font-weight:800;line-height:1.16;letter-spacing:-0.8px;text-wrap:balance}}
.rule{{font-weight:700;color:{MUTED};line-height:1.2;margin-top:18px}}
.chart{{position:relative;width:{CH_W}px;height:{CH_H}px;margin-top:auto;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}}
.chart [data-el]{{position:absolute;line-height:1.2;text-align:center}}
.val{{font-weight:800}} .hot{{color:{RED}}} .yr{{font-weight:700;color:{MUTED}}}
.chart .mark{{font-weight:700;text-align:right}}
.foot{{margin-top:12px;border-top:2px solid {RULE};padding-top:8px;line-height:1.25;color:{MUTED};letter-spacing:-0.35px}}
</style></head><body><div class="wrap">
{t('big', 'big')}{t('h1', 'h1')}{t('rule', 'rule')}
<div class="chart"><svg class="marks" width="{CH_W}" height="{CH_H}" viewBox="0 0 {CH_W} {CH_H}">{''.join(svg)}</svg>{''.join(lab)}</div>
{t('foot', 'foot')}
</div></body></html>
"""


READ = """() => {
  const box = q => [q.left, q.top, q.right, q.bottom];
  const els = [...document.querySelectorAll('[data-el]')].map(e => { const t = e.querySelector('.t');
    const rs = [...t.getClientRects()].filter(q => q.width > 0.5);
    return {id: e.dataset.el, fs: parseFloat(getComputedStyle(e).fontSize), rects: rs.map(box), box: box(t.getBoundingClientRect()),
            lines: new Set(rs.map(q => Math.round(q.bottom / 4))).size, ink: getComputedStyle(t).color,
            broken: [...e.querySelectorAll('.nb')].some(s => s.getClientRects().length > 1)}; });
  const w = document.querySelector('.wrap'), c = document.querySelector('.chart').getBoundingClientRect();
  return {els, over: w.scrollHeight > 1501 || w.scrollWidth > 1501, chart: box(c),
    bars: [...document.querySelectorAll('[data-bar]')].map(b => ({year: b.dataset.bar, value: b.dataset.value, box: box(b.getBoundingClientRect()), fill: b.getAttribute('fill')})),
    marks: [...document.querySelectorAll('[data-mark]')].map(b => box(b.getBoundingClientRect())), axis: box(document.querySelector('[data-axis]').getBoundingClientRect())};
}"""


def hit(p, q):
    return p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1


def faults(d, C):
    bad = ['the page overflows'] if d['over'] else []
    R = {e['id']: e for e in d['els']}
    top = {b['year']: b['box'] for b in d['bars']}
    if sorted(top) != YEARS or len(d['bars']) != len(YEARS):
        bad.append('not one bar a year')
    for e in d['els']:
        if e['fs'] * 560 / 1500 < MIN_AT_560:
            bad.append(f"too small at 560 pixels: {e['id']}")
        if e['box'][0] < SIDE - 1 or e['box'][2] > 1500 - SIDE + 1 or e['box'][1] < 0 or e['box'][3] > 1500 - 14:
            bad.append(f"outside the page: {e['id']}")
        if e['broken']:
            bad.append(f"a number broken across lines: {e['id']}")
        if e['lines'] > {'h1': 3, 'mark': 3}.get(e['id'], 1):
            bad.append(f"{e['id']} has {e['lines']} lines")
        for b in d['bars']:
            if any(hit(r, b['box']) for r in e['rects']):
                bad.append(f"a text over a bar: {e['id']} and {b['year']}")
        for m in d['marks']:
            if any(r[0] < m[2] and m[0] < r[2] and r[1] < m[3] and m[1] < r[3] for r in e['rects']):
                bad.append(f"a text over the dashed line: {e['id']}")
    for i, a in enumerate(d['els']):
        for b in d['els'][i + 1:]:
            if any(hit(p, q) for p in a['rects'] for q in b['rects']):
                bad.append(f"overlap: {a['id']} and {b['id']}")
    base = d['chart'][1] + BASE
    for b in d['bars']:
        v = int(C[f"clients_{b['year']}"])
        if str(v) != b['value'] or abs(b['box'][3] - base) > 1 or abs(b['box'][3] - b['box'][1] - v * SCALE) > 1:
            bad.append(f"the bar {b['year']} is not its value on the scale")
        if (b['fill'] == RED) != (b['year'] == '2025'):
            bad.append(f"the bar {b['year']} has the wrong colour")
        n = R[f"val.{b['year']}"]['box']
        if abs((n[0] + n[2]) / 2 - (b['box'][0] + b['box'][2]) / 2) > 3 or not 0 <= b['box'][1] - n[3] <= 16:
            bad.append(f"the number of {b['year']} is not above its bar")
    if len(d['marks']) != 1 or not top['2022'][2] < d['marks'][0][0] < top['2023'][0]:
        bad.append('the dashed line is not between the bars of 2022 and 2023')
    if d['chart'][3] - d['chart'][1] < 0.6 * 1500:
        bad.append('the chart is under 60% of the page')
    return bad


def measure(doc, C, chrome, home, render):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('no browser: Playwright for Python is not installed')
        sys.exit(3)
    if chrome and not os.access(chrome, os.X_OK):
        print(f'no browser: {chrome} is not there')
        sys.exit(3)
    with sync_playwright() as pw:
        kw = {'executable_path': chrome} if chrome else {}
        try:
            b = pw.chromium.launch(args=['--headless=new', '--disable-crash-reporter'], env=dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / 'c'), XDG_CACHE_HOME=str(home / 'k')), **kw)
        except Exception as e:
            print(f'no browser: {type(e).__name__} {str(e)[:300]}')
            sys.exit(3)
        pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        pg.set_content(doc)
        if not pg.evaluate("""async () => { const w=[400,700,800]; await Promise.all(w.map(x=>document.fonts.load(x+' 24px "Card Inter"'))); await document.fonts.ready;
                return w.every(x=>document.fonts.check(x+' 24px "Card Inter"')); }"""):
            sys.exit('build: the fonts of build/fonts/ were not applied')
        d = pg.evaluate(READ)
        bad = faults(d, C)
        png = pg.screenshot(animations='disabled') if render and not bad else None
        v = b.version
        b.close()
    return v, d, bad, png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ['figure.html', 'elements.tsv'] + (['layout.tsv', 'bars_drawn.tsv'] if a.measure or a.render else []) + (['figure.png'] if a.render else []):
        if (out / n).exists():
            sys.exit(f'refused: {n} exists')
    els, C = elements(FOLDER)
    doc = page(els, C)
    (out / 'figure.html').write_text(doc, encoding='utf-8')
    with open(out / 'elements.tsv', 'x', encoding='utf-8') as f:
        f.write('element_id\tkind\tsize_px_on_1500\ttext\trests_on\n')
        for r in els:
            f.write('\t'.join((r['element_id'], r['kind'], r['size_px_on_1500'], r['text'], r['rests_on'] or 'typed')) + '\n')
    line = f'build: wrote figure.html ({len(els)} texts)'
    if not (a.measure or a.render):
        print(line)
        return
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    v, d, bad, png = measure(doc, C, a.chrome, home, a.render)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tpx_on_1500\tpx_at_560\tpx_at_430\tleft\ttop\tright\tbottom\tlines\tink\n')
        for e in d['els']:
            f.write('\t'.join([e['id'], f"{e['fs']:g}", f"{e['fs'] * 560 / 1500:.2f}", f"{e['fs'] * 430 / 1500:.2f}"] + [f'{x:.1f}' for x in e['box']] + [str(e['lines']), e['ink']]) + '\n')
    with open(out / 'bars_drawn.tsv', 'x') as f:
        f.write('year\tvalue\tleft\ttop\tright\tbottom\tfill\n')
        for b in d['bars']:
            f.write('\t'.join([b['year'], b['value']] + [f'{x:.1f}' for x in b['box']] + [b['fill']]) + '\n')
    line += f"; browser {v}; {len(d['els'])} texts measured, smallest {min(e['fs'] for e in d['els']) * 560 / 1500:.2f} px at 560; {len(d['bars'])} bars read back; {len(bad)} faults"
    for x in bad:
        print('  LAYOUT', x)
    if png:
        if struct.unpack('>II', png[16:24]) != (3000, 3000):
            sys.exit('build: the picture is not 3000 by 3000')
        (out / 'figure.png').write_bytes(png)
        line += '; picture 3000x3000'
    print(line)
    print('build:', 'FAIL' if bad else 'PASS')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
