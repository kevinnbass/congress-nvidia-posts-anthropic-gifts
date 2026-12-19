#!/usr/bin/env python3
"""Draw cards 1 to 3 of entry PF1 (Public First Action's ads that name a member of Congress).
Card 1, the count; cards 2 and 3, who is named (members 1 to 10 and 11 to 20: 20 two-line rows do not fit one card at 70 px type).
Reads tables/card_numbers.tsv, tables/subjects.tsv, tables/dollars_by_medium.tsv, tables/members_named.tsv (relative to the
folder root). Writes cards/card_{1,2,3}.png, views/card_*_{430,390}.png, tables/elements_card{1,2,3}.tsv.
Every figure drawn is recorded with the table, key and column it came from, and re-read from that table at the end.
  python3 -I -B build/build_cards_1_to_3.py"""
import csv, datetime as dt, hashlib, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)
# ---- colours and type in ONE table (LOOK.md section 7)
C = dict(paper='#faf9f5', ink='#141413', ink2='#4a4843', ink3='#77736a', line='#e1dcd0', panel='#eeebe2',
         acc='#c96442', acc_t='#9a3e20', dem='#275a82', rep='#b04130')
SERIF_W, MIN_PX = 650, 70
W, M, HMAX = 3000, 135, 3750
KICK = "PUBLIC FIRST ACTION’S ADS THAT NAME A MEMBER OF CONGRESS"
_fc = {}


