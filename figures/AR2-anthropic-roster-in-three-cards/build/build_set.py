"""Draws the three cards of this entry from the record of the published entry AR1 (record.tsv, record/rows.tsv, record/hits.tsv,
record/council.tsv, record/AR1_elements.tsv, build/rule_words.tsv, LIMITS.md point 11): figure_1.html (the map), figure_2.html (the
lobbyists by name), figure_3.html (the council by name) and elements.tsv (every drawn element, its words, its red words and the record row
it rests on). With --measure or --render it opens each page in Chrome through Playwright for Python and tests the layout; with --render it
also writes figure_N.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2), only for a page that passes.
Layout tests: every text at least 22 px on the page (44 at full size), every name at least 36 (72); no text or mark outside the margin; no
two text boxes overlapping (a text box: each line's width, and the line height around the line's centre); no break inside a quarter, a
span of years or a part in brackets; every text read back equal to elements.tsv; the red words equal the column red_words, in order.
Card 1: the four columns are the word list's groups and hold the 12 drawn lobbyists only; a mark is solid, or a ring where every place
the matched words stand in the drawn wording is inside a committee's name ("Cmte on ..."). The advisory council stands below the grid,
full width, by name in the order of record/council.tsv, without any mark of the word list.
Usage: python3 -I -B build/build_set.py --outdir <new folder> [--measure | --render] [--chrome <path>]
          [--plant small|overlap|text|red|wide|council_in_grid|croghan_solid|ketchel_ring]
--plant puts one fault in (the tests must then fail). Writes only into the new folder, refuses a file that exists, removes nothing.
Exit: 0 done; 1 a test failed; 3 no browser."""
import argparse
import os
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import make_record as M  # noqa: E402  (the published matcher: hits())

PAGE, MARGIN = 1500, 30
FLOOR, NAME_FLOOR = 22.0, 36.0
PAPER, INK, MUTED, RED, RULE = '#f7f4ed', '#1c211f', '#565d59', '#c8321f', '#cfcabd'
LOB, COU = '#8a4300', '#1f3f6e'          # one colour for lobbyists, one for council members, on every card
NB = re.compile(r'[0-9]{4} Q[1-4]|[0-9]{4}-[0-9]{4}|(?:Aug|Dec)\. [0-9]{1,2}, [0-9]{4}|\([^()]{1,24}\)|github\.com/\S+')
COUNCIL_LINE = "Not sorted by the word list. Each member's past post, in the release's words: card 3."
RING_KEY = "ring: matched inside a House committee's name (the words are on card 2)"
IN_COMMITTEE = re.compile(r'(?:Cmte|Committee|Comm\.?) on $')


def in_committee_name(words, matched):
    """True when every place the matched words stand in the drawn wording follows a committee's "Cmte on " (or "Committee on ")."""
    at = [i for i in range(len(words)) if words.startswith(matched, i)]
    return bool(at) and all(IN_COMMITTEE.search(words[:i]) for i in at)


def tsv(p):
    return M.tsv(p)


