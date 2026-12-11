"""Draws card 1 (the 59 members, each with two marks) or card 2 (the five with a position on a pause, by name) from elements.tsv and
rows.tsv: card_N.html (the fonts are written into it). With --measure or --render it opens the page in Chrome through Playwright for
Python and tests the layout; with --render it also writes card_N.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
Layout tests: the page exactly 1500 by 1500; every text at least 8.5 px when the picture is shown 560 wide; no text outside the margin;
no two texts overlapping; the headline at most 2 lines on card 1 and 3 on card 2; the foot at most 4 lines (on card 2 the line of the
three members for a pause who are not among the 59 sits above the foot, at most 2 lines); on card 1 the roster's rule at most 2 lines and
the line of the members not drawn at most 3; no break inside a bill
number, a date or a part in brackets; every text read back equal to elements.tsv; on card 1, every cell read back (member, chips mark,
pause mark, letter) equal to rows.tsv, and the grid at least 45 percent of the page's height.
Usage: python3 -I -B build/build.py --card 1|2 --outdir <folder> [--measure] [--render] [--chrome <path>] [--baserate]
       [--plant small|overlap|text|wide|plainmark|pauseclass|badgeedge|nobase]
--baserate (card 1 only) draws the base rate as two pairs of bars in place of its line of type (a second picture, not card_1.png).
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
PAPER, INK, MUTED, RED, BLUE, GREY, RULE, BROWN, OLIVE, PLUM = '#f7f4ed', '#1c211f', '#565d59', '#c8321f', '#1f3f6e', '#8f9590', '#cfcabd', '#8a4b08', '#4d5e1f', '#6a3d78'
NB = re.compile(r'(?:H\.R\.|S\.|H\.Res\.) [0-9]+|(?:Jan|Feb|Aug|Sept|Oct|Nov|Dec)\. [0-9]{1,2}, [0-9]{4}|(?:March|April|May|June|July) [0-9]{1,2}, [0-9]{4}|'
                r'\([^()]{1,24}\)|[0-9]+ of (?:the )?[0-9]+|[A-Z]-[A-Z]{2}\b')


# card 1: the padding above and below each name cell (px on the 1500 page), and the most empty space allowed under the last line
CELL_PAD = 4
BAND_MAX = 40

def tsv(p):
    ls = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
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


def base_css(extra=''):
    return f'''<style>{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:28px 34px 22px;display:flex;flex-direction:column}}.t{{line-height:1.2}}.nb{{white-space:nowrap}}
.h1{{font-weight:800;line-height:1.08;letter-spacing:-1px}}.muted{{color:{MUTED}}}
.sq{{display:inline-block;width:22px;height:22px;flex:none;border-radius:3px;vertical-align:-3px}}
.chips-bill{{background:{RED}}}.chips-posts{{border:4px solid {RED}}}
.pause-against{{background:{BLUE}}}.pause-mention{{background:linear-gradient(135deg,{GREY} 50%,transparent 50%);border:3px solid {GREY}}}
.pause-none{{border:3px dashed {GREY}}}.pause-for{{background:{BROWN}}}
.tag{{display:inline-flex;align-items:center;justify-content:center;width:27px;height:27px;border-radius:14px;background:{INK};color:{PAPER};font-weight:800;flex:none;line-height:1}}
.foot{{border-top:2px solid {RULE};margin-top:8px;padding-top:6px;color:{MUTED}}}{extra}</style>'''


def card1(E, rows, plant='', baserate=False):
    def t(k, cls='', tag='div', fs=None):
        s = E[k]['text']
        if plant == 'text' and k == 'c1.band.A.none.n':
            s = '41'
        size = 17 if plant == 'small' and k == 'c1.foot' else (fs or E[k]['size_px_on_1500'])
        return f'<{tag} class="t {cls}" id="{k}" data-el="{k}" style="font-size:{size}px">{txt(s)}</{tag}>'
    R = [r for r in rows if r['among_the_59'] == 'yes']
    R.sort(key=lambda r: r['drawn_on_card_1_at'])
    band = ''.join(f'<div class="bk">{t(f"c1.band.{k}.n", "bn")}{t(f"c1.band.{k}.t", "bt")}</div>' for k in ('A.for', 'A.against', 'A.mention', 'A.none'))
    blocks = {}
    for cls in ('for', 'against', 'mention', 'none'):
        cells = ''
        for r in R:
            if r['pause_mark'] != cls:
                continue
            n = r['drawn_on_card_1_at']
            pm = r['pause_mark']
            letter = r['line_d_mark']
            if plant == 'pauseclass' and n == '05':
                pm = 'none'
            if plant == 'plainmark' and n == next(x['drawn_on_card_1_at'] for x in R if x['line_d_mark'] != '-' or x is R[-1]):
                letter = '-'
            tagh = t(f'c1.cell.{n}.tag', 'tag', 'span') if letter != '-' else ''
            cells += (f'<div class="cell" data-cell="{n}" data-member="{escape(r["member"])}" data-chips="{r["chips_mark"]}" data-pause="{pm}" '
                      f'data-letter="{letter}"><span class="sq chips-{r["chips_mark"]}"></span><span class="sq pause-{pm}"></span>'
                      f'<span class="who">{t(f"c1.cell.{n}.name", "name", "span")} <span class="pst">{t(f"c1.cell.{n}.ps", "ps", "span")}{tagh}</span></span></div>')
        blocks[cls] = t(f'c1.sec.{cls}', f'sec sec-{cls}') + f'<div class="flow flow-{cls}">{cells}</div>'
        if cls == 'for':
            blocks[cls] += t('c1.notdrawn', 'notdrawn')
    grid = (f'<div class="pair"><div>{blocks["for"]}</div><div>{blocks["against"]}</div></div>' + blocks['mention'] + blocks['none'])
    if baserate:
        C = {r['id']: int(r['value']) for r in tsv(F / 'record.tsv')}
        W = 520

        def bar(k, n, d, lab):
            return (f'<div class="brow"><div class="t blab" data-el="alt.{k}" style="font-size:23px">{lab}</div>'
                    f'<div class="bar" style="width:{round(W * n / d)}px"></div><div class="t bnum" data-el="alt.{k}.n" style="font-size:23px">{n} of {d}</div></div>')
        base = (f'<div class="t bhd" data-el="alt.hd" style="font-size:24px">The base rate, every member with posts</div><div class="bgrid">'
                f'<div><div class="t bq" data-el="alt.q1" style="font-size:23px">A post pairing data centers with a word of pause</div>'
                f'{bar("ros1", C["base.roster_pause"], C["base.roster"], "roster")}{bar("o1", C["base.other_pause"], C["base.other"], "others")}</div>'
                f'<div><div class="t bq" data-el="alt.q2" style="font-size:23px">A post naming data centers at all</div>'
                f'{bar("ros2", C["base.roster_dc"], C["base.roster"], "roster")}{bar("o2", C["base.other_dc"], C["base.other"], "others")}</div></div>')
    else:
        base = '' if plant == 'nobase' else t('c1.base', 'base')
    marks = sorted({r['line_d_mark'] for r in R if r['line_d_mark'] != '-'})
    key = (f'<div class="keys"><div class="krow"><span class="sq chips-bill"></span><span class="sq chips-posts"></span>{t("c1.key.chips", "", "span")}'
           f'<span class="gap"></span><span class="sq pause-against"></span><span class="sq pause-mention"></span><span class="sq pause-none"></span>'
           f'{t("c1.key.pause", "", "span")}</div>'
           + (f'<div class="kitem lead"><span class="tag" style="font-size:23px">{marks[0]}</span>{t("c1.key.lead", "", "span")}</div>' if marks
              else t('c1.key.lead', 'lead')) + '</div>')
    over = '#c1\\.foot{position:relative;top:-60px}' if plant == 'overlap' else '#c1\\.cell\\.07\\.name{margin-left:400px;white-space:nowrap}' if plant == 'wide' else '.cell{position:relative}.cell .tag{position:absolute;right:0;top:1px}' if plant == 'badgeedge' else ''
    css = base_css(f'''
.band{{display:grid;grid-template-columns:0.8fr 0.9fr 1.35fr 1.15fr;column-gap:20px;margin-top:12px;border-top:5px solid {INK};padding-top:8px}}
.bk{{display:flex;align-items:center;gap:12px}}.bn{{font-weight:800;line-height:0.9;letter-spacing:-3px}}.bt{{font-weight:700;line-height:1.1}}
#c1\\.band\\.A\\.against\\.n{{color:{BLUE}}}#c1\\.band\\.A\\.none\\.n{{color:{MUTED}}}#c1\\.band\\.A\\.mention\\.n{{color:{MUTED}}}
.of{{color:{MUTED};margin-top:4px;font-weight:700}}.bills{{margin-top:14px;font-weight:700}}.base{{margin-top:4px;font-weight:700;color:{BLUE}}}
.date{{color:{MUTED};margin-top:5px}}.rule{{margin-top:3px;font-weight:700}}.notdrawn{{margin-top:2px;font-weight:700}}
.grid{{display:block;margin-top:2px}}.pair{{display:grid;grid-template-columns:2fr 1fr;column-gap:12px}}.flow{{column-count:4;column-gap:12px}}.flow-for{{column-count:2}}.flow-against{{column-count:1}}
.sec{{font-weight:800;letter-spacing:0.5px;border-bottom:3px solid {INK};margin-top:4px;padding-bottom:2px}}
.sec-against{{color:{BLUE};border-color:{BLUE};}}.sec-mention,.sec-none{{color:{MUTED};border-color:{GREY}}}
.cell{{display:flex;align-items:flex-start;gap:4px;padding:{1 if plant == 'emptyband' else CELL_PAD}px 0;min-width:0;break-inside:avoid}}.cell .sq{{margin-top:3px}}
.who{{min-width:0;line-height:1.15}}.name{{font-weight:700}}.ps{{color:{MUTED}}}.pst{{white-space:nowrap}}.cell .tag{{margin-left:7px;vertical-align:-3px}}
.keys{{border-top:2px solid {RULE};margin-top:5px;padding-top:4px}}.krow{{display:flex;align-items:center;gap:6px;font-weight:700}}.gap{{width:26px}}
.lead{{margin-top:5px;font-weight:700}}.kl{{display:grid;grid-template-columns:1fr 1fr;column-gap:22px;row-gap:2px;margin-top:3px}}
.kitem{{display:flex;gap:8px;align-items:flex-start}}
.bhd{{margin-top:8px;font-weight:800;color:{BLUE}}}.bgrid{{display:grid;grid-template-columns:1fr 1fr;column-gap:30px}}.bq{{font-weight:700}}
.brow{{display:flex;align-items:center;gap:10px;height:30px}}.blab{{width:90px;color:{MUTED};font-weight:700}}.bar{{height:20px;background:{BLUE}}}.bnum{{font-weight:800;color:{BLUE}}}
{over}''')
    return (f'<!doctype html><meta charset="utf-8"><title>{escape(E["c1.h1"]["text"])}</title>{css}<div class="wrap">{t("c1.h1", "h1")}'
            f'<div class="band">{band}</div>{t("c1.bills", "bills")}{base}{t("c1.date", "date")}{t("c1.rule", "rule")}'
            f'<div class="grid">{grid}</div>{key}<div class="foot">{t("c1.foot")}</div></div>\n')


def card2(E, plant=''):
    def t(k, cls='', tag='div'):
        s = E[k]['text']
        if plant == 'text' and k == 'c2.none.hd':
            s = s.replace(': 50', ': 49')
        size = 17 if plant == 'small' and k == 'c2.foot2' else E[k]['size_px_on_1500']
        return f'<{tag} class="t {cls}" id="{k}" data-el="{k}" style="font-size:{size}px">{txt(s)}</{tag}>'
    side = {'for': BROWN, 'right': OLIVE, 'against': BLUE, 'choice': PLUM}
    groups = []  # the order of elements.tsv: each class's head, then its rows
    for k in E:
        if re.fullmatch(r'c2\.g[0-9]+\.hd', k):
            groups.append((k, []))
        elif re.fullmatch(r'c2\.r[0-9]+\.name', k):
            groups[-1][1].append(k[:-5])
    body = ''
    for hk, rks in groups:
        hd = E[hk]['text'].lower()
        sd = ('against' if hd.startswith('against') else 'right' if hd.startswith('names a right') else 'choice' if hd.startswith('calls a moratorium')
              else 'for')
        rows = ''.join(f'<div class="row"><div class="L">{t(k + ".name", "name")}{t(k + ".meta", "meta")}</div>'
                       f'<div class="R">{t(k + ".words", "words")}{t(k + ".kind", "kind")}{t(k + ".cond", "cond")}</div></div>' for k in rks)
        body += f'<div class="grp" style="--c:{side[sd]}">{t(hk, "ghd")}{rows}</div>'
    body += f'<div class="none">{t("c2.none.hd", "ghd nhd")}{t("c2.none.t", "nt")}</div>'
    over = '#c2\\.foot1{position:relative;top:-80px}' if plant == 'overlap' else '#c2\\.r3\\.words{margin-left:300px;white-space:nowrap}' if plant == 'wide' else ''
    css = base_css(f'''
.body{{display:flex;flex-direction:column;flex:1;justify-content:space-between;margin-top:6px;border-top:5px solid {INK};padding-top:2px}}
.ghd{{font-weight:800;letter-spacing:0.3px;color:var(--c);border-bottom:3px solid var(--c);padding:3px 0 1px}}
.t{{line-height:1.12}}.row{{display:grid;grid-template-columns:262px 1fr;column-gap:22px;padding:1px 0 2px;border-bottom:2px solid {RULE}}}
.grp .row:last-child{{border-bottom:none}}
.L .name{{font-weight:800}}.L .meta{{color:{MUTED};font-weight:700}}
.words{{font-weight:700}}.kind{{margin-top:1px}}.cond{{color:{MUTED}}}
.none{{display:grid;grid-template-columns:max-content 1fr;column-gap:22px;align-items:start;border-top:3px solid {GREY};padding-top:5px;--c:{MUTED}}}
.nhd{{border-bottom:none;padding:0;white-space:nowrap}}.nt{{font-weight:700}}
.foot .three{{color:{INK};font-weight:700;margin-bottom:3px}}
{over}''')
    return (f'<!doctype html><meta charset="utf-8"><title>{escape(E["c2.h1"]["text"])}</title>{css}<div class="wrap">{t("c2.h1", "h1")}'
            f'<div class="body">{body}</div>'
            f'<div class="foot">{t("c2.three", "three")}{t("c2.foot1")}{t("c2.foot2")}</div></div>\n')


JS = r"""() => {const o={t:[],nb:[],cells:[],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],wrap:document.querySelector('.wrap').scrollHeight,grid:null};
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const L=[];
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9,y0:q.top,y1:q.bottom};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);l.y0=Math.min(l.y0,q.top);l.y1=Math.max(l.y1,q.bottom)}
 o.t.push({el:el.dataset.el,fs:parseFloat(getComputedStyle(el).fontSize),text:el.textContent,L:L})}
