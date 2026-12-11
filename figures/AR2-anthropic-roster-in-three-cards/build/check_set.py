"""Checks the three cards of this entry against the record of the published entry AR1, then plants faults and requires each refused.
Tests: elements.tsv is what build/build_set.py makes; every name, firm, quarter, quoted word and red word equals the record (record/rows.tsv,
record/AR1_elements.tsv, quotes.tsv, record/hits.tsv, record/council.tsv); every drawn lobbyist is one AR1 draws and every one AR1 draws is
here; every mark in card 1's columns rests on rows of record/hits.tsv, and no hits row of a drawn lobbyist lacks its mark; no council
member has a mark in a column, and no key line for squares stands; the council's line under its names is the one LIMITS.md gives, letter
for letter; the one mark drawn as a ring is MARY CROGHAN's under Departments, the hits row whose matched words
stand inside "Cmte on Homeland Security", and every other mark is solid; every number printed outside a quotation is a value of record.tsv, a year, a
quarter, a date the record prints or the card's place in the set; "not lobbyists" stands on cards 1 and 3; no personal pronoun, no dollar
figure, no Nvidia count on a card; then, measured in the rendered pages: each mark sits in its person's row and its group's column; no
two text boxes overlap and nothing leaves the page; type at least 22 px on the page (44 at full size), names at least 36 (72); the
red words drawn red; lobbyists in one colour and round marks, council members in another and square marks; the contrast of every text
colour and mark against the paper, and the two person colours apart for readers who cannot tell red from green.
Usage: python3 -I -B build/check_set.py [--chrome <path>] [--contrast <new file>]. Writes only into a new temporary folder for the planted faults; removes
nothing. Last line: check_set: PASS or FAIL."""
import argparse
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import make_record as M  # noqa: E402
import build_set as B  # noqa: E402

PRONOUN = re.compile(r'\b(he|him|his|she|her|hers|himself|herself|they|them|their)\b', re.I)
PRONOUN_OK = {'of them list a past government post (a covered position)'}  # AR1's band text: "them" is the 49 lobbyists, not a person
REFUSED = re.compile(r'\$|\bdollars?\b|\bhired?\b|revolving|nvidia', re.I)
NOT_DRAWN = ('JAMES WILLIAMS', 'KIRSTEN CHADWICK', 'WILLIAM KIRK BLALOCK')
# the council's line, the ring's key line and the one ring, written here as fixed for this entry (not read from the build)
FIXED_LINE = "Not sorted by the word list. Each member's past post, in the release's words: card 3."
FIXED_RING_KEY = "ring: matched inside a House committee's name (the words are on card 2)"
FIXED_RING = ('MARY CROGHAN', 3, 'Homeland Security', 'Cmte on Homeland Security')   # name, group, term, the committee's name it stands in


def tsv(p):
    return M.tsv(p)


