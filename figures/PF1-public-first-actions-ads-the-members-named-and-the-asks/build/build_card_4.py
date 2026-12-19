#!/usr/bin/env python3
"""Card 4 of PF1 (the pages). Run from the folder root:  python3 -I -B build/build_card_4.py
Reads tables/*.tsv (csv.QUOTE_NONE) and crops/*.png relative to the root. Writes cards/card_4.png,
views/card_4_{430,390}.png, tables/elements_card4.tsv. Every figure drawn is read from a table and re-found there at the end."""
import csv, datetime as dt, hashlib, os, re, sys
from decimal import Decimal as D
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)
# ---- colours and type in ONE table (LOOK.md section 7)
C = dict(paper='#faf9f5', ink='#141413', ink2='#4a4843', ink3='#77736a', line='#e1dcd0', panel='#eeebe2', acc='#c96442', acc_t='#9a3e20')
W, M, MIN_PX, HMAX, BOTTOM = 3000, 135, 70, 3750, 110
S = dict(kicker=70, head=100, sub=70, label=72, second=72, foot=72, src=70)
KICK = 'PUBLIC FIRST ACTION’S ADS THAT NAME A MEMBER OF CONGRESS'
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


def one(rs, what, **kv):
    hit = [r for r in rs if all((v(r[k]) if callable(v) else r[k] == v) for k, v in kv.items())]
    if len(hit) != 1:
        raise SystemExit(f'REFUSED: {what}: {len(hit)} rows match {kv}')
    return hit[0]


MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MONTH_FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
usd = lambda x: '$' + f'{int(D(x).quantize(D("1"))):,}'
day = lambda s: f'{MON[int(s[5:7]) - 1]} {int(s[8:10])}, {s[:4]}'
month = lambda s: f'{MON[int(s[5:7]) - 1]} {s[:4]}'

# ---- figures: each is (token as drawn, source, a check that re-reads the table and returns the token again)
FIGS = []


def fig(token, src, recheck):
    FIGS.append(dict(token=token, source=src, recheck=recheck))
    return token


NUM = lambda k: one(rows('tables', 'card_numbers.tsv'), k, key=k)['value']
Q = lambda **kv: one(rows('tables', 'quotes.tsv'), 'quotes', **kv)
MO = lambda **kv: one(rows('tables', 'missouri_documents.tsv'), 'missouri_documents', **kv)
TB = lambda **kv: one(rows('tables', 'tv_buys.tsv'), 'tv_buys', **kv)
LB = lambda lab: one(rows('tables', 'tv_by_label.tsv'), 'tv_by_label', label=lab)
MN = lambda name: one(rows('tables', 'members_named.tsv'), 'members_named', member=name)
CR = lambda f: one(rows('crops', 'CROPS.tsv'), 'CROPS', file=f)
CF = lambda: rows('tables', 'closing_frames.tsv')


