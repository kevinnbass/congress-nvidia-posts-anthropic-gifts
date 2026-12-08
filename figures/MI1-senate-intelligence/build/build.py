#!/usr/bin/env python3
"""Senate Intelligence named grid: draws figure.png (3000 wide) from record.tsv, with Pillow.

Form: every seat a tile, in the page's order (name, party-state, the figure), with a bar per tile on one scale, the ex officio
seats drawn apart. Reads record.tsv and the seat table in record/ (for each seat's side); fonts from build/fonts.
Writes figure.png, elements.tsv (every drawn text with its record ids) and render_log.tsv (text positions and lines, tile fills,
each bar's length on the dollar scale as len=; a bar shorter than 16 pixels on that scale is drawn as a round mark 17 pixels
across) into the folder given with
--out, whose record.tsv it reads; it refuses a file that is already there. Removes nothing.
Run from the figure's folder: python3 -I -B build/build.py --out <folder>
"""
import csv, re, sys
from decimal import Decimal as D
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FIG = HERE.parent
if '--out' not in sys.argv:
    sys.exit('give --out <folder>: the folder to write into (it must exist; files already in it are not overwritten)')
OUT = Path(sys.argv[sys.argv.index('--out') + 1])
with open(OUT / 'record.tsv', newline='', encoding='utf-8') as fh:
    REC = {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}


def P(i):
    r = REC[i]
    if r['kind'] == 'template':
        return re.sub(r'\{(\w+)\}', lambda m: P(m.group(1)), r['value'])
    return r['printed']


def refs(i):
    r = REC[i]
    return ';'.join([i] + (re.findall(r'\{(\w+)\}', r['value']) if r['kind'] == 'template' else []))


FD = str(HERE / 'fonts') + '/'
_fc = {}


def F(name, size):
    if (name, size) not in _fc:
        p = {'reg': FD + 'Inter-Regular.otf', 'med': FD + 'Inter-Medium.otf', 'semi': FD + 'Inter-SemiBold.otf', 'bold': FD + 'Inter-Bold.otf',
             'serif': FD + 'NotoSerif-Bold.ttf'}[name]
        _fc[(name, size)] = ImageFont.truetype(p, size)
    return _fc[(name, size)]


PAPER = '#FAF9F5'; INK = '#141413'; GRAY = '#4A4843'; MUTED = '#77736A'; RULE = '#E1DCD0'
ACC = '#C96442'; ACC_DK = '#9A3E20'; FILL = '#F8ECE6'; FILL_BD = '#E9C9BB'; APART_BG = '#EFECE5'; APART_BAR = '#8E897E'
W = 3000; M = 130; COLS = 4; GAP = 36
TW = (W - 2 * M - (COLS - 1) * GAP) // COLS
PAD = 30
BAR_W = TW - 2 * PAD

img = Image.new('RGB', (W, 9000), PAPER)
d = ImageDraw.Draw(img)
elements, renders = [], []
MAXUSD = max(D(REC[k]['value']) for k in REC if re.fullmatch(r'S\d\d\.usd', k))


def pos(v):
    """A logged position: whole pixels as they are, a fraction to one decimal place."""
    return v if isinstance(v, int) else round(v, 1)


def el(eid, kind, text, rec):
    assert all(e[0] != eid for e in elements), eid
    elements.append([eid, kind, text, rec])


def text(eid, xy, s, font, fill=INK, kind=None, rec=None):
    d.text(xy, s, font=font, fill=fill)
    renders.append([eid, 'text', s, int(xy[0]), int(xy[1]), ''])
    if kind:
        el(eid, kind, s, rec or eid)
    return d.textbbox(xy, s, font=font)


def wrap(s, font, width):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(eid, x, y, s, font, width, fill=INK, lh=1.3, kind='text', rec=None):
    """Draws a wrapped paragraph; the element is the whole string (lines logged in render_log)."""
    lines = wrap(s, font, width)
    size = font.size
    for k, ln in enumerate(lines):
        d.text((x, y + k * size * lh), ln, font=font, fill=fill)
        renders.append([eid, 'line', ln, int(x), int(y + k * size * lh), f'line {k + 1} of {len(lines)}'])
    el(eid, kind, s, rec or refs(eid) if (rec is None and eid in REC) else (rec or eid))
    return y + len(lines) * size * lh


def dashed_rect(box, color, dash=18, gapp=12, width=3):
    x0, y0, x1, y1 = box
    for (a, b, horiz, c) in ((x0, x1, True, y0), (x0, x1, True, y1), (y0, y1, False, x0), (y0, y1, False, x1)):
        p = a
        while p < b:
            q = min(p + dash, b)
            d.line([(p, c), (q, c)] if horiz else [(c, p), (c, q)], fill=color, width=width)
            p = q + gapp


