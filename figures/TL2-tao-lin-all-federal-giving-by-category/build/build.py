"""Draws the card from elements.tsv with PIL and the bundled Newsreader and Inter fonts (build/fonts): figure.png (3000 pixels wide, at most
3750 high: a squarish card), figure.html (the same texts and marks at the same places, the fonts written into the page) and layout.tsv (every
drawn line of text: element, size, place, font, colour). The words and numbers are the rows of elements.tsv; this file adds none.
Every colour and type size is in the one table LOOK / TYPE below (the look of the Frontier Ledger's cards); change it there and rebuild.
Top to bottom: the kicker and a hairline; the title; the line under it; the big number with its accent bar and its two-line label; the key's
two lines; one row per category, largest first (name and dollars, the count, a bar on one scale from zero to the largest row), hairlines
between rows; the foot. Bar parts: the accent, the part the earlier card counted; ink, the rest on lines listing Anthropic; the muted tone,
lines matched by name and ZIP code (elements.tsv names the parts red, ink and grey, as the entry has named them from its first version).
Tests on the drawn layout (faults_of): every text at least 70 px (9 px when the picture is shown 390 wide); the lines that make the card true
and dated (the dates, what is not added, how it was made) no smaller than the foot type of the earlier card TL1 (TL1_FOOT_PX); every text
inside the margin; no two texts and no text and mark overlapping; no drawn line wider than its column (nothing cut); the title at most 3
lines; no break inside a run of NOBREAK; every text drawn once and read back equal to its row; no text drawn without a row; every bar part
at its dollars on the one scale (to half a pixel), the parts joined and every bar from the one left edge; the card at most HMAX high; at least
NUM_GAP_MIN px between the line under the title and the big number (and its label) below it.
Tests on the picture itself (bars_in_png, gap_in_png): every bar part measured in the pixels of figure.png at its dollars on the scale (to 2 px);
the blank rows between the ink of the line under the title and the ink of the big number at least NUM_GAP_MIN.
--plant <name> plants a fault for its own test, which must then fail: small, margin, overlap, title_long, cut, nobreak, text, extra, bar5,
tl1foot, tall (the canvas 300 px taller than HMAX allows), crowd (the big number placed as close under the line above it as in the drawing before, about 15 px).
--no-tests draws without testing (the ladder uses it to draw a planted picture for bars_in_png).
Usage: python3 -I -B build/build.py --outdir <new folder> [--plant <name>] [--no-tests]
       python3 -I -B build/build.py --png-test <figure.png>    (bars_in_png on a picture, against elements.tsv and the layout of a fresh draw)
       python3 -I -B build/build.py --gap-test <figure.png>    (gap_in_png on a picture: the blank rows above the big number)
Refuses a folder that exists; removes nothing. Exit 0: drawn and every test passed; 1: a test failed."""
import argparse
import re
import sys
from base64 import b64encode
from decimal import Decimal as D
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
E = HERE.parent