def load():
    D = {}
    D['E1'] = {e['element_id']: e for e in tsv(F / 'record' / 'AR1_elements.tsv')}
    D['R'] = {r['id']: r for r in tsv(F / 'record.tsv')}
    D['rows'] = {r['lobbyist_id']: r for r in tsv(F / 'record' / 'rows.tsv')}
    D['hits'] = [dict(r, line=i) for i, r in enumerate(tsv(F / 'record' / 'hits.tsv'), 2)]
    D['council'] = tsv(F / 'record' / 'council.tsv')
    D['W'] = tsv(HERE / 'rule_words.tsv')
    lim = (F / 'LIMITS.md').read_text(encoding='utf-8')
    m = re.search(r"^11\. The order of the rows follows the list's groups \(([^)]*)\)", lim, re.M)
    names = m.group(1).split(', ')
    assert len(names) == 4, names
    D['groups'] = [(g, n[0].upper() + n[1:]) for g, n in zip((1, 2, 3, 4), names)]
    E1 = D['E1']
    L = []
    for k in sorted({k.split('.')[0] for k in E1 if re.match(r'L[0-9]+\.name$', k)}):
        lid = re.search(r'lobbyist ([0-9]+)', E1[k + '.name']['rests_on']).group(1)
        r = D['rows'][lid]
        assert r['name_as_filed'] == E1[k + '.name']['text'] and r['drawn'] == 'yes', lid
        H = [h for h in D['hits'] if h['lobbyist_id'] == lid]
        L.append({'k': k, 'id': lid, 'name': r['name_as_filed'], 'meta': E1[k + '.meta']['text'], 'words': E1[k + '.words']['text'],
                  'red': E1[k + '.words']['red_words'], 'g': E1[k + '.g']['text'],
                  'groups': {g: [h for h in H if int(h['group']) == g] for g in (1, 2, 3, 4)}})
    C = []
    for i, c in enumerate(D['council'], 1):
        k = f'C{i:02d}'
        assert E1[k + '.name']['text'] == c['name_as_printed'] and E1[k + '.words']['text'] == '"' + c['words_drawn'] + '"', k
        H = M.hits(c['words_drawn'], D['W'])
        C.append({'k': k, 'order': c['order'], 'name': c['name_as_printed'], 'words': E1[k + '.words']['text'],
                  'groups': {g: [h for h in H if h[2] == g] for g in (1, 2, 3, 4)}, 'raw': c['words_drawn']})
    D['L'], D['C'] = L, C
    return D


# ---------------------------------------------------------------- texts
class Card:
    def __init__(self, n):
        self.n, self.els = n, []

    def t(self, eid, text, size, rests, red='', cls='', tag='div', style='', draw=None, draw_red=None):
        """draw, draw_red: a planted fault drawn on the page while elements.tsv keeps the true row"""
        eid = f'{self.n}.{eid}'
        self.els.append({'element_id': eid, 'size_px_on_1500': str(size), 'text': text, 'red_words': red, 'rests_on': rests})
        return (f'<{tag} class="t {cls}" id="{escape(eid)}" data-el="{escape(eid)}" style="font-size:{size}px;{style}">'
                f'{txt(text if draw is None else draw, red if draw_red is None else draw_red)}</{tag}>')

    def dot(self, eid, shape, size, rests, word_list):
        eid = f'{self.n}.{eid}'
        self.els.append({'element_id': eid, 'size_px_on_1500': str(size), 'text': shape, 'red_words': '', 'rests_on': rests + ' | ' + word_list})
        return f'<span class="dot {shape}" id="{escape(eid)}" data-dot="{escape(eid)}" style="width:{size}px;height:{size}px"></span>'


def marks(s, red):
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


BASE = f'''*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:28px 40px 24px;display:flex;flex-direction:column}}.t{{line-height:1.12}}.nb{{white-space:nowrap}}
.red{{color:{RED};font-weight:800;white-space:nowrap}}.top{{display:flex;justify-content:space-between;align-items:baseline;color:{MUTED};font-weight:700}}
.set{{color:{INK};font-weight:800;letter-spacing:1px}}.h1{{font-weight:800;line-height:1.06;letter-spacing:-0.8px;margin-top:6px}}
.foot{{border-top:2px solid {RULE};padding-top:6px;color:{MUTED};margin-top:auto}}
.dot{{display:inline-block}}.dot.circle{{border-radius:50%;background:{LOB}}}.dot.square{{background:{COU}}}
.lob{{color:{LOB}}}.cou{{color:{COU}}}.nm{{font-weight:800;line-height:1.04;white-space:nowrap}}'''


def head(c, D, with_date=True, title='', title_rests='', title_size=40, date_text=None, date_rests='record/AR1_elements.tsv date'):
    E1 = D['E1']
    d = date_text if date_text is not None else E1['date']['text']
    s = '<div class="top">' + c.t('set', f'{c.n} of 3', 24, 'the card\'s place in the set', cls='set')
    s += (c.t('date', d, 22, date_rests) if with_date else '') + '</div>'
    s += c.t('h1', title, title_size, title_rests, cls='h1')
    return s