def figures():
    FIGS.clear()
    F = {}
    F['oct21'] = fig(day(Q(id='K13')['date'][:10]), 'tables/quotes.tsv id K13, date', lambda: day(Q(id='K13')['date'][:10]))
    ceo = lambda: 'Anthropic CEO Dario Amodei' if 'Anthropic CEO Dario Amodei' in Q(id='K13h')['the_words'] and Q(id='K13')['who'].startswith('Dario Amodei') else '?'
    F['amodei'] = fig(ceo(), 'tables/quotes.tsv id K13h, the_words (the line under the page\'s title); id K13, who', ceo)
    F['feb12'] = fig(day(Q(id='K08')['date'][:10]), 'tables/quotes.tsv id K08, date', lambda: day(Q(id='K08')['date'][:10]))
    kshb_date = lambda: re.search(r'(\w+) (\d+), (\d{4})', Q(saved_file='fcc-doc-kshb-tv-01-05.pdf', the_words=lambda v: v.startswith('Date '), context_or_place='page 1 line 6')['the_words'])
    def kd():
        m = kshb_date(); return f'{MON[MONTH_FULL.index(m.group(1))]} {m.group(2)}, {m.group(3)}'
    F['jul13'] = fig(kd(), 'tables/quotes.tsv, KSHB form fcc-doc-kshb-tv-01-05.pdf, page 1 line 6 ("Date ...")', kd)
    F['kshb'] = fig(MO(file='fcc-doc-kshb-tv-01-05.pdf')['outlet'], 'tables/missouri_documents.tsv file fcc-doc-kshb-tv-01-05.pdf, outlet',
                    lambda: MO(file='fcc-doc-kshb-tv-01-05.pdf')['outlet'])
    F['kc'] = fig(MO(file='fcc-doc-kshb-tv-01-05.pdf')['market'], 'tables/missouri_documents.tsv, market', lambda: MO(file='fcc-doc-kshb-tv-01-05.pdf')['market'])
    F['hawley'] = fig(MN('Josh Hawley')['member'], 'tables/members_named.tsv member Josh Hawley', lambda: MN('Josh Hawley')['member'])
    kc = lambda: MO(file='fcc-doc-kctv-01-02.pdf', doc_kind='invoice')
    def kcm():
        r = kc(); return month(r['flight_start']) if month(r['flight_start']) == month(r['flight_end']) else '?'
    F['kctv_month'] = fig(kcm(), 'tables/missouri_documents.tsv KCTV invoice fcc-doc-kctv-01-02.pdf, flight_start and flight_end', kcm)
    F['kctv'] = fig(kc()['outlet'], 'tables/missouri_documents.tsv KCTV invoice, outlet', lambda: kc()['outlet'])
    F['kc2'] = fig(kc()['market'], 'tables/missouri_documents.tsv KCTV invoice, market', lambda: kc()['market'])
    def mo_inv():
        return NUM('missouri_station_invoices') if NUM('missouri_station_invoices') == LB('MO- Hawley')['buys_with_an_invoice'] \
            and NUM('missouri_station_invoices_gross_usd') == NUM('tv_invoiced_usd: Josh Hawley') else '?'
    F['mo_inv'] = fig(mo_inv(), 'tables/card_numbers.tsv key missouri_station_invoices (equal to tables/tv_by_label.tsv label MO- Hawley)', mo_inv)
    def sum20():
        m = re.search(r'\$(\d+) million', Q(id='K08a')['the_words'])
        return f'${m.group(1)} million' if D(NUM('anthropic_page_feb12_2026_sum_usd')) == int(m.group(1)) * 1000000 else '?'
    F['sum20'] = fig(sum20(), 'tables/quotes.tsv id K08a, the_words; tables/card_numbers.tsv key anthropic_page_feb12_2026_sum_usd', sum20)
    F['mo_usd'] = fig(usd(NUM('tv_invoiced_usd: Josh Hawley')), 'tables/card_numbers.tsv key tv_invoiced_usd: Josh Hawley',
                      lambda: usd(NUM('tv_invoiced_usd: Josh Hawley')))
    kt = lambda: TB(group='AR-Cotton', station='KTHV')
    def ktm():
        r = kt(); return month(r['flight_first']) if month(r['flight_first']) == month(r['flight_last']) else '?'
    F['kthv_month'] = fig(ktm(), 'tables/tv_buys.tsv group AR-Cotton station KTHV, flight_first and flight_last', ktm)
    F['kthv'] = fig(kt()['station'], 'tables/tv_buys.tsv group AR-Cotton station KTHV, station', lambda: kt()['station'])
    F['lr'] = fig(kt()['city'].title(), 'tables/tv_buys.tsv group AR-Cotton station KTHV, city', lambda: kt()['city'].title())
    def ar_inv():
        r = LB('AR-Cotton')
        ok = r['buys'] == r['buys_with_an_invoice'] == NUM('arkansas_buys') == NUM('arkansas_buys_with_an_invoice') and NUM('arkansas_invoiced_usd') == NUM('tv_invoiced_usd: Tom Cotton')
        return NUM('arkansas_station_invoices') if ok else '?'
    F['ar_inv'] = fig(ar_inv(), 'tables/card_numbers.tsv key arkansas_station_invoices (every Arkansas buy has an invoice: tables/tv_by_label.tsv label AR-Cotton)', ar_inv)
    F['idx'] = fig(day(NUM('stations_index_read_day')), 'tables/card_numbers.tsv key stations_index_read_day', lambda: day(NUM('stations_index_read_day')))
    F['ar_usd'] = fig(usd(NUM('tv_invoiced_usd: Tom Cotton')), 'tables/card_numbers.tsv key tv_invoiced_usd: Tom Cotton',
                      lambda: usd(NUM('tv_invoiced_usd: Tom Cotton')))
    def sec():
        v = {r['frame_at_second'] for r in CF()}
        return v.pop() if len(v) == 1 and len(CF()) == 2 else '?'
    def length():
        v = {r['length_whole_seconds'] for r in CF()}
        return v.pop() if len(v) == 1 and len(CF()) == 2 else '?'
    F['sec'] = fig(sec(), 'tables/closing_frames.tsv, frame_at_second (both rows)', sec)
    F['len'] = fig(length(), 'tables/closing_frames.tsv, length_whole_seconds (both rows)', length)
    return F


