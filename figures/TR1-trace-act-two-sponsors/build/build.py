"""Draws the card from elements.tsv and record/gift_lines.tsv: figure.html (the fonts are written into it). With --measure or --render it
opens the page in Chrome through Playwright for Python and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels:
a 1500 by 1500 page at scale 2). Layout tests: every text at least 8.5 px when the picture is shown 560 wide; no text outside the margin;
no two texts overlapping; each text inside its own column; the title at most 2 lines, the foot at most 4; no break inside a dollar amount,
a date or a count; every text read back equal to elements.tsv; one block drawn for each gift, its width on one scale of dollars.
Usage: python3 -I -B build/build.py --outdir <folder> [--measure] [--render] [--chrome <path>] [--plant small|overlap|text|bar|wide]
--plant puts one fault in (the tests must then fail). Refuses a file that exists; removes nothing. Exit: 0 done; 1 a test failed; 3 no browser."""
import argparse
import os
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
PAGE, MARGIN, FLOOR = 1500, 36, 8.5 * 1500 / 560
PX_PER_1000 = 14.0
PAPER, INK, MUTED, RED, PINK = '#f7f4ed', '#1c211f', '#565d59', '#c8321f', '#f9e2da'
NB = re.compile(r'\$[0-9][0-9,]*|(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|[0-9]+(?:th|st|nd)? of [0-9]+'
                r'|H\.R\. [0-9]+|[0-9]+ (?:people|gifts)|USD [0-9,]+|github\.com/\S+|2025 Q4')


def tsv(p):
    ls = p.read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def txt(s):
    out, i = [], 0
    for m in NB.finditer(s):
        out += [escape(s[i:m.start()], False), '<span class="nb">' + escape(m.group(0), False) + '</span>']
        i = m.end()
    return ''.join(out) + escape(s[i:], False)