# ---- THE ONE TABLE of colours and type (the look of the Frontier Ledger's cards: its colours, fonts and type sizes, as measured from that website's figures) ----
LOOK = {
    'paper': '#faf9f5',        # the whole card
    'ink': '#141413',          # title, big number, row names and dollars, the ink part of a bar
    'secondary': '#4a4843',    # the line under the title, the key, the count of each row
    'muted': '#77736a',        # the kicker, the sources; the part of a bar on lines matched by name and ZIP code
    'hairline': '#e1dcd0',     # rules between blocks and rows
    'accent': '#c96442',       # the ONE accent: the bar beside the big number, the part of the earlier card
}
TYPE = {   # role: (family, weight, size in px at 3000 wide, line height)
    'kicker': ('inter', 600, 70, 1.2),
    'title': ('newsreader', 650, 96, 1.1),
    'big': ('newsreader', 650, 200, 1.0),
    'label': ('inter', 600, 80, 1.16),
    'sub': ('inter', 400, 72, 1.2),
    'key': ('inter', 400, 72, 1.2),
    'row_name': ('inter', 600, 74, 1.12),
    'row_usd': ('inter', 700, 78, 1.12),
    'count': ('inter', 400, 70, 1.14),
    'foot_bold': ('inter', 600, 70, 1.2),
    'foot': ('inter', 400, 72, 1.2),      # the smallest grey text (the unit, the sources, how it was made): one step over 70
}
BAR = {'red': LOOK['accent'], 'ink': LOOK['ink'], 'grey': LOOK['muted']}   # the bar parts, by the names elements.tsv gives them
KICKER_SPACING = 4          # letter-spacing of the kicker, px
TNUM = {'row_usd'}          # roles set with tabular figures
FONT_FILES = {'newsreader': 'newsreader.woff2', 'inter': 'inter.woff2'}
FAMILY_CSS = {'newsreader': 'Card Newsreader', 'inter': 'Card Inter'}
W, M = 3000, 135            # width; margins (4.5 percent each side)
HMAX = 3750                 # the height the card may reach (1.25 times the width)
BAR_H = 34                  # every bar's height
RULE = 4                    # a hairline's thickness between blocks; 3 between rows
ACC_W = 12                  # the accent bar beside the big number
SWATCH = 52                 # the key's square
TOP, BOTTOM = 84, 60        # space above the kicker and below the foot
ROWGAP = 22                 # the space between two rows (the hairline in its middle)
NUM_GAP = 98                # the space after the line under the title, before the big number's block
NUM_GAP_MIN = 60            # the least gap between the ink of the line under the title and the ink below it (layout and pixels)
MIN_PX = 70                 # no text under 70 px at 3000 wide (9 px at 390 wide is 69.2)
TL1_FOOT_PX = 64            # the foot type of the earlier card TL1: 32 px on its page 1500 wide, drawn at scale 2 (3000 wide)
TRUE_AND_DATED = ('foot.dates', 'foot.notadded', 'foot.made')
NB = '\u00a0'
NOBREAK = re.compile(r'\$[0-9][0-9,]*|(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|[0-9]+ (?:lines?|members|candidates|committees?)'
                     r'|[0-9]+ more members?|Scott Wiener|Tao Lin|ZIP code|members of Congress|2025 on')


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


_fc = {}


def font(role, size=None):
    fam, wt, sz, _ = TYPE[role]
    sz = size or sz
    if (fam, wt, sz) not in _fc:
        f = ImageFont.truetype(str(HERE / 'fonts' / FONT_FILES[fam]), sz)
        f.set_variation_by_axes([wt, 72] if fam == 'newsreader' else [14, wt])   # Newsreader: weight, optical size; Inter: optical size, weight
        _fc[(fam, wt, sz)] = f
    return _fc[(fam, wt, sz)]


def feats(role):
    return ['tnum'] if role in TNUM else None


def spacing(role):
    return KICKER_SPACING if role == 'kicker' else 0


def length(role, t, size=None):
    return font(role, size).getlength(t, features=feats(role)) + spacing(role) * max(len(t) - 1, 0)


def glue(s):
    return NOBREAK.sub(lambda m: m.group(0).replace(' ', NB), s)