class Card:
    def __init__(self, name):
        self.name, self.ops, self.el = name, [], []

    def add(self, eid, kind, text, src):
        self.el.append(dict(id=eid, kind=kind, text=text, source=src))

    def text(self, eid, x, y, s, fam, size, wght, col, src, track=0, right=False):
        assert size >= MIN_PX, (eid, size)
        f = font(fam, size, wght)
        w = sum(f.getlength(ch) for ch in s) + track * (len(s) - 1) if track else f.getlength(s)
        if right:
            x -= w
        xx = x
        if track:
            for ch in s:
                self.ops.append(('t', eid, xx, y, ch, f, col)); xx += f.getlength(ch) + track
        else:
            self.ops.append(('t', eid, x, y, s, f, col))
        self.add(eid, 'text', s, src)
        return w

    def para(self, eid, x, y, s, fam, size, wght, col, width, src, lh=1.28, bold=(), bcol=None, bw=None, kind='text'):
        """wraps s to width; words inside any string of bold are set in weight bw and colour bcol"""
        assert size >= MIN_PX, (eid, size)
        f = font(fam, size, wght); fb = font(fam, size, bw or wght)
        flag = [False] * len(s)
        for b in bold:
            i = s.find(b)
            if i < 0:
                raise SystemExit(f'REFUSED: bold "{b}" not in {eid}')
            flag[i:i + len(b)] = [True] * len(b)
        words, pos = [], 0
        for wd in s.split(' '):
            words.append((wd, any(flag[pos:pos + len(wd)]))); pos += len(wd) + 1
        sp = f.getlength(' ')
        lw = lambda ws: sum((fb if m else f).getlength(t) for t, m in ws) + sp * (len(ws) - 1)
        lines, cur = [], []
        for wd in words:
            if cur and lw(cur + [wd]) > width:
                lines.append(cur); cur = [wd]
            else:
                cur.append(wd)
        lines.append(cur)
        for li, ln in enumerate(lines):
            yy, xx = y + li * size * lh, x
            for t, m in ln:
                ff = fb if m else f
                self.ops.append(('t', eid, xx, yy, t, ff, (bcol or col) if m else col)); xx += ff.getlength(t) + sp
        self.add(eid, kind, s, src)
        return len(lines) * size * lh

    def rule(self, eid, y, x0=M, x1=W - M):
        self.ops.append(('r', x0, y, x1, y + 4, C['line']))

    def image(self, eid, name, x, y, w, src):
        im = Image.open(P('crops', name))
        w = min(w, im.width)                       # never scaled up
        h = round(im.height * w / im.width)
        self.ops.append(('r', x - 3, y - 3, x + w + 3, y + h + 3, C['line']))   # hairline frame
        self.ops.append(('i', P('crops', name), x, y, w, h))
        self.add(eid, 'image', f'crops/{name}', src)
        return w, h

    def render(self, H, out=True):
        im = Image.new('RGB', (W, H), C['paper']); d = ImageDraw.Draw(im)
        bad = []
        for op in self.ops:
            if op[0] == 't':
                _, eid, x, y, s, f, col = op
                d.text((x, y), s, font=f, fill=col, anchor='la')
                bb = d.textbbox((x, y), s, font=f, anchor='la')
                if bb[2] > W - M + 2 or bb[3] > H - BOTTOM + 2 or bb[0] < M - 2:
                    bad.append((eid, s, bb))
            elif op[0] == 'r':
                d.rectangle([op[1], op[2], op[3] - 1, op[4] - 1], fill=op[5])
            else:
                src = Image.open(op[1]).convert('RGB')
                if src.size != (op[4], op[5]):
                    src = src.resize((op[4], op[5]), Image.LANCZOS)
                im.paste(src, (round(op[2]), round(op[3])))
                if op[2] + op[4] > W - M + 2 or op[3] + op[5] > H - BOTTOM + 2:
                    bad.append(('image', op[1], (op[2], op[3], op[2] + op[4], op[3] + op[5])))
        return im, bad