def card1(D, plant=''):
    c = Card(1)
    E1, R = D['E1'], D['R']
    s = head(c, D, title=E1['h1']['text'], title_rests='record/AR1_elements.tsv h1', title_size=36)
    # the funnel: three bars to scale, the entry's own words; the council beside it
    n = [int(R[k]['value']) for k in ('A.lobbyists', 'A.with', 'A.picked')]
    assert [str(x) for x in n] == [E1[f'band.{i}n']['text'] for i in (1, 2, 3)]
    full = 560
    rows = ''
    for i, (k, v) in enumerate(zip(('A.lobbyists', 'A.with', 'A.picked'), n), 1):
        big = i == 3
        num = '16' if (plant == 'text' and big) else None
        w = round(full * v / n[0])
        rows += (f'<div class="fr{" big" if big else ""}">' + c.t(f'f{i}.n', str(v), 108 if big else 52, f'record.tsv {k}', cls='fn' + (' red' if big else ' lob'), draw=num)
                 + '<div class="fb">' + c.t(f'f{i}.t', E1[f'band.{i}t']['text'], 22, f'record/AR1_elements.tsv band.{i}t', cls='ft')
                 + f'<div class="bar{" rb" if big else ""}" data-bar="{i}" style="width:{w}px"></div></div></div>')
    cm = R['C.members']
    box = ('<div class="cbox"><div class="cn">' + c.t('c.n', cm['value'], 74, 'record.tsv C.members', cls='fn cou')
           + c.t('c.not', 'NOT LOBBYISTS', 24, 'record/AR1_elements.tsv hd.R; LIMITS.md point 14', cls='cnot cou') + '</div>'
           + c.t('c.t', cm['what'], 22, 'record.tsv C.members (what)', cls='ct') + '</div>')
    s += f'<div class="funnel"><div class="frs">{rows}</div>{box}</div>'
    # the matrix: the lobbyists only; the council below it, outside the grid
    G = D['groups']
    g = '<div class="mx">' + '<div class="mh0"></div>' + ''.join(
        c.t(f'col{gi}', name, 22, f'LIMITS.md point 11; build/rule_words.tsv group {gi}', cls='mh') for gi, name in G)
    lab_l = E1['hd.L']['text'].split(':')[0]
    g += ('<div class="lab">' + c.t('lab.L', lab_l, 22, 'record/AR1_elements.tsv hd.L', cls='lob labt', tag='span')
          + '<span class="keys"><span class="key">' + c.dot('key.L', 'circle', 22, 'legend', 'a word of the list in the filing\'s words')
          + c.t('key.Lt', 'a word of the published list, in the filing\'s words', 22, 'build/rule_words.tsv; record/hits.tsv', cls='keyt', tag='span')
          + '</span><span class="key">' + c.dot('key.R', 'ring', 22, 'legend', 'matched inside a House committee\'s name')
          + c.t('key.Rt', RING_KEY, 22, 'LIMITS.md (head) and point 8; record/hits.tsv', cls='keyt', tag='span')
          + '</span></span></div>')
    first_l = None
    for i, p in enumerate(D['L']):
        if plant == 'drop' and i == 1:
            continue
        cls = ' newg' if first_l is not None and p['g'] != first_l else ''
        first_l = p['g']
        g += f'<div class="nmc{cls}">' + c.t(f'{p["k"]}.name', p['name'], 36, f'record/rows.tsv lobbyist {p["id"]}', cls='nm lob') + '</div>'
        for gi, _ in G:
            if gi == 4:
                if i == 0:
                    g += ('<div class="zero" style="grid-row:span %d">' % len(D['L'])
                          + c.t('zero', R['A.committee_words']['what'].split('In words: ', 1)[1], 22, 'record.tsv A.committee_words (its sentence after "In words:")', cls='zt') + '</div>')
                continue
            H = p['groups'][gi]
            gi_draw = gi
            if plant == 'move' and i == 0:
                gi_draw = {1: 2, 2: 1}.get(gi, gi)
                H = p['groups'][gi_draw]
            g += f'<div class="cell{cls}">'
            if plant == 'council_in_grid' and i == 0 and gi == 3:
                g += c.dot(f'{D["C"][1]["k"]}.g1', 'square', 30, f'record/council.tsv order {D["C"][1]["order"]}', 'a planted council mark')
            if H:
                ring = all(in_committee_name(p['words'], h['words_matched']) for h in H)
                if plant == 'croghan_solid' and p['name'] == 'MARY CROGHAN':
                    ring = False
                if plant == 'ketchel_ring' and p['name'] == 'MICAH KETCHEL':
                    ring = True
                g += c.dot(f'{p["k"]}.g{gi}', 'ring' if ring else 'circle', 30,
                           'record/hits.tsv lines ' + ', '.join(str(h['line']) for h in H) + f' (lobbyist {p["id"]})',
                           'matched: ' + ', '.join(dict.fromkeys(h['words_matched'] for h in H))
                           + ('; inside a committee\'s name in the drawn words' if ring else ''))
            g += '</div>'
    g += '</div>'
    s += g
    # the council: its own block, full width, outside the grid; names only, in the order of record/council.tsv
    lab_c = E1['hd.R']['text'].split(':')[0].replace("ITS ", "ANTHROPIC'S ", 1)
    k = '<div class="cblock">' + c.t('lab.C', lab_c, 26, 'record/AR1_elements.tsv hd.R', cls='cou labt') + '<div class="cnames">'
    for i, p in enumerate(D['C']):
        lob_colour = plant == 'colour' and i == 0
        k += ('<div class="cnm">' + c.dot(f'{p["k"]}.mark', 'square', 24, 'the mark of a council member (as on card 3)', 'no word')
              + c.t(f'{p["k"]}.name', p['name'], 38, f'record/council.tsv order {p["order"]}', cls='nm ' + ('lob' if lob_colour else 'cou')) + '</div>')
    k += '</div>' + c.t('c.line', COUNCIL_LINE, 24, 'LIMITS.md (head); card 3', cls='cline') + '</div>'
    s += k
    s += '<div class="foot">' + c.t('foot', E1['foot.2']['text'], 22, 'record/AR1_elements.tsv foot.2; record.tsv A.not_drawn') + '</div>'
    css = f'''.funnel{{display:flex;gap:28px;margin-top:12px;border-top:5px solid {INK};padding-top:10px}}.frs{{flex:1;display:flex;flex-direction:column;gap:6px}}
.fr{{display:grid;grid-template-columns:118px 1fr;column-gap:14px;align-items:center}}.fn{{font-weight:800;line-height:1;letter-spacing:-2px;text-align:right}}
.fb{{display:flex;flex-direction:column;gap:5px}}.ft{{font-weight:700;line-height:1.1}}.bar{{height:12px;background:{LOB}}}.bar.rb{{background:{RED};height:16px}}
.cbox{{width:430px;border-left:5px solid {COU};padding-left:16px}}.cn{{display:flex;align-items:center;gap:14px}}.cnot{{font-weight:800;letter-spacing:0.5px}}
.ct{{font-weight:700;color:{COU};line-height:1.12;margin-top:4px}}
.mx{{display:grid;grid-template-columns:520px repeat(4,225px);margin-top:14px;align-items:center}}
.mh{{font-weight:800;line-height:1.08;align-self:end;padding:0 8px 6px;text-align:center;border-bottom:3px solid {INK};height:100%;display:flex;align-items:flex-end;justify-content:center}}
.mh0{{border-bottom:3px solid {INK};height:100%}}
.lab{{grid-column:1/-1;display:flex;flex-direction:column;gap:6px;padding:8px 0 6px}}.labt{{font-weight:800;letter-spacing:0.4px}}.keyt{{color:{MUTED};font-weight:700}}
.keys{{display:flex;gap:40px}}.key{{display:flex;align-items:center;gap:10px}}
.dot.ring{{border-radius:50%;background:transparent;border:5px solid {LOB}}}
.nmc{{height:47px;display:flex;align-items:center}}.cell{{height:47px;display:flex;align-items:center;justify-content:center;border-left:1px solid {RULE}}}
.newg{{border-top:2px solid {RULE}}}
.zero{{border-left:1px solid {RULE};align-self:stretch;display:flex;align-items:center;padding:0 12px}}.zt{{color:{MUTED};font-weight:700;line-height:1.15}}
.cblock{{border-top:5px solid {COU};margin-top:14px;padding-top:10px}}
.cnames{{display:grid;grid-template-columns:repeat(3,auto);justify-content:space-between;grid-template-rows:repeat(4,auto);grid-auto-flow:column;row-gap:8px;column-gap:20px;margin-top:10px}}
.cnm{{display:flex;align-items:center;gap:14px}}.cline{{font-weight:700;color:{COU};margin-top:10px;margin-bottom:6px}}'''
    if plant == 'small':
        css += '#\\31 \\.foot{font-size:17px !important}'
    if plant == 'overlap':
        css += '.foot{position:relative;top:-60px}'
    if plant == 'wide':
        css += '.cbox{margin-right:-120px}'
    return c, s, css