class Card:
    def __init__(self, S, plant=''):
        self.S, self.plant = S, plant
        self.items = []     # texts: dict(el, role, size, color, lines=[(s, x, y)], col=(x0, x1))
        self.rects = []     # (kind, el, x0, y0, x1, y1, color)

    def wrap(self, s, role, size, width):
        words, lines, cur = glue(s).split(' '), [], ''
        for wd in words:
            t = wd if not cur else cur + ' ' + wd
            if cur and length(role, t.replace(NB, ' '), size) > width:
                lines.append(cur)
                cur = wd
            else:
                cur = t
        lines.append(cur)
        return [ln.replace(NB, ' ') for ln in lines]

    def block(self, el, x, y, width, role, color, size=None, align='left'):
        s = self.S[el]
        sz = size or TYPE[role][2]
        lh = TYPE[role][3]
        if self.plant == 'text' and el == 'r02.usd':
            s = s[:-1] + ('1' if s[-1] != '1' else '2')
        lines = self.wrap(s, role, sz, width)
        if self.plant == 'nobreak' and el.endswith('.count') and 'Scott Wiener' in s:
            j = s.index('Scott Wiener') + len('Scott')
            lines = [s[:j], s[j + 1:]]
        out = []
        for i, ln in enumerate(lines):
            lx = x if align == 'left' else x + width - length(role, ln, sz)
            out.append((ln, lx, y + i * sz * lh))
        self.items.append({'el': el, 'role': role, 'size': sz, 'color': color, 'lines': out, 'col': (x, x + width)})
        return y + len(lines) * sz * lh

    def layout(self):
        S, P = self.S, self.plant
        cw = W - 2 * M
        y = TOP
        # the kicker (the line of capitals that names the card) and a hairline
        y = self.block('kicker', M, y, cw, 'kicker', LOOK['muted']) + 22
        self.rects.append(('rule', 'rule.kicker', M, y, W - M, y + RULE, LOOK['hairline']))
        y += RULE + 48
        # the title, at most three lines
        y = self.block('title', M, y, 1500 if P == 'title_long' else cw, 'title', LOOK['ink']) + 28
        # the line under it
        y = self.block('scope', M, y, cw, 'sub', LOOK['secondary']) + (44 if P == 'crowd' else NUM_GAP)
        # THE NUMBER with its accent bar and its two-line label
        nb = TYPE['big'][2]
        nw = length('big', S['big.num'])
        nx = M + ACC_W + 52
        lab_x = nx + nw + 90
        labs = [el for el in ('big.lab', 'big.lab.2') if el in S]
        lab_h = sum(len(self.wrap(S[el], 'label', None, W - M - lab_x)) for el in labs) * TYPE['label'][2] * TYPE['label'][3]
        bh = max(round(nb * 1.0), round(lab_h))
        self.block('big.num', nx, y + (bh - nb) / 2 - nb * 0.06, nw + 4, 'big', LOOK['ink'])
        ly = y + (bh - lab_h) / 2
        for el in labs:
            ly = self.block(el, lab_x, ly, W - M - lab_x, 'label', LOOK['ink'])
        self.rects.append(('accent', 'big.accent', M, y, M + ACC_W, y + bh, LOOK['accent']))
        y += bh + 40
        self.rects.append(('rule', 'rule.top', M, y, W - M, y + RULE, LOOK['hairline']))
        y += RULE + 32
        # the key, two lines, each with its square
        for el, col in (('key.earlier', 'red'), ('key.zip', 'grey')):
            ks = TYPE['key'][2]
            self.rects.append(('swatch', el, M, y + (ks * 1.2 - SWATCH) / 2 + 4, M + SWATCH, y + (ks * 1.2 - SWATCH) / 2 + 4 + SWATCH, BAR[col]))
            y = self.block(el, M + SWATCH + 30, y, cw - SWATCH - 30, 'key', LOOK['secondary'])
        y += 34
        # the rows
        rows = sorted({k.split('.')[0] for k in S if re.fullmatch(r'r\d\d\.name', k)})
        bars = {}
        for b in self.marks:
            bars.setdefault(b['element_id'].split('.')[0], []).append(b)
        top = max(sum(D(b['text'].split(' ')[1]) for b in v) for v in bars.values())
        uw = max(length('row_usd', S[r + '.usd']) for r in rows)
        self.scale = (top, cw)
        for n, r in enumerate(rows):
            if n:
                self.rects.append(('rule', f'rule.{r}', M, y - ROWGAP / 2 - 1.5, W - M, y - ROWGAP / 2 + 1.5, LOOK['hairline']))
            y0 = y
            name_w = cw - length('row_usd', S[r + '.usd']) - 50   # the name runs up to its own row's dollars
            ny = self.block(r + '.name', M, y, 300 if (P == 'cut' and r == 'r04') else name_w, 'row_name', LOOK['ink'])
            self.block(r + '.usd', W - M - uw - (0 if P != 'margin' else -260), y - 4, uw, 'row_usd', LOOK['ink'], align='right')
            y = max(ny, y0 + TYPE['row_usd'][2] * TYPE['row_usd'][3])
            if P == 'overlap' and r == 'r03':
                y -= 70
            y = self.block(r + '.count', M, y, cw, 'count', LOOK['secondary'], size=60 if (P == 'small' and r == 'r08') else None) + 12
            x = M
            for b in bars[r]:
                col, v = b['text'].split(' ')
                wpx = float(D(v) / top * cw)
                if P == 'bar5' and r == 'r03':
                    wpx *= 1.05
                self.rects.append(('bar', b['element_id'], x, y, x + wpx, y + BAR_H, BAR[col]))
                x += wpx
            y += BAR_H + ROWGAP
        # the foot
        y += 4 - ROWGAP / 2
        self.rects.append(('rule', 'rule.foot', M, y, W - M, y + RULE, LOOK['hairline']))
        y += RULE + 36
        y = self.block('foot.dates', M, y, cw, 'foot_bold', LOOK['ink']) + 4
        y = self.block('foot.notadded', M, y, cw, 'foot_bold', LOOK['ink'], size=62 if P == 'tl1foot' else None) + 4
        x = M
        fs = TYPE['foot'][2] * TYPE['foot'][3]
        for el in ('key.unit', 'foot.sources', 'foot.made'):
            tw = length('foot', S[el])
            if x > M and x + tw > W - M:
                x, y = M, y + fs
            self.block(el, x, y, tw + 2, 'foot', LOOK['muted'])
            x += tw + 34
        y += fs
        if P == 'extra':
            self.items.append({'el': 'nobody', 'role': 'foot', 'size': 70, 'color': LOOK['muted'], 'lines': [('$1', M, y + 10)], 'col': (M, W - M)})
            y += 90
        self.H = int(y + BOTTOM) + (HMAX - int(y + BOTTOM) + 300 if P == 'tall' else 0)

    def boxes(self):
        d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        out = []
        for it in self.items:
            f = font(it['role'], it['size'])
            for ln, x, y in it['lines']:
                b = d.textbbox((x, y), ln, font=f, features=feats(it['role']))
                out.append((it['el'], ln, (b[0], b[1], b[2] + spacing(it['role']) * max(len(ln) - 1, 0), b[3]), it))
        return out

    def draw_png(self, path):
        im = Image.new('RGB', (W, self.H), LOOK['paper'])
        d = ImageDraw.Draw(im)
        for kind, el, x0, y0, x1, y1, col in self.rects:
            if round(x1) > round(x0):      # a part narrower than half a pixel is not drawn (its place is in layout and html)
                d.rectangle([round(x0), round(y0), round(x1) - 1, round(y1) - 1], fill=col)
        for it in self.items:
            f = font(it['role'], it['size'])
            sp = spacing(it['role'])
            for ln, x, y in it['lines']:
                if sp:
                    xx = x
                    for ch in ln:
                        d.text((xx, y), ch, font=f, fill=it['color'])
                        xx += f.getlength(ch) + sp
                else:
                    d.text((x, y), ln, font=f, fill=it['color'], features=feats(it['role']))
        im.save(path, optimize=True)

    def html(self):
        css = [f'@font-face{{font-family:"{FAMILY_CSS[k]}";font-weight:100 900;src:url(data:font/woff2;base64,{b64encode((HERE / "fonts" / n).read_bytes()).decode()}) format("woff2")}}'
               for k, n in FONT_FILES.items()]
        body = []
        for kind, el, x0, y0, x1, y1, col in self.rects:
            body.append(f'<i data-mk="{el}" data-kind="{kind}" style="left:{round(x0)}px;top:{round(y0)}px;width:{round(x1) - round(x0)}px;height:{round(y1) - round(y0)}px;background:{col}"></i>')
        for it in self.items:
            fam, wt = TYPE[it['role']][0], TYPE[it['role']][1]
            extra = (f';letter-spacing:{spacing(it["role"])}px' if spacing(it['role']) else '') + (';font-feature-settings:"tnum"' if it['role'] in TNUM else '') + \
                    (';font-variation-settings:"opsz" 72' if fam == 'newsreader' else '')
            for i, (ln, x, y) in enumerate(it['lines']):
                body.append(f'<div data-el="{it["el"]}" data-line="{i}" style="left:{x:.1f}px;top:{y:.1f}px;font-family:\'{FAMILY_CSS[fam]}\';font-size:{it["size"]}px;'
                            f'font-weight:{wt};color:{it["color"]}{extra}">{escape(ln)}</div>')
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Tao Lin: all federal gifts, by category</title><style>\n' + '\n'.join(css) +
                f'\n*{{margin:0;padding:0}} body{{width:{W}px;height:{self.H}px;background:{LOOK["paper"]};position:relative}}'
                ' div{position:absolute;white-space:pre;line-height:1;font-kerning:normal} i{position:absolute;display:block}\n</style></head><body>\n' +
                '\n'.join(body) + '\n</body></html>\n')