def lines_of(s):
    ls = s.rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def t_record(E):
    """Elements against the record."""
    X = []
    E1 = {e['element_id']: e for e in tsv(F / 'record' / 'AR1_elements.tsv')}
    R = {r['id']: r for r in tsv(F / 'record.tsv')}
    rows = {r['lobbyist_id']: r for r in tsv(F / 'record' / 'rows.tsv')}
    hits = [dict(r, line=i) for i, r in enumerate(tsv(F / 'record' / 'hits.tsv'), 2)]
    council = tsv(F / 'record' / 'council.tsv')
    quotes = tsv(F / 'quotes.tsv')
    W = tsv(HERE / 'rule_words.tsv')
    by = {e['element_id']: e for e in E}
    drawn = {r['lobbyist_id'] for r in rows.values() if r['drawn'] == 'yes'}
    ar1_ids = {k.split('.')[0]: re.search(r'lobbyist ([0-9]+)', e['rests_on']).group(1) for k, e in E1.items() if re.match(r'L[0-9]+\.name$', k)}
    for card in ('1', '2'):
        got = {}
        for e in E:
            m = re.match(rf'{card}\.(L[0-9]+)\.name$', e['element_id'])
            if m:
                lid = re.search(r'lobbyist ([0-9]+)', e['rests_on']).group(1)
                got[lid] = e
                if rows[lid]['name_as_filed'] != e['text']:
                    X.append(f'{e["element_id"]}: name {e["text"]!r} is not the filing\'s')
                if ar1_ids.get(m.group(1)) != lid:
                    X.append(f'{e["element_id"]}: not AR1\'s row {m.group(1)}')
        if set(got) != drawn:
            X.append(f'card {card}: lobbyists drawn {len(got)}, AR1 draws {len(drawn)}; missing {sorted(drawn - set(got))}, extra {sorted(set(got) - drawn)}')
    if len(drawn) != int(R['A.drawn']['value']):
        X.append('drawn rows differ from record.tsv A.drawn')
    # firm, quarter, words, red words (card 2)
    qby = {}
    for q in quotes:
        m = re.search(r'lobbyist ([0-9]+)', q['place_in_the_source'])
        if m:
            qby.setdefault(m.group(1), []).append(q['quotation'])
    for k, lid in ar1_ids.items():
        r = rows[lid]
        firm = "Anthropic's own reports" if r['in_house'] == 'yes' else r['registrant_as_filed']
        meta = by.get(f'2.{k}.meta')
        if meta is None or meta['text'] != f'{firm}, from {r["first_quarter"]}:':
            X.append(f'2.{k}.meta: firm or quarter not as rows.tsv prints them')
        w = by.get(f'2.{k}.words')
        if w is None:
            X.append(f'2.{k}.words missing')
            continue
        if w['text'] != E1[f'{k}.words']['text'] or w['red_words'] != E1[f'{k}.words']['red_words']:
            X.append(f'2.{k}.words: words or red words differ from AR1')
        body = w['text'].strip('"')
        pieces = [p.strip(' ;') for p in re.split(r'\s*\.\.\.\s*', body) if p.strip(' ;')]
        for p in pieces:
            for part in [x.strip() for x in p.split('; ')]:
                if not any(part in q for q in qby.get(lid, [])):
                    X.append(f'2.{k}.words: {part!r} not in the filing\'s words (quotes.tsv)')
        reds = [x for x in w['red_words'].split(' | ') if x]
        matched = {h['words_matched'] for h in hits if h['lobbyist_id'] == lid}
        X += [f'2.{k}.words: red {x!r} is no match of hits.tsv' for x in reds if x not in matched]
        if 'Trump' in ' '.join(reds) or 'President Donald' in ' '.join(reds):
            X.append(f'2.{k}.words: the President\'s name drawn red')
    # council
    for i, c in enumerate(council, 1):
        k = f'C{i:02d}'
        for card in ('1', '3'):
            n = by.get(f'{card}.{k}.name')
            if n is None or n['text'] != c['name_as_printed']:
                X.append(f'{card}.{k}.name: not the release\'s name')
        w = by.get(f'3.{k}.words')
        if w is None or w['text'] != '"' + c['words_drawn'] + '"' or not any(q['quotation'] == c['words_drawn'] for q in quotes):
            X.append(f'3.{k}.words: not the drawn words of record/council.tsv and quotes.tsv')
    # the marks of card 1
    for k, lid in ar1_ids.items():
        for g in (1, 2, 3, 4):
            H = [h for h in hits if h['lobbyist_id'] == lid and int(h['group']) == g]
            d = by.get(f'1.{k}.g{g}')
            if H and d is None:
                X.append(f'1.{k}.g{g}: hits rows {[h["line"] for h in H]} without a mark')
            if d is not None:
                lines = [int(x) for x in re.findall(r'[0-9]+', d['rests_on'].split('lines ', 1)[-1].split(' (')[0])]
                if not H or sorted(lines) != sorted(h['line'] for h in H):
                    X.append(f'1.{k}.g{g}: a mark that rests on no hits row of its group')
    # the council: no mark in a column, no key line for squares, the line under its names
    X += [f'{e["element_id"]}: a council mark inside a column' for e in E if re.match(r'1\.C[0-9]+\.g[0-9]$', e['element_id'])]
    X += [f'{e["element_id"]}: a key line for squares' for e in E if e['element_id'].startswith('1.key.C')]
    ln = [e for e in E if e['element_id'] == '1.c.line']
    if len(ln) != 1 or ln[0]['text'] != FIXED_LINE:
        X.append(f'1.c.line: the council line is not the fixed line, letter for letter: {[e["text"] for e in ln]}')
    kr = [e for e in E if e['element_id'] == '1.key.Rt']
    if len(kr) != 1 or kr[0]['text'] != FIXED_RING_KEY or not any(e['element_id'] == '1.key.R' and e['text'] == 'ring' for e in E):
        X.append('1.key.R: the ring\'s key line is not the fixed line')
    # the ring: read from the record, then held to the one row fixed for this entry
    want_ring = set()
    for k, lid in ar1_ids.items():
        words = E1[f'{k}.words']['text']
        for h in hits:
            if h['lobbyist_id'] == lid and h['words_matched'] in words:
                at = [i for i in range(len(words)) if words.startswith(h['words_matched'], i)]
                if all(re.search(r'(?:Cmte|Committee) on $', words[:i]) for i in at):
                    want_ring.add((k, int(h['group']), h['line']))
    rr = [(k, g) for k, g, _ in want_ring]
    nm, grp, term, cname = FIXED_RING
    k0 = next(k for k, lid in ar1_ids.items() if rows[lid]['name_as_filed'] == nm)
    if rr != [(k0, grp)] or cname not in E1[f'{k0}.words']['text']:
        X.append(f'ring: the record gives {sorted(want_ring)}, the entry fixes one row of {nm} in group {grp}')
    for e in E:
        mm = re.match(r'1\.(L[0-9]+)\.g([1-4])$', e['element_id'])
        if mm:
            ring_wanted = (mm.group(1), int(mm.group(2))) in rr
            if (e['text'] == 'ring') != ring_wanted:
                X.append(f'{e["element_id"]}: ring drawn {e["text"] == "ring"}, the entry wants {ring_wanted}')
            if e['text'] not in ('ring', 'circle'):
                X.append(f'{e["element_id"]}: a lobbyist mark of shape {e["text"]!r}')
    X += [f'{e["element_id"]}: a mark of no person' for e in E if re.match(r'1\.[A-Z][0-9]+\.g[0-9]$', e['element_id'])
          and e['element_id'].split('.')[1] not in ar1_ids and not re.match(r'C[0-9]+$', e['element_id'].split('.')[1])]
    # numbers, words that must not stand, the council line
    allowed = {r['value'] for r in R.values()} | {'1', '2', '3'}
    for e in E:
        t = e['text']
        if e['element_id'].endswith('.words') or e['text'] in ('circle', 'square', 'ring'):
            continue
        t2 = re.sub(r'[0-9]{4} Q[1-4]|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\. [0-9]{1,2}, [0-9]{4}|\b20[0-9]{2}\b|github\.com/\S+', '', t)
        t2 = t2.replace('third quarter', '')
        for n in re.findall(r'[0-9]+', t2):
            if n not in allowed:
                X.append(f'{e["element_id"]}: number {n} is not a record.tsv value')
    for k, v in (('1.f1.n', 'A.lobbyists'), ('1.f2.n', 'A.with'), ('1.f3.n', 'A.picked'), ('1.c.n', 'C.members')):
        if by.get(k, {}).get('text') != R[v]['value']:
            X.append(f'{k}: not record.tsv {v} ({R[v]["value"]})')
    for card in ('1', '3'):
        if not any('not lobbyists' in e['text'].lower() for e in E if e['element_id'].startswith(card + '.')):
            X.append(f'card {card}: the council line "not lobbyists" is missing')
    for e in E:
        if e['text'] in PRONOUN_OK:
            continue
        if PRONOUN.search(e['text']) and not e['element_id'].endswith('.words'):
            X.append(f'{e["element_id"]}: pronoun {PRONOUN.search(e["text"]).group(0)!r}')
        bare = re.sub(r'github\.com/\S+', '', e['text'])  # the repository's address holds the word nvidia
        if REFUSED.search(bare):
            X.append(f'{e["element_id"]}: refused word {REFUSED.search(bare).group(0)!r}')
        if any(n in e['text'] for n in NOT_DRAWN):
            X.append(f'{e["element_id"]}: a person AR1 does not draw')
    if not any(e['element_id'] == '1.zero' and e['text'] == R['A.committee_words']['what'].split('In words: ', 1)[1] for e in E):
        X.append('card 1: the committee zero without its control sentence')
    return X