for(const s of document.querySelectorAll('.nb'))o.nb.push([s.textContent,[...s.getClientRects()].filter(q=>q.width>.5).length]);
for(const c of document.querySelectorAll('[data-cell]')){const b=c.getBoundingClientRect();o.cells.push({n:c.dataset.cell,member:c.dataset.member,chips:c.dataset.chips,pause:c.dataset.pause,
 letter:c.dataset.letter,tag:(c.querySelector('.tag')||{}).textContent||'-',name:(c.querySelector('.name')||{}).textContent,box:[b.left,b.right,b.top,b.bottom]})}
o.badges=[];const R=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(q=>q.width>.5)};
for(const c of document.querySelectorAll('[data-cell]')){const tg=c.querySelector('.tag');if(!tg)continue;const b=tg.getBoundingClientRect(),cb=c.getBoundingClientRect();
 const ov=q=>Math.min(q.bottom,b.bottom)-Math.max(q.top,b.top)>4;
 const own=[...R(c.querySelector('.name')),...R(c.querySelector('.ps'))].filter(q=>ov(q)&&q.right<=b.left+1);
 const ownGap=own.length?b.left-Math.max(...own.map(q=>q.right)):1e9;let other=1e9,who='';
 for(const d of document.querySelectorAll('[data-cell]')){if(d===c)continue;for(const e of d.querySelectorAll('.sq,.name,.ps,.tag')){
  for(const q of (e.classList.contains('sq')||e.classList.contains('tag'))?[e.getBoundingClientRect()]:R(e)){if(ov(q)&&q.left>=b.left-1&&q.left-b.right<other){other=q.left-b.right;who=d.dataset.member}}}}
 o.badges.push({n:c.dataset.cell,member:c.dataset.member,letter:tg.textContent,own:ownGap,other:other,next:who,box:[b.left,b.right,b.top,b.bottom],cell:[cb.left,cb.right,cb.top,cb.bottom]})}
