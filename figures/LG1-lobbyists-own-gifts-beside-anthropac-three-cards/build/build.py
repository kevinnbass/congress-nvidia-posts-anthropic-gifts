"""Draws the three cards from elements.tsv with Pillow and the Inter fonts of build/fonts/: lays out every text and mark at a page of 1500 px
wide, tests that layout, and with --render writes figure_N.png (the page at scale 2: 3000 pixels wide) and figure_N.html (every line of text
and every mark at the same place, absolutely positioned, fonts written in).
Tests, at the size of a picture shown 390 pixels wide: every text at least 9 px; no text outside the margin; no two texts overlapping; no text
over a mark or a leader line; the line of what is counted directly after the title; no break inside a date, a count or a share; every text
read back equal to its row of elements.tsv and no text without a row; every mark drawn once, in its color, at its value on its track; card 1:
both rows on one scale and every label tied to its own tick (the centre of the label's number nearer its own tick than any other tick of the
row by at least 25 px at 3000 wide, or a leader line that starts at the middle third of the label's number, ends on the label's own tick and
touches no other tick); card 2: the segments of a
bar end to end from the track's left edge, each segment's label centred inside its own segment; cards 2 and 3: the second title sentence the
same size as the first; card 3: bars from the track's left edge, each bar's label directly above its own bar. With --render the picture is
read back: every mark's centre pixel has the mark's color.
Round 3: on every card the foot's last line holds at least two words, and the foot stands 24 to 48 px below the lowest text, mark or band
above it (card 3's height is set by its content, so no empty band); a company's name is never parted from its share pair ("Qualcomm's 75%
against 33%").
--plant <name> plants a fault that its test must refuse. Usage: python3 -I -B build/build.py --elements <elements.tsv> --outdir <folder>
[--render] [--figure 1|2|3|all] [--plant <name>] [--ties]   Refuses a file that exists; removes nothing. Exit 0 done; 1 a test failed."""
import argparse
import math
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = 1500
# round 3: card 2 is one foot line taller than in round 2 (the Sources sentence, point D, adds a line to its foot, and the foot keeps its distance
# from the line above); card 3's height is set by its content (point C: no empty band above the foot)
HEIGHT = {'1': 1500, '2': 1690, '3': None}
FOOT_GAP = 32  # card 3: page px between the last band and the foot (card 1 has 31.2)
GAP_MIN, GAP_MAX = 24, 48  # every card: the foot stands this far below the lowest text, mark or band above it
MARGIN = 44
PADX = 56
CW = W - 2 * PADX
SCALE1 = (-10.0, 62.0)
K = 2  # pixels per page px in the picture
PAPER, INK, MUTED, GREY, PINK, ROSE, RED, BAND2, READBG, FOOT = '#f6f3ec', '#1c1d1b', '#4f524a', '#cdc7ba', '#f6dede', '#e58a97', '#c8102e', '#ece8df', '#efebe2', '#33352f'
COL = {'red': RED, 'ink': INK, 'grey': GREY, 'rose': ROSE}
FONTFILE = {400: 'Inter-Regular.otf', 700: 'Inter-Bold.otf', 800: 'Inter-ExtraBold.otf'}
TIE_PX = 25  # at 3000 wide
NOBREAK = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|\$[0-9,]+ or more|[0-9]+ of [0-9]+|[0-9]+ \([0-9]+%\)|[A-Z][A-Za-z]+\x27s (?:largest [0-9]+ recipients )?[0-9]+% against [0-9]+%|[0-9]+% against [0-9]+%|[+-][0-9]+ \([A-Za-z]+\)|second of 16')
NUM = re.compile(r'[+-]?[0-9]+')
_F = {}


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def font(fs, wt):
    k = (fs, wt)
    if k not in _F:
        _F[k] = ImageFont.truetype(str(HERE / 'fonts' / FONTFILE[wt]), round(fs * K), layout_engine=ImageFont.Layout.BASIC)
    return _F[k]


def tw(s, fs, wt):
    return font(fs, wt).getlength(s) / K


def metrics(fs, wt):
    a, d = font(fs, wt).getmetrics()
    return a / K, d / K


def wrap(s, fs, wt, maxw):
    t = NOBREAK.sub(lambda m: m.group(0).replace(' ', '\u00a0'), s)
    lines, cur = [], ''
    for w_ in t.split(' '):
        cand = w_ if not cur else cur + ' ' + w_
        if cur and tw(cand.replace('\u00a0', ' '), fs, wt) > maxw:
            lines.append(cur)
            cur = w_
        else:
            cur = cand
    lines.append(cur)
    return [x.replace('\u00a0', ' ') for x in lines]