TH = 372


def tile(sid, x, y, apart=False):
    name, party, title, usd = P(sid + '.name'), P(sid + '.party'), P(sid + '.title'), D(REC[sid + '.usd']['value'])
    seat = str(int(sid[1:]))
    gift = usd > 0
    box = (x, y, x + TW, y + TH)
    if apart:
        d.rounded_rectangle(box, radius=16, fill=APART_BG, outline='#D9D4C7', width=3)
        kind = 'apart'
    elif gift:
        d.rounded_rectangle(box, radius=16, fill=FILL, outline=FILL_BD, width=3)
        kind = 'gift'
    else:
        d.rounded_rectangle(box, radius=16, fill='#FFFFFF')
        dashed_rect((x + 2, y + 2, x + TW - 2, y + TH - 2), '#A9A396')
        kind = 'none'
    renders.append([sid, 'tile', kind, pos(x), pos(y), f'{TW}x{TH}'])
    tx, ty = x + PAD, y + 22
    text(sid + '.seat', (tx, ty), f'{seat} · {party}', F('semi', 34), MUTED, 'seat', f'{sid}.party')
    given, _, sur = name.rpartition(' ')
    text(sid + '.given', (tx, ty + 46), given, F('med', 40), GRAY if not apart else MUTED, 'name', f'{sid}.name')
    nb = text(sid + '.sur', (tx, ty + 92), sur, F('bold', 58), INK if not apart else GRAY, 'name', f'{sid}.name')
    assert nb[2] <= x + TW - PAD, f'name spills: {sid}'
    if title:
        text(sid + '.title', (tx, ty + 162), title.upper(), F('bold', 30), ACC_DK, 'title', f'{sid}.title')
    amt = f'${usd:,.0f}'
    assert amt == P(sid + '.usd'), (amt, P(sid + '.usd'))
    text(sid + '.usd', (tx, y + TH - 112), amt, F('bold', 54), (INK if gift else MUTED) if not apart else GRAY, 'amount', f'{sid}.usd')
    # bar on one scale
    by = y + TH - 40
    d.rounded_rectangle((tx, by, tx + BAR_W, by + 16), radius=8, fill='#ECE7DC')
    L = int(round(float(usd / MAXUSD) * BAR_W))
    if L > 0:
        d.rounded_rectangle((tx, by, tx + max(L, 16), by + 16), radius=8, fill=APART_BAR if apart else ACC)
    renders.append([sid, 'bar', f'{usd}', pos(tx), pos(by), f'len={L};full={BAR_W};max={MAXUSD}'])
    return kind


def block_head(eid, y, rid):
    text(eid, (M, y), P(rid).upper(), F('bold', 36), MUTED, 'block head', refs(rid))
    d.line([(M, y + 56), (W - M, y + 56)], fill=RULE, width=3)
    return y + 80


def grid(sids, y, apart=False):
    for k, sid in enumerate(sids):
        r, c = divmod(k, COLS)
        tile(sid, M + c * (TW + GAP), y + r * (TH + GAP), apart)
    rows_ = (len(sids) + COLS - 1) // COLS
    return y + rows_ * (TH + GAP) - GAP


seats = sorted({k.split('.')[0] for k in REC if re.fullmatch(r'S\d\d\.name', k)})
side = {}
with open(FIG / 'record' / 'SLIN_senate-intelligence.tsv', encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh, delimiter='\t'):
        side[f"S{int(r['seat_on_the_page']):02d}"] = r['side']

y = 110
HL, HLH = 100, 124
text('kicker', (M, y), P('T_KICKER'), F('bold', 44), ACC_DK, 'kicker', refs('T_KICKER'))
y += 100
for k, ln in enumerate(wrap(P('T_HEADLINE'), F('serif', HL), W - 2 * M)):
    d.text((M, y + k * HLH), ln, font=F('serif', HL), fill=INK)
    renders.append(['headline', 'line', ln, pos(M), pos(y + k * HLH), ''])
nl = len(wrap(P('T_HEADLINE'), F('serif', HL), W - 2 * M))
el('headline', 'headline', P('T_HEADLINE'), refs('T_HEADLINE'))
y += nl * HLH + 30
y = para('sub', M, y, P('T_SUB'), F('reg', 50), W - 2 * M, GRAY, 1.35, 'subtitle', refs('T_SUB')) + 50

