"""Draws the two pictures of this entry from the tables of record/ (read at build time), record/strings.tsv (the frame of every drawn
text) and settings.tsv (the switches; --set switch=value changes one for this build only).
Picture A (figure.png): one axis of months, January 2025 to November 2026, and three rows on it, each with its own dollar scale and its
own total, never added to another row: (1) gifts to sitting members from people who list Anthropic as their employer (red) beside the
people who list Google, Microsoft, Goldman Sachs or Amazon (grey, together), from the entry EM11; (2) money the same people put into
super PACs, Anthropic's (red) beside the four's together (grey); with company_pac_row=in, then the companies' own PACs' gifts to the
533 serving members, Anthropic's PAC (red) beside the four PACs together (grey); (3) lobbying expense from each company's own
reports by quarter: Anthropic's red bar spans its quarter's three months, and each of the four is a grey step line, flat across each
quarter. Picture B (figure_b.png): the same months; Anthropic's two announced gifts to Public First Action as outlined bars, the six
filed lines into the super PAC Public First by month as filled bars, on one dollar scale, with the six lines as the filing prints them.
With row4_place=in, Public First is a fourth row of picture A and there is no picture B.
With --measure the page is opened in Chrome through Playwright for Python and its layout tested without writing a picture: every text
inside its box and the page, no two texts overlapping, no text over a bar or a line, no number broken across lines, no text under 20
pixels on the page of 1500 (40 on the picture of 3000), each bar and each line read back from the page at its value on its row's
scale within half a pixel. With --render it makes the same tests and writes the pictures, 3000 by 3000 pixels (a page of 1500 at
scale 2). Writes layout.tsv (and layout_b.tsv) beside them.
Usage: python3 -I -B build/build.py --outdir <dir> [--set switch=value ...] [--measure | --render] [--chrome <path to the browser>]
Writes only new files in --outdir (refuses a file that exists) and removes nothing; --measure and --render also make a folder
browser_home there. Exit codes: 0 done; 1 a test failed; 3 no browser.
"""
import argparse
import os
import re
import struct
import sys
from base64 import b64encode
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
INK, MUTED, RULE, GRID, RED, GREY, PAPER, LINE = '#1b211e', '#5a625e', '#d8d2c4', '#e6e0d4', '#c8321f', '#b4b6b0', '#f7f4ee', '#7d817b'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
W = 1500
SIDE = 36
MIN_PX = 20.0                      # no text under 20 px on the page of 1500 (40 on the picture)
PX0 = 120                          # the plot's left edge (the axis values end at PX0 - 12)
RG = 80                            # space right of the plot, for the line labels of row 3
PX1 = W - SIDE - RG
MONTHS = [f'{y}-{m:02d}' for y in (2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 11)]
QUARTERS = ['2025 Q1', '2025 Q2', '2025 Q3', '2025 Q4', '2026 Q1', '2026 Q2', '2026 Q3']
FOUR = ['google', 'microsoft', 'goldman_sachs', 'amazon']
NAMES = {'google': 'Google', 'microsoft': 'Microsoft', 'goldman_sachs': 'Goldman Sachs', 'amazon': 'Amazon'}
MARKED = ('2026-10', '2026-11')
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MON_DOT = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
NUM = re.compile(r'(?:(?:Jan|Feb|Aug|Sept|Oct|Nov|Dec)\. |(?:March|April|May|June|July) )[0-9]{1,2}|\$?[0-9][0-9,]*(?:\.[0-9]+)?%?(?: million)?')
GREY_W, RED_W, PAIR_GAP = 16, 24, 3


# ---------- the record ----------
def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def half_up(v, q='1'):
    return Decimal(str(v)).quantize(Decimal(q), rounding=ROUND_HALF_UP)


def dollars(v):
    return '$' + f'{int(half_up(v)):,}'


def millions(v):
    return f'${half_up(Decimal(str(v)) / Decimal(1000000), "0.1")} million'


def millions_whole(v):
    """Millions with no decimal where the amount is a whole number of millions ($40 million), else as millions()."""
    d = Decimal(str(v)) / Decimal(1000000)
    return f'${int(d)} million' if d == int(d) else millions(v)


def day_words(d):
    y, m, dd = d.split('-')
    return f'{MON_DOT[int(m) - 1]} {int(dd)}'


def settings(folder, over):
    S = {r['switch']: r['value'] for r in tsv(folder / 'settings.tsv')}
    allowed = {r['switch']: [v.strip() for v in r['allowed_values'].split('|')] for r in tsv(folder / 'settings.tsv')}
    for kv in over or []:
        k, v = kv.split('=', 1)
        if k not in S or v not in allowed[k]:
            sys.exit(f'build: no such setting {kv}')
        S[k] = v
    if S.get('company_pac_row') == 'in' and S.get('row4_place') == 'in':
        sys.exit('build: company_pac_row=in and row4_place=in are not drawn together')
    return S