const g=document.querySelector('.grid');if(g){const b=g.getBoundingClientRect();o.grid=[b.top,b.bottom]}
return o}"""


def faults(m, card, rows, baserate=False):
    X = []
    E = {e['element_id']: e['text'] for e in tsv(F / 'elements.tsv') if e['element_id'].startswith(f'c{card}.')}
    got = {t['el']: t for t in m['t']}
    X += [f'text {k}: drawn {got[k]["text"] if k in got else None!r}' for k in E if k not in got or got[k]['text'] != E[k]
          if not (baserate and k == 'c1.base')]
    X += [f'text {k} in no row' for k in got if k not in E and not (baserate and k.startswith('alt.'))]
    for t in m['t']:
        if t['fs'] < FLOOR:
            X.append(f'size {t["el"]}: {t["fs"] * 560 / 1500:.2f} px at 560')
        for q in t['L']:
            if q['x0'] < MARGIN or q['x1'] > PAGE - MARGIN or q['y0'] < 16 or q['y1'] > PAGE - 16:
                X.append(f'outside the page {t["el"]}')
        n = {'c1.h1': 2, 'c2.h1': 3, 'c1.rule': 2, 'c1.notdrawn': 3, 'c2.three': 2, 'c2.none.t': 3, 'c1.key.lead': 2}.get(t['el'])
        if n and len(t['L']) > n:
            X.append(f'lines {t["el"]}: {len(t["L"])}')
    if sum(len(t['L']) for t in m['t'] if 'foot' in t['el']) > 4:
        X.append('foot lines over 4')
    A = [(t['el'], q) for t in m['t'] for q in t['L']]
    for i, (a, p) in enumerate(A):
        for b, q in A[i + 1:]:
            if a != b and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 3:
                X.append(f'overlap {a} / {b}')
    X += [f'break inside {s}' for s, n in m['nb'] if n != 1]
    if m['page'] != [PAGE, PAGE] or m['wrap'] > PAGE:
        X.append(f'page {m["page"]} content {m["wrap"]}')
    if card == 1:
        want = {r['drawn_on_card_1_at']: r for r in rows if r['among_the_59'] == 'yes'}
        cells = {c['n']: c for c in m['cells']}
        if sorted(cells) != sorted(want):
            X.append(f'cells drawn {len(cells)} of {len(want)}')
        for n, r in want.items():
            c = cells.get(n)
            if not c:
                continue
            for a, b in (('member', r['member']), ('name', r['member']), ('chips', r['chips_mark']), ('pause', r['pause_mark']),
                         ('letter', r['line_d_mark']), ('tag', r['line_d_mark'])):
                if c[a] != b:
                    X.append(f'cell {n} {r["member"]}: {a} drawn {c[a]!r}, the table {b!r}')
            if c['box'][1] > PAGE - MARGIN or c['box'][0] < MARGIN:
                X.append(f'cell {n} outside the page')
        for g in m['badges']:
            if not g['own'] < g['other']:
                X.append(f'badge {g["letter"]} of {g["member"]}: {g["own"]:.0f} px from its own name, {g["other"]:.0f} px from {g["next"]}')
            if g['own'] > 20:
                X.append(f'badge {g["letter"]} of {g["member"]}: {g["own"]:.0f} px from its own name, over 20')
            b, c = g['box'], g['cell']
            if b[0] < c[0] - 1 or b[1] > c[1] + 1 or b[2] < c[2] - 1 or b[3] > c[3] + 1:
                X.append(f'badge {g["letter"]} of {g["member"]} outside its own cell')
        if len(m['badges']) != sum(1 for c in m['cells'] if c['letter'] != '-'):
            X.append(f'badges drawn {len(m["badges"])}')
        low = max(q['y1'] for t in m['t'] for q in t['L'])
        if PAGE - low > BAND_MAX:  # no empty band under the sources line
            X.append(f'empty band under the foot: {PAGE - low:.0f} px, over {BAND_MAX}')
        if m['grid'] and (m['grid'][1] - m['grid'][0]) < 0.45 * PAGE:
            X.append(f'grid height {m["grid"][1] - m["grid"][0]:.0f} under 45 percent')
    return X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--card', required=True, choices=['1', '2'])
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--baserate', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    a = ap.parse_args()
    if a.baserate and a.card != '1':
        sys.exit('refused: --baserate is for card 1')
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    h, g = out / f'card_{a.card}.html', out / f'card_{a.card}.png'
    for p in (h, g):
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    E = {e['element_id']: e for e in tsv(F / 'elements.tsv')}
    rows = tsv(F / 'rows.tsv')
    s = card1(E, rows, a.plant, a.baserate) if a.card == '1' else card2(E, a.plant)
    with open(h, 'x', encoding='utf-8') as fh:
        fh.write(s)
    if not (a.measure or a.render):
        print(f'build: wrote card_{a.card}.html')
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
        X = faults(m, int(a.card), rows, a.baserate)
        v = b.version
        if a.render and not X:
            p.screenshot(path=str(g))
        b.close()
    for g in m.get('badges', []):
        print(f'  badge {g["letter"]}: {g["member"]}, {g["own"]:.0f} px after its own label, nearest other member\'s mark on its line '
              + (f'{g["other"]:.0f} px away ({g["next"]})' if g['other'] < 1e8 else 'none'))
    for x in X:
        print('  FAULT', x)
    gh = (f'; grid {m["grid"][1] - m["grid"][0]:.0f} px high; below the last line {PAGE - max(q["y1"] for t in m["t"] for q in t["L"]):.0f} px'
          if m['grid'] else '')
    print(f'build: card {a.card}; browser {v}; {len(m["t"])} texts measured; content height {m["wrap"]} of {PAGE}{gh}; smallest text '
          f'{min(t["fs"] for t in m["t"]) * 560 / 1500:.2f} px at 560; {len(X)} faults' + (f'; card_{a.card}.png 3000 by 3000' if a.render and not X else ''))
    print('build:', 'PASS' if not X else 'FAIL')
    return 1 if X else 0


if __name__ == '__main__':
    sys.exit(main())