# the strip
cw = (W - 2 * M - 2 * 60) // 3
strip = [('strip.a', f"{P('N_GIFT')} of {P('N_COUNT')}", 'N_GIFT;N_COUNT', 'T_TRI_A_D', ACC),
         ('strip.b', f"{P('CH_GIFT')} of {P('CH_N')}", 'CH_GIFT;CH_N', 'T_TRI_B_D', INK),
         ('strip.c', P('USD_TOTAL'), 'USD_TOTAL', 'T_TRI_C_D', ACC)]
for k, (eid, val, rec, lab, col) in enumerate(strip):
    x = M + k * (cw + 60)
    d.rectangle((x, y, x + cw, y + 8), fill=col)
    renders.append([eid, 'rule', col, pos(x), pos(y), f'w={cw}'])
    text(eid + '.v', (x, y + 34), val, F('serif', 120), INK, 'number', rec)
    para(eid + '.d', x, y + 200, P(lab), F('reg', 44), cw, GRAY, 1.3, 'label', refs(lab))
y += 340
text('party.h', (M, y), P('T_PARTY_HEAD'), F('bold', 44), INK, 'label', refs('T_PARTY_HEAD'))
xx = d.textbbox((M, y), P('T_PARTY_HEAD'), font=F('bold', 44))[2] + 24
text('party.v', (xx, y), P('PARTY_SPLIT').replace('; ', '   ·   '), F('reg', 44), INK, 'number', 'PARTY_SPLIT')
y += 72
y = para('king', M, y, P('T_KING_NOTE'), F('reg', 38), W - 2 * M, MUTED, 1.3, 'note', refs('T_KING_NOTE')) + 40

counted = [s for s in seats if REC[s + '.count']['value'] == 'yes']
apart = [s for s in seats if REC[s + '.count']['value'] != 'yes']
y = block_head('side_maj', y, 'T_SIDE_MAJ')
y = grid([s for s in counted if side[s] == 'majority'], y) + 50
y = block_head('side_min', y, 'T_SIDE_MIN')
y = grid([s for s in counted if side[s] == 'minority'], y) + 40
y = para('key', M, y, P('T_KEY'), F('reg', 40), W - 2 * M, GRAY, 1.3, 'legend', refs('T_KEY')) + 20
y = para('top3', M, y, P('T_TOP3'), F('semi', 44), W - 2 * M, INK, 1.3, 'note', refs('T_TOP3')) + 10
y = para('none', M, y, P('T_NONE'), F('semi', 44), W - 2 * M, INK, 1.3, 'names', refs('T_NONE')) + 70

# the ex officio seats, drawn apart
d.line([(M, y), (W - M, y)], fill='#A9A396', width=4)
y += 40
y = block_head('side_apart', y, 'T_SIDE_APART')
must = {REC[s + '.must']['value'] for s in apart}
assert len(must) == 1, must
y = para('apart.must', M, y, P(apart[0] + '.must'), F('reg', 42), W - 2 * M, GRAY, 1.3, 'note (the seat table\'s column what_must_be_said)', ';'.join(s + '.must' for s in apart)) + 20
y = grid(apart, y, apart=True) + 70

# foot
d.line([(M, y), (W - M, y)], fill=RULE, width=3)
y += 40
y = para('foot1', M, y, P('FOOT_1'), F('bold', 42), W - 2 * M, INK, 1.35, 'foot', 'FOOT_1') + 6
y = para('foot2', M, y, P('FOOT_2'), F('bold', 42), W - 2 * M, INK, 1.35, 'foot', 'FOOT_2') + 6
y = para('foot3', M, y, P('FOOT_3'), F('reg', 42), W - 2 * M, GRAY, 1.35, 'foot', 'FOOT_3') + 6
y = para('foot4', M, y, P('FOOT_4'), F('reg', 42), W - 2 * M, GRAY, 1.35, 'foot', 'FOOT_4') + 16
y = para('source', M, y, P('FOOT_SRC'), F('reg', 36), W - 2 * M, MUTED, 1.35, 'source line', 'FOOT_SRC') + 90

H = int(y)
im = img.crop((0, 0, W, H))
with open(OUT / 'figure.png', 'xb') as fh:
    im.save(fh, format='PNG')


def wtsv(p, head, rows_):
    with open(p, 'x', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n')
        wr.writerow(head)
        wr.writerows(rows_)


wtsv(OUT / 'elements.tsv', ['element_id', 'kind', 'text', 'record_ids'], elements)
wtsv(OUT / 'render_log.tsv', ['element_id', 'call', 'text', 'x', 'y', 'extra'], renders)
print(f'figure.png {W}x{H}; elements {len(elements)}; render calls {len(renders)}; max bar ${MAXUSD:,.0f}')
