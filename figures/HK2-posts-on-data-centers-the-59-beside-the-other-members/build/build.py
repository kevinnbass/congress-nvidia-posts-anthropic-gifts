#!/usr/bin/env python3
"""Draws figure.png (3000 by 3000) from record.tsv and build/strings.tsv only, with Pillow and the fonts in build/fonts/ (no
browser). Writes elements.tsv (every string and mark drawn, with the record rows it rests on) and render_log.tsv (what the
draw calls put on the canvas: each text with its box and font size, each bar with its rectangle, length and fill).
Usage: python3 -I -B build/build.py --record FILE --outdir DIR   (refuses files that exist; removes nothing)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the scripts run with -I, which leaves their own folder off the path
from PIL import Image, ImageDraw, ImageFont
from common import ROWS, read_tsv, write_tsv, usdate

HERE = Path(__file__).resolve().parent
a = sys.argv[1:]
if len(a) != 4 or a[0::2] != ['--record', '--outdir']:
    sys.exit('usage: python3 -I -B build/build.py --record FILE --outdir DIR')
REC, OUT = Path(a[1]), Path(a[3])
OUT.mkdir(parents=True, exist_ok=True)
V = {r['id']: r['value'] for r in read_tsv(REC)}
S = {r['key']: r['string'] for r in read_tsv(HERE / 'strings.tsv')}

W = H = 3000
M = 150
PAPER, INK, GRAY, RULE, PANEL = '#FBFAF7', '#161616', '#4D4D4D', '#C9C4BC', '#EFEDE8'
C59, COTH = '#1F4E79', '#8DA8C3'   # the 59, the other members: two blues; no red anywhere
SIZE_HEAD, SIZE_SUB, SIZE_ROW, SIZE_NOTE, SIZE_FOOT = 92, 60, 58, 48, 46
SCALE_MAX = 30   # per cent at the right end of the bars, the same for every row and both groups
FD = str(HERE / 'fonts') + '/'
_fc = {}


def font(kind, size):
    if (kind, size) not in _fc:
        _fc[kind, size] = ImageFont.truetype(FD + {'reg': 'Inter-Regular.otf', 'semi': 'Inter-SemiBold.otf', 'bold': 'Inter-Bold.otf'}[kind], size)
    return _fc[kind, size]


img = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(img)
elements, renders = [], []


def el(eid, kind, text, rests_on, emphasis='-'):
    elements.append({'element_id': eid, 'kind': kind, 'text': text, 'rests_on': rests_on, 'emphasis': emphasis})


def wrap(s, f, width):
    out, cur = [], ''
    for w in s.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + ([cur] if cur else [])


def text(eid, x, y, s, kind, size, width, fill=INK, lh=1.22, draw=True):
    f = font(kind, size)
    lines = wrap(s, f, width)
    step = round(size * lh)
    x1 = x
    for i, ln in enumerate(lines):
        if draw:
            d.text((x, y + i * step), ln, font=f, fill=fill)
        x1 = max(x1, x + d.textlength(ln, font=f))
    y1 = y + len(lines) * step
    if draw:
        renders.append({'element_id': eid, 'kind': 'text', 'text': s, 'x0': x, 'y0': y, 'x1': round(x1), 'y1': y1,
                        'font_size': size, 'fill': fill, 'detail': f'lines={len(lines)}'})
    return y1


def bar(eid, x, y, length, h, fill, share):
    d.rectangle([x, y, x + max(length, 0), y + h], fill=fill) if length > 0 else None
    renders.append({'element_id': eid, 'kind': 'bar', 'text': share, 'x0': x, 'y0': y, 'x1': round(x + length), 'y1': y + h,
                    'font_size': 0, 'fill': fill, 'detail': f'px={length:.3f}'})


n59, noth, nbase = V['N_59'], V['N_OTHER'], V['N_BASE']
TW = W - 2 * M
# 1. the headline, both sides, in one size; the window under it
y = 120
y = text('S.headline', M, y, S['hk2_headline'], 'bold', SIZE_HEAD, TW)
el('S.headline', 'headline', S['hk2_headline'], 'PLS.K59;N_59;PLS.K466;N_OTHER')
y = text('S.window', M, y + 22, 'Own posts on X, Oct. 27 to Dec. 4, 2026.', 'reg', SIZE_SUB, TW, GRAY)
el('S.window', 'sub-head', 'Own posts on X, Oct. 27 to Dec. 4, 2026.', 'FIRST_DAY;LAST_DAY')
# 2. the legend: two groups, the same size
y += 52
LEG = [('S.leg59', f'The {n59} members of Congress for restricting chip exports', C59, 'N_59'),
       ('S.leg466', f'The other {noth} members who posted', COTH, 'N_OTHER')]
for eid, s, col, rid in LEG:
    d.rectangle([M, y + 8, M + 56, y + 8 + 48], fill=col)
    renders.append({'element_id': eid + '.swatch', 'kind': 'swatch', 'text': '-', 'x0': M, 'y0': y + 8, 'x1': M + 56, 'y1': y + 56,
                    'font_size': 0, 'fill': col, 'detail': '-'})
    y = text(eid, M + 84, y, s, 'semi', SIZE_ROW, TW - 84) + 10
    el(eid, 'legend', s, rid, 'colour: the group the entry is about, darker (condition K2: the 59 beside the other members)' if eid == 'S.leg59' else '-')
note = 'Share of each group, on one scale. A member counts in each class the member has a post of.'
y = text('S.rule', M, y + 14, note, 'reg', SIZE_NOTE, TW, GRAY)
el('S.rule', 'note', note, 'N_59;N_OTHER')
# 3. the scale
LX, BX = M, 1240                      # label column, bar start
BW = W - M - 470 - BX                 # bar length for SCALE_MAX per cent; room for the count after it
y += 40
for t in range(0, SCALE_MAX + 1, 10):
    x = BX + BW * t / SCALE_MAX
    s = f'{t}%'
    tw = d.textlength(s, font=font('reg', SIZE_NOTE))
    text(f'S.tick{t}', round(x - tw / 2), y, s, 'reg', SIZE_NOTE, 400, GRAY)
    el(f'S.tick{t}', 'scale', s, 'N_59;N_OTHER')
y += round(SIZE_NOTE * 1.22) + 12
top_rows = y
# 4. one row per class
ROW_GAP = 38
BH = 64
FOOT = [('S.foot1', f"Own posts on X only (no reposts, releases, speeches or votes), Oct. 27 to Dec. 4, 2026; {nbase} of the {V['N_SERVING']} serving members have one or more.", 'N_BASE;N_SERVING;FIRST_DAY;LAST_DAY'),
        ('S.foot2', 'Classes by written rules; not checked by a person. A record of posts shows what was posted, not why.', 'RULES_FROZEN_AT'),
        ('S.foot3', S['hk2_foot3'], 'N_59;TABLES_CUTOFF_EASTERN;TABLES_CUTOFF_UTC;NEWEST_POST_TIME_EASTERN;NEWEST_POST_UTC;NEWEST_BEFORE_CUTOFF_S')]
for _w in (V['TABLES_CUTOFF_EASTERN'].replace(' Eastern', ''), V['NEWEST_POST_TIME_EASTERN'], f"The {V['N_59']}:"):
    if _w not in S['hk2_foot3']:
        sys.exit(f'the fixed foot line does not hold the record\'s {_w}')
if int(V['NEWEST_BEFORE_CUTOFF_S']) <= 0:
    sys.exit('the newest post is not before the cutoff')


def row_height(key, words):
    h = max(text('-', LX, 0, words, 'semi', SIZE_ROW, BX - LX - 40, draw=False), 2 * BH + 18)
    if key == 'P':
        h += 28 + text('-', LX + 30, 0, S['hk2_card_under_the_pause_row'], 'reg', SIZE_NOTE, TW - 60, draw=False) + 26
    return h


foot_h = sum(text('-', M, 0, s, 'reg', SIZE_FOOT, TW, draw=False) + 10 for e, s, r in FOOT)
rows_h = sum(row_height(k, w[0].upper() + w[1:]) for k, c, w in ROWS)
ROW_GAP = (H - 110 - foot_h - 40 - top_rows - rows_h) // len(ROWS)
if not 30 <= ROW_GAP <= 120:
    sys.exit(f'the rows do not fit the page: gap {ROW_GAP}')
y = top_rows
for key, cls, words in ROWS:
    label = words[0].upper() + words[1:]
    h = row_height(key, label)
    if key == 'P':
        d.rectangle([M - 24, y - 18, W - M + 24, y + h + 4], fill=PANEL)
        renders.append({'element_id': 'P.block', 'kind': 'panel', 'text': '-', 'x0': M - 24, 'y0': y - 18, 'x1': W - M + 24, 'y1': y + h + 4,
                        'font_size': 0, 'fill': PANEL, 'detail': 'the pause row and the line under it, one block'})
    text(f'{key}.label', LX, y, label, 'semi', SIZE_ROW, BX - LX - 40)
    el(f'{key}.label', 'row', label, f'{key}.K59;{key}.K466')
    for j, (grp, col, kid, nid) in enumerate([('59', C59, f'{key}.K59', 'N_59'), ('466', COTH, f'{key}.K466', 'N_OTHER')]):
        k, n = int(V[kid]), int(V[nid])
        by = y + 4 + j * (BH + 18)
        d.rectangle([BX, by, BX + BW, by + BH], fill='#F2F0EC')
        L = BW * (k / n) * 100 / SCALE_MAX
        bar(f'{key}.bar{grp}', BX, by, L, BH, col, f'{k}/{n}')
        el(f'{key}.bar{grp}', 'bar', f'{k} of {n}', f'{kid};{nid}', 'colour: the group (legend)' if grp == '59' else '-')
        pid = f'{key}.PCT59' if grp == '59' else f'{key}.PCT466'
        s = f'{k} of {n} ({V[pid]}%)'
        text(f'{key}.n{grp}', round(BX + max(L, 0) + 22), by + (BH - SIZE_ROW) // 2 - 6, s, 'bold', SIZE_ROW, 900)
        el(f'{key}.n{grp}', 'count', s, f'{kid};{nid};{pid}')
    if key == 'P':
        ly = y + 2 * BH + 18 + 28
        text('S.under_pause', LX + 30, ly, S['hk2_card_under_the_pause_row'], 'reg', SIZE_NOTE, TW - 60)
        el('S.under_pause', 'line under the pause row', S['hk2_card_under_the_pause_row'], 'P.K59;LINE_D.PAUSE;LINE_D.national')
    y += h + ROW_GAP
# 5. the foot
d.line([M, y - ROW_GAP // 2, W - M, y - ROW_GAP // 2], fill=RULE, width=3)
y += 10
for eid, s, rid in FOOT:
    y = text(eid, M, y, s, 'reg', SIZE_FOOT, TW, GRAY) + 10
    el(eid, 'foot', s, rid)
if y > H - 60:
    sys.exit(f'the foot runs off the page: {y}')
img.save(OUT / 'figure.png', format='PNG', optimize=False)
write_tsv(OUT / 'elements.tsv', ['element_id', 'kind', 'text', 'rests_on', 'emphasis'], elements)
write_tsv(OUT / 'render_log.tsv', ['element_id', 'kind', 'text', 'x0', 'y0', 'x1', 'y1', 'font_size', 'fill', 'detail'], renders)
print(f'figure: {W} by {H}; {len(elements)} elements; {len(renders)} draw calls logged; row gap {ROW_GAP}; foot ends at {y}')