def faults_of(c, S, K):
    F = []
    if c.H > HMAX:
        F.append(f'tall: the card is {c.H} px high, more than {HMAX} (1.25 times its width)')
    bx = c.boxes()
    for el, ln, b, it in bx:
        if it['size'] < MIN_PX:
            F.append(f'small: {el} at {it["size"]} px (under {MIN_PX})')
        if el in TRUE_AND_DATED and it['size'] < TL1_FOOT_PX:
            F.append(f'tl1foot: {el} at {it["size"]} px, smaller than the foot type of TL1 ({TL1_FOOT_PX} px)')
        if b[0] < M - 50 or b[2] > W - M + 50 or b[1] < 40 or b[3] > c.H - 40:
            F.append(f'margin: {el} "{ln[:30]}" at {tuple(round(v) for v in b)}')
        if length(it['role'], ln, it['size']) > it['col'][1] - it['col'][0] + 0.5:
            F.append(f'cut: {el} "{ln[:30]}" wider than its column')
    pad = 3
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i][2], bx[j][2]
            if a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad:
                F.append(f'overlap: {bx[i][0]} "{bx[i][1][:20]}" and {bx[j][0]} "{bx[j][1][:20]}"')
        for kind, el, x0, y0, x1, y1, col in c.rects:
            a = bx[i][2]
            if a[0] < x1 and x0 < a[2] and a[1] < y1 and y0 < a[3]:
                F.append(f'overlap: {bx[i][0]} on the {kind} {el}')
    g = num_gap(c)
    if g < NUM_GAP_MIN:
        F.append(f'crowd: {g:.0f} px between the line under the title and the big number, under {NUM_GAP_MIN}')
    tl = [it for it in c.items if it['el'] == 'title'][0]
    if len(tl['lines']) > 3:
        F.append(f'title_long: the title runs to {len(tl["lines"])} lines')
    drawn = {}
    for it in c.items:
        drawn.setdefault(it['el'], []).append(it)
    for el, s in S.items():
        if el not in drawn:
            F.append(f'text: {el} not drawn')
            continue
        if len(drawn[el]) != 1:
            F.append(f'text: {el} drawn {len(drawn[el])} times')
        got = ' '.join(ln for ln, _, _ in drawn[el][0]['lines'])
        if got != s:
            F.append(f'text: {el} reads "{got}" against its row "{s}"')
        for m in NOBREAK.finditer(s):
            if not any(m.group(0) in ln for ln, _, _ in drawn[el][0]['lines']):
                F.append(f'nobreak: "{m.group(0)}" broken in {el}')
    for el in drawn:
        if el not in S:
            F.append(f'extra: {el} drawn with no row')
    top, cw = c.scale
    seen = {}
    for kind, el, x0, y0, x1, y1, col in c.rects:
        if kind != 'bar':
            continue
        r = el.split('.')[0]
        k = next(m for m in K if m['element_id'] == el)
        want = float(D(k['text'].split(' ')[1]) / top * cw)
        if abs((x1 - x0) - want) > 0.5:
            F.append(f'bar5: {el} is {x1 - x0:.1f} px, its dollars give {want:.1f}')
        if BAR[k['text'].split(' ')[0]] != col:
            F.append(f'bar: {el} in the wrong colour')
        prev = seen.get(r, M)
        if abs(x0 - prev) > 0.01:
            F.append(f'bar: {el} does not start where the row\'s bar before it ends ({x0:.1f} against {prev:.1f})')
        seen[r] = x1
    if len([m for m in K if m['kind'] == 'bar']) != len([r for r in c.rects if r[0] == 'bar']):
        F.append('bar: the bars drawn are not the bars of elements.tsv')
    return F


