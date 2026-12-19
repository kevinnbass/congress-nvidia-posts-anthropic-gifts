#!/usr/bin/env python3
"""Draw the five cards of SG2 (the sponsor of New York's AI safety law and the money) from tables/card_numbers.tsv
(made by build/make_tables.py from the gifts study's tables and the two filings), tables/employers_joined_1958064.tsv,
record/quotes.tsv and the crops in crops/.
Look: paper, ink, one accent; Newsreader for headlines and figures, Inter for labels (the fonts in build/fonts).
Writes cards/card_{1..5}.png, views/card_{n}_{430,390}.png, tables/elements_card{n}.tsv and elements.tsv (all five).
Refuses: a card taller than 1.25 times its width; a text under 56 px or past its column; a quotation (between curly
double quotes) that is not word for word in record/quotes.tsv; a figure that is not in tables/card_numbers.tsv.
  python3 -I -B build/build_cards.py"""
import csv, datetime as dt, os, re, sys
from decimal import Decimal as D
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)
C = dict(paper='#faf9f5', ink='#141413', ink2='#4a4843', ink3='#77736a', line='#e1dcd0', acc='#c96442', acc_t='#9a3e20',
         field='#3f5560', bar='#b9b2a3', grey='#ddd8cc', against='#5b6770', band='#f1eee6')
W, M, MIN_PX = 3000, 130, 56
FX = 'build/build_cards.py (fixed text)'
KICK = 'THE SPONSOR OF NEW YORK’S AI SAFETY LAW AND THE MONEY'
ASOF_OUT = 'Outside spending: the spenders’ own regular reports received through Dec. 9, 2026, each expenditure once.'
ASOF_GIFTS = 'Gifts: the committee’s own regular reports through Sept. 30, 2026.'
NCARDS = 5
# the gifts study's wording (its correction of Dec. 19, 2026); its check refuses the two shorter forms
PFA = ('Public First Action files no report of its receipts with the Commission; its one filing there, a notice of an ad that names another '
       'candidate, lists no donor.')
_fc = {}


