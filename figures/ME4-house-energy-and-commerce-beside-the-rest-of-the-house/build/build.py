#!/usr/bin/env python3
"""Draws figure.png (3000 wide) from record.tsv only, with Pillow and the fonts in build/fonts/.
Writes out/elements.tsv (every text and number drawn, with its record id) and out/render_log.tsv (what the draw calls put
on the canvas: each text with its box, each tile with its rectangle and fill, each bar with its pixel length).
Never removes or overwrites anything (refuses existing files).
Usage: python3 -I -B build/build.py [--record PATH] [--outdir DIR]   (defaults: out/record.tsv, out/ in this folder)
The line on the 42 committees is drawn when record.tsv holds the row F.line42."""
import csv, sys
from decimal import Decimal
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent   # this folder
_ARGS = [a for a in sys.argv[1:] if a not in ()]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--record', '--outdir') for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --record FILE and --outdir DIR)')
args = sys.argv[1:]
REC = Path(args[args.index('--record') + 1]) if '--record' in args else ROOT / 'out' / 'record.tsv'
OUT = Path(args[args.index('--outdir') + 1]) if '--outdir' in args else ROOT / 'out'
OUT.mkdir(parents=True, exist_ok=True)

with open(REC, newline='', encoding='utf-8') as fh:
    RR = {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}
R = {k: v['printed'] for k, v in RR.items()}
V = {k: v['value'] for k, v in RR.items()}

FD = str(HERE / 'fonts') + '/'
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        p = {'reg': FD + 'Inter-Regular.otf', 'semi': FD + 'Inter-SemiBold.otf', 'bold': FD + 'Inter-Bold.otf',
             'serif': FD + 'NotoSerif-Bold.ttf'}[name]
        _fc[k] = ImageFont.truetype(p, size)
    return _fc[k]

PAPER = '#FAF8F5'; INK = '#1B1B1B'; GRAY = '#5A5A5A'; LIGHT = '#D9D4CE'; FAINT = '#ECE8E3'
HOUSE = '#C98A00'          # the House's color
TINT = '#F5E6C2'           # a tile with a gift
KICK = '#8A5E00'
W = 3000; M = 120
COLS = 8; GAP = 20
TW = (W - 2 * M - (COLS - 1) * GAP) // COLS
TH = 276
SCALE = Decimal(V['SCALE_MAX'])

elements = []   # element_id, kind, text, record_ids
renders = []    # element_id, kind, text, x0, y0, x1, y1, extra


def el(eid, kind, text, recids):
    elements.append([eid, kind, text, recids])