def card2(D, plant=''):
    c = Card(2)
    E1 = D['E1']
    s = head(c, D, title="Lobbyists named on Anthropic's lobbying filings: the past post, in the filing's words",
             title_rests='record/AR1_elements.tsv hd.L')
    s += c.t('sub', 'In red, the words the list matched.', 26, 'record/AR1_elements.tsv hd.L', cls='sub')
    s += '<div class="rows">'
    last = None
    for p in D['L']:
        words, red = p['words'], p['red']
        dw = words.replace('Clandestine', 'Covert') if (plant == 'text' and p['k'] == 'L02') else None
        dr = ' | '.join(red.split(' | ')[1:]) if (plant == 'red' and p['k'] == 'L02') else None
        rests = f'record/AR1_elements.tsv {p["k"]}.words; quotes.tsv lobbyist {p["id"]}; record/hits.tsv'
        cls = ' newg' if last is not None and p['g'] != last else ''
        last = p['g']
        s += (f'<div class="r2{cls}"><div class="nl">' + c.dot(f'{p["k"]}.mark', 'circle', 24, 'the mark of a lobbyist (card 1)', 'no word')
              + c.t(f'{p["k"]}.name', p['name'], 36, f'record/rows.tsv lobbyist {p["id"]}', cls='nm lob') + '</div>'
              + '<div class="wl">' + c.t(f'{p["k"]}.meta', p['meta'], 22, f'record/AR1_elements.tsv {p["k"]}.meta', cls='meta', tag='span') + ' '
              + c.t(f'{p["k"]}.words', words, 24, rests, red=red, cls='wd', tag='span', draw=dw, draw_red=dr) + '</div></div>')
    s += '</div><div class="foot">' + c.t('foot', E1['foot.1']['text'], 22, 'record/AR1_elements.tsv foot.1; LIMITS.md point 1') + '</div>'
    css = f'''.sub{{font-weight:700;color:{RED};margin-top:6px}}.rows{{margin-top:10px;border-top:5px solid {INK};padding-top:4px}}
.nl{{display:flex;align-items:center;gap:14px}}.r2{{padding:7px 0 8px;border-bottom:1px solid {RULE}}}.r2.newg{{border-top:3px solid {RULE}}}.wl{{line-height:1.18;margin-top:1px}}
.meta{{color:{MUTED};font-weight:700}}.wd{{line-height:1.18}}'''
    if plant == 'overlap':
        css += '.foot{position:relative;top:-80px}'
    return c, s, css


