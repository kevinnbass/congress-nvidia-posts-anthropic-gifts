"""Draws the picture from record/strings.tsv (the frames of the drawn texts), record/cells.tsv and record/quarters.tsv: writes
figure.html (the page the picture is rendered from; the fonts written into it) and elements.tsv (every drawn text, filled from the
record). The picture: one bar a quarter, January 2025 to Dec. 4, 2026, as tall as the AI bills introduced in it, on an axis that begins at
0; each bar split by the party of the bill's sponsor (blue Democratic, red Republican, grey Independent); the count printed above every
bar and the quarter under it; the last quarter, which is not whole, drawn pale, with its last day in its label.
--view month draws the second view, the same bills by month from record/months.tsv (the last month pale).
With --measure it opens the page in Chrome through Playwright for Python and tests the layout without writing a picture: no text
outside the page; no two texts overlapping and no text over a bar; every text at least 8.5 pixels high when the picture is shown 560
pixels wide; the headline at most 3 lines, each of its sentences on a line of its own, the rule line at most 2, the note on the share at most 5 (no count in it breaks), the foot at most 2; every other label on one line; each part of a bar,
read back from the page, as tall as its record value on the scale and standing on the part below it, the lowest on the axis; each printed
count above its own bar; the pale bar is the last and no other. With --render it makes the same tests and then renders figure.png
(3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
Usage: python3 -I -B build/build.py --outdir <folder> [--view quarter|month] [--measure | --render] [--chrome <path to the browser>]
It refuses a file that exists and removes nothing; --measure and --render also make a folder browser_home there.
Exit codes: 0 done; 1 a layout test failed; 3 no browser.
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
INK, MUTED, RULE, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#f7f4ee'
BLUE, RED, GREY = '#24578f', '#c8321f', '#8b908a'
PARTS = (('democratic', BLUE), ('republican', RED), ('independent', GREY))
SIDE = 56
W = 1500 - 2 * SIDE
MIN_AT_560 = 8.5
MAX_LINES = {'h1': 3, 'sub': 2, 'foot': 2, 'share': 5}
VIEW = {'quarter': dict(table='quarters', chart_h=930, base=790, scale=10.2, bar=0.74, gap=26), 'month': dict(table='months', chart_h=930, base=790, scale=18.0, bar=0.78, gap=20)}
PALE = '0.5'
SHARE_ENDS = ('of any kind,', 'in the first', ')', 'third quarter')
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def elements(folder, view):
    C = {r['id']: r['value'] for r in tsv(folder / 'record' / 'cells.tsv')}
    return [dict(r, text=re.sub(r'\{([a-z0-9_]+)\}', lambda m: C[m.group(1)], r['frame']), rests_on='; '.join(re.findall(r'\{([a-z0-9_]+)\}', r['frame'])))
            for r in tsv(folder / 'record' / 'strings.tsv') if r['view'] in ('both', view)]


def bars(folder, view):
    t = VIEW[view]['table']
    return [(r[t[:-1]], [int(r[p]) for p, _ in PARTS], int(r['ai_bills']), r['whole'] == 'yes') for r in tsv(folder / 'record' / f'{t}.tsv')]


def fonts():
    return '\n'.join(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b64encode((HERE / "fonts" / n).read_bytes()).decode()}) format("opentype");font-display:block}}'
                     for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')))


def page(els, B, view):
    E = {r['element_id']: r for r in els}
    v = VIEW[view]
    slot = (W - v['gap']) / len(B)

    def t(k, cls, style=''):
        words = escape(E[k]['text'], quote=False)
        if k == 'h1':
            words = words.replace('. ', '.<br>')
        if k == 'share':   # five lines; a share and its division never break
            for end in SHARE_ENDS:
                words = words.replace(end + ' ', end + '<br>')
        return f'<div class="{cls}" style="font-size:{E[k]["size_px_on_1500"]}px;{style}" data-el="{k}"><span class="t">{words}</span></div>'
    svg, lab = [], []
    for i, (k, parts, n, whole) in enumerate(B):
        left = i * slot + (v['gap'] if k >= '2026' else 0)
        x, w, top = left + slot * (1 - v['bar']) / 2, slot * v['bar'], v['base']
        for (p, colour), c in zip(PARTS, parts):
            if c:
                top -= c * v['scale']
                svg.append(f'<rect data-bar="{k}" data-part="{p}" data-value="{c}" x="{x:.2f}" y="{top:.2f}" width="{w:.2f}" height="{c * v["scale"]:.2f}" fill="{colour}" opacity="{1 if whole else PALE}"/>')
        fs = int(E[f'val.{k}']['size_px_on_1500'])
        lab.append(t(f'val.{k}', 'val', f'left:{left:.2f}px;width:{slot:.2f}px;top:{top - fs * 1.22:.2f}px;line-height:{fs * 1.22:.1f}px'))
        lab.append(t(f'x.{k}', 'x' if whole else 'x part', f'left:{left:.2f}px;width:{slot:.2f}px;top:{v["base"] + 10}px'))
    half = len(B) // 2
    for y, a in (('2025', 0), ('2026', half * slot + v['gap'])):
        svg.append(f'<line x1="{a + 8:.2f}" x2="{a + half * slot - 8:.2f}" y1="{v["base"] + 72}" y2="{v["base"] + 72}" stroke="{MUTED}" stroke-width="2"/>')
        lab.append(t(f'year.{y}', 'year', f'left:{a:.2f}px;width:{half * slot:.2f}px;top:{v["base"] + 76}px'))
    svg.append(f'<line data-axis="0" x1="0" x2="{W}" y1="{v["base"]}" y2="{v["base"]}" stroke="{INK}" stroke-width="3"/>')
    if 'share' in E:
        lab.append(t('share', 'share', 'left:0;width:640px;top:56px'))
    keys = ''.join(f'<div class="keyrow"><i style="background:{c}"></i>{t(k, "key")}</div>' for k, c in (('key.d', BLUE), ('key.r', RED)))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>AI bills of the 119th Congress</title><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:36px {SIDE}px 24px;display:flex;flex-direction:column}}
.head{{display:flex;align-items:center;gap:44px;height:274px}}
.big{{font-weight:800;line-height:1;letter-spacing:-10px;white-space:nowrap}}
.h1{{font-weight:800;line-height:1.12;letter-spacing:-1px}}
.sub{{color:{MUTED};line-height:1.3;margin-top:12px;text-wrap:balance}}
.keys{{display:flex;gap:56px;margin-top:22px}}
.keyrow{{display:flex;align-items:center;gap:14px}} .keyrow i{{display:inline-block;width:34px;height:34px}} .key{{font-weight:700;line-height:1.2}}
.chart{{position:relative;width:{W}px;height:{v['chart_h']}px;margin-top:8px;flex:0 0 auto}}
.marks{{position:absolute;left:0;top:0}} .chart [data-el]{{position:absolute}}
.val{{font-weight:800;text-align:center;white-space:nowrap}} .x{{font-weight:700;text-align:center;white-space:nowrap;line-height:1.2}} .part{{color:{MUTED};white-space:{'normal' if view == 'month' else 'nowrap'} !important}}
.year{{font-weight:800;text-align:center;line-height:1.1}}
.share{{font-weight:700;line-height:1.28;text-wrap:balance}}
.foot{{margin-top:auto;border-top:2px solid {RULE};padding-top:8px;color:{MUTED};line-height:1.28}}
</style></head><body><div class="wrap">
<div class="head">{t('big', 'big')}{t('h1', 'h1')}</div>{t('sub', 'sub')}<div class="keys">{keys}</div>
<div class="chart"><svg class="marks" width="{W}" height="{v['chart_h']}" viewBox="0 0 {W} {v['chart_h']}">{''.join(svg)}</svg>{''.join(lab)}</div>
{t('foot', 'foot')}
</div></body></html>
"""