def font(fam, size, wght):
    k = (fam, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(P('build', 'fonts', 'inter.woff2' if fam == 'sans' else 'newsreader.woff2'), size)
        f.set_variation_by_axes([min(32, max(14, size / 3)), wght] if fam == 'sans' else [wght, 72])
        _fc[k] = f
    return _fc[k]


def rows(name):
    with open(P('tables', name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def usd(x):
    return '$' + f'{int(D(x).quantize(D("1"), rounding=ROUND_HALF_UP)):,}'


MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def day(s):
    d = dt.date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}, {d.year}'


def ident(x):
    return x


def curl(s):
    """a straight apostrophe from a table is drawn as the typographic one"""
    return s.replace("'", "’")


# ---- the figures, each with where it came from: (table, key column, key, value column)
NUM_T = 'card_numbers.tsv'
NUM = {r['key']: r['value'] for r in rows(NUM_T)}


def fig(table, kcol, key, vcol, fmt=ident):
    """read one cell and return (formatted text, provenance)"""
    hit = [r for r in rows(table) if r[kcol] == key]
    if len(hit) != 1:
        raise SystemExit(f'REFUSED: {table} {kcol}={key}: {len(hit)} rows')
    return fmt(hit[0][vcol]), (table, kcol, key, vcol, fmt)


def num(key, fmt=ident):
    return fig(NUM_T, 'key', key, 'value', fmt)


class Card:
    def __init__(self, name, of):
        self.name, self.of, self.ops, self.el = name, of, [], []

    def add(self, eid, kind, text, src, facts=()):
        self.el.append(dict(id=eid, kind=kind, text=curl(text), source=src, facts=list(facts)))

    def _src(self, facts, src):
        if src:
            return src
        if not facts:
            return 'wording'
        return '; '.join(f'tables/{t} {kc}={k} column {vc}' for t, kc, k, vc, _ in facts)

    def text(self, eid, x, y, s, fam, size, wght, col, facts=(), src=None, right=False, track=0):
        if size < MIN_PX:
            raise SystemExit(f'REFUSED: {eid} {size}px')
        s = curl(s)
        f = font(fam, size, wght)
        w = f.getlength(s) + track * max(0, len(s) - 1)
        if right:
            x = x - w
        self.ops.append(('t', x, y, s, f, col, track))
        self.add(eid, 'text', s, self._src(facts, src), facts)
        return w

    def para(self, eid, x, y, s, fam, size, wght, col, width, facts=(), src=None, lh=1.2, bold=(), bw=None, bcol=None):
        """ragged-right paragraph; words inside any string of `bold` drawn in weight bw (and colour bcol)"""
        if size < MIN_PX:
            raise SystemExit(f'REFUSED: {eid} {size}px')
        s = curl(s)
        f = font(fam, size, wght); fb = font(fam, size, bw or wght)
        flag = [False] * len(s)
        for m in bold:
            i = s.find(curl(m))
            if i < 0:
                raise SystemExit(f'REFUSED: "{m}" not in {eid}')
            for k in range(i, i + len(m)):
                flag[k] = True
        words, pos = [], 0
        for wd in s.split(' '):
            words.append((wd, any(flag[pos:pos + len(wd)]))); pos += len(wd) + 1
        sp = f.getlength(' ')
        lw = lambda ws: sum((fb if b else f).getlength(t) for t, b in ws) + sp * (len(ws) - 1)
        lines, cur = [], []
        for wd in words:
            if cur and lw(cur + [wd]) > width:
                lines.append(cur); cur = [wd]
            else:
                cur.append(wd)
        lines.append(cur)
        for li, ln in enumerate(lines):
            if lw(ln) > width + 1:
                raise SystemExit(f'REFUSED: {eid}: a word wider than its column')
            yy, xx = y + li * size * lh, x
            for t, b in ln:
                ff = fb if b else f
                self.ops.append(('t', xx, yy, t, ff, (bcol or col) if b else col, 0)); xx += ff.getlength(t) + sp
        self.add(eid, 'text', s, self._src(facts, src), facts)
        self.last_w = lw(lines[-1])
        return len(lines) * size * lh

    def rect(self, x0, y0, x1, y1, col):
        self.ops.append(('r', x0, y0, x1, y1, col))

    def head(self, headline, hfacts, sub, sfacts, hs=120):
        self.text('kicker', M, 92, KICK, 'sans', 70, 600, C['ink3'], track=3)
        self.text('kicker_n', W - M, 92, f'{self.name} / {self.of}', 'sans', 70, 600, C['ink3'], right=True)
        self.rect(M, 196, W - M, 200, C['line'])
        y = 250
        y += self.para('headline', M, y, headline, 'serif', hs, SERIF_W, C['ink'], W - 2 * M, hfacts, lh=1.06)
        y += 34
        y += self.para('subhead', M, y, sub, 'sans', 72, 450, C['ink2'], W - 2 * M, sfacts, lh=1.22)
        return y + 90

    def number(self, y, big, bfacts, label, lfacts, bold=()):
        """THE NUMBER: accent bar, the figure in Newsreader, its label to the right"""
        f = font('serif', 230, SERIF_W)
        bw = f.getlength(big)
        x0 = M + 44
        self.text('number', x0, y - 40, big, 'serif', 230, SERIF_W, C['ink'], bfacts)
        lx = x0 + bw + 80
        h = self.para('number_label', lx, y + 8, label, 'sans', 72, 450, C['ink'], W - M - lx, lfacts, lh=1.22,
                      bold=bold, bw=650)
        hh = max(h + 16, 230)
        self.rect(M, y, M + 16, y + hh, C['acc'])
        return y + hh + 50

    def foot(self, y, principle, sources, sfacts):
        self.rect(M, y, W - M, y + 4, C['line']); y += 40
        y += self.para('foot_principle', M, y, principle, 'sans', 70, 700, C['ink'], W - 2 * M, lh=1.22) + 10
        y += self.para('foot_sources', M, y, sources, 'sans', 70, 400, C['ink3'], W - 2 * M, sfacts, lh=1.22)
        return y

    def render(self, y_end):
        H = max(3000, round(y_end + 115))
        if H > HMAX:
            raise SystemExit(f'REFUSED: card {self.name} {W}x{H} is taller than {HMAX}')
        im = Image.new('RGB', (W, H), C['paper']); d = ImageDraw.Draw(im)
        bad = []
        for op in self.ops:
            if op[0] == 't':
                _, x, y, s, f, col, tr = op
                if tr:
                    xx = x
                    for ch in s:
                        d.text((xx, y), ch, font=f, fill=col, anchor='la'); xx += f.getlength(ch) + tr
                    bb = (x, *d.textbbox((x, y), s, font=f, anchor='la')[1:2], xx - tr, d.textbbox((x, y), s, font=f, anchor='la')[3])
                else:
                    d.text((x, y), s, font=f, fill=col, anchor='la')
                    bb = d.textbbox((x, y), s, font=f, anchor='la')
                if bb[0] < M - 2 or bb[2] > W - M + 2 or bb[3] > H - 100:
                    bad.append((s, [round(v) for v in bb]))
            else:
                d.rectangle([op[1], op[2], max(op[1], op[3] - 1), max(op[2], op[4] - 1)], fill=op[5])
                if op[3] > W - M + 2 or op[4] > H - 100:
                    bad.append(('rect', op[1:5]))
        if bad:
            raise SystemExit(f'REFUSED: card {self.name}: past the margin: {bad[:5]}')
        out = P('cards', f'card_{self.name}.png'); im.save(out, optimize=True)
        for vw in (430, 390):
            im.resize((vw, round(H * vw / W)), Image.LANCZOS).save(P('views', f'card_{self.name}_{vw}.png'))
        self.H = H
        print(f'card {self.name}: {W} x {H}, ratio {H / W:.3f}; texts inside the margins (textbbox): yes')


# ---------------------------------------------------------------- CARD 1, THE COUNT
SHORT_SUBJ = {"export controls on advanced chips": "chip export controls",
              "Washington overriding the states' AI rules": "state AI rules",
              "AI used for chemical or biological weapons": "weapons misuse",
              "regulating AI in the economy (workers)": "AI in the economy",
              "AI companies reporting to the government when something goes wrong": "incident reporting",
              "AI scams and fakes": "AI scams"}
SHORT_ASK = {"asks viewers to tell the member to keep going": "call: keep going", "thanks the member": "thanks",
             "asks viewers to tell the member to stand strong": "call: stand strong", "words not read": "not read"}


def card1():
    c = Card('1', 4)
    y = c.head('Every ad whose words are on record praises the member it names', (),
               'Public First Action’s ads, read from their sound. Counted by what the words do with the member named.', ())
    praise, f1 = num('ads_read_praise_by_rule')
    read, f2 = num('ads_words_read')
    keep, f3 = num('ask_ads: tell the member to keep going or to stand strong')
    thank, f4 = num('ask_ads: thanks the member')
    label = (f'ads whose words are on record praise the member named. {keep} tell viewers to call the member and say keep going '
             f'or stand strong; {thank} thank the member.')
    y = c.number(y, f'{praise} of {read}', [f1, f2], label, [f3, f4], bold=(f'{keep} tell', f'{thank} thank'))
    # four counts, each its own category, never added; column widths follow the length of each label
    crit, f5 = num('ads_read_any_criticism_by_reader')
    vid, f6 = num('ads_not_read_video_page_only')
    tvl, f7 = num('ads_not_read_station_label_only')
    lab, f8 = fig('members_named.tsv', 'member', 'Jim Banks', 'tv_labels')
    if tvl != '1' or vid == '1':
        raise SystemExit('REFUSED: the wording "videos" and "TV ad" assumes more than one video and one TV ad')
    four = [(praise, [f1], 'read: praise the member', C['acc_t'], ()),
            (crit, [f5], 'read: criticize the member', C['ink'], ()),
            (vid, [f6], 'videos not read (no file of them is saved)', C['ink3'], ()),
            (tvl, [f7], f'TV ad not read (known only by the stations’ label {lab})', C['ink3'], [f8])]
    c.rect(M, y, W - M, y + 4, C['line']); y += 40
    gap = 90
    lens = [font('sans', 70, 500).getlength(t[2]) for t in four]
    room = W - 2 * M - 3 * gap
    cws = [room * L / sum(lens) for L in lens]
    hmax, x = 0, M
    for i, (v, fv, lt, col, lf) in enumerate(four):
        c.text(f'count{i + 1}', x, y - 8, v, 'sans', 120, 700, col, fv)
        h = c.para(f'count{i + 1}_label', x, y + 140, lt, 'sans', 70, 500, C['ink3'] if col == C['ink3'] else C['ink2'], cws[i], lf, lh=1.18)
        hmax = max(hmax, 140 + h)
        if i:
            c.rect(x - gap / 2 - 2, y, x - gap / 2 + 2, y + 140 + h, C['line'])
        x += cws[i] + gap
    y += hmax + 26
    c.rect(M, y, W - M, y + 4, C['line']); y += 40
    # members named, by party
    mn, f9 = num('members_named'); r_, f10 = num('members_named_party_R'); d_, f11 = num('members_named_party_D')
    w = c.text('members_line_a', M, y, f'{mn} members named:', 'sans', 74, 700, C['ink'], [f9])
    x = M + w + 34
    c.rect(x, y + 24, x + 48, y + 72, C['rep']); x += 70
    w = c.text('members_line_r', x, y, f'{r_} Republicans,', 'sans', 74, 500, C['ink'], [f10]); x += w + 34
    c.rect(x, y + 24, x + 48, y + 72, C['dem']); x += 70
    c.text('members_line_d', x, y, f'{d_} Democrats', 'sans', 74, 500, C['ink'], [f11])
    y += 102
    c.rect(M, y, W - M, y + 4, C['line']); y += 46
    top = y
    # left: subjects
    subj = rows('subjects.tsv')
    SR = M + 1330                                   # right edge of the subjects block
    c.para('subjects_title', M, y, f'What the {read} ads are about', 'sans', 74, 700, C['ink'], SR - M, [f2])
    y += 104
    LX = M + 700
    c.text('subjects_head_ads', LX, y, 'ads', 'sans', 70, 600, C['ink3'])
    c.text('subjects_head_tv', SR, y, 'TV invoiced', 'sans', 70, 600, C['ink3'], right=True)
    y += 96
    vmax = max(int(r['ads_read_that_hold_it']) for r in subj)
    BW = 160
    tvmax = max(D(r['tv_invoiced_usd']) for r in subj)      # the largest dollar figure is drawn in the accent, as the largest count is
    for i, r in enumerate(subj):
        s = r['subject_by_keyword']
        fs = ('subjects.tsv', 'subject_by_keyword', s, 'subject_by_keyword', lambda v: SHORT_SUBJ.get(v, v))
        name = SHORT_SUBJ.get(s, s)
        c.text(f'subject{i + 1}', LX - 30, y, name, 'sans', 70, 600 if i == 0 else 450, C['acc_t'] if i == 0 else C['ink'], [fs], right=True)
        n_ads, fa = fig('subjects.tsv', 'subject_by_keyword', s, 'ads_read_that_hold_it')
        L = BW * int(n_ads) / vmax
        c.rect(LX, y + 16, LX + L, y + 68, C['acc'] if i == 0 else C['ink'])
        c.text(f'subject{i + 1}_ads', LX + L + 20, y, n_ads, 'sans', 70, 600, C['acc_t'] if i == 0 else C['ink'], [fa])
        tv, ft = fig('subjects.tsv', 'subject_by_keyword', s, 'tv_invoiced_usd', lambda v: 'none on file' if D(v) == 0 else usd(v))
        top_tv = D(r['tv_invoiced_usd']) == tvmax
        c.text(f'subject{i + 1}_tv', SR, y, tv, 'sans', 70, 600 if top_tv else 450,
               C['acc_t'] if top_tv else (C['ink2'] if D(r['tv_invoiced_usd']) else C['ink3']), [ft], right=True)
        y += 88
        c.rect(M, y - 10, SR, y - 8, C['line'])
    yl = y
    # right: dollars by medium
    y = top
    DX = SR + 130; DW = W - M - DX
    y += c.para('dollars_title', DX, y, 'Dollars on record, low and high', 'sans', 74, 700, C['ink'], DW, lh=1.18) + 30
    dm = rows('dollars_by_medium.tsv')
    if dm[4]['medium'] != 'ALL FOUR':
        raise SystemExit('REFUSED: dollars_by_medium.tsv row 5 is not ALL FOUR')
    for i, r in enumerate(dm[:5]):
        m = r['medium']; last = i == 4
        fm = ('dollars_by_medium.tsv', 'medium', m, 'medium', ident)
        lo, fl = fig('dollars_by_medium.tsv', 'medium', m, 'low_usd', usd)
        hi, fh = fig('dollars_by_medium.tsv', 'medium', m, 'high_usd', usd)
        val = lo if lo == hi else f'{lo} to {hi}'
        if last:
            c.rect(DX, y - 12, W - M, y - 8, C['ink'])
        h = c.para(f'medium{i + 1}', DX, y, m, 'sans', 70, 700 if last else 450, C['ink'] if last else C['ink2'], DW, [fm], lh=1.15)
        vw = font('sans', 74, 700 if last else 600).getlength(val)
        if c.last_w + 60 + vw <= DW:
            y += h - 70 * 1.15                      # same line as the end of the name
        else:
            y += h
        c.text(f'medium{i + 1}_usd', W - M, y - 2, val, 'sans', 74, 700 if last else 600, C['ink'], [fl, fh], right=True)
        y += 104
        if i < 3:
            c.rect(DX, y - 12, W - M, y - 10, C['line'])
    c.rect(SR + 63, top, SR + 67, max(y, yl) - 30, C['line'])
    y = max(y, yl) + 10
    y += c.para('notes', M, y, 'An ad with two subjects stands in both rows with its TV dollars: the rows do not add. '
                'TV: invoiced, plus one station affidavit; the high figure adds orders with no invoice. '
                'Google and Meta: the ends of their ranges.', 'sans', 70, 450, C['ink3'], W - 2 * M, lh=1.18)
    y += 60
    idx, fi = num('stations_index_read_day', day)
    dm_g = [r for r in dm if r['medium'].startswith('Google')][0]; dm_m = [r for r in dm if r['medium'].startswith('Meta')][0]
    ISO = lambda v: re.search(r'\d{4}-\d\d-\d\d', v).group(0)
    if ISO(dm_g['as_of']) != ISO(dm_m['as_of']):
        raise SystemExit('REFUSED: Google and Meta read on different days; the sources line names one day')
    gday, fg = fig('dollars_by_medium.tsv', 'medium', dm_g['medium'], 'as_of', lambda v: day(ISO(v)))
    _, fmeta = fig('dollars_by_medium.tsv', 'medium', dm_m['medium'], 'as_of', lambda v: day(ISO(v)))
    src = (f'Sources: the stations’ public political files (index read {idx}); Google’s political-ads list and Meta’s ad library '
           f'(read {gday}); one notice at the FEC; the ads’ words read from the saved videos by a transcription service, two readings each.')
    y = c.foot(y, 'A record shows what an ad says and what a station billed. It does not show whose dollars paid for it.', src, [fi, fg, fmeta])
    c.render(y)
    return c


# ---------------------------------------------------------------- CARD 2, WHO IS NAMED (2a, 2b)
def card2():
    MT = 'members_named.tsv'
    mem = rows(MT)
    nn, f1 = num('members_named')
    if len(mem) != int(nn):
        raise SystemExit('REFUSED: members_named.tsv rows differ from card_numbers members_named')
    wg, f2 = num('members_with_gifts'); gs, f3 = num('gifts_sum_usd', usd)
    idx, f4 = num('stations_index_read_day', day); gby, f5 = num('gifts_reports_on_file_by', day)
    head = f'The {nn} members the ads name, by TV dollars invoiced'
    sub = 'What each ad asks and its subject.'
    am, f6 = num('all_members'); ag, f7 = num('all_members_with_gifts')
    ar, f8 = num('all_members_party_R'); arg, f9 = num('all_members_party_R_with_gifts')
    nr, f10 = num('members_named_party_R'); nrg, f11 = num('members_named_party_R_with_gifts')
    label = (f'also received gifts from people who name Anthropic as their employer: {gs} in all. '
             f'Across Congress: {ag} of {am} members. Republicans: {nrg} of the {nr} named, {arg} of all {ar}.')
    tvmax = max(D(r['tv_invoiced_usd']) for r in mem)
    FS, LP = 70, 80
    # column widths from the widest content (two lines a row: name / (party, seat); the ad / subject; ... ; gifts / names)
    def cell(r):
        subj = '; '.join(SHORT_SUBJ.get(s, s) for s in r['subjects_by_keyword'].split('; '))
        g = D(r['gifts_from_people_who_name_anthropic_as_employer_usd']); nm = int(r['givers_by_name'])
        return dict(name=r['member'], ps=f'({r["party"]}, {r["seat"]})', ask=SHORT_ASK[r['what_the_ad_asks']], subj=subj,
                    tv='none' if D(r['tv_invoiced_usd']) == 0 else usd(r['tv_invoiced_usd']),
                    ord='none' if D(r['tv_ordered_no_invoice_usd']) == 0 else usd(r['tv_ordered_no_invoice_usd']),
                    gift='none' if g == 0 else usd(g), names='' if g == 0 else f'{nm} name' + ('' if nm == 1 else 's'))
    cells = [cell(r) for r in mem]
    fn = lambda w: font('sans', FS, w)
    wid = dict(rank=max(fn(600).getlength(r['rank_by_tv_invoiced']) for r in mem),
               name=max(max(fn(600).getlength(x['name']), fn(450).getlength(x['ps']) + 46) for x in cells),
               ask=max(max(fn(450).getlength(x['ask']), fn(450).getlength(x['subj'])) for x in cells),
               tv=max(fn(600).getlength(x['tv']) for x in cells + [dict(tv='invoiced')]),
               ord=max(fn(450).getlength(x['ord']) for x in cells + [dict(ord='no invoice')]),
               gift=max(max(fn(600).getlength(x['gift']), fn(450).getlength(x['names'])) for x in cells))
    free = W - 2 * M - sum(wid.values()) - 24
    gapw = free / 5                                 # five shares: the gap between the two TV dollar columns takes two
    if gapw < 30:
        raise SystemExit(f'REFUSED: card 2 columns do not fit at {FS} px (gap {gapw:.0f})')
    X = {}; x = M
    for k in ('rank', 'name', 'ask', 'tv', 'ord', 'gift'):
        X[k] = (x, x + wid[k]); x += wid[k] + (24 if k == 'rank' else 2 * gapw if k == 'tv' else gapw)
    print(f'card 2 column gap {gapw:.0f} px')
    out = []
    halves = [('2', mem[:10], cells[:10], 1), ('3', mem[10:], cells[10:], 11)]
    for cname, part, pcells, first in halves:
        c = Card(cname, 4)
        y = c.head(head, [f1], f'{sub} Members {first} to {first + len(part) - 1} of {nn}.', [f1], hs=104)
        y = c.number(y, f'{wg} of {nn}', [f2, f1], label, [f3, f6, f7, f8, f9, f10, f11], bold=(gs,))
        # column heads, two lines
        H1, H2 = y, y + 84
        c.text('head_member', X['name'][0], H2, 'member', 'sans', FS, 600, C['ink3'])
        c.text('head_ad', X['ask'][0], H1, 'the ad', 'sans', FS, 600, C['ink3'])
        c.text('head_subject', X['ask'][0], H2, 'subject', 'sans', FS, 600, C['ink3'])
        c.text('head_tv1', X['tv'][1], H1, 'TV', 'sans', FS, 600, C['ink3'], right=True)
        c.text('head_tv2', X['tv'][1], H2, 'invoiced', 'sans', FS, 600, C['ink3'], right=True)
        c.text('head_ord1', X['ord'][1], H1, 'ordered,', 'sans', FS, 600, C['ink3'], right=True)
        c.text('head_ord2', X['ord'][1], H2, 'no invoice', 'sans', FS, 600, C['ink3'], right=True)
        c.text('head_gift', X['gift'][1], H2, 'gifts', 'sans', FS, 600, C['ink3'], right=True)
        y = H2 + 100
        c.rect(M, y, W - M, y + 4, C['line']); y += 26
        for r, x_ in zip(part, pcells):
            k = r['member']; rid = re.sub(r'[^a-z]+', '_', k.lower()).strip('_')
            F = lambda col, fmt=ident: (MT, 'member', k, col, fmt)
            c.text(f'{rid}_rank', X['rank'][1], y, r['rank_by_tv_invoiced'], 'sans', FS, 600, C['ink2'], [F('rank_by_tv_invoiced')], right=True)
            c.text(f'{rid}_name', X['name'][0], y, x_['name'], 'sans', FS, 600, C['ink'], [F('member')])
            c.rect(X['name'][0], y + LP + 24, X['name'][0] + 30, y + LP + 54, C['rep'] if r['party'] == 'R' else C['dem'])
            c.text(f'{rid}_party_seat', X['name'][0] + 46, y + LP, x_['ps'], 'sans', FS, 450, C['ink2'], [F('party'), F('seat')])
            c.text(f'{rid}_ad', X['ask'][0], y, x_['ask'], 'sans', FS, 450, C['ink'], [F('what_the_ad_asks', lambda v: SHORT_ASK[v])])
            c.text(f'{rid}_subject', X['ask'][0], y + LP, x_['subj'], 'sans', FS, 450, C['ink2'],
                   [F('subjects_by_keyword', lambda v: '; '.join(SHORT_SUBJ.get(s, s) for s in v.split('; ')))])
            c.text(f'{rid}_tv', X['tv'][1], y, x_['tv'], 'sans', FS, 600, C['ink'], [F('tv_invoiced_usd', lambda v: 'none' if D(v) == 0 else usd(v))], right=True)
            tvw = X['tv'][1] - X['tv'][0]
            c.rect(X['tv'][0], y + LP + 32, X['tv'][1], y + LP + 46, C['line'])
            L = tvw * float(D(r['tv_invoiced_usd']) / tvmax)
            if L > 0:
                c.rect(X['tv'][0], y + LP + 32, X['tv'][0] + max(L, 4), y + LP + 46, C['ink'])
            c.text(f'{rid}_ordered', X['ord'][1], y, x_['ord'], 'sans', FS, 450, C['ink3'] if x_['ord'] == 'none' else C['ink2'],
                   [F('tv_ordered_no_invoice_usd', lambda v: 'none' if D(v) == 0 else usd(v))], right=True)
            c.text(f'{rid}_gifts', X['gift'][1], y, x_['gift'], 'sans', FS, 600, C['ink'],
                   [F('gifts_from_people_who_name_anthropic_as_employer_usd', lambda v: 'none' if D(v) == 0 else usd(v))], right=True)
            if x_['names']:
                c.text(f'{rid}_givers', X['gift'][1], y + LP, x_['names'], 'sans', FS, 450, C['ink2'], [F('givers_by_name')], right=True)
            yy = y + 2 * LP
            note = None
            if k == 'Abraham J. Hamadeh':
                v, fv = fig(MT, 'member', k, 'tv_on_an_affidavit_usd', usd)
                note = (f'TV, not in the invoiced column: {v} on a station’s affidavit of performance', [fv])
            elif k == 'Nikki Budzinski':
                v, fv = fig(MT, 'member', k, 'tv_ad_reported_to_the_fec_usd', usd)
                note = (f'TV, not in the invoiced column: an ad reported to the FEC, {v}', [fv])
            elif k == 'Jim Banks':
                note = ('named on the stations’ label only; the ad is on no file', [])
            if note:
                yy += c.para(f'{rid}_note', X['name'][0], yy, note[0], 'sans', FS, 450, C['ink3'], W - M - X['name'][0], note[1], lh=1.14)
            y = yy + 12
            c.rect(M, y, W - M, y + 3, C['line']); y += 18
        y += 40
        src = (f'TV: station invoices on file by {idx}, gross as billed. Gifts: FEC reports on file by {gby}, '
               f'from this repository’s members table.')
        y = c.foot(y, 'A person’s gift is that person’s own money. No record ties a gift to an ad.', src, [f4, f5])
        c.render(y)
        out.append(c)
    return out


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def main():
    for d in ('cards', 'views'):
        os.makedirs(P(d), exist_ok=True)
    cards = [card1(), *card2()]
    nfig = 0
    for c in cards:
        with open(P('tables', f'elements_card{c.name}.tsv'), 'w', encoding='utf-8', newline='') as f:
            f.write('id\tkind\ttext\tsource\n')
            for e in c.el:
                f.write('\t'.join(norm(str(e[k])).replace('\t', ' ') for k in ('id', 'kind', 'text', 'source')) + '\n')
        # every figure found again in its source table (fresh read)
        for e in c.el:
            for t, kc, k, vc, fmt in e['facts']:
                hit = [r for r in rows(t) if r[kc] == k]
                if len(hit) != 1 or curl(fmt(hit[0][vc])) not in e['text']:
                    raise SystemExit(f'REFUSED: card {c.name} {e["id"]}: {t} {k} {vc} not found in "{e["text"]}"')
                nfig += 1
        # every digit group drawn has a provenance
        for e in c.el:
            if re.search(r'\d', e['text']) and not e['facts'] and e['id'] not in ('kicker_n',):
                raise SystemExit(f'REFUSED: card {c.name} {e["id"]} shows a figure with no source: {e["text"]}')
        if c.H > HMAX or W != 3000:
            raise SystemExit('REFUSED: size')
    print(f'figures re-read from their tables: {nfig}, all found')
    for c in cards:
        p = P('cards', f'card_{c.name}.png')
        with Image.open(p) as im:
            print(f'check card_{c.name}.png: width {im.width} (3000: {im.width == 3000}), height {im.height} (<= 3750: {im.height <= 3750}), '
                  f'sha256 {hashlib.sha256(open(p, "rb").read()).hexdigest()}')


if __name__ == '__main__':
    main()