def card3(D, plant=''):
    c = Card(3)
    E1 = D['E1']
    rel = re.search(r'\(([A-Z]{3}\. [0-9]{1,2}, [0-9]{4})\)', E1['hd.R']['text']).group(1)
    rel = rel[0] + rel[1:3].lower() + rel[3:]
    s = head(c, D, title="Anthropic's advisory council, not lobbyists", title_rests='record/AR1_elements.tsv hd.R', title_size=62,
             date_text=f'Named in its release of {rel}', date_rests='record/AR1_elements.tsv hd.R; record.tsv C.members; sources.tsv REL')
    s += c.t('sub', "The past post, in its release's words", 26, 'record/AR1_elements.tsv hd.R', cls='sub3')
    s += '<div class="rows3">'
    for p in D['C']:
        s += ('<div class="r3"><div class="nl">' + c.dot(f'{p["k"]}.mark', 'square', 24, 'the mark of a council member (card 1)', 'no word')
              + c.t(f'{p["k"]}.name', p['name'], 48, f'record/council.tsv order {p["order"]}', cls='nm cou') + '</div>'
              + c.t(f'{p["k"]}.words', p['words'], 32, f'record/council.tsv order {p["order"]}; quotes.tsv', cls='w3') + '</div>')
    s += '</div><div class="foot">' + c.t('foot', E1['foot.3']['text'], 22, 'record/AR1_elements.tsv foot.3; sources.tsv') + '</div>'
    css = f'''.sub3{{font-weight:700;color:{MUTED};margin-top:6px}}.rows3{{margin-top:12px;border-top:5px solid {COU};padding-top:4px;display:flex;flex-direction:column}}
.nl{{display:flex;align-items:center;gap:16px}}.r3{{padding:22px 0 23px;border-bottom:1px solid {RULE};display:grid;grid-template-columns:600px 1fr;column-gap:24px;align-items:center}}.w3{{line-height:1.15}}'''
    return c, s, css