class Canvas:
    def __init__(self, h):
        self.img = Image.new('RGB', (W, h), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def text(self, eid, xy, s, font, fill=INK, kind='text'):
        self.d.text(xy, s, font=font, fill=fill)
        b = self.d.textbbox(xy, s, font=font)
        renders.append([eid, kind, s, *b, ''])
        return b


def wrap(d, s, font, width):
    words = s.split(' '); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def wrapped(cv, eid, x, y, s, font, width, lh, fill=INK):
    lines = wrap(cv.d, s, font, width)
    x1 = x
    for i, ln in enumerate(lines):
        cv.d.text((x, y + i * lh), ln, font=font, fill=fill)
        x1 = max(x1, x + cv.d.textlength(ln, font=font))
    renders.append([eid, 'text', s, x, y, round(x1), y + len(lines) * lh, f'lines={len(lines)}'])
    return y + len(lines) * lh


def dashed_rect(d, box, color, dash=14, gap=9, width=3):
    x0, y0, x1, y1 = box
    for (a, b, horiz, c) in ((x0, x1, True, y0), (x0, x1, True, y1), (y0, y1, False, x0), (y0, y1, False, x1)):
        p = a
        while p < b:
            q = min(p + dash, b)
            d.line([(p, c), (q, c)] if horiz else [(c, p), (c, q)], fill=color, width=width)
            p = q + gap


def tile(cv, m, x, y):
    d = cv.d
    gift = V[f'{m}.gift'] == 'yes'
    box = [x, y, x + TW, y + TH]
    if gift:
        d.rounded_rectangle(box, radius=10, fill=TINT, outline=HOUSE, width=3)
    else:
        d.rounded_rectangle(box, radius=10, fill='#FFFFFF')
        dashed_rect(d, box, '#A9A396')
    renders.append([f'{m}.tile', 'tile', 'gift' if gift else 'none', *box, ''])
    px = x + 18; inner = TW - 36
    meta = R[f'{m}.ps']
    b = cv.text(f'{m}.ps', (px, y + 14), meta, F('semi', 26), GRAY)
    if f'{m}.place' in R and V['LARGEST_NAME'] != V[f'{m}.name']:
        pf = F('bold', 23); pw = cv.d.textlength(R[f'{m}.place'], font=pf)
        if px + inner - pw < b[2] + 10:
            raise RuntimeError(f'no room for the place mark: {m}')
        cv.text(f'{m}.place', (px + inner - pw, y + 16), R[f'{m}.place'], pf, KICK)
        el(f'{m}.place', 'place mark', R[f'{m}.place'], f'{m}.place')
    el(f'{m}.ps', 'party-state', meta, f'{m}.ps')
    if R[f'{m}.title']:
        t = R[f'{m}.title'].upper()
        cv.text(f'{m}.title', (b[2] + 14, y + 16), t, F('bold', 23), KICK)
        el(f'{m}.title', 'title', t, f'{m}.title')
    nf = F('bold', 35)
    lines = wrap(d, R[f'{m}.name'], nf, inner)
    if len(lines) > 2:
        raise RuntimeError(f'name over two lines: {m}')
    for i, ln in enumerate(lines):
        d.text((px, y + 52 + i * 41), ln, font=nf, fill=INK)
    x1 = max(px + d.textlength(ln, font=nf) for ln in lines)
    renders.append([f'{m}.name', 'text', R[f'{m}.name'], px, y + 52, round(x1), y + 52 + 41 * len(lines), f'lines={len(lines)}'])
    el(f'{m}.name', 'name', R[f'{m}.name'], f'{m}.name')
    if V['LARGEST_NAME'] == V[f'{m}.name']:
        if len(lines) != 1:
            raise RuntimeError('no room for the mark')
        cv.text('F.top_mark', (px, y + 98), R['F.top_mark'], F('bold', 24), KICK)
        el('F.top_mark', 'mark', R['F.top_mark'], 'F.top_mark;LARGEST_NAME;H_RANK1')
    amt = R[f'{m}.usd']
    cv.text(f'{m}.usd', (px, y + 150), amt, F('serif', 52), INK if gift else '#9A958A')
    el(f'{m}.usd', 'amount', amt, f'{m}.usd')
    # bar on one scale
    by = y + TH - 36
    d.rectangle([px, by, px + inner, by + 16], fill=FAINT)
    L = float(Decimal(V[f'{m}.usd']) / SCALE * inner)
    if L > 0:
        d.rectangle([px, by, px + max(L, 3), by + 16], fill=HOUSE)
    renders.append([f'{m}.bar', 'bar', V[f'{m}.usd'], px, by, round(px + L, 3), by + 16, f'px={L:.4f};full={inner}'])
    if V[f'{m}.count'] != 'yes':
        raise RuntimeError(f'{m}: a seat not in the count; this table has none and the layout has no place for one')


def layout(cv):
    d = cv.d
    y = 100
    cv.text('F.kicker', (M, y), R['F.kicker'], F('semi', 40), KICK); el('F.kicker', 'kicker', R['F.kicker'], 'F.kicker')
    y += 78
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 50
    y = wrapped(cv, 'F.headline', M, y, R['F.headline'], F('serif', 104), W - 2 * M, 132); el('F.headline', 'headline', R['F.headline'], 'F.headline;N_GIFT;N_SEATS;O_GIFT;O_MEMBERS')
    y += 24
    y = wrapped(cv, 'F.subtitle', M, y, R['F.subtitle'], F('reg', 46), W - 2 * M, 62, GRAY); el('F.subtitle', 'subtitle', R['F.subtitle'], 'F.subtitle')
    y += 56
    # strip: three numbers
    colw = (W - 2 * M - 2 * 80) // 3
    ybot = y
    for i, (num, cap, col, rec) in enumerate([('F.s1_num', 'F.s1_cap', HOUSE, 'PCT;O_PCT;N_GIFT;N_SEATS;O_GIFT;O_MEMBERS'),
                                              ('F.s2_num', 'F.s2_cap', HOUSE, 'USD_ALL;SHARE_DOLLARS;H_USD;SHARE_MEMBERS'),
                                              ('F.s3_num', 'F.s3_cap', INK, 'LARGEST_USD;LARGEST_NAME;H_RANK1')]):
        x = M + i * (colw + 80)
        d.rectangle([x, y, x + colw, y + 10], fill=col)
        nf = F('serif', 96)
        if ' against ' in R[num]:
            # two shares in one size, the word between them smaller: the committee's in its colour, the rest of the House's in ink
            a_, b_ = R[num].split(' against ')
            wf = F('semi', 40)
            xa = x; d.text((xa, y + 30), a_, font=nf, fill=HOUSE); xa += d.textlength(a_, font=nf) + 22
            d.text((xa, y + 76), 'against', font=wf, fill=GRAY); xa += d.textlength('against', font=wf) + 22
            d.text((xa, y + 30), b_, font=nf, fill=INK); xe = xa + d.textlength(b_, font=nf)
            bb = d.textbbox((x, y + 30), a_, font=nf)
            renders.append([num, 'text', R[num], bb[0], bb[1], round(xe), bb[3], 'pieces=3'])
            if xe > x + colw:
                raise RuntimeError(f'strip number wider than its column: {num}')
        else:
            if cv.d.textlength(R[num], font=nf) > colw:
                raise RuntimeError(f'strip number wider than its column: {num}')
            cv.text(num, (x, y + 30), R[num], nf)
        el(num, 'strip number', R[num], rec)
        yy = wrapped(cv, cap, x, y + 160, R[cap], F('reg', 40), colw, 52, GRAY); el(cap, 'strip caption', R[cap], rec)
        if i == 0:
            # share track: 0 to 100 percent; dot at the committee's share, tick at the rest of the House's
            ty = yy + 40; x0, x1 = x, x + colw - 20
            d.line([(x0, ty), (x1, ty)], fill=LIGHT, width=6)
            hx = x0 + float(Decimal(V['O_GIFT']) / Decimal(V['O_MEMBERS'])) * (x1 - x0)
            cx = x0 + float(Decimal(V['N_GIFT']) / Decimal(V['N_SEATS'])) * (x1 - x0)
            d.line([(hx, ty - 26), (hx, ty + 26)], fill=INK, width=6)
            d.ellipse([cx - 18, ty - 18, cx + 18, ty + 18], fill=HOUSE)
            renders.append(['TRACK.rest_tick', 'mark', f"{V['O_GIFT']}/{V['O_MEMBERS']}", round(hx, 3), ty, round(hx, 3), ty, f'x0={x0};x1={x1}'])
            renders.append(['TRACK.committee_dot', 'mark', f"{V['N_GIFT']}/{V['N_SEATS']}", round(cx, 3), ty, round(cx, 3), ty, f'x0={x0};x1={x1}'])
            lf = F('semi', 30)
            s1 = R['F.track_rest']; w1 = d.textlength(s1, font=lf)
            b1 = cv.text('F.track_rest', (max(x0, hx + 12 - w1), ty + 34), s1, lf, INK); el('F.track_rest', 'track label', s1, 'F.track_rest;O_PCT')
            s2 = R['F.track_comm']
            b2 = cv.text('F.track_comm', (max(cx - 18, b1[2] + 24), ty + 34), s2, lf, KICK); el('F.track_comm', 'track label', s2, 'F.track_comm;PCT')
            if b2[2] > x1 + 20:
                raise RuntimeError('track labels do not fit')
            yy = ty + 80
        ybot = max(ybot, yy)
    y = ybot + 20
    if 'F.line42' in R:
        y = wrapped(cv, 'F.line42', M, y, R['F.line42'], F('semi', 42), W - 2 * M, 56); el('F.line42', 'strip line', R['F.line42'], 'F.line42;ALLC_N;ALLC_MIN_CODE;ALLC_LEAST_OFTEN;ALLC_MIN_P_X42;SHUFFLE_P')
        y += 30
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 40
    # legend
    x = M
    d.rounded_rectangle([x, y + 4, x + 70, y + 48], radius=6, fill=TINT, outline=HOUSE, width=3)
    b = cv.text('F.leg_gift', (x + 88, y + 2), R['F.leg_gift'], F('semi', 40)); el('F.leg_gift', 'legend', R['F.leg_gift'], 'F.leg_gift')
    x = b[2] + 80
    d.rounded_rectangle([x, y + 4, x + 70, y + 48], radius=6, fill='#FFFFFF'); dashed_rect(d, [x, y + 4, x + 70, y + 48], '#A9A396', dash=10, gap=7)
    b = cv.text('F.leg_none', (x + 88, y + 2), R['F.leg_none'], F('semi', 40)); el('F.leg_none', 'legend', R['F.leg_none'], 'F.leg_none')
    y += 70
    y = wrapped(cv, 'F.leg_place', M, y, R['F.leg_place'], F('reg', 36), W - 2 * M, 48, KICK); el('F.leg_place', 'legend', R['F.leg_place'], 'F.leg_place;H_CUT')
    y = wrapped(cv, 'F.leg_bar', M, y, R['F.leg_bar'], F('reg', 36), W - 2 * M, 48, GRAY); el('F.leg_bar', 'legend', R['F.leg_bar'], 'F.leg_bar;SCALE_MAX')
    y += 30
    n = 0
    while f'M{n + 1:02d}.name' in R:
        n += 1
    for side, lab in (('majority', 'F.side_maj'), ('minority', 'F.side_min')):
        ms = [f'M{i:02d}' for i in range(1, n + 1) if V[f'M{i:02d}.side'] == side]
        y += 20
        cv.text(lab, (M, y), R[lab], F('bold', 36), GRAY); el(lab, 'side label', R[lab], lab + (';N_MAJ;N_GIFT_MAJ;USD_MAJ;PARTY_MAJ' if side == 'majority' else ';N_MIN;N_GIFT_MIN;USD_MIN;PARTY_MIN'))
        y += 56
        d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 18
        for k, m in enumerate(ms):
            tile(cv, m, M + (k % COLS) * (TW + GAP), y + (k // COLS) * (TH + GAP))
        y += ((len(ms) + COLS - 1) // COLS) * (TH + GAP) + 10
    y += 20
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 40
    for rid, font in (('F.foot1', F('reg', 38)), ('F.foot_refunds', F('reg', 38)), ('F.foot2', F('semi', 38)), ('F.foot3', F('reg', 38))):
        y = wrapped(cv, rid, M, y, R[rid], font, W - 2 * M, 52); el(rid, 'foot', R[rid], rid + (';REFUND.M001163;REFUND.K000389' if rid == 'F.foot_refunds' else '')); y += 8
    y += 16
    y = wrapped(cv, 'F.source', M, y, R['F.source'], F('reg', 34), W - 2 * M, 46, GRAY); el('F.source', 'source line', R['F.source'], 'F.source')
    return y + 90


def save(img, name):
    with open(OUT / name, 'xb') as fh:
        img.save(fh, format='PNG')


def main():
    probe = Canvas(10)
    h = layout(probe)
    elements.clear(); renders.clear()
    cv = Canvas(int(h))
    layout(cv)
    save(cv.img, 'figure.png')
    for name, hdr, rows in (('elements.tsv', ['element_id', 'kind', 'text', 'record_ids'], elements),
                            ('render_log.tsv', ['element_id', 'kind', 'text', 'x0', 'y0', 'x1', 'y1', 'extra'], renders)):
        with open(OUT / name, 'x', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
    print(f'figure.png {cv.img.width}x{cv.img.height}; elements {len(elements)}; render rows {len(renders)}; tile width {TW}')


if __name__ == '__main__':
    main()