def build(p):
    w2, w4, lw6, with6 = p['w2'], p['w4'], p['lw6'], p['with6']
    F = figures()
    c = Card('4')
    T = 'wording'
    # kicker and hairline
    fk = font('sans', S['kicker'], 600)
    nw = fk.getlength('4 / 4')
    room = W - 2 * M - nw - 80                  # at least 80 px between the kicker and "3 / 3"
    track = max(0, min(5, (room - sum(fk.getlength(ch) for ch in KICK)) / (len(KICK) - 1)))
    c.text('kicker', M, 92, KICK, 'sans', S['kicker'], 600, C['ink3'], T, track=track)
    c.text('kicker_n', W - M, 92, '4 / 4', 'sans', S['kicker'], 600, C['ink3'], T, right=True)
    c.rule('rule_top', 196)
    y = 240
    head = 'Anthropic’s chief executive named two senators. Public First Action’s TV ads named the same two.'
    y += c.para('headline', M, y, head, 'serif', S['head'], 650, C['ink'], W - 2 * M, T, lh=1.08) + 22
    y += c.para('subhead', M, y, 'The passages as the saved pages and the stations’ documents print them, by date.',
                'sans', S['sub'], 400, C['ink2'], W - 2 * M, T) + 40
    c.rule('rule_head', y); y += 48
    CW = W - 2 * M; GAP = 90

    def block(eid, x, y, w, label, lsrc, crops, second=None, ssrc=None, sbold=()):
        y += c.para(f'{eid}_label', x, y, label, 'sans', S['label'], 600, C['ink'], w, lsrc) + 18
        for i, (nm, csrc) in enumerate(crops):
            _, h = c.image(f'{eid}_crop{i + 1}', nm, x + 3, y + 3, w - 6, csrc)
            y += h + 6 + (18 if i < len(crops) - 1 else 0)
        if second:
            y += 20
            y += c.para(f'{eid}_second', x, y, second, 'sans', S['second'], 400, C['ink2'], w, ssrc, bold=sbold, bcol=C['ink'], bw=700)
        return y

    CS = lambda nm: f'crops/CROPS.tsv file {nm}'
    # block 1: full width
    b1 = f'{F["oct21"]} · anthropic.com, a statement from {F["amodei"]}'
    y = block('b1', M, y, CW, b1, 'tables/quotes.tsv id K13 (date), id K13h (the signer and office as the page prints them)',
              [('1_amodei_statement_oct21_2025.png', CS('1_amodei_statement_oct21_2025.png'))]) + 36
    c.rule('rule_1', y); y += 40
    # blocks 2 and 3 side by side
    b2 = f'{F["feb12"]} · anthropic.com, the page announcing {F["sum20"]} for Public First Action: one of the group’s listed priorities'
    b3 = f'{F["jul13"]} · {F["kshb"]}-TV, {F["kc"]}: the station’s form on the spot that names {F["hawley"]}'
    y2 = block('b2', M, y, w2, b2, 'tables/quotes.tsv id K08 (date), id K08a (the sum)',
               [('2_anthropic_page_feb12_2026_priority.png', CS('2_anthropic_page_feb12_2026_priority.png'))])
    y3 = block('b3', M + w2 + GAP, y, CW - w2 - GAP, b3, 'tables/quotes.tsv KSHB form page 1 line 6 (date); tables/missouri_documents.tsv (outlet, market); tables/members_named.tsv (member)',
               [('3_kshb_form_jul13_2026_content_of_the_spot.png', CS('3_kshb_form_jul13_2026_content_of_the_spot.png'))])
    y = max(y2, y3) + 36
    c.rule('rule_23', y); y += 40
    # blocks 4 and 5 side by side
    b4c = [('4_kctv_invoice_product_line.png', CS('4_kctv_invoice_product_line.png'))]
    if with6:
        b4c.append(('5_kctv_invoice_gross_total.png', CS('5_kctv_invoice_gross_total.png')))
    s4 = f'In Missouri: {F["mo_inv"]} station invoices, {F["mo_usd"]} invoiced.'
    s5 = f'In Arkansas: {F["ar_inv"]} station invoices, {F["ar_usd"]} invoiced.'
    y4 = block('b4', M, y, w4, f'{F["kctv_month"]} · {F["kctv"]}, {F["kc2"]}: an invoice of the Missouri buy',
               'tables/missouri_documents.tsv KCTV invoice fcc-doc-kctv-01-02.pdf (flight month, outlet, market); wording', b4c, s4,
               'tables/card_numbers.tsv missouri_station_invoices, tv_invoiced_usd: Josh Hawley', (F['mo_usd'],))
    y5 = block('b5', M + w4 + GAP, y, CW - w4 - GAP, f'{F["kthv_month"]} · {F["kthv"]}, {F["lr"]}: an invoice of the Arkansas buy',
               'tables/tv_buys.tsv AR-Cotton KTHV (flight month, station, city); wording',
               [('6_kthv_invoice_product_line.png', CS('6_kthv_invoice_product_line.png')), ('7_kthv_invoice_gross_total.png', CS('7_kthv_invoice_gross_total.png'))],
               s5, 'tables/card_numbers.tsv arkansas_station_invoices, tv_invoiced_usd: Tom Cotton', (F['ar_usd'],))
    y = max(y4, y5) + 36
    c.rule('rule_45', y); y += 40
    # block 6: its label at the left, the two frames side by side on one row, same height
    FG = 50
    frame_w = min(1280, int((CW - lw6 - GAP - FG) / 2) - 6)
    yl = y + c.para('b6_label', M, y, f'The closing cards of the two ads, from the saved videos (second {F["sec"]} of {F["len"]})', 'sans', S['label'], 600, C['ink'], lw6,
                    'tables/closing_frames.tsv (frame_at_second, length_whole_seconds)')
    fx = W - M - 2 * (frame_w + 6) - FG
    _, h9 = c.image('b6_crop_cotton', '8_cotton_ad_closing_card_frame_second_29.png', fx + 3, y + 3, frame_w, CS('8_cotton_ad_closing_card_frame_second_29.png'))
    _, h10 = c.image('b6_crop_hawley', '9_hawley_ad_closing_card_frame_second_29.png', fx + 3 + frame_w + 6 + FG, y + 3, frame_w, CS('9_hawley_ad_closing_card_frame_second_29.png'))
    assert h9 == h10
    p['frame_w'] = frame_w
    y = max(yl, y + h9 + 6) + 44
    c.rule('rule_foot', y); y += 44
    y += c.para('foot_principle', M, y, 'A record shows dates and words, not a motive. No record shows whose dollars paid for an ad.',
                'sans', S['foot'], 700, C['ink'], CW, T, lh=1.25) + 10
    y += c.para('foot_sources', M, y, 'Sources: anthropic.com (two pages, saved); the public political files of KSHB-TV, KCTV and KTHV at the FCC '
                f'(index read {F["idx"]}); Public First Action’s two videos as saved. The ads’ words are read from the saved videos, not from the stations’ papers.',
                'sans', S['src'], 400, C['ink3'], CW, 'tables/card_numbers.tsv key stations_index_read_day; wording', lh=1.25)
    H = round(y + BOTTOM)
    return c, H, F