READ = """() => {
  const box = q => [q.left, q.top, q.right, q.bottom];
  return {
    over: [document.querySelector('.wrap').scrollHeight, document.querySelector('.wrap').scrollWidth],
    els: [...document.querySelectorAll('[data-el]')].map(e => { const t = e.querySelector('.t'), rs = [...t.getClientRects()].filter(q => q.width > 0.5);
      return {id: e.dataset.el, fs: parseFloat(getComputedStyle(e).fontSize), rects: rs.map(box), box: box(t.getBoundingClientRect()), lines: new Set(rs.map(q => Math.round(q.top))).size}; }),
    bars: [...document.querySelectorAll('[data-bar]')].map(b => ({k: b.dataset.bar, p: b.dataset.part, v: b.dataset.value, box: box(b.getBoundingClientRect()), fill: b.getAttribute('fill'), opacity: b.getAttribute('opacity')})),
    axis: (q => (q.top + q.bottom) / 2)(document.querySelector('[data-axis]').getBoundingClientRect())};
}"""


def faults(M, B, view):
    bad, v = [], VIEW[view]
    hit = lambda a, b: a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1
    if M['over'][0] > 1501 or M['over'][1] > 1501:
        bad.append(f"the page overflows: {M['over']}")
    for i, e in enumerate(M['els']):
        b = e['box']
        if b[0] < 40 or b[2] > 1460 or b[1] < 0 or b[3] > 1480:
            bad.append(f"outside the page: {e['id']} {[round(x) for x in b]}")
        if e['fs'] * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append(f"too small at 560 pixels: {e['id']}")
        most = 2 if e['id'] == 'x.2026-12' else MAX_LINES.get(e['id'], 1)
        if e['lines'] > most:
            bad.append(f"{e['id']} has {e['lines']} lines, more than {most}")
        for f in M['els'][i + 1:]:
            if any(hit(p, q) for p in e['rects'] for q in f['rects']):
                bad.append(f"overlap: {e['id']} and {f['id']}")
        for r in M['bars']:
            if any(hit(p, r['box']) for p in e['rects']):
                bad.append(f"a text over a bar: {e['id']} and {r['k']}")
    E = {e['id']: e for e in M['els']}
    drawn = {}
    for r in M['bars']:
        drawn.setdefault(r['k'], []).append(r)
    if sorted(drawn) != sorted(k for k, *_ in B):
        bad.append('the bars drawn are not the periods of the record')
        return bad
    for k, parts, n, whole in B:
        want = [(p, c, col) for (p, col), c in zip(PARTS, parts) if c]
        have = [(r['p'], int(r['v']), r['fill']) for r in drawn[k]]
        if want != have:
            bad.append(f'the parts of {k} are {have}, the record {want}')
        foot = M['axis']
        for r in drawn[k]:
            if abs(r['box'][3] - foot) > 1 or abs(r['box'][3] - r['box'][1] - int(r['v']) * v['scale']) > 1:
                bad.append(f"the part {r['p']} of {k} does not stand on the part below, or is not as tall as its value")
            if (r['opacity'] != '1') == whole:
                bad.append(f'{k}: pale and whole do not agree')
            foot = r['box'][1]
        b = E[f'val.{k}']['box']
        if abs((b[0] + b[2]) / 2 - (drawn[k][0]['box'][0] + drawn[k][0]['box'][2]) / 2) > 2 or not -1 <= foot - b[3] <= 6:
            bad.append(f'the count of {k} does not stand above its bar')
    return bad


