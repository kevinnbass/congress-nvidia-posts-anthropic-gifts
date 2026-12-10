"""Draws the card from elements.tsv: figure.html (the fonts are written into it). With --measure or --render it opens the page in
Chrome through Playwright for Python and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels: a 1500 by 1500
page at scale 2). Layout tests: every text at least 8.5 px when the picture is shown 560 wide; no text outside the margin; no two texts
overlapping; each text inside its own column; the title at most 2 lines, the foot at most 4; no break inside a quarter, a date, a span
of years or a part in brackets; every text read back equal to elements.tsv; the words in red equal the column red_words, in order.
Usage: python3 -I -B build/build.py --outdir <folder> [--measure] [--render] [--chrome <path>] [--mirror] [--plant small|overlap|text|red|wide]
--mirror adds one line of the counts of record/mirror.tsv under the band (a second picture, not figure.png).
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
PAGE, MARGIN, FLOOR = 1500, 30, 8.5 * 1500 / 560
PAPER, INK, MUTED, RED, BLUE, RULE = '#f7f4ed', '#1c211f', '#565d59', '#c8321f', '#1f3f6e', '#cfcabd'
NB = re.compile(r'[0-9]{4} Q[1-4]|[0-9]{4}-[0-9]{4}|(?:Aug|Dec)\. [0-9]{1,2}, [0-9]{4}|\([^()]{1,24}\)|github\.com/\S+')


def tsv(p):
    ls = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def marks(s, red):
    """Intervals (a, b, cls): the red words in order, then no-break spans that touch no red word."""
    R, at = [], 0
    for w in [w for w in red.split(' | ') if w]:
        i = s.index(w, at)
        R.append((i, i + len(w), 'red'))
        at = i + len(w)
    for m in NB.finditer(s):
        if not any(a < m.end() and m.start() < b for a, b, _ in R):
            R.append((m.start(), m.end(), 'nb'))
    return sorted(R)


def txt(s, red=''):
    out, i = [], 0
    for a, b, c in marks(s, red):
        out += [escape(s[i:a], False), f'<span class="{c}">' + escape(s[a:b], False) + '</span>']
        i = b
    return ''.join(out) + escape(s[i:], False)


def fonts():
    return '\n'.join('@font-face{font-family:"Card Inter";font-weight:%d;src:url(data:font/otf;base64,%s) format("opentype");font-display:block}'
                     % (w, b64encode((HERE / 'fonts' / n).read_bytes()).decode())
                     for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')))


def page(plant='', mirror=False):
    E = {e['element_id']: e for e in tsv(F / 'elements.tsv')}

    def t(k, tag='div'):
        s, red = E[k]['text'], E[k]['red_words']
        if plant == 'text' and k == 'band.1n':
            s = '48'
        if plant == 'red' and k == 'L02.words':
            red = red.split(' | ')[0]
        size = 17 if plant == 'small' and k == 'foot.3' else E[k]['size_px_on_1500']
        return f'<{tag} class="t {k.split(".")[-1]}" id="{k}" data-el="{k}" data-red="{escape(red)}" style="font-size:{size}px">{txt(s, red)}</{tag}>'

    L = sorted({k.split('.')[0] for k in E if re.match(r'L[0-9]+\.', k)})
    C = sorted({k.split('.')[0] for k in E if re.match(r'C[0-9]+\.', k)})
    left, last = [], None
    for k in L:
        g = E[k + '.g']['text']
        left.append(f'<div class="lrow{" newg" if last is not None and g != last else ""}">{t(k + ".name", "span")} {t(k + ".meta", "span")} {t(k + ".words", "span")}</div>')
        last = g
    right = ''.join(f'<div class="crow">{t(k + ".name", "span")} {t(k + ".words", "span")}</div>' for k in C)
    mir = ''
    if mirror:
        M = {r['client']: r for r in tsv(F / 'record' / 'mirror.tsv')}
        n = M['Nvidia']
        mir = (f'<div class="t mirror" id="mirror" data-el="mirror" data-red="" style="font-size:23px">Nvidia\'s filings, same source, years, word list and day saved: '
               f'{n["lobbyists_by_id"]} lobbyists, {n["with_a_covered_position"]} with a past government post, {n["picked_by_the_word_list"]} that match.</div>')
    over = '#foot\\.1{position:relative;top:-90px}' if plant == 'overlap' else '#L02\\.words{margin-left:300px;white-space:nowrap}' if plant == 'wide' else ''
    if mirror:  # room for the one added line: the left rows lose 2 px of padding each
        over += '.lrow{padding:1px 0 1px}.lrow.newg{padding-top:4px}.cols{margin-top:4px}.mirror{margin-top:0}.band{margin-top:8px}'
    return f'''<!doctype html><meta charset="utf-8"><title>{escape(E["h1"]["text"])}</title><style>{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:30px 40px 26px;display:flex;flex-direction:column}}.t{{line-height:1.2}}.nb{{white-space:nowrap}}
.red{{color:{RED};font-weight:800;white-space:nowrap}}
.h1{{font-weight:800;line-height:1.08;letter-spacing:-1px}}
.band{{display:grid;grid-template-columns:1fr 1fr 1.5fr;column-gap:28px;margin-top:12px;border-top:5px solid {INK};padding-top:7px}}
.bk{{display:flex;align-items:flex-start;gap:12px}}.bk .t:first-child{{font-weight:800;line-height:0.95;letter-spacing:-2px}}#band\\.3n{{color:{RED}}}
.bk .t:last-child{{font-weight:700;line-height:1.12}}
.date{{color:{MUTED};margin-top:6px;font-weight:700}}.mirror{{color:{MUTED};margin-top:2px}}
.cols{{flex:1;display:grid;grid-template-columns:950px 430px;column-gap:40px;margin-top:9px;min-height:0}}
.c{{display:flex;flex-direction:column;min-width:0}}
.hd{{font-weight:800;letter-spacing:0.5px;padding-bottom:6px;margin-bottom:4px}}#hd\\.L{{border-bottom:4px solid {RED}}}#hd\\.R{{border-bottom:4px solid {BLUE};color:{BLUE}}}
.lrow{{padding:2px 0 2px}}.lrow.newg{{border-top:2px solid {RULE};margin-top:3px;padding-top:6px}}
.lrow{{line-height:1.2}}.lrow .name{{font-weight:800}}.lrow .meta{{color:{MUTED}}}
.crow{{padding:4px 0 5px}}.crow .name{{font-weight:800;color:{BLUE}}}
.foot{{border-top:2px solid {RULE};margin-top:8px;padding-top:6px;color:{MUTED}}}#foot\\.2{{font-weight:700;color:{INK}}}{over}</style>
<div class="wrap">{t("h1")}
<div class="band"><div class="bk">{t("band.1n")}{t("band.1t")}</div><div class="bk">{t("band.2n")}{t("band.2t")}</div><div class="bk">{t("band.3n")}{t("band.3t")}</div></div>
{t("date")}{mir}
<div class="cols"><div class="c">{t("hd.L")}{"".join(left)}</div><div class="c">{t("hd.R")}{right}</div></div>
<div class="foot">{t("foot.1")}{t("foot.2")}{t("foot.3")}</div></div>
'''


JS = r"""() => {const o={t:[],nb:[],red:[],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],wrap:document.querySelector('.wrap').scrollHeight};
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const L=[];
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9,y0:q.top,y1:q.bottom};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);l.y0=Math.min(l.y0,q.top);l.y1=Math.max(l.y1,q.bottom)}
 const col=el.closest('.c'),p=(col||el.parentElement).getBoundingClientRect();
 o.t.push({el:el.dataset.el,fs:parseFloat(getComputedStyle(el).fontSize),text:el.textContent,L:L,col:[p.left,p.right,p.top,p.bottom],incol:!!col,
  red:[...el.querySelectorAll('.red')].map(s=>s.textContent),redcolor:[...el.querySelectorAll('.red')].map(s=>getComputedStyle(s).color)})}