JS = r"""() => {const o={t:[],d:[]};
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const cs=getComputedStyle(el);
 const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.2;const L=[];
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);l.y0=c-lh/2;l.y1=c+lh/2}
 const b=el.getBoundingClientRect();
 o.t.push({el:el.dataset.el,text:el.textContent,fs:parseFloat(cs.fontSize),color:cs.color,L:L,box:[b.left,b.right,b.top,b.bottom],
   red:[...el.querySelectorAll('.red')].map(s=>[s.textContent,getComputedStyle(s).color])})}
for(const d of document.querySelectorAll('[data-dot],[data-bar]')){const q=d.getBoundingClientRect();const cs=getComputedStyle(d);
 o.d.push({el:d.dataset.dot||('bar'+d.dataset.bar),x0:q.left,x1:q.right,y0:q.top,y1:q.bottom,color:cs.backgroundColor,round:cs.borderRadius==='50%',
  border:cs.borderTopColor,bw:parseFloat(cs.borderTopWidth)||0})}
const g=document.querySelector('.mx');if(g){const q=g.getBoundingClientRect();o.grid=[q.left,q.right,q.top,q.bottom]}
o.size=[document.documentElement.scrollWidth,document.documentElement.scrollHeight];return o}"""


def rgb(s):
    if s.startswith('#'):
        return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(int(float(x)) for x in re.findall(r'[0-9.]+', s)[:3])


def lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(c):
    r, g, b = (lin(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


CVD = {'protan': ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
       'deutan': ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
       'tritan': ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900))}


def lab(lrgb):
    r, g, b = (min(1, max(0, v)) for v in lrgb)
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))


def de(a, b, m=None):
    A, Bc = [lin(x) for x in a], [lin(x) for x in b]
    if m:
        A = [sum(m[i][j] * A[j] for j in range(3)) for i in range(3)]
        Bc = [sum(m[i][j] * Bc[j] for j in range(3)) for i in range(3)]
    return sum((p - q) ** 2 for p, q in zip(lab(A), lab(Bc))) ** 0.5


def measure(pages, chrome):
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        for n, h in pages.items():
            p = b.new_page(viewport={'width': 1500, 'height': 1500})
            p.goto(Path(h).resolve().as_uri())
            p.evaluate('document.fonts.ready.then(() => true)')
            out[n] = p.evaluate(JS)
            p.close()
        b.close()
    return out


def t_render(E, Mm, report=None):
    X = []
    paper = rgb(B.PAPER)
    LOB, COU = rgb(B.LOB), rgb(B.COU)
    E1 = {e['element_id']: e for e in tsv(F / 'record' / 'AR1_elements.tsv')}
    for n, m in Mm.items():
        card = n.split('_')[1][0]
        if m['size'] != [1500, 1500]:
            X.append(f'{n}: page {m["size"]}')
        T = {t['el']: t for t in m['t']}
        for t in m['t']:
            name = t['el'].endswith('.name') or bool(re.search(r'\.b[0-9]$', t['el']))
            if t['fs'] < (36 if name else 22):
                X.append(f'{n} {t["el"]}: {t["fs"]} px on the page')
            for q in t['L']:
                if q['x0'] < 30 or q['x1'] > 1470 or q['y0'] < 14 or q['y1'] > 1486:
                    X.append(f'{n} {t["el"]}: leaves the card')
            if name:
                want = COU if re.match(r'[0-9]\.C[0-9]+\.', t['el']) else LOB
                if rgb(t['color']) != want:
                    X.append(f'{n} {t["el"]}: a {"council member" if want == COU else "lobbyist"} in the other colour')
            et = next((e['text'] for e in E if e['element_id'] == t['el']), None)
            if t['text'] != et:
                X.append(f'{n} {t["el"]}: drawn text {t["text"]!r} is not its elements.tsv row')
            X += [f'{n} {t["el"]}: red word {w!r} not red' for w, c in t['red'] if rgb(c) != rgb(B.RED)]
            m2 = re.match(r'2\.(L[0-9]+\.words)$', t['el'])  # card 2: the red words AR1 draws, read from AR1's own elements
            src = E1[m2.group(1)]['red_words'] if m2 else next((e['red_words'] for e in E if e['element_id'] == t['el']), '')
            want_red = [w for w in src.split(' | ') if w]
            if [w for w, _ in t['red']] != want_red:
                X.append(f'{n} {t["el"]}: red words drawn {[w for w, _ in t["red"]]}')
            r = ratio(rgb(t['color']), paper)
            need = 3.0 if t['fs'] * 2 >= 60 else 4.5
            if report is not None:
                report.append(f'{n}\t{t["el"]}\t{t["fs"] * 2:.0f} px at full size\t{t["color"]}\t{r:.2f} to 1\tneeds {need}')
            if r < need:
                X.append(f'{n} {t["el"]}: contrast {r:.2f} under {need}')
            for w, c in t['red']:
                rr = ratio(rgb(c), paper)
                if rr < 4.5:
                    X.append(f'{n} {t["el"]}: red contrast {rr:.2f}')
        for d in m['d']:
            if d['x0'] < 30 or d['x1'] > 1470 or d['y0'] < 14 or d['y1'] > 1486:
                X.append(f'{n} {d["el"]}: leaves the card')
            if d['el'].startswith('bar'):
                continue
            council = bool(re.match(r'[0-9]\.C[0-9]+\.', d['el'])) or d['el'].endswith('key.C')
            ring = d['bw'] >= 3 and 'rgba(0, 0, 0, 0)' in d['color']   # drawn as a ring: no fill, a border
            ring_row = next((e['text'] == 'ring' for e in E if e['element_id'] == d['el']), False)
            if ring != ring_row:
                X.append(f'{n} {d["el"]}: drawn as a ring {ring}, its elements.tsv row says ring {ring_row}')
            col = rgb(d['border']) if ring else rgb(d['color'])
            if council and (d['round'] or col != COU):
                X.append(f'{n} {d["el"]}: a council mark drawn as a lobbyist\'s')
            if not council and (not d['round'] or col != LOB):
                X.append(f'{n} {d["el"]}: a lobbyist mark drawn as a council member\'s')
            if council and n == 'figure_1' and m.get('grid'):
                cx, cy = (d['x0'] + d['x1']) / 2, (d['y0'] + d['y1']) / 2
                gx0, gx1, gy0, gy1 = m['grid']
                if gx0 <= cx <= gx1 and gy0 <= cy <= gy1:
                    X.append(f'{n} {d["el"]}: a council mark inside a column of the grid')
            if ratio(col, paper) < 3:
                X.append(f'{n} {d["el"]}: mark contrast under 3')
            mm = re.match(r'1\.([LC][0-9]+)\.g([1-4])$', d['el'])
            if card == '1' and mm and n == 'figure_1':
                nm, col = T.get(f'1.{mm.group(1)}.name'), T.get(f'1.col{mm.group(2)}')
                cx, cy = (d['x0'] + d['x1']) / 2, (d['y0'] + d['y1']) / 2
                if nm is None or col is None or not (nm['box'][2] - 4 <= cy <= nm['box'][3] + 4) or not (col['box'][0] - 8 <= cx <= col['box'][1] + 8):
                    X.append(f'{n} {d["el"]}: the mark is not in its person\'s row and its group\'s column')
        A = [(t['el'], q) for t in m['t'] for q in t['L']] + [(d['el'], d) for d in m['d']]
        for i, (a, p) in enumerate(A):
            for b2, q in A[i + 1:]:
                if a != b2 and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 1:
                    X.append(f'{n}: {a} overlaps {b2}')
    return X