def font(fam, size, wght):
    k = (fam, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(P('build', 'fonts', 'inter.woff2' if fam == 'sans' else 'newsreader.woff2'), size)
        f.set_variation_by_axes([min(32, max(14, size / 3)), wght] if fam == 'sans' else [wght, 72])
        _fc[k] = f
    return _fc[k]


def rows(*name):
    with open(P(*name), encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


QUOTES = rows('record', 'quotes.tsv')
SQ = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')).strip()
NUM = {r['key']: r['value'] for r in rows('tables', 'card_numbers.tsv')}


def n(k):
    if k not in NUM:
        raise SystemExit(f'REFUSED: no figure {k} in tables/card_numbers.tsv')
    return NUM[k]


def usd(x):
    return '$' + f'{int(D(x).quantize(D("1"))):,}'


def mil(x):
    return '$' + str(D(x) / D(1000000)).split('.')[0] + '.' + f'{(D(x) / D(1000000)).quantize(D("0.1"))}'.split('.')[1] + ' million'


MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def day(s, year=True):
    d = dt.date(int(s[:4]), int(s[4:6]), int(s[6:]))
    return f'{MON[d.month - 1]} {d.day}' + (f', {d.year}' if year else '')


def must_quote(s, eid):
    for frag in re.findall(r'“(.+?)”', s):
        if not any(SQ(frag) in SQ(q['quote']) for q in QUOTES):
            raise SystemExit(f'REFUSED: {eid}: a quotation is in no row of record/quotes.tsv: {frag[:60]}')


class Card:
    def __init__(self, name):
        self.name, self.ops, self.el = name, [], []

    def add(self, eid, kind, text, x, y, w, h, src):
        self.el.append(dict(card=self.name, id=eid, kind=kind, text=text, x=round(x), y=round(y), w=round(w), h=round(h), source=src))

    def text(self, eid, x, y, s, fam, size, wght, col, src, right=False):
        if size < MIN_PX:
            raise SystemExit(f'REFUSED: {eid} {size}px')
        must_quote(s, eid)
        f = font(fam, size, wght); w = f.getlength(s)
        if right:
            x = x - w
        if x < M - 2 or x + w > W - M + 2:
            raise SystemExit(f'REFUSED: {self.name} {eid} runs past its column: {s}')
        self.ops.append(('t', x, y, s, f, col)); self.add(eid, 'text', s, x, y, w, size, src)
        return w

    def para(self, eid, x, y, s, fam, size, wght, col, width, src, lh=1.24, marks=(), mcol=None, mw=None):
        if size < MIN_PX:
            raise SystemExit(f'REFUSED: {eid} {size}px')
        must_quote(s, eid)
        f = font(fam, size, wght); fm = font(fam, size, mw or wght)
        flag = [False] * len(s)
        for m in marks:
            i = s.find(m)
            if i < 0:
                raise SystemExit(f'REFUSED: mark "{m}" not in {eid}')
            for k in range(i, i + len(m)):
                flag[k] = True
        words, pos = [], 0
        for wd in s.split(' '):
            words.append((wd, any(flag[pos:pos + len(wd)]))); pos += len(wd) + 1
        sp = f.getlength(' ')
        lw = lambda ws: sum((fm if m else f).getlength(t) for t, m in ws) + sp * (len(ws) - 1)
        lines, cur = [], []
        for wd in words:
            if cur and lw(cur + [wd]) > width:
                lines.append(cur); cur = [wd]
            else:
                cur.append(wd)
        lines.append(cur)
        for ln in lines:
            if lw(ln) > width + 1:
                raise SystemExit(f'REFUSED: {eid}: a word wider than its column')
        if x + width > W - M + 2:
            raise SystemExit(f'REFUSED: {self.name} {eid} column runs past the margin')
        for li, ln in enumerate(lines):
            yy = y + li * size * lh; xx = x
            for t, m in ln:
                ff = fm if m else f
                self.ops.append(('t', xx, yy, t, ff, mcol if m else col)); xx += ff.getlength(t) + sp
        self.add(eid, 'text', s, x, y, width, len(lines) * size * lh, src)
        return len(lines) * size * lh

    def rect(self, eid, x0, y0, x1, y1, col, src, kind='mark', text=''):
        self.ops.append(('r', x0, y0, x1, y1, col)); self.add(eid, kind, text, x0, y0, x1 - x0, y1 - y0, src)

    def image(self, eid, name, x, y, w, src):
        p = P('crops', name)
        im = Image.open(p); h = round(im.height * w / im.width)
        self.ops.append(('r', x - 4, y - 4, x + w + 4, y + h + 4, C['line']))
        self.ops.append(('i', p, x, y, w, h)); self.add(eid, 'image', f'crops/{name}', x, y, w, h, src)
        return h

    def head(self, i, headline, marks, sub, src, hs=104):
        self.text('kicker', M, 96, f'{KICK}  ·  {i} OF {NCARDS}', 'sans', 62, 600, C['ink3'], FX)
        self.rect('rule_top', M, 190, W - M, 194, C['line'], FX, 'rule')
        y = 236
        y += self.para('headline', M, y, headline, 'serif', hs, 560, C['ink'], W - 2 * M, src, lh=1.16, marks=marks, mcol=C['acc_t'], mw=700)
        y += 18
        if sub:
            y += self.para('subhead', M, y, sub, 'sans', 64, 500, C['ink2'], W - 2 * M, src)
        return y + 30

    def render(self, H):
        if H > 1.25 * W:
            raise SystemExit(f'REFUSED: card {self.name} {W}x{H} is taller than 1.25 times its width')
        im = Image.new('RGB', (W, H), C['paper']); d = ImageDraw.Draw(im)
        for op in self.ops:
            if op[0] == 't':
                d.text((op[1], op[2]), op[3], font=op[4], fill=op[5], anchor='la')
            elif op[0] == 'r':
                d.rectangle([op[1], op[2], max(op[1], op[3] - 1), max(op[2], op[4] - 1)], fill=op[5])
            elif op[0] == 'c':
                d.ellipse([op[1] - op[3], op[2] - op[3], op[1] + op[3], op[2] + op[3]], fill=op[4])
            else:
                src = Image.open(op[1]).convert('RGB')
                im.paste(src.resize((op[4], op[5]), Image.LANCZOS), (round(op[2]), round(op[3])))
        for e in self.el:
            if e['y'] + e['h'] > H + 2:
                raise SystemExit(f'REFUSED: {self.name} {e["id"]} runs past the foot')
        out = P('cards', f'card_{self.name}.png'); im.save(out, optimize=True)
        for vw in (430, 390):
            im.resize((vw, round(H * vw / W)), Image.LANCZOS).save(P('views', f'card_{self.name}_{vw}.png'))
        self.H = H
        print('card', self.name, W, H, round(H / W, 3))


# ---------------------------------------------------------------- a period or a day on a month strip (to scale)
def strip(c, eid, x, y, w, a0, a1, s0, s1, col, src):
    """months a0..a1 (YYYYMM) across w px; a span s0..s1 (YYYYMMDD) as a bar, a day (s0 == s1) as a dot"""
    t0 = dt.date(int(a0[:4]), int(a0[4:]), 1)
    e = dt.date(int(a1[:4]), int(a1[4:]), 1)
    t1 = dt.date(e.year + (e.month == 12), e.month % 12 + 1, 1)
    span = (t1 - t0).days
    X = lambda dd: x + w * (dd - t0).days / span
    c.rect(eid + '_axis', x, y + 34, x + w, y + 38, C['line'], src, 'axis', f'{a0}..{a1}')
    m = t0
    while m < t1:
        c.rect(eid + f'_tick{m:%Y%m}', X(m), y + 24, X(m) + 3, y + 48, C['line'], src, 'tick', f'{m:%Y%m}')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    d0 = dt.date(int(s0[:4]), int(s0[4:6]), int(s0[6:])); d1 = dt.date(int(s1[:4]), int(s1[4:6]), int(s1[6:]))
    if s0 == s1:
        c.ops.append(('c', X(d0), y + 36, 22, col)); c.add(eid + '_day', 'day', s0, X(d0) - 22, y + 14, 44, 44, src)
    else:
        x0, x1 = X(d0), X(d1 + dt.timedelta(days=1))
        c.rect(eid + '_span', x0, y + 18, x1, y + 54, col, src, 'span', f'{s0}..{s1}')
    return (t0, t1, x, w)


def strip_labels(c, x, y, w, a0, a1, labels, pre='axis'):
    t0 = dt.date(int(a0[:4]), int(a0[4:]), 1)
    e = dt.date(int(a1[:4]), int(a1[4:]), 1)
    t1 = dt.date(e.year + (e.month == 12), e.month % 12 + 1, 1)
    span = (t1 - t0).days
    for ym, lab in labels:
        d = dt.date(int(ym[:4]), int(ym[4:]), 1)
        c.text(f'{pre}_label_{ym}', x + w * (d - t0).days / span + 4, y, lab, 'sans', 56, 500, C['ink3'], FX)


# ---------------------------------------------------------------- CARD 1, THE SPENDING
def card1():
    c = Card('1')
    J, T, Y, DN, G = 'C00928374', 'C00923417', 'C00946830', 'C00928069', 'C00949487'
    head = (f'Committees spent {mil(n("outside for total"))} to elect the sponsor of New York’s AI safety law to Congress. '
            f'The largest got {mil(n("JDP from Public First Action"))} of its {mil(n(J + " receipts"))} from Public First Action, '
            f'the group Anthropic said on Feb. 12, 2026 it was giving $20 million. Bores lost the primary.')
    sub = (f'Democratic primary for New York’s 12th District, June 23, 2026: Lasher {n("primary Lasher")}, Bores {n("primary Bores")}. '
           f'Spending against Bores came from one committee funded by Leading the Future.')
    y = c.head(1, head, (mil(n('outside for total')),), sub, 'tables/card_numbers.tsv: outside for total, JDP from Public First Action, C00928374 receipts, primary')
    # totals, side by side, never added
    bw = (W - 2 * M - 60) / 2
    for i, (lab, k, ncom, col) in enumerate((('FOR BORES', 'outside for total', 'four committees', C['acc']),
                                            ('AGAINST BORES', 'outside against total', 'one committee', C['against']))):
        x = M + i * (bw + 60)
        c.rect(f'total_band_{i}', x, y, x + bw, y + 250, C['band'], FX, 'band')
        c.rect(f'total_edge_{i}', x, y, x + 14, y + 250, col, FX, 'mark')
        c.text(f'total_label_{i}', x + 50, y + 26, f'{lab}, {ncom}', 'sans', 60, 650, C['ink2'], FX)
        c.text(f'total_{i}', x + 50, y + 104, usd(n(k)), 'serif', 120, 650, C['acc_t'] if i == 0 else C['ink'], f'tables/card_numbers.tsv {k}')
    y += 270
    c.text('not_added', M, y, 'The two sides are drawn apart and are not added.', 'sans', 58, 500, C['ink3'], FX)
    y += 100
    X1, X2, X3 = M, 1430, 2110
    def colheads():
      nonlocal y
      c.text('col1', X1, y, 'WHO FUNDED IT (its own reports)', 'sans', 58, 650, C['ink3'], FX)
      c.text('col2', X2, y, 'THE COMMITTEE', 'sans', 58, 650, C['ink3'], FX)
      c.text('col3', X3, y, 'SPENT ON THIS RACE', 'sans', 58, 650, C['ink3'], FX)
      y += 84
      c.rect('rule_cols', M, y, W - M, y + 4, C['line'], FX, 'rule'); y += 30
    colheads()
    FULL = D(n(J + ' spent')); BARW = W - M - X3
    def row(rid, funders, name, cid, side, extra=None):
        nonlocal y
        y0 = y; yl = y
        for i, (txt, acc, src) in enumerate(funders):
            yl += c.para(f'{rid}_funder{i}', X1, yl, txt, 'sans', 58 if i else 62, 650 if acc else (600 if i == 0 else 500),
                         C['acc_t'] if acc else C['ink'] if i == 0 else C['ink2'], X2 - X1 - 120, src) + 14
        c.text(f'{rid}_arrow1', X2 - 90, y0 + 6, '→', 'sans', 72, 500, C['ink3'], FX)
        ym = y0
        ym += c.para(f'{rid}_name', X2, ym, name, 'serif', 72, 650, C['ink'], X3 - X2 - 120, FX)
        ym += c.para(f'{rid}_receipts', X2, ym + 6, f'its receipts {usd(n(cid + " receipts"))}', 'sans', 58, 500, C['ink2'], X3 - X2 - 120,
                     f'tables/card_numbers.tsv {cid} receipts') + 6
        c.text(f'{rid}_arrow2', X3 - 90, y0 + 6, '→', 'sans', 72, 500, C['ink3'], FX)
        yr = y0
        sp = n(cid + ' spent')
        c.text(f'{rid}_spent', X3, yr, usd(sp), 'serif', 100, 650, C['acc_t'] if side == 'for' else C['ink'], f'tables/card_numbers.tsv {cid} spent')
        yr += 118
        L = BARW * float(D(sp) / FULL)
        c.rect(f'{rid}_bar', X3, yr, X3 + L, yr + 40, C['acc'] if side == 'for' else C['against'],
               f'tables/card_numbers.tsv {cid} spent; length = {BARW} px x dollars / {FULL}', 'bar', sp)
        yr += 58
        pct = n(cid + ' share pct')
        share = 'all of its independent expenditures' if pct == '100.0' else f'{pct} percent of all its independent expenditures'
        yr += c.para(f'{rid}_dates', X3, yr, f'{side} Bores, paid {day(n(cid + " first date"))} to {day(n(cid + " last date"))}', 'sans', 58, 600, C['ink2'],
                     BARW, f'tables/card_numbers.tsv {cid} first date, last date')
        yr += c.para(f'{rid}_share', X3, yr + 4, share, 'sans', 58, 500, C['ink2'], BARW, f'tables/card_numbers.tsv {cid} share pct') + 4
        y = max(yl, ym, yr) + 12
        if extra:
            y = extra(y)
        y += 24
        c.rect(f'{rid}_rule', M, y, W - M, y + 3, C['line'], FX, 'rule'); y += 30

    def pfa_crop(yy):
        h = c.image('crop_feb12', 'anthropic_feb12_2026_contributing_20_million.png', X1, yy, W - 2 * M, 'crops/anthropic_feb12_2026_contributing_20_million.json')
        yy += h + 16
        yy += c.para('crop_feb12_label', X1, yy, 'Anthropic’s own page, Feb. 12, 2026 (anthropic.com/news/donate-public-first-action)', 'sans', 56, 500, C['ink3'],
                     W - 2 * M, 'crops/anthropic_feb12_2026_contributing_20_million.json') + 14
        yy += c.para('pfa_no_report', X1, yy, PFA + ' No report shows which of its dollars came from that gift.',
                     'sans', 58, 600, C['ink'], W - 2 * M, 'MESSAGE of the gifts study (outside), point 3; its correction (pfa); tables/pfa_filings_read.tsv')
        return yy
    pf = [(f"Public First Action, an organization: {usd(n('JDP from Public First Action'))} ({usd(n('JDP from Public First Action in money'))} in money, "
           f"{usd(n('JDP from Public First Action in kind'))} in kind)", False, 'tables/card_numbers.tsv JDP from Public First Action; its parts in money and in kind (tables/pfa_to_jdp_lines_read.tsv)'),
          (f"the PAC Public First: {usd(n(J + ' funder PUBLIC FIRST'))}. Of its own {usd(n('Public First receipts'))}, six people who name Anthropic PBC as employer gave "
           f"{usd(n('Public First Anthropic PBC lines'))}: Dario Amodei {usd(n('Public First line Amodei, Dario'))}, Peter Lofgren {usd(n('Public First line Lofgren, Peter'))}, "
           f"Shauna Kravec {usd(n('Public First line Kravec, Shauna'))}, Jan Leike {usd(n('Public First line Leike, Jan'))}, "
           f"Nicholas Joseph {usd(n('Public First line Joseph, Nicholas'))}, Adam Jermyn {usd(n('Public First line Jermyn, Adam'))}", True,
           'tables/card_numbers.tsv C00928374 funder PUBLIC FIRST; Public First receipts; Public First line *'),
          (f"Jan Leike, a person who names Anthropic as employer: {usd(n(J + ' funder Leike, Jan [Anthropic]'))}", True, 'tables/card_numbers.tsv C00928374 funder Leike, Jan [Anthropic]')]
    row('jdp', pf, 'Jobs and Democracy PAC', J, 'for', pfa_crop)
    foot = (f'{ASOF_OUT} Federal Election Commission: Schedule E lines naming candidate H6NY12214; funders from Schedule A lines without memo code. '
            'The other four committees are on the next card. A person’s gift is that person’s own money. Election result: Board of Elections in the City of '
            'New York, certified July 14, 2026.')
    y += c.para('foot', M, y, foot, 'sans', 56, 400, C['ink3'], W - 2 * M, 'tables/outside_totals.tsv basis; tables/ny12_primary_result.tsv')
    c.render(round(y + 60))
    first = c
    c = Card('2')
    head = (f'Three more committees spent {mil(n("outside for other three total"))} for the sponsor of New York’s AI safety law. One committee, funded by '
            f'Leading the Future, spent {mil(n(T + " spent"))} against Bores. Bores lost the primary.')
    sub = (f'Democratic primary, June 23, 2026: Lasher {n("primary Lasher")}, Bores {n("primary Bores")}. All five committees: {usd(n("outside for total"))} for Bores, '
           f'{usd(n("outside against total"))} against, never added. Each bar is to the scale of the largest committee’s spending ({usd(FULL)}, previous card).')
    y = c.head(2, head, (mil(n('outside for other three total')),), sub, 'tables/card_numbers.tsv outside for other three total, C00923417 spent, primary')
    colheads()
    row('ycpb', [(f"Christian Larsen (Ripple): {usd(n(Y + ' funder LARSEN, CHRISTIAN [RIPPLE]'))}", False, 'tables/card_numbers.tsv C00946830 funder LARSEN'),
                 ('No line names Anthropic.', False, 'MESSAGE of the gifts study (outside), point 2')], 'You Can Push Back', Y, 'for')
    row('dream', [(f"Elevate America: {usd(n(DN + ' funder Elevate America'))}", False, 'tables/card_numbers.tsv C00928069 funder Elevate America'),
                  (f"Daniel Ziegler, a person who names Anthropic PBC as employer: {usd(n('Dream NYC Ziegler lines sum'))} in six lines", True, 'tables/card_numbers.tsv Dream NYC Ziegler lines sum'),
                  (f"Liam Donavan {usd(n(DN + ' funder Donavan, Liam [Self Employed]'))}; Juan Ceron Uribe (OpenAI) {usd(n(DN + ' funder Ceron Uribe, Juan [OpenAI]'))}", False,
                   'tables/card_numbers.tsv C00928069 funders')], 'Dream NYC', DN, 'for')
    row('guard', [(f"Guardrails Action, Inc.: {usd(n(G + ' funder Guardrails Action, Inc.'))}", False, 'tables/card_numbers.tsv C00949487 funder Guardrails Action'),
                  ('No line names Anthropic.', False, 'MESSAGE of the gifts study (outside), point 2')], 'Guardrails Alliance', G, 'for')
    c.text('against_title', M, y, 'AGAINST BORES', 'sans', 60, 700, C['against'], FX); y += 90
    row('think', [(f"Leading the Future: {usd(n(T + ' funder LEADING THE FUTURE / Leading The Future / Leading the Future'))}", False, 'tables/card_numbers.tsv C00923417 funder LEADING THE FUTURE'),
                  (f"Ronald Conway (SV Angel): {usd(n(T + ' funder Conway, Ronald [SV Angel]'))}", False, 'tables/card_numbers.tsv C00923417 funder Conway'),
                  ('Who funds Leading the Future is not read here.', False, 'MESSAGE of the gifts study (outside), point 2')], 'Think Big', T, 'against')
    foot = (f'{ASOF_OUT} Federal Election Commission: Schedule E lines naming candidate H6NY12214; funders from Schedule A lines without memo code. '
            'A person’s gift is that person’s own money. Election result: Board of Elections in the City of New York, '
            'certified July 14, 2026.')
    y += c.para('foot', M, y, foot, 'sans', 56, 400, C['ink3'], W - 2 * M, 'tables/outside_totals.tsv basis; tables/ny12_primary_result.tsv')
    c.render(round(y + 60))
    return first, c


# ---------------------------------------------------------------- CARD 2, THE GIFTS
def card3():
    c = Card('3')
    gross, names = n('first report gross'), n('first report names')
    head = (f'On the first report of Bores’s run for Congress, the largest named employer of the givers was Anthropic: {usd(gross)} from {names} people. '
            f'{usd(n("first report general-election gifts"))} of it was refunded after Bores lost the primary.')
    sub = (f'Bores lost the Democratic primary of June 23, 2026. The committee refunded the {n("first report general-election lines")} general-election gifts in it '
           f'on Aug. 6, 2026. Year-end report 2025 as amended Apr. 6, 2026 (file 1958064); first filed, it gives the same Anthropic figures.')
    y = c.head(3, head, (usd(gross),), sub, 'tables/card_numbers.tsv first report gross, names, general-election gifts')
    JR = [r for r in rows('tables', 'employers_joined_1958064.tsv') if r['row'] != 'join: a printed string']
    named_all = [r for r in JR if r['group'] not in ('Not Employed', 'Self Employed')]
    TOPN = 10
    while TOPN > 1 and named_all[TOPN - 1]['usd'] == named_all[TOPN]['usd']:
        TOPN -= 1                                   # a tie at the cut moves the cut up
    named = named_all[:TOPN]
    apart = [r for r in JR if r['group'] in ('Not Employed', 'Self Employed')]
    c.text('rank_title', M, y, f'The givers’ employers on that report, ranked by dollars (the {TOPN} largest named employers)', 'sans', 64, 650, C['ink'],
           'tables/employers_joined_1958064.tsv'); y += 110
    name_w = 900; bx = M + name_w + 30; BW = 1250
    full = max(D(r['usd']) for r in named + apart)
    # one scale for all twelve rows, chosen so that every value label sits to the right of its bar (round 4)
    lab_of = lambda r: f'{usd(r["usd"])}, {r["names"]} people' + (', tied' if any(x is not r and x['usd'] == r['usd'] for x in named + apart) else '')
    room = W - M - bx - 24
    BW = int(min([BW] + [(room - font('sans', 62, 650).getlength(lab_of(r)) - 2) * float(full / D(r['usd'])) for r in named + apart]))
    def bar(r, yy, grey=False):
        d = D(r['usd']); L = BW * float(d / full)
        a = r['group'] == 'Anthropic'
        col = C['grey'] if grey else C['acc'] if a else C['bar']
        nm = r['group']
        f = font('sans', 62, 650 if a else 500)
        src = f'tables/employers_joined_1958064.tsv rank {r["rank"]}'
        c.text(f'name_{nm}', M + name_w - f.getlength(nm), yy + 8, nm, 'sans', 62, 650 if a else 500, C['acc_t'] if a else C['ink3'] if grey else C['ink'], src)
        c.rect(f'bar_{nm}', bx, yy + 6, bx + L, yy + 80, col, f'{src} usd; length = {BW} px x dollars / {full}; colour {col}', 'bar', r['usd'])
        tied = [x for x in named + apart if x is not r and x['usd'] == r['usd']]
        lab = f'{usd(r["usd"])}, {r["names"]} people' + (', tied' if tied else '')
        vx = bx + L + 24
        c.text(f'val_{nm}', vx, yy + 8, lab, 'sans', 62, 650 if a else 500, C['acc_t'] if a else C['ink2'], f'{src} usd, names')
    for r in named:
        bar(r, y); y += 94
    y += 16
    c.text('apart_title', M, y, 'Not employers, shown apart (the form’s own answers), same scale:', 'sans', 60, 600, C['ink3'], FX); y += 84
    for r in apart:
        bar(r, y, True); y += 94
    y += 20
    c.rect('rule_low', M, y, W - M, y + 4, C['line'], FX, 'rule'); y += 40
    line = (f'The whole record, every regular report through Sept. 30, 2026: people who name Anthropic as their employer gave {n("gifts lines")} gifts from '
            f'{n("gifts names")} people, {usd(n("gifts gross"))}. The committee refunded {usd(n("refunds total"))}. Net {usd(n("gifts net"))}.')
    y += c.para('count_line', M, y, line, 'serif', 76, 560, C['ink'], W - 2 * M, 'tables/card_numbers.tsv gifts lines, names, gross, refunds total, gifts net',
                lh=1.2, marks=(usd(n('gifts net')) + '.',), mcol=C['acc_t'], mw=700)
    y += 30
    foot = (f'{ASOF_GIFTS} Federal Election Commission, Alex Bores for NY (C00923706). Itemized gifts of individuals. Employers are grouped by one key '
            '(letters and digits only, upper case, spaces taken out, a legal form such as PBC, INC, LLC or CORP dropped where it is the last word), plus joins by hand where printed strings name one '
            'body by its own name; every join is a row of the entry’s table. A gift is that person’s own money. Anthropic’s PAC gave this committee nothing.')
    y += c.para('foot', M, y, foot, 'sans', 56, 400, C['ink3'], W - 2 * M, 'tables/bores_totals.tsv; tables/employers_joined_1958064.tsv; MESSAGE of the gifts study (gifts), point 4; its ruling (joins)')
    c.render(round(y + 60))
    return c


# ---------------------------------------------------------------- the dated rows of cards 3 and 4
def dated(c, y, events, a0, a1, labels, src_axis, note='Months to scale: a bar is a period or a run of payments; a dot is a day.'):
    DX, SX, SW = M, M, 820                  # the date and, under it, its month strip
    TX = M + SW + 80                        # the document and its words
    TW = W - M - TX
    strip_labels(c, SX, y, SW, a0, a1, labels, 'axis')
    c.text('axis_note', TX, y, note, 'sans', 56, 500, C['ink3'], FX)
    y += 76
    c.rect('rule_axis', M, y, W - M, y + 3, C['line'], FX, 'rule'); y += 24
    for i, ev in enumerate(events):
        y0 = y
        yd = y0 + c.para(f'ev{i}_date', DX, y0, ev['label'], 'serif', 70, 650, C['acc_t'] if ev.get('acc', True) else C['against'], SW, ev['src'])
        yd += 6
        strip(c, f'ev{i}', SX, yd, SW, a0, a1, ev['s0'], ev['s1'], C['acc'] if ev.get('acc', True) else C['against'], ev['src'])
        yd += 70
        yt = y0
        yt += c.para(f'ev{i}_doc', TX, yt, ev['doc'], 'sans', 58, 650, C['ink2'], TW, ev['src']) + 6
        if ev['words']:
            yt += c.para(f'ev{i}_words', TX, yt, ev['words'], 'serif', 64, 450, C['ink'], TW, ev['src'], lh=1.2) + 6
        if ev.get('crop'):
            yt += 10
            yt += c.image(f'ev{i}_crop', ev['crop'], TX, yt, ev.get('crop_w', TW), ev['crop_src']) + 14
            if ev.get('crop_label'):
                yt += c.para(f'ev{i}_crop_label', TX, yt, ev['crop_label'], 'sans', 56, 500, C['ink3'], TW, ev['crop_src'])
        y = max(yd, yt) + 8
        c.rect(f'ev{i}_rule', M, y, W - M, y + 3, C['line'], FX, 'rule'); y += 12
    return y


def lob(fid):
    period, bills, parties, lobbyists = n(f'lobbying {fid}').split(' ## ')
    return period, bills, [p.strip() for p in parties.split('|')], lobbyists


PERIOD = {'May/June': ('0501', '0630'), 'July/Aug': ('0701', '0831'), 'Sep/Oct': ('0901', '1031'), 'Nov/Dec': ('1101', '1231')}


def pspan(period):
    p, yr = period.rsplit(' ', 1)
    return yr + PERIOD[p][0], yr + PERIOD[p][1]


# ---------------------------------------------------------------- CARD 3, BY DATE, 2025: THE BILL
def card4():
    c = Card('4')
    head = ('In 2025 Anthropic’s own lobbying reports in New York name the AI safety bill and its sponsor. The sponsor’s memo quotes Anthropic. '
            f'On Oct. 20, 2025, the day the Commission received the statement of organization of the sponsor’s committee for Congress, {n("Oct 20 gifts names")} people who name Anthropic as their employer gave {usd(n("Oct 20 gifts usd"))}.')
    y = c.head(4, head, (usd(n('Oct 20 gifts usd')),), None, 'tables/card_numbers.tsv Oct 20 gifts; tables/ny_lobbying_by_filing.tsv')
    p1 = lob('736966'); p2 = lob('748842'); p3 = lob('757424'); p4 = lob('775362')
    LS = 'tables/ny_lobbying_by_filing.tsv form '
    ev = [
        dict(label=p1[0], period=True, s0=pspan(p1[0])[0], s1=pspan(p1[0])[1], src=LS + '736966',
             doc='Anthropic PBC’s own lobbying report in New York (form 736966)', words=f'Bills {p1[1].replace("; ", " and ")}. Party lobbied: “{p1[2][0]}”'),
        dict(label='June 12, 2025', s0='20250612', s1='20250612', src='record/ny_assembly_a6453__body.html, actions; crops/CROPS.json',
             doc=('The Assembly’s page: “06/12/2025 passed assembly”. On the same page, the sponsor’s memorandum in support of A6453-B, '
                  '“REVISED 6/12/25”, quotes Anthropic:'),
             words='', crop='2_anthropic_paragraph__marked.png', crop_label='',
             crop_src='crops/CROPS.json 2_anthropic_paragraph marked_file'),
        dict(label=p2[0], period=True, s0=pspan(p2[0])[0], s1=pspan(p2[0])[1], src=LS + '748842',
             doc='Anthropic PBC’s lobbying report (form 748842; amended as 778251)', words=f'Party lobbied: “{p2[2][0]}”'),
        dict(label=p3[0], period=True, s0=pspan(p3[0])[0], s1=pspan(p3[0])[1], src=LS + '757424',
             doc='Anthropic PBC’s lobbying report (form 757424)', words=f'Parties lobbied: the sponsor, a staff member, “{p3[2][2]}”'),
        dict(label='Oct. 20, 2025', s0='20251020', s1='20251020', src='tables/card_numbers.tsv Oct 20 gifts; 1958064.fec itemized lines dated 20251020',
             doc='The Federal Election Commission receives the committee’s statement of organization',
             words=(f'{n("Oct 20 gifts lines")} gifts from {n("Oct 20 gifts names")} people who name Anthropic as their employer are dated that day: '
                    f'{usd(n("Oct 20 gifts usd"))}. {n("1958064.fec itemized lines dated 20251020")} of the report’s '
                    f'{int(n("1958064.fec itemized lines")):,} itemized receipts carry that date.')),
        dict(label=p4[0], period=True, s0=pspan(p4[0])[0], s1=pspan(p4[0])[1], src=LS + '775362',
             doc='Anthropic PBC’s lobbying report (form 775362)', words=f'Bill {p4[1]}. Its lobbyists, as printed: “{p4[3]}”'),
        dict(label='Dec. 19, 2025', s0='20251219', s1='20251219', src='record/ny_assembly_a6453__body.html, actions',
             doc='The Assembly’s page for A6453', words='“12/19/2025 SIGNED CHAP.699”'),
    ]
    y = dated(c, y, ev, '202505', '202512', [(f'2025{m:02d}', 'MJJASOND'[m - 5]) for m in range(5, 13)], FX,
              note='Months to scale: a bar is a two-month reporting period; a dot is a day.')
    foot = ('Lobbying: New York’s open-data table t9kf-dqbc as saved Oct. 11, 2026; a filing gives a period, not a day, and names a bill and the parties '
            'lobbied, not a position. ' + ASOF_GIFTS + ' A gift is that person’s own money.')
    y += c.para('foot', M, y, foot, 'sans', 56, 400, C['ink3'], W - 2 * M, 'tables/ny_lobbying_anthropic_read.tsv saved_copy; MESSAGE of the gifts study (plan), B3')
    c.render(round(y + 60))
    return c


# ---------------------------------------------------------------- CARD 4, BY DATE, 2026: THE RACE
def card5():
    c = Card('5')
    J, T, Y, DN, G = 'C00928374', 'C00923417', 'C00946830', 'C00928069', 'C00949487'
    first = n(J + ' first date')
    gap = (dt.date(int(first[:4]), int(first[4:6]), int(first[6:])) - dt.date(2026, 2, 12)).days
    if gap != 5:
        raise SystemExit(f'REFUSED: "five days" does not hold: {gap}')
    head = ('Five days after Anthropic said it was giving Public First Action $20 million, a committee funded mostly by Public First Action began spending '
            f'to elect the sponsor to Congress: {mil(n(J + " spent"))} by June.')
    y = c.head(5, head, ('Five days',), f'By date. Bores lost the primary of June 23, 2026.', 'tables/card_numbers.tsv C00928374 first date, spent')
    PM = 'JDP from Public First Action in money'
    ev = [
        dict(label=f'{day(n(T + " first date"))} to {day(n(T + " last date"))}', s0=n(T + ' first date'), s1=n(T + ' last date'), acc=False,
             src='tables/card_numbers.tsv C00923417', doc='Think Big, funded by Leading the Future (Schedule E)',
             words=f'Pays {usd(n(T + " spent"))} against Bores: {n(T + " share pct")} percent of all its independent expenditures.'),
        dict(label='Feb. 12, 2026', s0='20260212', s1='20260212', src='crops/anthropic_feb12_2026_contributing_20_million.json',
             doc='Anthropic’s own page', words='It is contributing $20 million to Public First Action.', crop='anthropic_feb12_2026_contributing_20_million.png',
             crop_label='anthropic.com/news/donate-public-first-action, Feb. 12, 2026', crop_src='crops/anthropic_feb12_2026_contributing_20_million.json'),
        dict(label=f'{day(n(PM + " first date"), False)} to {day(n(PM + " last date"))}', s0=n(PM + ' first date'), s1=n(PM + ' last date'),
             src='tables/card_numbers.tsv JDP from Public First Action in money, first date, last date (tables/pfa_to_jdp_lines_read.tsv); C00928374 receipts',
             doc='Jobs and Democracy PAC’s own reports (Schedule A)',
             words=(f'Public First Action gives it {usd(n("JDP from Public First Action in money"))} in money. '
                    f'The PAC’s receipts in all: {usd(n(J + " receipts"))}.')),
        dict(label=f'{day(n(J + " first date"))} to {day(n(J + " last date"))}', s0=n(J + ' first date'), s1=n(J + ' last date'),
             src='tables/card_numbers.tsv C00928374, C00928069, C00946830, C00949487', doc='Jobs and Democracy PAC (Schedule E)',
             words=(f'Pays {usd(n(J + " spent"))} for Bores ({n(J + " share pct")} percent of all its independent expenditures). Also for Bores: '
                    f'Dream NYC {usd(n(DN + " spent"))}, {day(n(DN + " first date"), False)} to {day(n(DN + " last date"), False)}; '
                    f'You Can Push Back {usd(n(Y + " spent"))}, {day(n(Y + " first date"), False)} to {day(n(Y + " last date"), False)}; '
                    f'Guardrails Alliance {usd(n(G + " spent"))}, {day(n(G + " first date"), False)} to {day(n(G + " last date"), False)}.')),
        dict(label='June 23, 2026', s0='20260623', s1='20260623', src='tables/ny12_primary_result.tsv',
             doc='Democratic primary, 12th District (certified July 14, 2026)', words=f'Bores loses, {n("primary Bores")} to Lasher’s {n("primary Lasher")}.'),
        dict(label='July 21, 2026', s0='20260721', s1='20260721', src='crops/anthropic_jul21_2026_additional_20_million.json',
             doc='Anthropic’s own page, four weeks after the primary', words='A second $20 million:', crop='anthropic_jul21_2026_additional_20_million.png',
             crop_label='anthropic.com/news/donation-public-first-action, July 21, 2026', crop_src='crops/anthropic_jul21_2026_additional_20_million.json'),
        dict(label='Aug. 6, 2026', s0='20260806', s1='20260806', src='tables/card_numbers.tsv refunds 20260806',
             doc='The committee’s own report (Schedule B)',
             words=f'It refunds {n("refunds 20260806 lines")} general-election gifts of people who name Anthropic as their employer: {usd(n("refunds 20260806 total"))}.'),
    ]
    y = dated(c, y, ev, '202512', '202608', [(ym, l) for ym, l in zip(['202512', '202601', '202602', '202603', '202604', '202605', '202606', '202607', '202608'], 'DJFMAMJJA')], FX)
    foot = (f'{ASOF_OUT} {ASOF_GIFTS} {PFA} No report shows which of its dollars came from Anthropic’s gift. A person’s gift is that person’s own money.')
    y += c.para('foot', M, y, foot, 'sans', 56, 400, C['ink3'], W - 2 * M, 'tables/outside_totals.tsv; tables/pfa_filings_read.tsv; MESSAGE of the gifts study (outside), point 3; its correction (pfa)')
    c.render(round(y + 60))
    return c


def main():
    os.makedirs(P('cards'), exist_ok=True); os.makedirs(P('views'), exist_ok=True)
    cards = [*card1(), card3(), card4(), card5()]
    cols = ['card', 'id', 'kind', 'text', 'x', 'y', 'w', 'h', 'source']
    allrows = []
    for c in cards:
        with open(P('tables', f'elements_card{c.name}.tsv'), 'w', encoding='utf-8') as f:
            f.write('\t'.join(cols) + '\n')
            for e in c.el:
                f.write('\t'.join(str(e[k]).replace('\t', ' ').replace('\n', ' ') for k in cols) + '\n')
        allrows += c.el
    with open(P('elements.tsv'), 'w', encoding='utf-8') as f:
        f.write('\t'.join(cols) + '\n')
        for e in allrows:
            if e['kind'] in ('text', 'image'):
                f.write('\t'.join(str(e[k]).replace('\t', ' ').replace('\n', ' ') for k in cols) + '\n')


if __name__ == '__main__':
    main()