def record(folder):
    """Every series and every single value the pictures draw, each with the table, row and column it is read from."""
    R = folder / 'record'
    D = {}
    em = [r for r in tsv(R / 'EM11' / 'months.tsv') if r['basis'] == 'drawn']
    for r in em:
        if r['employer'] in ('anthropic', 'the_four_together'):
            D[('r1', r['employer'], r['month'])] = (Decimal(r['net_dollars']), f"record/EM11/months.tsv: basis drawn, employer {r['employer']}, month {r['month']}, net_dollars")
    tot = {r['employer']: r for r in tsv(R / 'EM11' / 'totals.tsv') if r['basis'] == 'drawn'}
    for r in tsv(R / 'panel2_pac_gifts_by_month.tsv'):
        for c in ['anthropic', 'the_four_together'] + FOUR:
            D[('r2', c, r['month'])] = (Decimal(r[c]), f'record/panel2_pac_gifts_by_month.tsv: month {r["month"]}, column {c}')
    for r in tsv(R / 'row5_superpacs_by_month.tsv'):
        for c in ['anthropic', 'the_four_together'] + FOUR:
            D[('s', c, r['month'])] = (Decimal(r[c]), f'record/row5_superpacs_by_month.tsv: month {r["month"]}, column {c}')
    p3 = tsv(R / 'panel3_five_by_quarter.tsv')
    for r in p3:
        for c in ['anthropic'] + FOUR:
            D[('r3', c, r['quarter'])] = (Decimal(r[c]), f'record/panel3_five_by_quarter.tsv: quarter {r["quarter"]}, column {c}')
    r4 = tsv(R / 'row4_public_first.tsv')
    ann = [r for r in r4 if r['kind'].startswith('announced')]
    filed = [r for r in r4 if r['kind'].startswith('filed line')]
    for r in tsv(R / 'row4_public_first_by_month.tsv'):
        D[('b', 'announced', r['month'])] = (Decimal(r['announced_by_anthropic_for_the_nonprofit'] or '0'), f'record/row4_public_first_by_month.tsv: month {r["month"]}, column announced_by_anthropic_for_the_nonprofit')
        D[('b', 'filed', r['month'])] = (Decimal(r['filed_lines_into_the_super_pac_from_people_who_list_anthropic'] or '0'), f'record/row4_public_first_by_month.tsv: month {r["month"]}, column filed_lines_into_the_super_pac_from_people_who_list_anthropic')
    C = {}
    C['r1_total_m'] = millions(tot['anthropic']['net_dollars'])
    C['r1_four_m'] = millions(tot['the_four_together']['net_dollars'])
    C['r1_share_2026'] = str(half_up(tot['anthropic']['share_dated_2026_pct']))
    C['r1_2026_09'] = dollars(D[('r1', 'anthropic', '2026-09')][0])
    C['s_total_m'] = millions(sum(D[('s', 'anthropic', m)][0] for m in MONTHS))
    C['s_total'] = dollars(sum(D[('s', 'anthropic', m)][0] for m in MONTHS))
    C['s_four_m'] = millions(sum(D[('s', 'the_four_together', m)][0] for m in MONTHS))
    C['s_2026_06'] = dollars(D[('s', 'anthropic', '2026-06')][0])
    C['r2_total'] = dollars(sum(D[('r2', 'anthropic', m)][0] for m in MONTHS))
    C['r2_four_m'] = millions(sum(D[('r2', 'the_four_together', m)][0] for m in MONTHS))
    C['r2_2026_09'] = dollars(D[('r2', 'anthropic', '2026-09')][0])
    C['r3_total_m'] = millions(sum(D[('r3', 'anthropic', q)][0] for q in QUARTERS))
    C['r3_q1_2025'] = dollars(D[('r3', 'anthropic', '2025 Q1')][0])
    C['r3_q3_2026_m'] = millions(D[('r3', 'anthropic', '2026 Q3')][0])
    for c in FOUR:
        C[f'r3_{c}_m'] = millions(sum(D[('r3', c, q)][0] for q in QUARTERS))
    C['b_ann_total_m'] = millions_whole(sum(Decimal(r['dollars']) for r in ann))
    for i, r in enumerate(sorted(ann, key=lambda r: r['day']), 1):
        C[f'b_ann_{i}_m'] = millions_whole(r['dollars'])
        C[f'b_ann_{i}_day'] = day_words(r['day'])
    C['b_filed_total'] = dollars(sum(Decimal(r['dollars']) for r in filed))
    C['b_filed_2026_05'] = dollars(D[('b', 'filed', '2026-05')][0])
    C['b_filed_2026_06'] = dollars(D[('b', 'filed', '2026-06')][0])
    for i, r in enumerate(filed):
        C[f'b_line_{i}_name'] = r['from'].split(';')[0].strip()
        y, m, d = r['day'].split('-')
        C[f'b_line_{i}_day'] = f'{MON_DOT[int(m) - 1]} {int(d)}, {y}'
        C[f'b_line_{i}_amount'] = dollars(r['dollars'])
    return D, C


def fill(frame, C):
    return re.sub(r'\{([a-z0-9_.]+)\}', lambda m: C[m.group(1)], frame)


def shown(r, S):
    if not r['shown_when']:
        return True
    k, v = r['shown_when'].split('=')
    return S[k] == v


# ---------- geometry ----------
def slot_w(x0=PX0, x1=PX1):
    return (x1 - x0) / len(MONTHS)


def slot_left(i):
    return PX0 + i * slot_w()


def q_left(q):
    return slot_left(QUARTERS.index(q) * 3)


def q_right(q):
    return slot_left(QUARTERS.index(q) * 3 + 3)


class Row:
    def __init__(self, key, head_y, head_h, plot_y, plot_h, lo, hi, ticks, tick_fmt):
        self.key, self.head_y, self.head_h, self.plot_y, self.plot_h = key, head_y, head_h, plot_y, plot_h
        self.lo, self.hi, self.ticks, self.tick_fmt = lo, hi, ticks, tick_fmt

    def y(self, v):
        return self.plot_y + (self.hi - float(v)) * self.plot_h / (self.hi - self.lo)

    @property
    def base(self):
        return self.y(0)

    @property
    def scale(self):
        return self.plot_h / (self.hi - self.lo)   # page pixels per dollar


def layout(S, picture):
    """The rows of a picture, top to bottom, with their boxes on the page of 1500."""
    def m(v):
        return f'${v / 1e6:g}M' if v else '$0'
    rows = []
    if picture == 'a':
        four = S['row4_place'] == 'in'
        pac = S['company_pac_row'] == 'in'
        y = 150
        keys = ['r1', 'r2'] + (['r2p'] if pac else []) + ['r3'] + (['r4'] if four else [])
        if len(keys) == 3:
            heads = {'r1': 124, 'r2': 100, 'r3': 96}
            belows = {'r1': 40, 'r2': 40, 'r3': 10}
        else:
            heads = {'r1': 118, 'r2': 100, 'r2p': 100, 'r3': 96, 'r4': 112}
            belows = {'r1': 34, 'r2': 34, 'r2p': 34, 'r3': 22, 'r4': 10}
        axis_y = 1306
        free = axis_y - y - sum(heads[k] + belows[k] for k in keys)
        ph = free / len(keys)
        form_a = S['row3_form'] == 'a'
        dom = {'r1': (0, 2600000, (0, 1000000, 2000000)),
               'r2': (0, 2600000, (0, 1000000, 2000000)),
               'r2p': (-28000, 640000, (0, 200000, 400000, 600000)),
               'r3': ((0, 2400000, (0, 1000000, 2000000)) if form_a else (0, 5000000, (0, 1000000, 2000000, 3000000, 4000000, 5000000))),
               'r4': (0, 26000000, (0, 10000000, 20000000))}
        for k in keys:
            lo, hi, t = dom[k]
            fmt = (lambda v: '$0' if not v else (f'${v / 1e6:g}M'))
            rows.append(Row(k, y, heads[k], y + heads[k], ph, lo, hi, t, fmt))
            y += heads[k] + ph + belows[k]
        return rows, axis_y
    rows.append(Row('b', 158, 150, 318, 952, 0, 22500000, (0, 5000000, 10000000, 15000000, 20000000), m))
    return rows, 1270