def page(c, s, css):
    title = next(e['text'] for e in c.els if e['element_id'].endswith('.h1'))
    return f'<!doctype html><meta charset="utf-8"><title>{escape(title)}</title><style>{fonts()}\n{BASE}\n{css}</style>\n<div class="wrap">{s}</div>\n'


JS = r"""() => {const o={t:[],dots:[],nb:[],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight]};
const w=document.querySelector('.wrap');o.wrap=w.scrollHeight;
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const L=[];
 const cs=getComputedStyle(el);const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.2;
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9,y0:1e9,y1:-1e9};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);
  l.y0=Math.min(l.y0,c-lh/2);l.y1=Math.max(l.y1,c+lh/2)}
 o.t.push({el:el.dataset.el,fs:parseFloat(cs.fontSize),text:el.textContent,L:L,color:cs.color,
  red:[...el.querySelectorAll('.red')].map(s=>s.textContent),redcolor:[...el.querySelectorAll('.red')].map(s=>getComputedStyle(s).color)})}
for(const d of document.querySelectorAll('[data-dot]')){const q=d.getBoundingClientRect();const cs=getComputedStyle(d);
 o.dots.push({el:d.dataset.dot,x0:q.left,x1:q.right,y0:q.top,y1:q.bottom,color:cs.backgroundColor,radius:cs.borderRadius})}
for(const b of document.querySelectorAll('[data-bar]')){const q=b.getBoundingClientRect();o.dots.push({el:'bar'+b.dataset.bar,x0:q.left,x1:q.right,y0:q.top,y1:q.bottom,color:getComputedStyle(b).backgroundColor,radius:''})}
for(const s of document.querySelectorAll('.nb,.red'))o.nb.push([s.textContent,[...s.getClientRects()].filter(q=>q.width>.5).length]);
return o}"""


