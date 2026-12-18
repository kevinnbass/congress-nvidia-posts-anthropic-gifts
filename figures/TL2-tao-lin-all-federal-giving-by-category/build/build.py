"""Draws the card from elements.tsv with PIL and the bundled Inter fonts: figure.png (3000 pixels wide; the height follows the rows),
figure.html (the same texts and marks at the same places, the fonts written into the page) and layout.tsv (every drawn line: element,
size, place). The words and numbers are the rows of elements.tsv; this file adds none.
One row per category, largest first: name, dollars, the count (lines and recipients), and a bar on one scale (zero to the largest row,
the full width between the margins). Bar parts: red, the part the earlier card counted; ink, the rest on lines listing Anthropic;
grey, lines matched by name and ZIP code.
Tests on the drawn layout (faults_of): every text at least 9 px when the picture is shown 390 wide (69.3 px here); the lines that make the
card true and dated (the dates, what is not added, how it was made) no smaller than the foot type of the earlier card TL1 (TL1_FOOT_PX); every text inside
the margin; no two texts and no text and bar overlapping; no drawn line wider than its column (nothing cut); the title at most 3 lines;
no break inside a run of NOBREAK; every text drawn once and read back equal to its row; no text drawn without a row; every bar part at
its dollars on the one scale (to half a pixel), the parts joined and every bar from the one left edge.
Tests on the picture itself (bars_in_png): every bar part measured in the pixels of figure.png at its dollars on the scale (to 2 px).
The big number's ink ends inside the pink panel (ink_below_panel: in the layout, and in the picture's pixels under the panel).
--plant <name> plants a fault for its own test, which must then fail: small, margin, overlap, title_long, cut, nobreak, text, extra, bar5, tl1foot,
comma (the panel at its earlier depth, so that the comma's tail runs below it).
--no-tests draws without testing (the ladder uses it to draw a planted picture for bars_in_png).
Usage: python3 -I -B build/build.py --outdir <new folder> [--plant <name>] [--no-tests]
       python3 -I -B build/build.py --png-test <figure.png>    (bars_in_png on a picture, against elements.tsv and the layout of a fresh draw)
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
W, M = 3000, 110
PAPER, INK, BODY, MUTED, RED, PINK, GREY = '#f6f3ec', '#1c1d1b', '#33352f', '#4f524a', '#c8102e', '#f6dede', '#a8a294'
BAR = {'red': RED, 'ink': INK, 'grey': GREY}
MIN_PX = 9 * W / 390          # 69.23: 9 px at 390 wide
TL1_FOOT_PX = 64              # the foot type of the earlier card TL1: 32 px on its page 1500 wide, drawn at scale 2 (3000 wide)
TRUE_AND_DATED = ('foot.dates', 'foot.notadded', 'foot.made')
FONTS = {'r': 'Inter-Regular.otf', 'b': 'Inter-Bold.otf', 'x': 'Inter-ExtraBold.otf'}
NB = '\u00a0'
NOBREAK = re.compile(r'\$[0-9][0-9,]*|(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|[0-9]+ (?:lines?|members|candidates|committees?)'
                     r'|[0-9]+ more members?|Scott Wiener|Tao Lin|ZIP code|members of Congress|2025 on')
BAR_H = 64


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


_fc = {}


def font(w, size):
    if (w, size) not in _fc:
        _fc[(w, size)] = ImageFont.truetype(str(HERE / 'fonts' / FONTS[w]), size)
    return _fc[(w, size)]


def glue(s):
    return NOBREAK.sub(lambda m: m.group(0).replace(' ', NB), s)


class Card:
    def __init__(self, S, plant=''):
        self.S, self.plant = S, plant
        self.items = []     # texts: dict(el, w, size, color, lines=[(s, x, y)], col=(x0, x1))
        self.rects = []     # (kind, el, x0, y0, x1, y1, color)

    def wrap(self, s, w, size, width):
        f = font(w, size)
        words, lines, cur = glue(s).split(' '), [], ''
        for wd in words:
            t = wd if not cur else cur + ' ' + wd
            if cur and f.getlength(t.replace(NB, ' ')) > width:
                lines.append(cur)
                cur = wd
            else:
                cur = t
        lines.append(cur)
        return [ln.replace(NB, ' ') for ln in lines]

    def block(self, el, x, y, width, w, size, color, lh=1.18, align='left'):
        s = self.S[el]
        if self.plant == 'text' and el == 'r02.usd':
            s = s[:-1] + ('1' if s[-1] != '1' else '2')
        lines = self.wrap(s, w, size, width)
        if self.plant == 'nobreak' and el.endswith('.count') and 'Scott Wiener' in s:
            j = s.index('Scott Wiener') + len('Scott')
            lines = [s[:j], s[j + 1:]]
        f = font(w, size)
        out = []
        for i, ln in enumerate(lines):
            lx = x if align == 'left' else x + width - f.getlength(ln)
            out.append((ln, lx, y + i * size * lh))
        self.items.append({'el': el, 'w': w, 'size': size, 'color': color, 'lines': out, 'col': (x, x + width)})
        return y + len(lines) * size * lh

    def layout(self):
        S, P = self.S, self.plant
        cw = W - 2 * M
        y = 92
        y = self.block('kicker', M, y, cw, 'x', 80, RED) + 22
        y = self.block('title', M, y, 1500 if P == 'title_long' else cw, 'x', 116, INK, lh=1.08) + 30
        y = self.block('scope', M, y, cw, 'b', 76, BODY) + 44
        # the big number on pale pink
        fn = font('x', 300)
        bx0, by0 = M - 34, y
        nw = fn.getlength(S['big.num'])
        self.block('big.num', M, by0 + 26, nw + 4, 'x', 300, RED, lh=1.0)
        lab_x = M + nw + 70
        # the label in two lines, each its own element (big.lab, big.lab.2)
        labs = [el for el in ('big.lab', 'big.lab.2') if el in S]
        lab_h = sum(len(self.wrap(S[el], 'b', 80, W - M - lab_x)) for el in labs) * 80 * 1.16
        # round 4: the panel is 40 px deeper than round 3's 370, so that the comma's tail ends inside it (ink_below_panel tests it in the
        # layout and in the picture's pixels); the plant 'comma' draws round 3's panel, which both tests must refuse
        box_h = 300 + 70 + (0 if P == 'comma' else 40)
        ly = by0 + (box_h - lab_h) / 2 - 6
        for el in labs:
            ly = self.block(el, lab_x, ly, W - M - lab_x, 'b', 80, INK, lh=1.16)
        self.rects.insert(0, ('tint', 'big.box', bx0, by0, W - M + 34, by0 + box_h, PINK))
        y = by0 + box_h + 52
        # the key: each part after the one before it on the line, or on a line of its own when it does not fit
        x, line_end = M, y
        for el, col in (('key.earlier', 'red'), ('key.zip', 'grey')):
            f = font('b', 72)
            tw = f.getlength(S[el])
            if x > M and x + 110 + tw > W - M:
                x, y = M, line_end + 72 * 0.12
            self.rects.append(('swatch', el, x, y + 14, x + 90, y + 14 + 58, BAR[col]))
            line_end = max(line_end, self.block(el, x + 110, y, min(tw + 2, W - M - x - 110), 'b', 72, INK))
            x += 110 + tw + 90
        y = line_end + 70
        # the rows
        rows = sorted({k.split('.')[0] for k in S if re.fullmatch(r'r\d\d\.name', k)})
        bars = {}
        for b in (e for e in self.marks):
            bars.setdefault(b['element_id'].split('.')[0], []).append(b)
        top = max(sum(D(b['text'].split(' ')[1]) for b in v) for v in bars.values())
        fu = font('x', 96)
        uw = max(fu.getlength(S[r + '.usd']) for r in rows)
        name_w = cw - uw - 70
        self.scale = (top, cw)
        for r in rows:
            y0 = y
            ny = self.block(r + '.name', M, y, 300 if (P == 'cut' and r == 'r04') else name_w, 'b', 82, INK, lh=1.12)
            self.block(r + '.usd', W - M - uw - (0 if P != 'margin' else -260), y - 10, uw, 'x', 96, INK, align='right')
            y = max(ny, y0 + 96 * 1.1) + 6
            if P == 'overlap' and r == 'r03':
                y -= 70
            y = self.block(r + '.count', M, y, cw, 'r', 60 if (P == 'small' and r == 'r08') else 72, MUTED) + 16
            x = M
            for b in bars[r]:
                col, v = b['text'].split(' ')
                wpx = float(D(v) / top * cw)
                if P == 'bar5' and r == 'r03':
                    wpx *= 1.05
                self.rects.append(('bar', b['element_id'], x, y, x + wpx, y + BAR_H, BAR[col]))
                x += wpx
            y += BAR_H + 74
        # the foot
        y += 4
        self.rects.append(('rule', 'foot.rule', M, y, W - M, y + 4, '#cdc7ba'))
        y += 40
        y = self.block('foot.dates', M, y, cw, 'r', 72, BODY) + 10
        y = self.block('foot.notadded', M, y, cw, 'r', 62 if P == 'tl1foot' else 72, BODY) + 10
        x = M
        for el in ('key.unit', 'foot.sources', 'foot.made'):
            tw = font('r', 72).getlength(S[el])
            if x > M and x + tw > W - M:
                x, y = M, y + 72 * 1.18
            self.block(el, x, y, tw + 2, 'r', 72, BODY)
            x += tw + 40
        y += 72 * 1.18
        if P == 'extra':
            self.items.append({'el': 'nobody', 'w': 'r', 'size': 72, 'color': BODY, 'lines': [('$1', M, y + 10)], 'col': (M, W - M)})
        self.H = int(y + 96)

    def boxes(self):
        d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        out = []
        for it in self.items:
            f = font(it['w'], it['size'])
            for ln, x, y in it['lines']:
                out.append((it['el'], ln, d.textbbox((x, y), ln, font=f), it))
        return out

    def draw_png(self, path):
        im = Image.new('RGB', (W, self.H), PAPER)
        d = ImageDraw.Draw(im)
        for kind, el, x0, y0, x1, y1, col in self.rects:
            d.rectangle([round(x0), round(y0), round(x1) - 1, round(y1) - 1], fill=col)
        for it in self.items:
            f = font(it['w'], it['size'])
            for ln, x, y in it['lines']:
                d.text((x, y), ln, font=f, fill=it['color'])
        im.save(path, optimize=True)

    def html(self):
        css = []
        for w, n in (('r', 400), ('b', 700), ('x', 800)):
            b = b64encode((HERE / 'fonts' / FONTS[w]).read_bytes()).decode()
            css.append(f'@font-face{{font-family:"Card Inter";font-weight:{n};src:url(data:font/otf;base64,{b}) format("opentype")}}')
        wt = {'r': 400, 'b': 700, 'x': 800}
        body = []
        for kind, el, x0, y0, x1, y1, col in self.rects:
            body.append(f'<i data-mk="{el}" style="left:{round(x0)}px;top:{round(y0)}px;width:{round(x1) - round(x0)}px;height:{round(y1) - round(y0)}px;background:{col}"></i>')
        for it in self.items:
            for i, (ln, x, y) in enumerate(it['lines']):
                body.append(f'<div data-el="{it["el"]}" data-line="{i}" style="left:{x:.1f}px;top:{y:.1f}px;font-size:{it["size"]}px;font-weight:{wt[it["w"]]};color:{it["color"]}">{escape(ln)}</div>')
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Tao Lin: all federal gifts, by category</title><style>\n' + '\n'.join(css) +
                f'\n*{{margin:0;padding:0}} body{{width:{W}px;height:{self.H}px;background:{PAPER};position:relative;font-family:"Card Inter"}}'
                ' div{position:absolute;white-space:pre;line-height:1;font-kerning:normal} i{position:absolute;display:block}\n</style></head><body>\n' +
                '\n'.join(body) + '\n</body></html>\n')


def faults_of(c, S, K):
    F = []
    bx = c.boxes()
    for el, ln, b, it in bx:
        if it['size'] < MIN_PX:
            F.append(f'small: {el} at {it["size"]} px (under {MIN_PX:.1f}, 9 px at 390 wide)')
        if el in TRUE_AND_DATED and it['size'] < TL1_FOOT_PX:
            F.append(f'tl1foot: {el} at {it["size"]} px, smaller than the foot type of TL1 ({TL1_FOOT_PX} px)')
        if b[0] < M - 50 or b[2] > W - M + 50 or b[1] < 40 or b[3] > c.H - 40:
            F.append(f'margin: {el} "{ln[:30]}" at {tuple(round(v) for v in b)}')
        f = font(it['w'], it['size'])
        if f.getlength(ln) > it['col'][1] - it['col'][0] + 0.5:
            F.append(f'cut: {el} "{ln[:30]}" wider than its column')
    pad = 3
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i][2], bx[j][2]
            if a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad:
                F.append(f'overlap: {bx[i][0]} "{bx[i][1][:20]}" and {bx[j][0]} "{bx[j][1][:20]}"')
        for kind, el, x0, y0, x1, y1, col in c.rects:
            if kind == 'tint':
                continue
            a = bx[i][2]
            if a[0] < x1 and x0 < a[2] and a[1] < y1 and y0 < a[3]:
                F.append(f'overlap: {bx[i][0]} on the {kind} {el}')
    F += ink_below_panel_layout(c)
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


def panel_and_number(c):
    box = next(r for r in c.rects if r[0] == 'tint' and r[1] == 'big.box')
    it = next(i for i in c.items if i['el'] == 'big.num')
    f = font(it['w'], it['size'])
    ln, x, y = it['lines'][0]
    return box, ImageDraw.Draw(Image.new('RGB', (10, 10))).textbbox((x, y), ln, font=f)


def ink_below_panel_layout(c):
    """The big number's ink (its drawn box, descenders included) ends inside the pink panel."""
    box, b = panel_and_number(c)
    last = round(box[5]) - 1          # the panel's last row of pixels as drawn
    return [f'comma: the ink of big.num reaches row {b[3] - 1:.0f}, below the panel\'s last row {last}'] if b[3] - 1 > last else []