# ---------- the page ----------
def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def nb(text):
    out, i = [], 0
    for m in NUM.finditer(text):
        out.append(escape(text[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(text[i:]))
    return ''.join(out)


class Page:
    def __init__(self, picture):
        self.picture = picture
        self.texts, self.svg, self.els, self.marks = [], [], [], []

    def text(self, eid, txt, size, kind, cls, box, style='', rests='typed'):
        """box = (left, top, width, max_bottom): the text's own box; the layout test keeps it inside."""
        x, y, w, maxb = box
        self.texts.append(f'<div class="t0 {cls}" data-el="{eid}" data-maxb="{maxb:.2f}" data-l="{x:.2f}" data-r="{x + w:.2f}" '
                          f'style="left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;font-size:{size}px;{style}"><span class="t">{nb(txt)}</span></div>')
        self.els.append({'element_id': eid, 'kind': kind, 'font_px_on_3000': str(size * 2), 'text': txt, 'rests_on': rests})

    def text2(self, eid, txt, first, size1, size2, kind, box, rests):
        """One text drawn in two sizes: its first words (a number) large, the rest under them; the element's text is the whole string."""
        x, y, w, maxb = box
        rest = txt[len(first):].strip()
        self.texts.append(f'<div class="t0 big2" data-el="{eid}" data-maxb="{maxb:.2f}" data-l="{x:.2f}" data-r="{x + w:.2f}" '
                          f'style="left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;font-size:{size2}px"><span class="t"><span class="bn" style="font-size:{size1}px">{nb(first)}</span> '
                          f'<span class="rest">{nb(rest)}</span></span></div>')
        self.els.append({'element_id': eid, 'kind': kind, 'font_px_on_3000': f'{size1 * 2} and {size2 * 2}', 'text': txt, 'rests_on': rests})

    def vtext(self, eid, txt, size, kind, cx, bottom_y, rests):
        h = size * 1.2
        self.texts.append(f'<div class="t0 vert val" data-el="{eid}" data-maxb="{bottom_y + 1:.2f}" data-l="{cx - h:.2f}" data-r="{cx + h:.2f}" '
                          f'style="left:{cx - h / 2:.2f}px;width:{h:.1f}px;bottom:{W - bottom_y:.2f}px;line-height:{h:.1f}px;font-size:{size}px"><span class="t">{nb(txt)}</span></div>')
        self.els.append({'element_id': eid, 'kind': kind, 'font_px_on_3000': str(size * 2), 'text': txt, 'rests_on': rests})

    def rect(self, mid, value, x, y, w, h, kind, fill, stroke='none', sw=0, rests=''):
        self.svg.append(f'<rect data-bar="{mid}" data-value="{value}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"'
                        + (f' stroke="{stroke}" stroke-width="{sw}"' if sw else '') + '/>')
        self.marks.append({'element_id': mid, 'kind': kind, 'value': str(value), 'rests_on': rests,
                           'x': f'{x * 2:.1f}', 'y': f'{y * 2:.1f}', 'w': f'{w * 2:.1f}', 'h': f'{h * 2:.1f}'})

    def seg(self, mid, value, x0, x1, y, rests):
        self.svg.append(f'<line data-seg="{mid}" data-value="{value}" x1="{x0:.2f}" x2="{x1:.2f}" y1="{y:.2f}" y2="{y:.2f}" stroke="{LINE}" stroke-width="4" stroke-linecap="butt"/>')
        self.marks.append({'element_id': mid, 'kind': 'step line, one quarter', 'value': str(value), 'rests_on': rests,
                           'x': f'{x0 * 2:.1f}', 'y': f'{y * 2:.1f}', 'w': f'{(x1 - x0) * 2:.1f}', 'h': '0.0'})


def h_line(P, x0, x1, y, color, width, attr=''):
    P.svg.append(f'<line {attr} x1="{x0:.2f}" x2="{x1:.2f}" y1="{y:.2f}" y2="{y:.2f}" stroke="{color}" stroke-width="{width}"/>')


def v_line(P, x, y0, y1, color, width, attr=''):
    P.svg.append(f'<line {attr} x1="{x:.2f}" x2="{x:.2f}" y1="{y0:.2f}" y2="{y1:.2f}" stroke="{color}" stroke-width="{width}"/>')


def axis_rows(P, row, bottom_extra=0):
    for v in row.ticks:
        h_line(P, PX0, PX1, row.y(v), INK if v == 0 else GRID, 3 if v == 0 else 1.5, f'data-grid="{row.key}.{v}"')
        P.text(f'{row.key}.y.{v}', row.tick_fmt(v), 20, 'axis value', 'tick', (SIDE, row.y(v) - 13, PX0 - 12 - SIDE, row.y(v) + 14), 'text-align:right;line-height:26px')
    top, bot = row.plot_y, row.plot_y + row.plot_h
    for k in range(0, len(MONTHS) + 1, 3):
        x = slot_left(k) if k < len(MONTHS) else PX1
        v_line(P, x, top, bot + bottom_extra, RULE if MONTHS[min(k, len(MONTHS) - 1)] != '2026-01' or k == len(MONTHS) else MUTED, 1.5 if not (k < len(MONTHS) and MONTHS[k] == '2026-01') else 2.5, f'data-qgrid="{row.key}.{k}"')


def pair_bars(P, row, D, tag, red_key, grey_key, alone, values_from):
    sw = slot_w()
    for i, mo in enumerate(MONTHS):
        left = slot_left(i)
        pair = (GREY_W + PAIR_GAP + RED_W) if not alone else RED_W
        gl = left + (sw - pair) / 2
        rl = gl + (GREY_W + PAIR_GAP if not alone else 0)
        todo = [('anthropic', rl, RED_W, RED)] + ([] if alone else [(grey_key, gl, GREY_W, GREY)])
        for who, x_, w_, fill_ in todo:
            v, src = D[(tag, who, mo)]
            y0, y1 = sorted((row.base, row.y(v)))
            P.rect(f'{row.key}.{who}.{mo}', v, x_, y0, w_, y1 - y0, 'bar, one month', fill_, rests=src)


def bracket(P, row, eid, txt, rests, marked=MARKED):
    a, b = slot_left(MONTHS.index(marked[0])) + 3, slot_left(MONTHS.index(marked[-1])) + slot_w() - 3
    my = row.plot_y + row.plot_h + 10
    P.svg.append(f'<path data-mark="{row.key}:{' '.join(marked)}" d="M{a:.2f} {my - 6:.2f} V{my:.2f} H{b:.2f} V{my - 6:.2f}" fill="none" stroke="{MUTED}" stroke-width="2.5"/>')
    P.text(eid, txt, 20, 'note', 'note', (b - 620, my + 2, 620, my + 30), 'text-align:right;line-height:25px', rests)


def head(P, row, big_id, big_txt, big_rest, big_w, items, E):
    """The row's head: its large total at the left, then its title lines and legends, each item (element id, chip) one block."""
    hb = row.head_y + row.head_h
    if ' in ' in big_txt:
        P.text2(big_id, big_txt, big_txt.split(' in ')[0], E[big_id]['size'], 22, E[big_id]['kind'], (SIDE, row.head_y + 2, big_w, hb), big_rest)
    else:
        P.text(big_id, big_txt, E[big_id]['size'], E[big_id]['kind'], 'big', (SIDE, row.head_y + 2, big_w, hb), 'line-height:1.05', big_rest)
    x = SIDE + big_w + 16
    w = W - SIDE - x
    y = row.head_y + 4
    for eid, chip in items:
        e = E[eid]
        lines = e['lines']
        style = f'padding-left:{34 if chip else 0}px;line-height:1.24'
        if chip:
            P.svg.append(chip(x, y + 6))
        P.text(eid, e['text'], e['size'], e['kind'], e['cls'], (x, y, w, hb), style, e['rests'])
        y += lines * e['size'] * 1.24 + 3


def chip_box(color):
    return lambda x, y: f'<rect data-chip="1" x="{x:.2f}" y="{y:.2f}" width="22" height="22" fill="{color}"/>'


def chip_outline(x, y):
    return f'<rect data-chip="1" x="{x + 2:.2f}" y="{y + 2:.2f}" width="18" height="18" fill="none" stroke="{RED}" stroke-width="3.5"/>'


def chip_line(x, y):
    return f'<line data-chip="1" x1="{x:.2f}" x2="{x + 24:.2f}" y1="{y + 11:.2f}" y2="{y + 11:.2f}" stroke="{LINE}" stroke-width="4"/>'


def row_b_bars(P, row, D, compact):
    sw = slot_w()
    bw = 34 if not compact else 30
    for mo in MONTHS:
        cx = slot_left(MONTHS.index(mo)) + sw / 2
        v, src = D.get(('b', 'announced', mo), (Decimal(0), ''))
        if v:
            P.rect(f'{row.key}.announced.{mo}', v, cx - bw / 2 + 2, row.y(v) + 2, bw - 4, row.base - row.y(v) - 4, 'outlined bar: announced, not a filing', PAPER, RED, 4, src)
        v, src = D.get(('b', 'filed', mo), (Decimal(0), ''))
        if v:
            P.rect(f'{row.key}.filed.{mo}', v, cx - bw / 2, row.y(v), bw, row.base - row.y(v), 'filled bar: filed lines', RED, rests=src)


def build_page(folder, S, picture):
    D, C = record(folder)
    strings = [dict(r) for r in tsv(folder / 'record' / 'strings.tsv')]
    E = {}
    for r in strings:
        E[r['element_id']] = {'text': fill(r['frame'], C), 'size': int(r['size_px_on_1500']), 'kind': r['kind'], 'shown': shown(r, S),
                              'rests': '; '.join(['typed in this folder' if r['read_from'].startswith('typed') else r['read_from']]), 'cls': 'ttl', 'lines': 1}
    rows, axis_y = layout(S, picture)
    P = Page(picture)
    form_b = S['row3_form'] == 'b'
    sw = slot_w()
    if picture == 'a':
        four = S['row4_place'] == 'in'
        hid = 'h1' if S['headline'] == 'short' else 'h1.long'
        P.text(hid, E[hid]['text'], E[hid]['size'], 'headline', 'h1', (SIDE, 22, W - 2 * SIDE, 146), '', E[hid]['rests'])
        for row in rows:
            k = row.key
            if k == 'r1':
                E['r1.title']['lines'] = 3 if not four else 3
                E['r1.title']['cls'] = 'ttl'
                for kk in ('r1.key.a', 'r1.key.b'):
                    E[kk]['cls'] = 'key'
                head(P, row, 'r1.big', E['r1.big']['text'], E['r1.big']['rests'], 330, [('r1.title', None)], E)
                # the two legends on one line under the title
                ky = row.head_y + row.head_h - 28
                x = SIDE + 330 + 16
                P.svg.append(chip_box(RED)(x, ky + 2))
                P.text('r1.key.a', E['r1.key.a']['text'], 21, 'legend', 'key', (x, ky, 270, row.head_y + row.head_h), 'padding-left:32px', E['r1.key.a']['rests'])
                x2 = x + 290
                P.svg.append(chip_box(GREY)(x2, ky + 2))
                P.text('r1.key.b', E['r1.key.b']['text'], 21, 'legend', 'key', (x2, ky, W - SIDE - x2, row.head_y + row.head_h), 'padding-left:32px', E['r1.key.b']['rests'])
                axis_rows(P, row)
                pair_bars(P, row, D, 'r1', 'anthropic', 'the_four_together', False, 'r1')
                b = [m for m in P.marks if m['element_id'] == 'r1.anthropic.2026-09'][0]
                bx = float(b['x']) / 2
                ty = float(b['y']) / 2
                P.text('r1.val.2026-09', E['r1.val.2026-09']['text'], 22, 'bar value', 'val', (bx - 8 - GREY_W - PAIR_GAP - 150, ty - 4, 150, ty + 26), 'text-align:right;line-height:26px', E['r1.val.2026-09']['rests'])
                bracket(P, row, 'r1.mark', E['r1.mark']['text'], E['r1.mark']['rests'])
            elif k in ('r2', 'r2p'):
                tag = 's' if k == 'r2' else 'r2'
                vm = '2026-06' if k == 'r2' else '2026-09'
                items = [(f'{k}.key.a', chip_box(RED)), (f'{k}.key.b', chip_box(GREY))]
                E[f'{k}.key.a']['lines'] = 1
                E[f'{k}.key.b']['lines'] = 1 if k == 'r2' else 2
                head(P, row, f'{k}.big', E[f'{k}.big']['text'], E[f'{k}.big']['rests'], 330, items, E)
                axis_rows(P, row)
                pair_bars(P, row, D, tag, 'anthropic', 'the_four_together', False, tag)
                b = [m for m in P.marks if m['element_id'] == f'{k}.anthropic.{vm}'][0]
                if k == 'r2':
                    bx, ty = float(b['x']) / 2, float(b['y']) / 2
                    P.text(f'{k}.val.{vm}', E[f'{k}.val.{vm}']['text'], 22, 'bar value', 'val', (bx - 8 - GREY_W - PAIR_GAP - 150, ty - 4, 150, ty + 26), 'text-align:right;line-height:26px', E[f'{k}.val.{vm}']['rests'])
                else:
                    P.vtext(f'{k}.val.{vm}', E[f'{k}.val.{vm}']['text'], 22, 'bar value', float(b['x']) / 2 + RED_W / 2, float(b['y']) / 2 - 6, E[f'{k}.val.{vm}']['rests'])
                bracket(P, row, f'{k}.mark', E[f'{k}.mark']['text'], E[f'{k}.mark']['rests'], ('2026-11',))
            elif k == 'r3':
                E['r3.title']['lines'] = 2
                items = [('r3.title', None)]
                head(P, row, 'r3.big', E['r3.big']['text'], E['r3.big']['rests'], 330, items, E)
                ky = row.head_y + row.head_h - 28
                x = SIDE + 330 + 16
                P.svg.append(chip_box(RED)(x, ky + 2))
                P.text('r3.key.a', E['r3.key.a']['text'], 21, 'legend', 'key', (x, ky, 380, row.head_y + row.head_h), 'padding-left:32px', E['r3.key.a']['rests'])
                if form_b:
                    x2 = x + 400
                    P.svg.append(chip_line(x2, ky + 2))
                    P.text('r3.key.b', E['r3.key.b']['text'], 21, 'legend', 'key', (x2, ky, 420, row.head_y + row.head_h), 'padding-left:34px', E['r3.key.b']['rests'])
                axis_rows(P, row)
                for q in QUARTERS:
                    v, src = D[('r3', 'anthropic', q)]
                    a, b_ = q_left(q) + 4, q_right(q) - 4
                    P.rect(f'r3.anthropic.{q}', v, a, row.y(v), b_ - a, row.base - row.y(v), 'bar, one quarter (its three months)', RED, rests=src)
                if form_b:
                    ends = []
                    for c in FOUR:
                        prev = None
                        for q in QUARTERS:
                            v, src = D[('r3', c, q)]
                            yy = row.y(v)
                            if prev is not None:
                                v_line(P, q_left(q), prev, yy, LINE, 4, f'data-join="r3.{c}.{q}"')
                            P.seg(f'r3.{c}.{q}', v, q_left(q), q_right(q), yy, src)
                            prev = yy
                        ends.append([prev, c])
                    # labels at the end of each line, pushed apart where two would touch
                    ends.sort()
                    lh = 2 * 21 * 1.15 + 4
                    pos = [e[0] - lh / 2 for e in ends]
                    for i in range(1, len(pos)):
                        pos[i] = max(pos[i], pos[i - 1] + lh)
                    over = pos[-1] + lh - (row.base - 2)
                    if over > 0:
                        pos = [p - over for p in pos]
                        for i in range(len(pos) - 2, -1, -1):
                            pos[i] = min(pos[i], pos[i + 1] - lh)
                    xl = q_right(QUARTERS[-1]) + 16
                    for (ly, c), p in zip(ends, pos):
                        mid = p + lh / 2
                        if abs(mid - ly) > 2:
                            P.svg.append(f'<polyline data-leader="{c}" points="{q_right(QUARTERS[-1]):.2f},{ly:.2f} {xl - 14:.2f},{ly:.2f} {xl - 6:.2f},{mid:.2f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
                        else:
                            h_line(P, q_right(QUARTERS[-1]), xl - 6, ly, LINE, 2, f'data-leader="{c}"')
                        P.text(f'r3.name.{c}', E[f'r3.name.{c}']['text'], 21, 'line label', 'lname', (xl, p, W - SIDE - xl, p + lh / 2 + 2), 'line-height:24px', E[f'r3.name.{c}']['rests'])
                        P.text(f'r3.tot.{c}', E[f'r3.tot.{c}']['text'], 21, 'line label', 'ltot', (xl, p + lh / 2 - 2, W - SIDE - xl, p + lh + 2), 'line-height:24px', E[f'r3.tot.{c}']['rests'])
            elif k == 'r4':
                row_b_head(P, row, E, compact=True)
                axis_rows(P, row)
                row_b_bars(P, row, D, compact=True)
                row_b_labels(P, row, E, D, compact=True)
        months_axis(P, rows[-1], axis_y)
        foot(P, E, ['foot1' if S['company_pac_row'] == 'out' else 'foot1.p', 'foot2'], axis_y + 64)
    else:
        row = rows[0]
        P.text('b.h1', E['b.h1']['text'], E['b.h1']['size'], 'headline', 'h1', (SIDE, 24, W - 2 * SIDE, 152), '', E['b.h1']['rests'])
        row_b_head(P, row, E, compact=False)
        axis_rows(P, row)
        row_b_bars(P, row, D, compact=False)
        row_b_labels(P, row, E, D, compact=False)
        table(P, row, E)
        months_axis(P, row, axis_y)
        foot(P, E, ['b.foot1', 'b.foot2'], axis_y + 64)
    return P, D, C, rows


def row_b_head(P, row, E, compact):
    hb = row.head_y + row.head_h
    half = (W - 2 * SIDE) / 2
    size = 64 if not compact else 46
    for j, (big, cap, chip) in enumerate((('b.big.ann', 'b.cap.ann', chip_outline), ('b.big.filed', 'b.cap.filed', chip_box(RED)))):
        x = SIDE + j * (half + 10)
        P.text(big, E[big]['text'], size, 'large number', 'big' if j == 0 else 'big', (x, row.head_y, half - 20, hb), 'line-height:1.08', E[big]['rests'])
        cy = row.head_y + size * 1.08 + 6
        P.svg.append(chip(x, cy + 3))
        P.text(cap, E[cap]['text'], 22 if not compact else 21, 'caption', 'cap', (x, cy, half - 20, hb), 'padding-left:32px;line-height:1.24', E[cap]['rests'])


def row_b_labels(P, row, E, D, compact):
    sw = slot_w()
    for mo in ('2026-02', '2026-07'):
        cx = slot_left(MONTHS.index(mo)) + sw / 2
        v = D[('b', 'announced', mo)][0]
        top = row.y(v)
        ids = [f'b.ann.{mo}', f'b.ann.{mo}.day', f'b.ann.{mo}.v']
        if not compact:
            lh = 27
            y0 = top - 8 - 3 * lh
            for i, eid in enumerate(ids):
                P.text(eid, E[eid]['text'], 22, 'bar label', 'ann' if i == 0 else 'annv', (cx - 90, y0 + i * lh, 180, y0 + (i + 1) * lh + 1), 'text-align:center;line-height:27px', E[eid]['rests'])
        else:
            lh = 25
            right = mo == '2026-07'
            x = cx + 26 if right else cx - 26 - 240
            for i, eid in enumerate(ids):
                P.text(eid, E[eid]['text'], 20 if i else 20, 'bar label', 'ann' if i == 0 else 'annv', (x, top + i * lh, 240, top + (i + 1) * lh + 1),
                       f'text-align:{"left" if right else "right"};line-height:25px', E[eid]['rests'])
    for mo in ('2026-05', '2026-06'):
        cx = slot_left(MONTHS.index(mo)) + sw / 2
        v = D[('b', 'filed', mo)][0]
        P.vtext(f'b.val.{mo}', E[f'b.val.{mo}']['text'], 22 if not compact else 20, 'bar value', cx, row.y(v) - 6, E[f'b.val.{mo}']['rests'])


def table(P, row, E):
    x0 = PX0 + 14
    x1 = slot_left(12) - 18
    y = row.plot_y + 4
    P.svg.append(f'<rect data-panel="table" x="{x0 - 12:.2f}" y="{y - 6:.2f}" width="{x1 - x0 + 24:.2f}" height="{row.base - 2 - (y - 6):.2f}" fill="{PAPER}"/>')
    P.text('b.tab.title', E['b.tab.title']['text'], E['b.tab.title']['size'], 'table', 'tabt', (x0, y, x1 - x0, y + 3 * 32 + 2), 'line-height:32px', E['b.tab.title']['rests'])
    y += 3 * 32 + 20
    for i in range(6):
        for col, (dx, w, al) in (('name', (0, 300, 'left')), ('day', (304, 200, 'left')), ('amount', (x1 - x0 - 170, 170, 'right'))):
            eid = f'b.tab.{i}.{col}'
            P.text(eid, E[eid]['text'], E[eid]['size'], 'table', 'tab', (x0 + dx, y, w, y + 43), f'text-align:{al};line-height:42px', E[eid]['rests'])
        h_line(P, x0, x1, y + 44, RULE, 1)
        y += 50
    y += 30
    P.text('b.tab.part', E['b.tab.part']['text'], E['b.tab.part']['size'], 'table', 'tab', (x0, y, x1 - x0, y + 4 * 34 + 2), 'line-height:34px', E['b.tab.part']['rests'])


def months_axis(P, row, axis_y):
    sw = slot_w()
    for i, mo in enumerate(MONTHS):
        P.text(f'x.{mo}', MON[int(mo[5:]) - 1], 20, 'month', 'month', (slot_left(i), axis_y + 6, sw, axis_y + 32), 'text-align:center;line-height:25px')
    for yr, a, b in (('2025', 0, 11), ('2026', 12, len(MONTHS) - 1)):
        P.text(f'x.year.{yr}', yr, 24, 'year', 'year', (slot_left(a), axis_y + 32, slot_left(b) + sw - slot_left(a), axis_y + 62), 'text-align:center;line-height:29px')


def foot(P, E, ids, y):
    P.svg.append(f'<line data-rule="foot" x1="{SIDE}" x2="{W - SIDE}" y1="{y:.2f}" y2="{y:.2f}" stroke="{RULE}" stroke-width="2"/>')
    y += 8
    for eid in ids:
        lines = 3 if eid in ('foot1', 'foot1.p', 'b.foot1') else 1
        P.text(eid, E[eid]['text'], 20, 'foot', 'f1' if eid.endswith('1') else 'fx', (SIDE, y, W - 2 * SIDE, W - 14), 'line-height:25px', E[eid]['rests'])
        y += lines * 25 + 1


def page_html(P):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{W}px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.page{{position:relative;width:{W}px;height:{W}px}}
.marks{{position:absolute;left:0;top:0}}
.t0{{position:absolute}}
.nb{{white-space:nowrap}}
.h1{{text-wrap:balance;font-weight:800;line-height:1.14;letter-spacing:-0.4px}}
.big{{font-weight:800;color:{RED};letter-spacing:-1.5px}}
.big2{{color:{RED};line-height:1.05}} .big2 .bn{{display:block;font-weight:800;letter-spacing:-1.5px}} .big2 .rest{{display:block;font-weight:800;padding-top:2px}}
.ttl{{font-weight:700;color:{INK}}} .key{{font-weight:400;color:{INK};white-space:nowrap;line-height:26px}}
.cap{{font-weight:700;color:{INK}}}
.tick{{font-weight:700;color:{MUTED};white-space:nowrap}} .month{{font-weight:700;color:{MUTED};white-space:nowrap}} .year{{font-weight:800;color:{INK}}}
.val{{font-weight:800;color:{INK};white-space:nowrap}} .note{{font-weight:700;color:{MUTED};white-space:nowrap}}
.vert{{writing-mode:vertical-rl;transform:rotate(180deg)}}
.lname{{font-weight:800;color:{INK};white-space:nowrap}} .ltot{{font-weight:400;color:{INK};white-space:nowrap}}
.ann{{font-weight:800;color:{RED};white-space:nowrap}} .annv{{font-weight:700;color:{INK};white-space:nowrap}}
.tabt{{font-weight:800;color:{INK}}} .tab{{font-weight:400;color:{INK}}}
.f1{{color:{MUTED};text-wrap:pretty}} .fx{{color:{MUTED};font-weight:700}}
</style></head><body><div class="page">
<svg class="marks" width="{W}" height="{W}" viewBox="0 0 {W} {W}">{''.join(P.svg)}</svg>{''.join(P.texts)}
</div></body></html>
"""


LAYOUT = """() => {
  const out = [], bad = [];
  const els = [...document.querySelectorAll('[data-el]')];
  const bars = [...document.querySelectorAll('[data-bar]')].map(b => [b, b.getBoundingClientRect()]);
  const segs = [...document.querySelectorAll('[data-seg]')].map(b => [b, b.getBoundingClientRect()]);
  const whole = x => Math.round(x * 100) / 100;
  const boxes = [];
  for (const e of els) {
    const t = e.querySelector('.t');
    const vert = e.classList.contains('vert');
    const rs = [...t.getClientRects()].filter(q => q.width > 0.5);
    const tr = t.getBoundingClientRect();
    const lines = new Set(rs.map(q => Math.floor((vert ? q.left : q.top) + 0.5))).size;
    const fs = parseFloat(getComputedStyle(e).fontSize);
    boxes.push(rs.length ? rs : [tr]);
    out.push([e.dataset.el, fs, whole(tr.left), whole(tr.top), whole(tr.width), whole(tr.height), lines]);
    if (!vert && e.scrollWidth > e.clientWidth + 1) bad.push('wider than its box: ' + e.dataset.el);
    if (tr.right > parseFloat(e.dataset.r) + 1 || tr.left < parseFloat(e.dataset.l) - 1) bad.push('outside its box, left or right: ' + e.dataset.el);
    if (tr.bottom > parseFloat(e.dataset.maxb) + 1) bad.push('below its box: ' + e.dataset.el + ' ' + whole(tr.bottom) + ' > ' + e.dataset.maxb);
    if (tr.right > %W% - %SIDE% + 1 || tr.left < %SIDE% - 1 || tr.top < 10 || tr.bottom > %W% - 10) bad.push('outside the page: ' + e.dataset.el);
    for (const [b, q] of bars) {
      if (q.height < 0.5) continue;
      for (const p of rs) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) { bad.push('a text over a bar: ' + e.dataset.el + ' and ' + b.dataset.bar); break; }
    }
    for (const [b, q] of segs) {
      for (const p of rs) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) { bad.push('a text over a line: ' + e.dataset.el + ' and ' + b.dataset.seg); break; }
    }
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    let hit = false;
    for (const p of boxes[a]) for (const q of boxes[b]) if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit = true;
    if (hit) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    if (rs.length > 1) bad.push('a number broken across lines: ' + s.textContent + ' in ' + s.closest('[data-el]').dataset.el);
  }
  const grid = [...document.querySelectorAll('[data-grid]')].map(q => { const r = q.getBoundingClientRect(); return [q.dataset.grid, r.top + r.height / 2]; });
  const bd = bars.map(([b, q]) => [b.dataset.bar, b.dataset.value, q.left, q.top, q.width, q.height, b.getAttribute('stroke-width') || '0']);
  const sd = segs.map(([b, q]) => [b.dataset.seg, b.dataset.value, q.left, q.top + q.height / 2, q.width]);
  return [out, bad, grid, bd, sd];
}""".replace('%W%', str(W)).replace('%SIDE%', str(SIDE))


def layout_faults(rows_px, bad, grid, bars, segs, rows, P):
    R = {r[0]: r for r in rows_px}
    byrow = {r.key: r for r in rows}
    maxl = {'h1': 3, 'h1.long': 3, 'r2p.key.b': 2, 'foot1.p': 3, 'b.tab.part': 4, 'b.h1': 3, 'r1.title': 3, 'r3.title': 2, 'r2.key.b': 1, 'r2.key.a': 1, 'r2p.key.a': 1, 'foot1': 3, 'b.foot1': 3, 'b.tab.title': 3,
            'b.cap.ann': 2, 'b.cap.filed': 2}
    for el, r in R.items():
        n = maxl.get(el, 1 if not el.startswith('r3.big') else 2)
        if r[6] > n:
            bad.append(f'{el} has {r[6]} lines, more than {n}')
        if r[1] < MIN_PX - 1e-9:
            bad.append(f'{el} is {r[1]} px on the page of 1500, under {MIN_PX}')
    g = dict(grid)
    for row in rows:
        for v in row.ticks:
            if abs(g.get(f'{row.key}.{v}', -99) - row.y(v)) > 0.5:
                bad.append(f'the axis line {row.key}.{v} is not at its height')
            tr = R[f'{row.key}.y.{v}']
            if abs(tr[3] + tr[5] / 2 - row.y(v)) > 4:
                bad.append(f'the axis value {row.key}.{v} is not beside its line')
    for bid, value, left, top, w, h, sw in bars:
        row = byrow[bid.split('.')[0]]
        v = float(value)
        stroke = float(sw)
        if stroke:   # an outlined bar: the rect is drawn 2 px inside its value, so that the outer edge of its stroke of 4 is at the value and at 0
            if abs(top - (row.y(v) + 2)) > 0.5 or abs(top + h - (row.base - 2)) > 0.5:
                bad.append(f'the outlined bar {bid} does not stand at {value}')
            continue
        lo_edge, hi_edge = (row.base, row.y(v)) if v >= 0 else (row.y(v), row.base)
        if abs((top + h) - max(lo_edge, hi_edge)) > 0.5 or abs(top - min(lo_edge, hi_edge)) > 0.5:
            bad.append(f'the bar {bid} is not drawn from 0 to {value} on its scale')
        if '.anthropic.' in bid and bid.split('.')[2].count(' ') == 1:
            q = bid.split('.')[2]
            if not (q_left(q) <= left <= slot_left(QUARTERS.index(q) * 3 + 1) and slot_left(QUARTERS.index(q) * 3 + 2) <= left + w <= q_right(q)):
                bad.append(f'the quarter bar {bid} does not span its three months')
    for sid, value, left, ymid, w in segs:
        row = byrow[sid.split('.')[0]]
        q = sid.split('.')[2]
        if abs(ymid - row.y(float(value))) > 0.5:
            bad.append(f'the line {sid} does not stand at {value}')
        if abs(left - q_left(q)) > 0.5 or abs(left + w - q_right(q)) > 0.5:
            bad.append(f'the line {sid} is not flat across its quarter')
    return bad


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data[16:24])


def browser(chrome):
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        print(NO_BROWSER + ' (Playwright for Python is not installed)')
        sys.exit(3)
    if chrome and not (os.path.isfile(chrome) and os.access(chrome, os.X_OK)):
        print(NO_BROWSER + f' ({chrome} is not there)')
        sys.exit(3)


def open_page(pw, chrome, home):
    kw = {'args': ['--headless=new', '--disable-crash-reporter'],
          'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if chrome:
        kw['executable_path'] = chrome
    try:
        return pw.chromium.launch(**kw)
    except Exception as e:
        print(NO_BROWSER + f' ({type(e).__name__})')
        sys.exit(3)


def measure(b, doc, render):
    pg = b.new_page(viewport={'width': W, 'height': W}, device_scale_factor=2, offline=True)
    pg.set_content(doc)
    ok = pg.evaluate("""async () => { const ws=[400,700,800];
      await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Card Inter"'))); await document.fonts.ready;
      return ws.every(w=>document.fonts.check(w+' 24px "Card Inter"')); }""")
    if not ok:
        print('build: the fonts of build/fonts/ were not applied')
        sys.exit(1)
    res = pg.evaluate(LAYOUT)
    png = pg.screenshot(animations='disabled') if render else None
    pg.close()
    return res, png


def elements_table(P):
    head = 'element_id\tkind\tfont_px_on_3000\ttext\tvalue\trests_on\tx_on_3000\ty_on_3000\tw_on_3000\th_on_3000'
    out = [head]
    for e in P.els:
        out.append('\t'.join((e['element_id'], e['kind'], e['font_px_on_3000'], e['text'], '', e['rests_on'], '', '', '', '')))
    for m in P.marks:
        out.append('\t'.join((m['element_id'], m['kind'], '', '', m['value'], m['rests_on'], m['x'], m['y'], m['w'], m['h'])))
    return '\n'.join(out) + '\n'


def make(folder, S):
    """The pages: [(picture, file stem, html, elements table, Page, rows)]."""
    out = []
    pics = ['a'] + (['b'] if S['row4_place'] == 'apart' else [])
    for p in pics:
        P, D, C, rows = build_page(folder, S, p)
        stem = 'figure' if p == 'a' else 'figure_b'
        el = 'elements.tsv' if p == 'a' else 'elements_b.tsv'
        out.append((p, stem, el, page_html(P), elements_table(P), P, rows))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    S = settings(FOLDER, a.set)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    pages = make(FOLDER, S)
    made = []
    for p, stem, el, *_ in pages:
        made += [out / f'{stem}.html', out / el] + ([out / f'layout{"" if p == "a" else "_b"}.tsv'] if a.measure or a.render else []) \
            + ([out / f'{stem}.png'] if a.render else [])
    for f in made:
        if f.exists():
            sys.exit(f'refused: {f.name} exists')
    if a.measure or a.render:
        browser(a.chrome)
    for p, stem, el, doc, table_, P, rows in pages:
        (out / f'{stem}.html').write_text(doc, encoding='utf-8')
        with open(out / el, 'x', encoding='utf-8') as f:
            f.write(table_)
    line = 'build: settings ' + ', '.join(f'{k}={v}' for k, v in S.items()) + '; wrote ' + ', '.join(f'{stem}.html ({len(P.els)} texts, {len(P.marks)} marks)' for _, stem, _, _, _, P, _ in pages)
    if not (a.measure or a.render):
        print(line)
        return
    from playwright.sync_api import sync_playwright
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    faults = []
    pngs = {}
    with sync_playwright() as pw:
        b = open_page(pw, a.chrome, home)
        version = b.version
        for p, stem, el, doc, table_, P, rows in pages:
            (rows_px, bad, grid, bars, segs), png = measure(b, doc, a.render)
            bad = layout_faults(rows_px, bad, grid, bars, segs, rows, P)
            faults += [f'{stem}: {x}' for x in bad]
            with open(out / f'layout{"" if p == "a" else "_b"}.tsv', 'x', encoding='utf-8') as f:
                f.write('element\tfont_px_on_1500\tfont_px_on_3000\tfont_px_at_430\tleft\ttop\twidth\theight\tlines\n')
                for r in rows_px:
                    f.write('\t'.join(str(v) for v in [r[0], r[1], f'{r[1] * 2:g}', f'{r[1] * 430 / W:.2f}'] + r[2:7]) + '\n')
            pngs[stem] = png
            small = min(r[1] for r in rows_px)
            line += f'; {stem}: {len(rows_px)} texts measured (smallest {small:g} px of 1500), {len(bars)} bars and {len(segs)} line parts read back'
        b.close()
    line += f'; browser {version}; {len(faults)} faults'
    if faults:
        print(line)
        for v in faults:
            print('  LAYOUT', v)
        print('build: FAIL')
        sys.exit(1)
    if a.render:
        for stem, png in pngs.items():
            w, h = png_size(png)
            if (w, h) != (3000, 3000):
                print(f'build: {stem}.png is {w}x{h}, not 3000x3000')
                sys.exit(1)
            with open(out / f'{stem}.png', 'xb') as f:
                f.write(png)
        line += '; pictures ' + ', '.join(f'{s}.png 3000x3000' for s in pngs)
    print(line)
    print('build: PASS')


if __name__ == '__main__':
    main()