def fonts():
    return '\n'.join('@font-face{font-family:"Card Inter";font-weight:%d;src:url(data:font/otf;base64,%s) format("opentype");font-display:block}'
                     % (w, b64encode((HERE / 'fonts' / n).read_bytes()).decode())
                     for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')))


def page(plant=''):
    E = {e['element_id']: e for e in tsv(F / 'elements.tsv')}
    G = tsv(F / 'record' / 'gift_lines.tsv')

    def t(k):
        s = E[k]['text']
        if plant == 'text' and k == 'm2.fig':
            s = '$42,000'
        size = 17 if plant == 'small' and k == 'foot.2' else E[k]['size_px_on_1500']
        return f'<div class="t {k.split(".")[-1]}" id="{k}" data-el="{k}" style="font-size:{size}px">{txt(s)}</div>'

    def bar(b):
        out = []
        for g in [g for g in G if g['bioguide'] == b]:
            w = float(g['usd']) / 1000 * PX_PER_1000 * (2 if plant == 'bar' else 1)
            out.append(f'<i class="{"lp" if g["kind"] == "leadership PAC" else "cc"}" data-bar="{g["usd"]}" style="width:{w:g}px"></i>')
        return '<div class="bar">' + ''.join(out) + '</div>'

    def row(m, b):
        return (f'<div class="row"><div class="c">{t(m + ".name")}{t(m + ".seat")}{t(m + ".q")}{t(m + ".src")}</div>'
                f'<div class="c gift">{t(m + ".fig")}{t(m + ".who")}{bar(b)}{t(m + ".when")}{t(m + ".where")}{t(m + ".rank")}{t(m + ".none")}</div>'
                f'<div class="c">' + ''.join(t(k) for k in E if k.startswith(m + '.r')  and k != m + '.rank') + '</div></div>')
    over = '#foot\\.2{margin-top:-30px}' if plant == 'overlap' else '#m1\\.fig{margin-left:300px;white-space:nowrap}' if plant == 'wide' else ''
    return f'''<!doctype html><meta charset="utf-8"><title>{escape(E["h1"]["text"])}</title><style>{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:34px 44px 30px;display:flex;flex-direction:column}}.t{{line-height:1.24}}.nb{{white-space:nowrap}}
.h1{{font-weight:800;line-height:1.1;letter-spacing:-1.1px}}.sub{{font-weight:700;margin-top:16px;line-height:1.3}}
.hd,.row{{display:grid;grid-template-columns:430px 520px 394px;column-gap:34px}}
.hd{{margin-top:16px}}.hd .t{{font-weight:800;letter-spacing:1px;color:{MUTED}}}
.rows{{flex:1;display:flex;flex-direction:column}}
.row{{border-top:4px solid {INK};margin-top:8px;padding-top:10px;flex:1}}
.c{{display:flex;flex-direction:column;min-width:0}}
.gift{{background:{PINK};margin:0 -16px;padding:8px 16px 10px;margin-bottom:6px}}
.name{{font-weight:800;line-height:1.12}}.seat{{color:{MUTED};margin-top:4px}}.q{{font-weight:800;line-height:1.2;margin-top:20px;border-left:7px solid {INK};padding-left:16px}}.src{{color:{MUTED};margin-top:10px}}
.fig{{font-weight:800;color:{RED};line-height:1.0;letter-spacing:-3px;height:88px}}.who{{font-weight:700;margin-top:16px}}
.bar{{display:flex;gap:4px;height:28px;margin:8px 0 6px}}.bar i{{display:block;height:28px;background:{RED}}}.bar i.lp{{background:#e58f80}}
.when{{font-weight:700}}.rank{{font-weight:800;margin-top:4px}}.none{{margin-top:4px;color:{MUTED}}}
.r1{{font-weight:800;line-height:1.2}}.r2{{margin-top:8px}}.r3{{font-weight:800;margin-top:18px;line-height:1.2}}.r4{{margin-top:8px}}
.ch{{border-top:4px solid {INK};padding-top:8px;margin-top:4px}}.ch .t{{font-weight:800;line-height:1.25}}#ch\\.2{{margin-top:4px}}
.foot{{border-top:2px solid #cfcabd;margin-top:8px;padding-top:6px;color:{MUTED}}}#foot\\.1{{font-weight:700;color:{INK}}}{over}</style>
<div class="wrap">{t("h1")}{t("sub")}<div class="hd">{t("hd.1")}{t("hd.2")}{t("hd.3")}</div><div class="rows">{row("m1", "M001194")}{row("m2", "G000583")}</div>
<div class="ch">{t("ch.1")}{t("ch.2")}</div><div class="foot">{t("foot.1")}{t("foot.2")}{t("foot.3")}</div></div>
'''


JS = r"""() => {const o={t:[],nb:[],bars:[],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight]};
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const L=[];
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9,y0:q.top,y1:q.bottom};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);l.y0=Math.min(l.y0,q.top);l.y1=Math.max(l.y1,q.bottom)}
 const col=el.closest('.c'),p=(col||el).getBoundingClientRect();o.t.push({el:el.dataset.el,fs:parseFloat(getComputedStyle(el).fontSize),text:el.textContent,L:L,col:[p.left,p.right,p.top,p.bottom]})}
for(const s of document.querySelectorAll('.nb'))o.nb.push([s.textContent,[...s.getClientRects()].filter(q=>q.width>.5).length]);
for(const b of document.querySelectorAll('[data-bar]')){const q=b.getBoundingClientRect(),c=b.closest('.c').getBoundingClientRect();o.bars.push([b.dataset.bar,q.width,q.right<=c.right])}
return o}"""


def faults(m):
    X = []
    want = {e['element_id']: e['text'] for e in tsv(F / 'elements.tsv')}
    got = {t['el']: t['text'] for t in m['t']}
    X += [f'text {k}: drawn {got.get(k)!r}' for k in want if got.get(k) != want[k]] + [f'text {k} in no row' for k in got if k not in want]
    for t in m['t']:
        if t['fs'] < FLOOR:
            X.append(f'size {t["el"]}: {t["fs"] * 560 / 1500:.2f} px at 560')
        for q in t['L']:
            if q['x0'] < MARGIN or q['x1'] > PAGE - MARGIN or q['y0'] < 20 or q['y1'] > PAGE - 20:
                X.append(f'outside the page {t["el"]}')
            if q['x0'] < t['col'][0] - 1 or q['x1'] > t['col'][1] + 1 or q['y1'] > t['col'][3] + 4:
                X.append(f'outside its column {t["el"]}')
        n = {'h1': 2, 'sub': 3}.get(t['el'])
        if n and len(t['L']) > n:
            X.append(f'lines {t["el"]}: {len(t["L"])}')
    if sum(len(t['L']) for t in m['t'] if t['el'].startswith('foot')) > 4:
        X.append('foot lines over 4')
    A = [(t['el'], q) for t in m['t'] for q in t['L']]
    for i, (a, p) in enumerate(A):
        for b, q in A[i + 1:]:
            if a != b and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 4:
                X.append(f'overlap {a} / {b}')
    X += [f'break inside {s}' for s, n in m['nb'] if n != 1]
    G = [g['usd'] for g in tsv(F / 'record' / 'gift_lines.tsv')]
    if [b[0] for b in m['bars']] != G:
        X.append('the blocks are not the gift lines')
    X += [f'block {u}: {w} px' for u, w, inside in m['bars'] if abs(w - float(u) / 1000 * PX_PER_1000) > 0.5 or not inside]
    if m['page'] != [PAGE, PAGE]:
        X.append(f'page {m["page"]}')
    return X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    h, g = out / 'figure.html', out / 'figure.png'
    for p in (h, g):
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    s = page(a.plant)
    with open(h, 'x', encoding='utf-8') as fh:
        fh.write(s)
    if not (a.measure or a.render):
        print('build: wrote figure.html')
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build: Playwright for Python is not installed')
        return 3
    if not os.path.exists(a.chrome):
        print('build: no browser at the path named')
        return 3
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=a.chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        p = b.new_page(viewport={'width': PAGE, 'height': PAGE}, device_scale_factor=2)
        p.goto(h.resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => true)')
        m = p.evaluate(JS)
        X = faults(m)
        v = b.version
        if a.render and not X:
            p.screenshot(path=str(g))
        b.close()
    for x in X:
        print('  FAULT', x)
    print(f'build: browser {v}; {len(m["t"])} texts and {len(m["bars"])} blocks measured; smallest text {min(t["fs"] for t in m["t"]) * 560 / 1500:.2f} px at 560; '
          f'{len(X)} faults' + ('; figure.png 3000 by 3000' if a.render and not X else ''))
    print('build:', 'PASS' if not X else 'FAIL')
    return 1 if X else 0


if __name__ == '__main__':
    sys.exit(main())