def ink_below_panel(png, c):
    """In the picture's pixels: no pixel other than paper in the columns of the big number in the 40 rows under the panel (the key begins 52 rows under it)."""
    im = Image.open(png).convert('RGB')
    px = im.load()
    paper = tuple(int(PAPER[i:i + 2], 16) for i in (1, 3, 5))
    box, b = panel_and_number(c)
    y0 = round(box[5])
    hits = [(x, y) for y in range(y0, min(y0 + 40, im.size[1])) for x in range(max(0, int(b[0]) - 2), min(im.size[0], int(b[2]) + 3)) if px[x, y] != paper]
    return [f'png comma: {len(hits)} pixels of ink under the panel (row {y0} on), the lowest at row {max(h[1] for h in hits)}'] if hits else []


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
    a = ap.parse_args()
    rows = tsv(E / 'elements.tsv')
    S = {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}
    K = [e for e in rows if e['kind'] == 'bar']
    c = Card(S, a.plant)
    c.marks = K
    c.layout()
    if a.png_test:
        F = bars_in_png(a.png_test, c, K) + ink_below_panel(a.png_test, c)
        for f in F:
            print('FAULT', f)
        print('bars in the picture:', 'PASS' if not F else 'FAIL', f'({len(K)} parts)')
        sys.exit(1 if F else 0)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=False)
    c.draw_png(out / 'figure.png')
    (out / 'figure.html').write_text(c.html(), encoding='utf-8')
    with open(out / 'layout.tsv', 'w', encoding='utf-8') as f:
        f.write('element_id\tline\tsize_px\tsize_at_390\tx0\ty0\tx1\ty1\ttext\n')
        for el, ln, b, it in c.boxes():
            f.write(f'{el}\t{it["lines"].index(next(l for l in it["lines"] if l[0] == ln))}\t{it["size"]}\t{it["size"] * 390 / W:.2f}\t' + '\t'.join(str(round(v)) for v in b) + f'\t{ln}\n')
    print(f'drew {out / "figure.png"}: {W} by {c.H}')
    if a.no_tests:
        sys.exit(0)
    F = faults_of(c, S, K) + bars_in_png(out / 'figure.png', c, K) + ink_below_panel(out / 'figure.png', c)
    for f in F:
        print('FAULT', f)
    print('layout and bars:', 'PASS' if not F else 'FAIL', f'({len(S)} texts, {len(K)} bar parts)')
    sys.exit(1 if F else 0)


if __name__ == '__main__':
    main()