class Page:
    def __init__(self, fig):
        self.fig, self.H = fig, HEIGHT[fig] or 0
        self.texts, self.marks, self.leaders, self.rects, self.tracks, self.kmarks = [], [], [], [], [], []

    def text(self, el, s, x, y, maxw, fs, wt, color, lh, nowrap=False):
        ls = [s] if nowrap else wrap(s, fs, wt, maxw)
        a, d = metrics(fs, wt)
        L = []
        for i, ln in enumerate(ls):
            top = y + i * lh * fs
            base = top + (lh * fs - (a + d)) / 2 + a
            L.append({'x0': x, 'x1': x + tw(ln, fs, wt), 'top': top, 'base': base, 'y0': base - a, 'y1': base + d, 'text': ln})
        t = {'el': el, 'fs': fs, 'wt': wt, 'color': color, 'lh': lh, 'lines': L, 'text': s}
        self.texts.append(t)
        return t

    @staticmethod
    def bottom(t):
        return t['lines'][-1]['top'] + t['lh'] * t['fs']

    def mark(self, mid, kind, color, x0, y0, x1, y1, track):
        self.marks.append({'id': mid, 'kind': kind, 'color': color, 'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1, 'track': track})

    def rect(self, x0, y0, x1, y1, color):
        self.rects.append((x0, y0, x1, y1, color))


def load(rows, fig):
    rows = [e for e in rows if e['figure'] == fig]
    return {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}, [e for e in rows if e['kind'] != 'text']


def cv(v):
    c, x = v.split(' ')
    return c, x


def pos1(v):
    lo, hi = SCALE1
    return (float(v) - lo) / (hi - lo) * 100


def head(P, S):
    y = 30
    t = P.text('kicker', S['kicker'], PADX, y, CW, 38, 800, RED, 1.1)
    y = P.bottom(t) + 8
    t = P.text('title', S['title'], PADX, y, CW, 56, 800, INK, 1.06)
    y = P.bottom(t)
    if 'title2' in S:
        t = P.text('title2', S['title2'], PADX, y + 12, CW, 56, 800, INK, 1.06)
        y = P.bottom(t)
    t = P.text('counted', S['counted'], PADX, y + 12, CW, 35, 700, INK, 1.14)
    return P.bottom(t)


def foot_width(s):
    """Round 3 (points A and C): the widest measure at which the foot keeps its fewest lines and its last line holds at least two words and a
    quarter of the measure; failing that, the widest at which the last line holds at least two words."""
    n = len(wrap(s, 35, 400, CW))
    ok = [w for w in range(CW, CW - 400, -2) if len(wrap(s, 35, 400, w)) == n and len(wrap(s, 35, 400, w)[-1].split(' ')) >= 2]
    good = [w for w in ok if tw(wrap(s, 35, 400, w)[-1], 35, 400) >= CW / 4]
    return (good or ok or [CW])[0]


def foot_lines(s):
    return wrap(s, 35, 400, foot_width(s))


def foot(P, S):
    ls = foot_lines(S['foot'])
    y = P.H - 26 - len(ls) * 35 * 1.14
    P.text('foot', S['foot'], PADX, y, foot_width(S['foot']), 35, 400, FOOT, 1.14)


# strip geometry of card 1 (page px from the strip's top)
ST_H, UP_TOP, DN_TOP, LINE_TOP = 196, 0, 156, 93


def page1(S, Km):
    P = Page('1')
    y = head(P, S) + 22
    t = P.text('read', S['read'], PADX + 20, y + 8, CW - 34, 36, 700, INK, 1.14)
    y1 = P.bottom(t) + 8
    P.rect(PADX, y, W - PADX, y1, READBG)
    P.rect(PADX, y, PADX + 6, y1, RED)
    y = y1 + 14
    for r in ('r1', 'r2'):
        y0 = y
        y += 12
        y = P.bottom(P.text(r + '.label', S[r + '.label'], PADX, y, CW, 44, 800, INK, 1.08))
        if r == 'r1':
            y = P.bottom(P.text('r1.sub', S['r1.sub'], PADX, y, CW, 35, 700, MUTED, 1.14))
        else:
            y = P.bottom(P.text('r2.ruled1', S['r2.ruled1'], PADX, y, CW, 35, 700, INK, 1.14))
            y = P.bottom(P.text('r2.ruled2', S['r2.ruled2'], PADX, y, CW, 35, 700, INK, 1.14))
        sy = y + 6
        track = [PADX, sy, CW, ST_H]
        P.tracks.append(('strip', PADX, CW))
        band = len(P.rects)
        P.rect(PADX, sy + LINE_TOP, W - PADX, sy + LINE_TOP + 3, GREY)
        zx = PADX + pos1(0) / 100 * CW
        P.rect(zx - 1, sy + 66, zx + 1, sy + 124, MUTED)
        ticks = [m for m in Km if m['element_id'].startswith(r + '.t')]
        for j, m in enumerate(ticks):
            c, v = cv(m['value'])
            big, hi = c == 'red', j % 2 == 0
            w, h = (10, 34) if big else (8, 30)
            top = (sy + (60 if big else 64)) if hi else sy + 96
            x = PADX + pos1(v) / 100 * CW
            P.mark(m['element_id'], 'tick', COL[c], x - w / 2, top, x + w / 2, top + h, track)
        ri = next(j for j, m in enumerate(ticks) if m['value'].startswith('red'))
        oi = 1 if ri == 0 else 0
        for lab, j, red in ((r + '.lab.a', ri, True), ('r1.lab.next' if r == 'r1' else 'r2.lab.first', oi, False)):
            s = S[lab]
            q = next(m for m in P.marks if m['id'] == ticks[j]['element_id'])
            tx = (q['x0'] + q['x1']) / 2
            n = list(NUM.finditer(s))[-1]
            x0 = tx - tw(s[:n.start()], 38, 800) - tw(n.group(0), 38, 800) / 2
            x0 = min(max(x0, PADX), W - PADX - tw(s, 38, 800))
            up = j % 2 == 0
            t = P.text(lab, s, x0, sy + (UP_TOP if up else DN_TOP), CW, 38, 800, RED if red else INK, 1.0, nowrap=True)
            L = t['lines'][0]
            if up:
                ya, yb = L['base'] + 5, q['y0']
            else:
                ya, yb = q['y1'], L['base'] - 0.73 * 38 - 5
            P.leaders.append({'label': lab, 'tick': q['id'], 'x0': tx - 1, 'x1': tx + 1, 'y0': ya, 'y1': yb, 'color': RED if red else INK, 'up': up})
        y = sy + ST_H + 8
        P.rects.insert(band, (PADX - 20, y0, W - PADX + 20, y, PINK if r == 'r1' else BAND2))
        y += 18
    for x in (0, 20, 40, 60):
        s = S['axis.' + str(x)]
        cx = PADX + pos1(x) / 100 * CW
        P.text('axis.' + str(x), s, cx - tw(s, 35, 400) * (0.8 if x == 60 else 0.5), y + 2, CW, 35, 400, MUTED, 1.21, nowrap=True)
    foot(P, S)
    return P


def page2(S, Km):
    P = Page('2')
    mk = {m['element_id']: m for m in Km}
    y = head(P, S) + 22 + 6
    for k, c in (('both', RED), ('employees', ROSE), ('lobbyists', INK), ('neither', GREY)):
        t = P.text('key.' + k, S['key.' + k], PADX + 48, y, CW - 48, 36, 700, INK, 1.25)
        P.rect(PADX, y + 5.5, PADX + 34, y + 39.5, c)
        y = P.bottom(t)
    y += 10
    for b in ('b87', 'b446'):
        y += 14
        y = P.bottom(P.text(b + '.name', S[b + '.name'], PADX, y, CW, 44, 800, INK, 1.21)) + 8
        track = [PADX, y, CW, 96]
        P.tracks.append(('stack', PADX, CW))
        for j, k in enumerate(('both', 'employees', 'lobbyists', 'neither')):
            c, v = cv(mk[f'{b}.{k}']['value'])
            a, w = (float(t_) for t_ in v.split(':'))
            P.mark(f'{b}.{k}', 'seg', COL[c], PADX + a / 100 * CW, y, PADX + (a + w) / 100 * CW, y + 96, track)
            s = S[f'{b}.{k}.lab']
            mid, lw = a + w / 2, tw(s, 38, 800)
            ax = PADX + (mid if 8 < mid < 92 else a if mid <= 8 else a + w) / 100 * CW
            x0 = ax - lw / 2 if 8 < mid < 92 else ax if mid <= 8 else ax - lw
            P.text(f'{b}.{k}.lab', s, x0, y + 96 + (8 if j % 2 == 0 else 54), CW, 38, 800, INK, 1.0, nowrap=True)
        y += 96 + 96
    y += 18
    t = P.text('note.rule', S['note.rule'], PADX, y, CW, 36, 800, RED, 1.2)
    P.text('note.support', S['note.support'], PADX, P.bottom(t), CW, 36, 700, INK, 1.2)
    foot(P, S)
    return P


def page3(S, Km):
    P = Page('3')
    mk = {m['element_id']: m for m in Km}
    y = head(P, S) + 22
    for p in ('p1', 'p2', 'p3'):
        if p != 'p1':
            y += 10
        y0, band = y, len(P.rects)
        y += 8
        y = P.bottom(P.text(p + '.name', S[p + '.name'], PADX, y, CW, 40, 800, RED if p == 'p1' else INK, 1.21))
        for s_ in ('own', 'oth'):
            c, v = cv(mk[f'{p}.{s_}']['value'])
            col = RED if c == 'red' else INK if s_ == 'own' else MUTED
            t = P.text(f'{p}.{s_}.lab', S[f'{p}.{s_}.lab'], PADX, y + 6, CW, 38, 800 if s_ == 'own' else 700, col, 1.05, nowrap=True)
            y = P.bottom(t) + 4
            track = [PADX, y, CW, 40]
            P.tracks.append(('bar', PADX, CW))
            P.rect(PADX, y, W - PADX, y + 40, 'track:' + (PINK if p == 'p1' else BAND2))
            P.mark(f'{p}.{s_}', 'bar', COL[c], PADX, y, PADX + float(v) / 100 * CW, y + 40, track)
            y += 40
        y += 12
        P.rects.insert(band, (PADX - 20, y0, W - PADX + 20, y, PINK if p == 'p1' else BAND2))
    P.H = math.ceil(y + FOOT_GAP + len(foot_lines(S['foot'])) * 35 * 1.14 + 26)
    foot(P, S)
    return P


def shift_text(P, el, dx=0, dy=0):
    for t in P.texts:
        if t['el'] == el:
            for L in t['lines']:
                for k in ('x0', 'x1'):
                    L[k] += dx
                for k in ('top', 'base', 'y0', 'y1'):
                    L[k] += dy


def tick_x(P, mid):
    q = next(m for m in P.marks if m['id'] == mid)
    return (q['x0'] + q['x1']) / 2


def tick_at(P, row, value, tol):
    return next(m['element_id'] for m in P.kmarks if m['element_id'].startswith(row + '.t') and abs(float(cv(m['value'])[1]) - value) < tol)


def plant(P, name):
    T = {t['el']: t for t in P.texts}
    if name == '1:small':
        T['counted']['fs'] = 24
    elif name == '1:overlap':
        shift_text(P, 'foot', dy=-300)
    elif name == '1:number':
        T['r2.lab.a']['lines'][0]['text'] = 'AnthroPAC +43'
    elif name == '1:place':
        T['r2.ruled1']['lines'][0]['text'] = "Lobbyists' own gifts: AnthroPAC +42, third of 16 behind Pfizer"
    elif name == '1:mark_off':
        q = next(m for m in P.marks if m['id'] == 'r2.t02')
        q['x0'] += 0.04 * CW
        q['x1'] += 0.04 * CW
    elif name == '1:two_scales':
        for q in P.marks:
            if q['id'].startswith('r2.'):
                q['x0'] += 120
                q['x1'] += 120
                q['track'] = [q['track'][0] + 120] + q['track'][1:]
        P.tracks[1] = ('strip', PADX + 120, CW)
    elif name == '1:definition_moved':
        shift_text(P, 'counted', dy=1000)
    elif name == '1:mark_color':
        next(m for m in P.marks if m['id'] == 'r1.t01')['color'] = GREY
    elif name == '1:mark_less':
        P.marks = [m for m in P.marks if m['id'] != 'r1.t09']
    elif name == '1:label_on_other':
        # Pfizer's label moved so that its number stands on JPMorgan's tick; its leader line stays where it was
        own = next(ld['tick'] for ld in P.leaders if ld['label'] == 'r2.lab.first')
        shift_text(P, 'r2.lab.first', dx=tick_x(P, tick_at(P, 'r2', 40.37, 0.01)) - tick_x(P, own))
    elif name == '1:label_on_other_r1':
        # Qualcomm's label moved so that its number stands on Microsoft's tick, without a leader line
        own = next(ld['tick'] for ld in P.leaders if ld['label'] == 'r1.lab.next')
        shift_text(P, 'r1.lab.next', dx=tick_x(P, tick_at(P, 'r1', 21.20, 0.05)) - tick_x(P, own))
        P.leaders = [ld for ld in P.leaders if ld['label'] != 'r1.lab.next']
    elif name == '1:leader_other':
        # Pfizer's leader line drawn to end on JPMorgan's tick
        jpm = tick_at(P, 'r2', 40.37, 0.01)
        q = next(m for m in P.marks if m['id'] == jpm)
        x = tick_x(P, jpm)
        next(ld for ld in P.leaders if ld['label'] == 'r2.lab.first').update(x0=x - 1, x1=x + 1, y1=q['y0'])
    elif name in ('2:title2_small', '3:title2_small'):
        T['title2']['fs'] = 44
    elif name == '2:number':
        T['b87.both.lab']['lines'][0]['text'] = '56 (64%)'
    elif name == '2:seg_off':
        q = next(m for m in P.marks if m['id'] == 'b446.lobbyists')
        q['x0'] += 0.03 * CW
        q['x1'] += 0.03 * CW
    elif name == '2:margin':
        shift_text(P, 'kicker', dx=-60)
    elif name == '2:seg_label_off':
        shift_text(P, 'b87.lobbyists.lab', dx=-0.08 * CW)
    elif name == '3:number':
        T['p2.own.lab']['lines'][0]['text'] = '76%, 21 of 28'
    elif name == '3:bar_len':
        next(m for m in P.marks if m['id'] == 'p3.own')['x1'] += 0.04 * CW
    elif name == '3:bar_scale':
        for q in P.marks:
            if q['id'].startswith('p3.'):
                q['x1'] = q['x0'] + (q['x1'] - q['x0']) * 0.8
                q['track'] = q['track'][:2] + [q['track'][2] * 0.8, q['track'][3]]
        P.tracks[4] = ('bar', PADX, CW * 0.8)
        P.tracks[5] = ('bar', PADX, CW * 0.8)
    elif name == '3:bar_label_off':
        shift_text(P, 'p2.own.lab', dy=150)
    elif name in ('1:foot_one_word', '2:foot_one_word', '3:foot_one_word'):
        # the last word of the foot's next-to-last line moved down, and the last line's words but its last one moved up
        L = T['foot']['lines']
        a, b = L[-2]['text'].split(' '), L[-1]['text'].split(' ')
        L[-2]['text'] = ' '.join(a + b[:-1])
        L[-1]['text'] = b[-1]
        L[-2]['x1'] = L[-2]['x0'] + tw(L[-2]['text'], 35, 400)
        L[-1]['x1'] = L[-1]['x0'] + tw(L[-1]['text'], 35, 400)
    elif name == '3:title_break':
        # card 3's second title sentence broken after "Qualcomm's", as in round 2
        L = T['title2']['lines']
        i = next(i for i, x in enumerate(L) if x['text'].startswith("Qualcomm's "))
        L[i - 1]['text'] += " Qualcomm's"
        L[i]['text'] = L[i]['text'][len("Qualcomm's "):]
    elif name == '3:foot_gap':
        # the empty band of round 2: the card 130 px taller and the foot at its bottom
        P.H += 130
        shift_text(P, 'foot', dy=130)


PLANTS = ['1:small', '1:overlap', '1:number', '1:place', '1:mark_off', '1:two_scales', '1:definition_moved', '1:mark_color', '1:mark_less',
          '1:label_on_other', '1:label_on_other_r1', '1:leader_other', '2:title2_small', '2:number', '2:seg_off', '2:margin', '2:seg_label_off',
          '3:title2_small', '3:number', '3:bar_len', '3:bar_scale', '3:bar_label_off',
          '1:foot_one_word', '2:foot_one_word', '3:foot_one_word', '3:title_break', '3:foot_gap']
ROUND3_PLANTS = {'1:foot_one_word': 'foot: its last line holds one word', '2:foot_one_word': 'foot: its last line holds one word',
                 '3:foot_one_word': 'foot: its last line holds one word', '3:title_break': 'break inside', '3:foot_gap': 'foot: '}
TIE_PLANTS = ['1:label_on_other', '1:label_on_other_r1', '1:leader_other']
FLOOR = 9
LINES = {'kicker': 1, 'title': 4, 'title2': 4, 'counted': 3, 'foot': 6, 'read': 2, 'note.rule': 1, 'note.support': 2}
LABEL_OWN = ('r1.lab.a', 'r1.lab.next', 'r2.lab.a', 'r2.lab.first')


def hit(a, b, tol=0.0):
    return min(a['x1'], b['x1']) - max(a['x0'], b['x0']) > tol and min(a['y1'], b['y1']) - max(a['y0'], b['y0']) > tol


def ties(P):
    """Card 1: every label tied to its own tick. Returns (faults, report lines)."""
    F, rep = [], []
    for lab in LABEL_OWN:
        r = lab[:2]
        ticks = [m for m in P.marks if m['id'].startswith(r + '.t')]
        kt = [m for m in P.kmarks if m['element_id'].startswith(r + '.t')]
        ri = next(j for j, m in enumerate(kt) if m['value'].startswith('red'))
        own = kt[ri]['element_id'] if lab.endswith('.a') else kt[1 if ri == 0 else 0]['element_id']
        t = next(t for t in P.texts if t['el'] == lab)
        L = t['lines'][0]
        n = list(NUM.finditer(L['text']))[-1]
        nx0 = L['x0'] + tw(L['text'][:n.start()], t['fs'], t['wt'])
        nx1 = nx0 + tw(n.group(0), t['fs'], t['wt'])
        cx = (nx0 + nx1) / 2
        q = next((m for m in ticks if m['id'] == own), None)
        if q is None:
            F.append(f'tie {lab}: its own tick {own} is not drawn')
            continue
        ox = (q['x0'] + q['x1']) / 2
        d_other, near = min((abs(cx - (m['x0'] + m['x1']) / 2), m['id']) for m in ticks if m['id'] != own)
        margin = (d_other - abs(cx - ox)) * K
        a_ok = margin >= TIE_PX
        b_ok, why = False, 'no leader line'
        for ld in [x for x in P.leaders if x['label'] == lab]:
            lx = (ld['x0'] + ld['x1']) / 2
            cap = L['base'] - 0.73 * t['fs']
            starts = abs(lx - cx) <= (nx1 - nx0) / 6 and ((ld['up'] and 0 <= ld['y0'] - L['base'] <= 10) or (not ld['up'] and 0 <= cap - ld['y1'] <= 10))
            ends = q['x0'] <= lx <= q['x1'] and ((ld['up'] and abs(ld['y1'] - q['y0']) <= 1) or (not ld['up'] and abs(ld['y0'] - q['y1']) <= 1))
            seg = {'x0': ld['x0'], 'x1': ld['x1'], 'y0': min(ld['y0'], ld['y1']), 'y1': max(ld['y0'], ld['y1'])}
            touch = [m['id'] for m in ticks if m['id'] != own and hit(seg, {'x0': m['x0'] - 0.5, 'x1': m['x1'] + 0.5, 'y0': m['y0'] - 0.5, 'y1': m['y1'] + 0.5}, 0)]
            b_ok = starts and ends and not touch
            why = f'leader line starts at the number: {starts}; ends on its own tick: {ends}; touches {touch or "no other tick"}'
        rep.append(f'{lab} (own tick {own}): number centre x {cx * K:.1f} px, own tick {ox * K:.1f} px, nearest other tick {near} {d_other * K:.1f} px away: '
                   f'margin {margin:.1f} px ({"at least" if a_ok else "under"} {TIE_PX}); {why}: {"TIED" if a_ok or b_ok else "NOT TIED"}')
        if not (a_ok or b_ok):
            F.append(f'tie {lab}: not tied to its own tick {own} (margin {margin:.1f} px; {why})')
    return F, rep


def faults_of(P, S, Km):
    F, k390, fig, H = [], 390 / W, P.fig, P.H
    lead = 'title2' if 'title2' in S else 'title'
    T = {t['el']: t for t in P.texts}
    names = [t['el'] for t in sorted(P.texts, key=lambda t: (t['lines'][0]['y0'], t['lines'][0]['x0']))]
    if 'counted' not in names or lead not in names or names.index('counted') != names.index(lead) + 1:
        F.append('the line of what is counted must follow the title directly')
    if 'title2' in S and T['title2']['fs'] != T['title']['fs']:
        F.append(f'title2 {T["title2"]["fs"]} px, title {T["title"]["fs"]} px: not one size')
    for t in P.texts:
        if t['fs'] * k390 + 1e-6 < FLOOR:
            F.append(f'size {t["el"]}: {t["fs"] * k390:.2f} px at 390, under {FLOOR}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > W - MARGIN + 0.5 or L['y0'] < 14 or L['y1'] > H - 14:
                F.append(f'outside {t["el"]}')
    al = [(t['el'], {'x0': L['x0'], 'x1': L['x1'], 'y0': L['y0'] + 0.2 * t['fs'], 'y1': L['y1'] - 0.03 * t['fs']}) for t in P.texts for L in t['lines']]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > 4:
                F.append(f'overlap {a} / {b}')
    for q in P.marks:
        for a, L in al:
            if hit(q, L, 1):
                F.append(f'overlap mark {q["id"]} / {a}')
    for ld in P.leaders:
        seg = {'x0': ld['x0'], 'x1': ld['x1'], 'y0': min(ld['y0'], ld['y1']), 'y1': max(ld['y0'], ld['y1'])}
        for a, L in al:
            if a != ld['label'] and hit(seg, L, 1):
                F.append(f'overlap leader {ld["label"]} / {a}')
    ft = T.get('foot')
    if ft:
        if len(ft['lines'][-1]['text'].split(' ')) < 2:
            F.append(f'foot: its last line holds one word ({ft["lines"][-1]["text"]!r})')
        above = [P.bottom(t) for t in P.texts if t['el'] != 'foot'] + [q['y1'] for q in P.marks] + [r[3] for r in P.rects] + [max(ld['y0'], ld['y1']) for ld in P.leaders]
        gap = ft['lines'][0]['top'] - max(above)
        if not (GAP_MIN <= gap <= GAP_MAX):
            F.append(f'foot: {gap:.1f} px below the lowest text, mark or band above it, not {GAP_MIN} to {GAP_MAX} (an empty band, or no room)')
    for t in P.texts:
        if t['el'] in LINES and len(t['lines']) > LINES[t['el']]:
            F.append(f'lines {t["el"]}: {len(t["lines"])}')
        for m in NOBREAK.finditer(t['text']):
            if not any(m.group(0) in L['text'] for L in t['lines']):
                F.append(f'break inside "{m.group(0)}" ({t["el"]})')
    got = {t['el']: ' '.join(L['text'] for L in t['lines']) for t in P.texts}
    F += [f'read-back {k}: not its row of elements.tsv' for k in sorted(set(S) | set(got)) if S.get(k) != got.get(k)]
    want = {k['element_id']: k for k in Km}
    have = {}
    for q in P.marks:
        have.setdefault(q['id'], []).append(q)
    for k in sorted(set(want) | set(have)):
        if len(have.get(k, [])) != 1 or k not in want:
            F.append(f'marks {k}: drawn {len(have.get(k, []))}, rows {1 if k in want else 0}')
    lo, hi = SCALE1
    for k, qs in have.items():
        if k not in want or len(qs) != 1:
            continue
        q, e = qs[0], want[k]
        col, val = cv(e['value'])
        if q['color'] != COL[col]:
            F.append(f'mark color {k}: {q["color"]} for {col}')
        x0, _, w0, _ = q['track']
        if e['kind'] == 'tick':
            if abs((q['x0'] + q['x1']) / 2 - (x0 + (float(val) - lo) / (hi - lo) * w0)) > 0.3:
                F.append(f'mark {k}: not at {val} on its scale')
        elif e['kind'] == 'seg':
            a, w = (float(t) for t in val.split(':'))
            if abs(q['x0'] - (x0 + a / 100 * w0)) > 0.3 or abs((q['x1'] - q['x0']) - w / 100 * w0) > 0.3:
                F.append(f'segment {k}: not from {a:.2f}% for {w:.2f}%')
        elif e['kind'] == 'bar':
            if abs(q['x0'] - x0) > 0.3 or abs((q['x1'] - q['x0']) - float(val) / 100 * w0) > 0.3:
                F.append(f'bar {k}: not from the left edge to {val}%')
    for kind in sorted(set(x[0] for x in P.tracks)):
        tr = [x for x in P.tracks if x[0] == kind]
        if max(x[2] for x in tr) - min(x[2] for x in tr) > 0.5 or max(x[1] for x in tr) - min(x[1] for x in tr) > 0.5:
            F.append(f'tracks {kind}: not one scale (left edges {sorted(set(round(x[1], 1) for x in tr))}, widths {sorted(set(round(x[2], 1) for x in tr))})')
    if fig == '1':
        F += ties(P)[0]
    if fig == '2':
        for b in ('b87', 'b446'):
            segs = sorted([q for q in P.marks if q['id'].startswith(b + '.')], key=lambda q: q['x0'])
            if segs and (abs(segs[0]['x0'] - segs[0]['track'][0]) > 0.3 or abs(segs[-1]['x1'] - segs[-1]['track'][0] - segs[-1]['track'][2]) > 0.3
                         or any(abs(segs[i]['x1'] - segs[i + 1]['x0']) > 0.3 for i in range(len(segs) - 1))):
                F.append(f'bar {b}: segments not end to end across the track')
        for q in P.marks:
            t = T.get(q['id'] + '.lab')
            if t:
                L = t['lines'][0]
                if not (q['x0'] <= (L['x0'] + L['x1']) / 2 <= q['x1']):
                    F.append(f'tie {q["id"]}.lab: its centre is not inside its own segment')
    if fig == '3':
        for q in P.marks:
            t = T.get(q['id'] + '.lab')
            if t:
                L = t['lines'][-1]
                gap = q['y0'] - L['y1']
                if not (0 <= gap <= 14) or any(m is not q and L['y1'] <= m['y0'] < q['y0'] for m in P.marks):
                    F.append(f'tie {q["id"]}.lab: not directly above its own bar (gap {gap:.1f})')
    return F


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def render(P):
    im = Image.new('RGB', (W * K, P.H * K), rgb(PAPER))
    d = ImageDraw.Draw(im)
    box = lambda x0, y0, x1, y1: [round(x0 * K), round(y0 * K), round(x1 * K) - 1, round(y1 * K) - 1]  # noqa: E731
    for x0, y0, x1, y1, c in P.rects:
        col = tuple(round(v * 0.95) for v in rgb(c[6:])) if c.startswith('track:') else rgb(c)
        d.rectangle(box(x0, y0, x1, y1), fill=col)
    for q in P.marks:
        d.rectangle(box(q['x0'], q['y0'], q['x1'], q['y1']), fill=rgb(q['color']))
    for ld in P.leaders:
        d.rectangle(box(ld['x0'], min(ld['y0'], ld['y1']), ld['x1'], max(ld['y0'], ld['y1'])), fill=rgb(ld['color']))
    for t in P.texts:
        f = font(t['fs'], t['wt'])
        for L in t['lines']:
            d.text((L['x0'] * K, L['base'] * K), L['text'], font=f, fill=rgb(t['color']), anchor='ls')
    return im


def readback(P, im):
    px, bad = im.load(), []
    for q in P.marks:
        x, y = int((q['x0'] + q['x1']) / 2 * K), int((q['y0'] + q['y1']) / 2 * K)
        if px[x, y] != rgb(q['color']):
            bad.append(f'picture: mark {q["id"]} centre pixel {px[x, y]} is not {q["color"]}')
    return bad


def fonts_css():
    out = []
    for w, n in FONTFILE.items():
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def f2(v):
    return f'{v:.2f}'


def html(P):
    o = []
    for x0, y0, x1, y1, c in P.rects:
        col = 'rgba(0,0,0,.05)' if c.startswith('track:') else c
        o.append(f'<i class="a" style="left:{f2(x0)}px;top:{f2(y0)}px;width:{f2(x1 - x0)}px;height:{f2(y1 - y0)}px;background:{col}"></i>')
    for q in P.marks:
        o.append(f'<i class="a" data-mk="{q["id"]}" style="left:{f2(q["x0"])}px;top:{f2(q["y0"])}px;width:{f2(q["x1"] - q["x0"])}px;height:{f2(q["y1"] - q["y0"])}px;background:{q["color"]}"></i>')
    for ld in P.leaders:
        o.append(f'<i class="a" data-leader="{ld["label"]}" data-tick="{ld["tick"]}" style="left:{f2(ld["x0"])}px;top:{f2(min(ld["y0"], ld["y1"]))}px;'
                 f'width:{f2(ld["x1"] - ld["x0"])}px;height:{f2(abs(ld["y1"] - ld["y0"]))}px;background:{ld["color"]}"></i>')
    for t in P.texts:
        h = f2(t['lh'] * t['fs'])
        ls = ''.join(f'<span class="a" style="left:{f2(L["x0"])}px;top:{f2(L["top"])}px;height:{h}px;line-height:{h}px">{escape(L["text"])}</span>' for L in t['lines'])
        o.append(f'<div data-el="{t["el"]}" style="font-size:{t["fs"]}px;font-weight:{t["wt"]};color:{t["color"]}">{ls}</div>')
    css = (f'*{{box-sizing:border-box;margin:0;padding:0}}\nhtml,body{{width:{W}px;height:{P.H}px;background:{PAPER};font-family:"Card Inter";overflow:hidden;position:relative}}\n'
           '.a{position:absolute;display:block;white-space:nowrap;letter-spacing:0}')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts_css()}\n{css}\n</style></head><body>\n'
            '<!-- Every line of text and every mark at the place where the picture draws it (page px; the picture is drawn at scale 2 with Pillow). -->\n'
            + '\n'.join(o) + '\n</body></html>\n')


def build(fig, S, Km, plant_name=''):
    P = {'1': page1, '2': page2, '3': page3}[fig](S, Km)
    P.kmarks = Km
    if plant_name:
        plant(P, plant_name)
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--elements', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--figure', default='all', choices=['1', '2', '3', 'all'])
    ap.add_argument('--plant', default='', choices=[''] + PLANTS)
    ap.add_argument('--ties', action='store_true')
    a = ap.parse_args()
    figs = ['1', '2', '3'] if a.figure == 'all' else [a.figure]
    if a.plant:
        figs = [a.plant.split(':')[0]]
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for f in figs:
        for n in (f'figure_{f}.html', f'figure_{f}.png', f'layout_{f}.tsv'):
            if (out / n).exists():
                sys.exit(f'build: {n} exists')
    rows = tsv(a.elements)
    bad = 0
    for f in figs:
        S, Km = load(rows, f)
        P = build(f, S, Km, a.plant)
        F = faults_of(P, S, Km)
        if f == '1' and a.ties:
            for x in ties(P)[1]:
                print('tie', x)
        (out / f'figure_{f}.html').write_text(html(P), encoding='utf-8')
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / W:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in P.texts]
        (out / f'layout_{f}.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if a.render:
            im = render(P)
            F += readback(P, im)
            im.save(out / (f'faulty_{f}.png' if F else f'figure_{f}.png'))
        for x in F:
            print(f'FAULT {f}:', x)
        small = min(t['fs'] for t in P.texts)
        smallest = sorted({t['el'].split('.')[0] for t in P.texts if t['fs'] == small})
        print(f'build {f}: {"FAIL" if F else "PASS"} ({len(P.texts)} texts read back, {len(P.marks)} marks, {len(P.leaders)} leader lines; at 390 pixels wide the smallest text is '
              f'{small * 390 / W:.2f} px: {", ".join(smallest)}' + (f'; figure_{f}.png written)' if a.render and not F else ')'))
        bad += bool(F)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