def browser(pw, chrome, home):
    kw = {'args': ['--headless=new', '--disable-crash-reporter'], 'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if chrome:
        kw['executable_path'] = chrome
    try:
        return pw.chromium.launch(**kw)
    except Exception as e:
        print(NO_BROWSER + f' ({type(e).__name__})')
        sys.exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--view', choices=sorted(VIEW), default='quarter')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    look = a.measure or a.render
    for n in ['figure.html', 'elements.tsv'] + (['layout.tsv'] if look else []) + (['figure.png'] if a.render else []):
        if (out / n).exists():
            sys.exit(f'refused: {n} exists')
    els, B = elements(FOLDER, a.view), bars(FOLDER, a.view)
    doc = page(els, B, a.view)
    (out / 'figure.html').write_text(doc, encoding='utf-8')
    with open(out / 'elements.tsv', 'x', encoding='utf-8') as f:
        f.write('element_id\tkind\tsize_px_on_1500\ttext\trests_on\n')
        for r in els:
            f.write('\t'.join((r['element_id'], r['kind'], r['size_px_on_1500'], r['text'], r['rests_on'] or 'typed')) + '\n')
    line = f'build: wrote figure.html ({len(els)} texts, {len(B)} bars)'
    if not look:
        print(line)
        return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(NO_BROWSER + ' (Playwright for Python is not installed)')
        sys.exit(3)
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = browser(pw, a.chrome, home)
        pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        pg.set_content(doc)
        ok = pg.evaluate("""async () => { const ws = [400, 700, 800]; await Promise.all(ws.map(w => document.fonts.load(w + ' 24px "Card Inter"')));
          await document.fonts.ready; return ws.every(w => document.fonts.check(w + ' 24px "Card Inter"')); }""")
        M = pg.evaluate(READ)
        bad = faults(M, B, a.view) + ([] if ok else ['the fonts of build/fonts/ were not applied'])
        png = pg.screenshot(animations='disabled') if a.render else None
        version = b.version
        b.close()
    with open(out / 'layout.tsv', 'x', encoding='utf-8') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tfont_px_at_430\tleft\ttop\tright\tbottom\tlines\n')
        for e in M['els']:
            f.write('\t'.join([e['id'], f"{e['fs']:g}", f"{e['fs'] * 560 / 1500:.2f}", f"{e['fs'] * 430 / 1500:.2f}"] + [f'{x:.1f}' for x in e['box']] + [str(e['lines'])]) + '\n')
    print(f"{line}; browser {version}; smallest text {min(e['fs'] for e in M['els']) * 430 / 1500:.2f} px at 430; {len(M['bars'])} parts of bars read back; {len(bad)} faults")
    for x in bad:
        print('  LAYOUT', x)
    if png and not bad:
        if struct.unpack('>II', png[16:24]) != (3000, 3000):
            sys.exit('build: the picture is not 3000 by 3000')
        (out / 'figure.png').write_bytes(png)
    elif png:
        (out / 'figure_with_faults.png').write_bytes(png)
    print('build:', 'FAIL' if bad else 'PASS')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