def faults(m, els):
    X = []
    want = {e['element_id']: e for e in els if e['text'] not in ('circle', 'square', 'ring')}
    got = {t['el']: t for t in m['t']}
    X += [f'text {k}: drawn {got[k]["text"] if k in got else None!r}' for k in want if k not in got or got[k]['text'] != want[k]['text']]
    X += [f'text {k} in no row' for k in got if k not in want]
    for t in m['t']:
        red = [w for w in want.get(t['el'], {}).get('red_words', '').split(' | ') if w]
        if t['red'] != red:
            X.append(f'red {t["el"]}: {t["red"]}')
        if any(c != 'rgb(200, 50, 31)' for c in t['redcolor']):
            X.append(f'red colour {t["el"]}')
        floor = NAME_FLOOR if t['el'].endswith('.name') or re.search(r'\.b[0-9]$', t['el']) else FLOOR
        if t['fs'] < floor:
            X.append(f'size {t["el"]}: {t["fs"]:.1f} px on the page, {t["fs"] * 2:.0f} at full size')
        for q in t['L']:
            if q['x0'] < MARGIN or q['x1'] > PAGE - MARGIN or q['y0'] < 14 or q['y1'] > PAGE - 14:
                X.append(f'outside the page {t["el"]}')
    for d in m['dots']:
        if d['x0'] < MARGIN or d['x1'] > PAGE - MARGIN or d['y0'] < 14 or d['y1'] > PAGE - 14:
            X.append(f'outside the page {d["el"]}')
    A = [(t['el'], q) for t in m['t'] for q in t['L']] + [(d['el'], d) for d in m['dots']]
    for i, (a, p) in enumerate(A):
        for b, q in A[i + 1:]:
            if a != b and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 1:
                X.append(f'overlap {a} / {b}')
    X += [f'break inside {s}' for s, n in m['nb'] if n != 1]
    if m['page'] != [PAGE, PAGE] or m['wrap'] > PAGE:
        X.append(f'page {m["page"]} content {m["wrap"]}')
    return X


def cards(D, alternates=False, plant=''):
    return [('figure_1', card1(D, plant)), ('figure_2', card2(D, plant)), ('figure_3', card3(D, plant))]


def elements_table(C):
    head_ = ['element_id', 'size_px_on_1500', 'text', 'red_words', 'rests_on']
    rows = [e for _, (c, _s, _css) in C for e in c.els]
    return M.table(head_, [[e[h] for h in head_] for e in rows])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=['', 'small', 'overlap', 'text', 'red', 'wide', 'council_in_grid', 'croghan_solid', 'ketchel_ring'])
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    D = load()
    C = cards(D, False, a.plant)
    et = 'elements.tsv'
    names = [et] + [f'{n}.{x}' for n, _ in C for x in ('html', 'png')]
    for p in names:
        if (out / p).exists():
            sys.exit(f'refused: {p} exists')
    with open(out / et, 'x', encoding='utf-8') as fh:
        fh.write(elements_table(C))
    for n, (c, s, css) in C:
        with open(out / f'{n}.html', 'x', encoding='utf-8') as fh:
            fh.write(page(c, s, css))
    if not (a.measure or a.render):
        print(f'build_set: wrote {et} and {len(C)} pages')
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build_set: Playwright for Python is not installed')
        return 3
    if not os.path.exists(a.chrome):
        print('build_set: no browser at the path named')
        return 3
    bad = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=a.chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        v = b.version
        for n, (c, s, css) in C:
            p = b.new_page(viewport={'width': PAGE, 'height': PAGE}, device_scale_factor=2)
            p.goto((out / f'{n}.html').resolve().as_uri())
            p.evaluate('document.fonts.ready.then(() => true)')
            m = p.evaluate(JS)
            X = faults(m, c.els)
            if a.render and not X:
                p.screenshot(path=str(out / f'{n}.png'))
            p.close()
            for x in X:
                print('  FAULT', n, x)
            small = min(t['fs'] for t in m['t'])
            print(f'build_set: {n}: {len(m["t"])} texts and {len(m["dots"])} marks measured; content height {m["wrap"]} of {PAGE}; smallest text '
                  f'{small:.0f} px on the page ({small * 2:.0f} at full size, {small * 430 / 1500:.1f} at 430 wide); {len(X)} faults'
                  + (f'; {n}.png 3000 by 3000' if a.render and not X else ''))
            bad += len(X)
        b.close()
    print(f'build_set: browser {v}')
    print('build_set:', 'PASS' if not bad else 'FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