def main():
    for d in ('cards', 'views'):
        os.makedirs(P(d), exist_ok=True)
    note = []
    # column splits: each chosen in turn as the one that gives the lowest card (first lowest on a tie), all fixed steps
    p = dict(w2=1320, w4=1320, lw6=600, with6=True)
    for _ in range(2):
        for k in ('w2', 'w4'):
            best = None
            for v in range(1000, 1761, 40):
                q = dict(p, **{k: v}); H = build(q)[1]
                if best is None or H < best[0]:
                    best = (H, v)
            p[k] = best[1]
    # the frames are reduced first (a wider label beside them), and only then crop 6 is dropped
    fit = None
    for with6 in (True, False):
        for lw in range(620, 1401, 20):          # the label beside the frames keeps a width it can be read in
            q = dict(p, lw6=lw, with6=with6); c, H, F = build(q)
            if H <= HMAX:
                fit = q; break
        if fit:
            break
        note.append('crop 5_kctv_invoice_gross_total.png dropped: the card did not fit with the frames reduced')
    if not fit:
        raise SystemExit('REFUSED: card 4 does not fit even without the KCTV gross total')
    p = fit; c, H, F = build(p)
    frame_w, with6 = p['frame_w'], p['with6']
    note.append(f'columns: block 2 {p["w2"]} px, block 4 {p["w4"]} px, label of block 6 {p["lw6"]} px; frames {frame_w} px wide (own size 1280)')
    im, bad = c.render(H)
    im.save(P('cards', 'card_4.png'), optimize=True)
    for vw in (430, 390):
        im.resize((vw, round(H * vw / W)), Image.LANCZOS).save(P('views', f'card_4_{vw}.png'))
    with open(P('tables', 'elements_card4.tsv'), 'w', encoding='utf-8') as f:
        f.write('id\tkind\ttext\tsource\n')
        for e in c.el:
            f.write('\t'.join(str(e[k]).replace('\t', ' ').replace('\n', ' ') for k in ('id', 'kind', 'text', 'source')) + '\n')
    # ---- checks
    ok = True
    print(f'card 4: width {im.width} (3000: {im.width == W}), height {H} (<= {HMAX}: {H <= HMAX}), ratio {H / W:.4f}; frame_w {frame_w}; the KCTV gross total {"kept" if with6 else "dropped"}')
    ok &= im.width == W and H <= HMAX
    print(f'text or image past the right or bottom margin (textbbox): {len(bad)}')
    for b in bad[:10]:
        print('  ', str(b)[:120])
    ok &= not bad
    els = rows('tables', 'elements_card4.tsv')
    alltext = ' '.join(e['text'] for e in els if e['kind'] == 'text' and e['id'] != 'kicker_n')
    for g in FIGS:
        again = g['recheck']()
        found = again == g['token'] and g['token'] in alltext
        ok &= found
        print(f'  figure {g["token"][:24]:<24} drawn {g["token"] in alltext!s:<5} re-read from table {again == g["token"]!s:<5} {g["source"][:80]}')
    # figures drawn that no table gives (the task's wording)
    nums = set(re.findall(r'\$?\d[\d,]*(?: million)?', alltext))
    known = set(re.findall(r'\$?\d[\d,]*(?: million)?', ' '.join(g['token'] for g in FIGS)))
    print('  numbers drawn that no table gives:', sorted(nums - known))
    ok &= not (nums - known)
    min_px = min(min(o[5].size for o in c.ops if o[0] == 't'), 999)
    print('smallest type:', min_px, 'px;', 'notes:', '; '.join(note) or 'none')
    print('elements rows:', len(els))
    print('sha256 card_4.png', hashlib.sha256(open(P('cards', 'card_4.png'), 'rb').read()).hexdigest())
    print('ALL CHECKS', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