for(const s of document.querySelectorAll('.nb,.red'))o.nb.push([s.textContent,[...s.getClientRects()].filter(q=>q.width>.5).length]);
return o}"""


def faults(m, mirror=False):
    X = []
    E = tsv(F / 'elements.tsv')
    want = {e['element_id']: e['text'] for e in E if e['size_px_on_1500'] != '0'}
    reds = {e['element_id']: [w for w in e['red_words'].split(' | ') if w] for e in E}
    got = {t['el']: t for t in m['t']}
    X += [f'text {k}: drawn {got[k]["text"] if k in got else None!r}' for k in want if k not in got or got[k]['text'] != want[k]]
    X += [f'text {k} in no row' for k in got if k not in want and not (mirror and k == 'mirror')]
    for t in m['t']:
        if t['red'] != reds.get(t['el'], []):
            X.append(f'red {t["el"]}: {t["red"]}')
        if any(c != 'rgb(200, 50, 31)' for c in t['redcolor']):
            X.append(f'red colour {t["el"]}')
        if t['fs'] < FLOOR:
            X.append(f'size {t["el"]}: {t["fs"] * 560 / 1500:.2f} px at 560')
        for q in t['L']:
            if q['x0'] < MARGIN or q['x1'] > PAGE - MARGIN or q['y0'] < 16 or q['y1'] > PAGE - 16:
                X.append(f'outside the page {t["el"]}')
            if t['incol'] and (q['x0'] < t['col'][0] - 1 or q['x1'] > t['col'][1] + 1 or q['y1'] > t['col'][3] + 4):
                X.append(f'outside its column {t["el"]}')
        n = {'h1': 2}.get(t['el'])
        if n and len(t['L']) > n:
            X.append(f'lines {t["el"]}: {len(t["L"])}')
    if sum(len(t['L']) for t in m['t'] if t['el'].startswith('foot')) > 4:
        X.append('foot lines over 4')
    A = [(t['el'], q) for t in m['t'] for q in t['L']]
    for i, (a, p) in enumerate(A):
        for b, q in A[i + 1:]:
            if a != b and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 3:
                X.append(f'overlap {a} / {b}')
    X += [f'break inside {s}' for s, n in m['nb'] if n != 1]
    if m['page'] != [PAGE, PAGE] or m['wrap'] > PAGE:
        X.append(f'page {m["page"]} content {m["wrap"]}')
    return X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--mirror', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    h, g = out / 'figure.html', out / 'figure.png'
    for p in (h, g):
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    s = page(a.plant, a.mirror)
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
        X = faults(m, a.mirror)
        v = b.version
        if a.render and not X:
            p.screenshot(path=str(g))
        b.close()
    for x in X:
        print('  FAULT', x)
    print(f'build: browser {v}; {len(m["t"])} texts measured; content height {m["wrap"]} of {PAGE}; smallest text '
          f'{min(t["fs"] for t in m["t"]) * 560 / 1500:.2f} px at 560; {len(X)} faults' + ('; figure.png 3000 by 3000' if a.render and not X else ''))
    print('build:', 'PASS' if not X else 'FAIL')
    return 1 if X else 0


if __name__ == '__main__':
    sys.exit(main())