def build_pages(D, folder, plant=''):
    C = B.cards(D, False, plant)
    E = lines_of(B.elements_table(C))
    pages = {}
    for n, (c, s, css) in C:
        p = Path(folder) / f'{n}.html'
        p.write_text(B.page(c, s, css), encoding='utf-8')
        pages[n] = p
    return E, pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--contrast', default='', help='a new file for the contrast of every text, one line each')
    a = ap.parse_args()
    D = B.load()
    made = B.elements_table(B.cards(D))
    have = (F / 'elements.tsv').read_text(encoding='utf-8')
    E = lines_of(have)
    X0 = [] if made == have else ['elements.tsv differs from what build_set.py makes']
    for i in (1, 2, 3):
        c, s, css = B.cards(D)[i - 1][1]
        if (F / f'figure_{i}.html').read_text(encoding='utf-8') != B.page(c, s, css):
            X0.append(f'figure_{i}.html differs from what build_set.py makes')
    print(f'made again: {len(X0)} faults')
    X1 = t_record(E)
    print(f'record: {len(E)} elements, {len(X1)} faults')
    rep = []
    Mm = measure({f'figure_{i}': F / f'figure_{i}.html' for i in (1, 2, 3)}, a.chrome)
    X2 = t_render(E, Mm, rep)
    print(f'rendered: {sum(len(m["t"]) for m in Mm.values())} texts and {sum(len(m["d"]) for m in Mm.values())} marks measured, {len(X2)} faults')
    lob, cou, paper = rgb(B.LOB), rgb(B.COU), rgb(B.PAPER)
    print('contrast: every text colour against the paper (4.5 to 1 under 60 px at full size, 3 to 1 at 60 or more): '
          f'lowest {min(float(r.split(chr(9))[4].split()[0]) for r in rep):.2f} to 1 over {len(rep)} texts')
    for nm_, c in (('lobbyists', lob), ('council', cou), ('red', rgb(B.RED)), ('muted', rgb(B.MUTED)), ('ink', rgb(B.INK))):
        print(f'contrast: {nm_} {B.__dict__[{"lobbyists": "LOB", "council": "COU", "red": "RED", "muted": "MUTED", "ink": "INK"}[nm_]]} on paper {B.PAPER}: {ratio(c, paper):.2f} to 1')
    dz = {'normal': de(lob, cou)} | {k: de(lob, cou, m) for k, m in CVD.items()}
    print('colours apart (CIE76 difference of the lobbyist and council colours, simulated vision, Machado 2009 at full severity): '
          + ', '.join(f'{k} {v:.1f}' for k, v in dz.items()) + '; and by mark (round, square) and label ("LOBBYISTS ...", "NOT LOBBYISTS")')
    if a.contrast:
        with open(a.contrast, 'x', encoding='utf-8') as fh:
            fh.write('card\telement\tsize\tcolour\tcontrast against the paper ' + B.PAPER + '\tneeds\n' + '\n'.join(rep) + '\n')
    X3 = [f'person colours {k} only {v:.1f} apart' for k, v in dz.items() if v < 20]
    for x in X0 + X1 + X2 + X3:
        print('  FAULT', x)
    # planted faults
    tmp = tempfile.mkdtemp(prefix='check_set_plants_')
    P = [('a mark moved to another column', 'move', 'without a mark'), ('a person dropped', 'drop', 'lobbyists drawn'),
         ('a matched word not in red', 'red', 'red words drawn'), ('a quoted word changed', 'text', '2.L02.words: drawn text'),
         ('15 changed to 16', 'text', '1.f3.n: drawn text'), ('a council member coloured as a lobbyist', 'colour', 'in the other colour'),
         ('a text box overlapping another', 'overlap', 'overlaps'), ('a text leaving the card', 'wide', 'leaves the card'),
         ('type under 44 px at full size', 'small', 'px on the page'),
         ('a council square inside a column', 'council_in_grid', 'inside a column'),
         ("MARY CROGHAN's mark drawn solid", 'croghan_solid', 'ring drawn False, the entry wants True'),
         ("MICAH KETCHEL's mark drawn as a ring", 'ketchel_ring', 'ring drawn True, the entry wants False')]
    ok = 0
    for i, (what, pl, key) in enumerate(P):
        f = Path(tmp) / str(i)
        f.mkdir()
        Ep, pages = build_pages(D, f, pl)
        Xp = [x for x in t_record(Ep) + t_render(Ep, measure(pages, a.chrome)) if key in x and x not in X1 + X2]
        ok += bool(Xp)
        print(f'  {"refused" if Xp else "NOT REFUSED"}: {what}' + (f' ({Xp[0]})' if Xp else ''))
    for what, key, change in (('a pronoun on a card', 'pronoun', lambda E: E[3].update(text=E[3]['text'] + ' and her post')),
                         ('JAMES WILLIAMS drawn', 'does not draw', lambda E: E[3].update(text='JAMES WILLIAMS')),
                         ('a dollar figure on a card', 'refused word', lambda E: E[3].update(text=E[3]['text'] + ' $4,500')),
                         ('a column total counted from the marks', '1.total1', lambda E: E.append({'element_id': '1.total1', 'size_px_on_1500': '22', 'text': '8', 'red_words': '', 'rests_on': ''})),
                         ('the council line taken off card 3', 'council line', lambda E: [e.update(text=e['text'].replace('not lobbyists', '')) for e in E if e['element_id'].startswith('3.')]),
                         ('the committee zero without its control', 'committee zero', lambda E: [e.update(text='0') for e in E if e['element_id'] == '1.zero']),
                         ('the council line changed by one word', 'council line is not', lambda E: [e.update(text=e['text'].replace('Not sorted', 'Not ranked')) for e in E if e['element_id'] == '1.c.line']),
                         ('a key line for squares put back', 'key line for squares', lambda E: E.append({'element_id': '1.key.Ct', 'size_px_on_1500': '22', 'text': "a word of the published list, in the release's words", 'red_words': '', 'rests_on': ''})),
                         ('a firm changed', 'firm or quarter', lambda E: [e.update(text=e['text'].replace('BALLARD', 'BALLAD')) for e in E if e['element_id'] == '2.L02.meta'])):
        Ep = lines_of(have)
        change(Ep)
        Xp = [x for x in t_record(Ep) if key in x and x not in X1]
        ok += bool(Xp)
        print(f'  {"refused" if Xp else "NOT REFUSED"}: {what}' + (f' ({Xp[0]})' if Xp else ''))
    n = len(P) + 9
    print(f'planted faults: {ok} of {n} refused')
    good = not (X0 + X1 + X2 + X3) and ok == n
    print('check_set:', 'PASS' if good else 'FAIL')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