def num_gap(c):
    """The gap in the layout: from the lowest ink of the line under the title (scope) to the highest ink of the big number and its label."""
    bx = c.boxes()
    above = max(b[3] for el, ln, b, it in bx if el == 'scope')
    below = min(b[1] for el, ln, b, it in bx if el in ('big.num', 'big.lab', 'big.lab.2'))
    return below - above


def gap_in_png(png, c):
    """The gap in the picture: the run of blank rows (paper only, right of the accent bar) between the ink of the line under the title and the
    ink below it, searched from the top of the line's last row of text down to the bottom of the big number."""
    im = Image.open(png).convert('RGB')
    px = im.load()
    paper = tuple(int(LOOK['paper'][i:i + 2], 16) for i in (1, 3, 5))
    bx = c.boxes()
    y0 = max(b[1] for el, ln, b, it in bx if el == 'scope')
    y1 = max(b[3] for el, ln, b, it in bx if el == 'big.num')
    ink = [any(px[x, y] != paper for x in range(M + ACC_W + 8, W - M)) for y in range(int(y0), int(y1))]
    if not ink or not ink[0] or not any(ink):
        return ['png gap: no ink found where the line under the title should be']
    i = 0
    while i < len(ink) and ink[i]:
        i += 1
    j = i
    while j < len(ink) and not ink[j]:
        j += 1
    if j >= len(ink):
        return ['png gap: no ink of the big number found']
    c.png_gap = (j - i, int(y0) + i, int(y0) + j)
    return [] if j - i >= NUM_GAP_MIN else [f'png crowd: {j - i} blank rows between the line under the title and the big number, under {NUM_GAP_MIN}']


def bars_in_png(png, c, K):
    """Measures every bar part in the picture's pixels: the run of its colour along the bar's middle line."""
    im = Image.open(png).convert('RGB')
    px = im.load()
    rgb = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in BAR.items()}
    top, cw = c.scale
    F = []
    rows = {}
    for kind, el, x0, y0, x1, y1, col in c.rects:
        if kind == 'bar':
            rows.setdefault(el.split('.')[0], []).append((el, (y0 + y1) / 2))
    for r, parts in rows.items():
        ym = int(parts[0][1])
        x = M - 3
        while x < W and px[x, ym] not in rgb.values():
            x += 1
        if abs(x - M) > 1:
            F.append(f'png: the bar of {r} starts at {x}, not at the left edge {M}')
        for el, _ in parts:
            k = next(m for m in K if m['element_id'] == el)
            col, v = k['text'].split(' ')
            start = x
            while x < W and px[x, ym] == rgb[col]:
                x += 1
            want = float(D(v) / top * cw)
            if abs((x - start) - want) > 2:
                F.append(f'png: {el} measures {x - start} px in the picture, its dollars give {want:.1f}')
        if x < W and px[x, ym] in rgb.values():
            F.append(f'png: the bar of {r} runs on past its parts')
    return F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir')
    ap.add_argument('--plant', default='')
    ap.add_argument('--no-tests', action='store_true')
    ap.add_argument('--png-test')
    ap.add_argument('--gap-test')
    a = ap.parse_args()
    rows = tsv(E / 'elements.tsv')
    S = {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}
    K = [e for e in rows if e['kind'] == 'bar']
    c = Card(S, a.plant)
    c.marks = K
    c.layout()
    if a.png_test:
        F = bars_in_png(a.png_test, c, K)
        for f in F:
            print('FAULT', f)
        print('bars in the picture:', 'PASS' if not F else 'FAIL', f'({len(K)} parts)')
        sys.exit(1 if F else 0)
    if a.gap_test:
        F = gap_in_png(a.gap_test, c)
        for f in F:
            print('FAULT', f)
        g = getattr(c, 'png_gap', None)
        print('gap above the big number in the picture:', 'PASS' if not F else 'FAIL', f'({g[0]} blank rows, y={g[1]} to {g[2]})' if g else '')
        sys.exit(1 if F else 0)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=False)
    c.draw_png(out / 'figure.png')
    (out / 'figure.html').write_text(c.html(), encoding='utf-8')
    with open(out / 'layout.tsv', 'w', encoding='utf-8') as f:
        f.write('element_id\tline\tsize_px\tsize_at_390\tx0\ty0\tx1\ty1\tfont\tcolor\ttext\n')
        for el, ln, b, it in c.boxes():
            fam, wt = TYPE[it['role']][0], TYPE[it['role']][1]
            f.write(f'{el}\t{[l[0] for l in it["lines"]].index(ln)}\t{it["size"]}\t{it["size"] * 390 / W:.2f}\t' + '\t'.join(str(round(v)) for v in b) +
                    f'\t{fam} {wt}\t{it["color"]}\t{ln}\n')
    print(f'drew {out / "figure.png"}: {W} by {c.H}')
    if a.no_tests:
        sys.exit(0)
    F = faults_of(c, S, K) + bars_in_png(out / 'figure.png', c, K) + gap_in_png(out / 'figure.png', c)
    for f in F:
        print('FAULT', f)
    print('layout and bars:', 'PASS' if not F else 'FAIL', f'({len(S)} texts, {len(K)} bar parts)')
    sys.exit(1 if F else 0)


if __name__ == '__main__':
    main()
