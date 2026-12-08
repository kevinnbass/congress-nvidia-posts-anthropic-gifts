"""Senate Armed Services named grid, drawn with Pillow.

Reads only record.tsv and the fonts in build/fonts. Writes figure.png (3000 wide), elements.tsv (every text and number,
with its record id) and render_log.tsv (what each draw call put on the canvas: text, position, lines; bars with their
pixel length) into the folder given with --out, whose record.tsv it reads; it refuses a file already there.
Never removes anything. Run from the figure's folder: python3 -I -B build/build.py --out <folder>
"""
import csv, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
if '--out' not in sys.argv:
    sys.exit('give --out <folder>: the folder to write into (it must exist; files already in it are not overwritten)')
OUT = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])
with open(OUT / 'record.tsv', encoding='utf-8', newline='') as fh:
    REC = {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}


def P(i):
    r = REC[i]
    return re.sub(r'\{(\w+)\}', lambda m: P(m.group(1)), r['value']) if r['printed'] == 'template' else r['printed']


FD = str(HERE / 'fonts') + '/'
_fc = {}
def F(name, size):
    if (name, size) not in _fc:
        path = {'reg': FD + 'Inter-Regular.otf', 'med': FD + 'Inter-Medium.otf', 'semi': FD + 'Inter-SemiBold.otf', 'bold': FD + 'Inter-Bold.otf',
                'serif': FD + 'NotoSerif-Bold.ttf'}[name]
        _fc[(name, size)] = ImageFont.truetype(path, size)
    return _fc[(name, size)]

PAPER, INK, GRAY, MUTE, LIGHT = '#FAF8F5', '#1B1B1B', '#5A5A5A', '#77736A', '#D9D4CE'
KICK, ACC, TINT, TINTB, TRACK = '#5B3FC4', '#6a4ce2', '#EEEAFB', '#C9BEF2', '#DCD5F5'
W, M = 3000, 110
COLS, GAP = 5, 26
TW = (W - 2 * M - (COLS - 1) * GAP) // COLS
TH = 400
PAD = 30

ELEMENTS, LOG = [], []


def wrap(text, font, maxw, is_name=False):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    if is_name and len(lines) > 1 and ', ' in text and font.getlength(text.split(', ', 1)[0] + ',') <= maxw:
        a, b = text.split(', ', 1)          # a name as the page prints it: break after the comma
        if font.getlength(b) <= maxw:
            lines = [a + ',', b]
    for ln in lines:
        if font.getlength(ln) > maxw:
            raise RuntimeError(f'too wide: {ln!r}')
    return lines


class Canvas:
    def __init__(self, h):
        self.im = Image.new('RGB', (W, h), PAPER)
        self.d = ImageDraw.Draw(self.im)

    def text(self, eid, kind, text, source, x, y, font, fill, maxw, lh, upper=False):
        assert all(e['element_id'] != eid for e in ELEMENTS), eid
        ELEMENTS.append(dict(element_id=eid, kind=kind, text=text, source=source))
        shown = text.upper() if upper else text
        lines = wrap(shown, font, maxw, kind == 'name')
        for i, ln in enumerate(lines):
            self.d.text((x, y + i * lh), ln, font=font, fill=fill)
        LOG.append(dict(element_id=eid, kind='text', text=text, x=x, y=y, extra=f'lines={len(lines)}; upper={upper}'))
        return y + len(lines) * lh


def strings_for_tiles():
    sids = sorted({k.split('_')[0] for k in REC if re.fullmatch(r'S\d\d_NAME', k)})
    return [s for s in sids if P(s + '_SIDE') == 'majority'], [s for s in sids if P(s + '_SIDE') == 'minority']


def tile(c, sid, x, y):
    name, ps, raw = P(sid + '_NAME'), P(sid + '_PS'), REC[sid + '_USD']['value']
    gift = P(sid + '_GIFT') == 'yes'
    line = REC[sid + '_NAME']['source'].rsplit(' line ', 1)[1]
    src = f'table line {line}'
    if gift:
        c.d.rounded_rectangle((x, y, x + TW, y + TH), radius=26, fill=TINT, outline=TINTB, width=4)
    else:
        c.d.rounded_rectangle((x, y, x + TW, y + TH), radius=26, fill='#FFFFFF')
        # dashed outline
        for (x0, y0, x1, y1) in ((x + 26, y, x + TW - 26, y), (x + 26, y + TH, x + TW - 26, y + TH), (x, y + 26, x, y + TH - 26), (x + TW, y + 26, x + TW, y + TH - 26)):
            n = int(max(x1 - x0, y1 - y0) // 28)
            for k in range(n):
                if k % 2 == 0:
                    a = k / n; b = (k + 1) / n
                    c.d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill='#A9A396', width=4)
    iw = TW - 2 * PAD
    yy = c.text(sid + '.o', 'seat', f'{int(sid[1:])} · {ps}', f'{sid}_PS; {src} seat_on_the_page, party, state', x + PAD, y + 24, F('semi', 38), MUTE, iw, 46)
    yy = c.text(sid + '.nm', 'name', name, f'{sid}_NAME; {src} name_as_the_page_prints_it', x + PAD, yy + 6, F('bold', 54), INK if gift else GRAY, iw, 64)
    if sid + '_TITLE' in REC:
        c.text(sid + '.tt', 'title', P(sid + '_TITLE'), f'{sid}_TITLE; {src} title_as_printed', x + PAD, yy + 6, F('bold', 36), KICK, iw, 42, upper=True)
    usd = P(sid + '_USD')
    if gift:
        c.text(sid + '.usd', 'amount', usd, f'{sid}_USD; {src} gifts_from_anthropic_employees_usd', x + PAD, y + TH - 150, F('serif', 74), INK, iw, 86)
        ty = y + TH - 52
        c.d.rounded_rectangle((x + PAD, ty, x + PAD + iw, ty + 28), radius=8, fill=TRACK)
        L = iw * float(raw) / float(REC['LARGEST']['value'])
        c.d.rounded_rectangle((x + PAD, ty, x + PAD + L, ty + 28), radius=8, fill=ACC)
        LOG.append(dict(element_id=sid + '.bar', kind='bar', text=raw, x=x + PAD, y=ty, extra=f'px={L:.3f}; track_px={iw}'))
    else:
        c.text(sid + '.usd', 'amount', usd, f'{sid}_USD; {src} gifts_from_anthropic_employees_usd', x + PAD, y + TH - 150, F('serif', 62), '#8C877E', iw, 76)
        c.text(sid + '.zl', 'label', P('T_ZERO'), f'T_ZERO; {src} with_a_gift', x + PAD, y + TH - 70, F('med', 38), '#8C877E', iw, 46)


def draw(c):
    y = 100
    y = c.text('kicker', 'kicker', P('T_KICKER'), 'T_KICKER', M, y, F('bold', 46), KICK, W - 2 * M, 56, upper=True)
    c.d.line((M, y + 22, W - M, y + 22), fill=LIGHT, width=4)
    y = c.text('headline', 'headline', P('T_HEADLINE'), 'T_HEADLINE <- N_MEMBERS; SUM; N_COMMITTEES', M, y + 60, F('serif', 118), INK, W - 2 * M, 142)
    y = c.text('sub', 'subtitle', P('T_SUB'), 'T_SUB', M, y + 30, F('reg', 56), GRAY, W - 2 * M, 78)
    # strip
    y += 60
    cw = [1060, 800, 800]; xs = [M, M + 1060 + 60, M + 1060 + 60 + 800 + 60]
    cells = [('strip.sum', 'number', P('SUM'), 'SUM', 'strip.sum.d', P('T_STRIP_SUM'), 'T_STRIP_SUM <- N_MEMBERS; N_COMMITTEES; RANK', ACC),
             ('strip.n', 'count', P('T_STRIP_N'), 'T_STRIP_N <- N_GIFT; N_MEMBERS', 'strip.n.d', P('T_STRIP_N_LAB'), 'T_STRIP_N_LAB', ACC),
             ('strip.ch', 'count', P('T_STRIP_CH'), 'T_STRIP_CH <- CH_GIFT; CH_N', 'strip.ch.d', P('T_STRIP_CH_LAB'), 'T_STRIP_CH_LAB', '#9A93B8')]
    bottoms = []
    for (i, k, v, s, di, dv, ds, col), x, w in zip(cells, xs, cw):
        c.d.rectangle((x, y, x + w, y + 14), fill=col)
        yy = c.text(i, k, v, s, x, y + 40, F('serif', 120), INK, w, 140)
        bottoms.append(c.text(di, 'label', dv, ds, x, yy + 6, F('reg', 50), GRAY, w, 64))
    y = max(bottoms) + 50
    y = c.text('party.h', 'label', P('T_PARTY_HEAD'), 'T_PARTY_HEAD', M, y, F('bold', 42), MUTE, W - 2 * M, 54, upper=True)
    for pid in ('R', 'D', 'I'):
        y = c.text('party.' + pid, 'party line', P('T_PARTY_' + pid), f'T_PARTY_{pid} <- SPLIT_{pid}; SPLIT_{pid}_USD', M, y + 8, F('med', 52), INK, W - 2 * M, 66)
    # key
    y += 40
    x = M
    c.d.rounded_rectangle((x, y + 8, x + 80, y + 56), radius=8, fill=TINT, outline=TINTB, width=4)
    c.text('key.gift', 'legend', P('T_LEG_GIFT'), 'T_LEG_GIFT <- N_GIFT', x + 105, y, F('reg', 48), GRAY, 1300, 62)
    x2 = M + 1500
    c.d.rounded_rectangle((x2, y + 8, x2 + 80, y + 56), radius=8, fill='#FFFFFF', outline='#A9A396', width=4)
    c.text('key.zero', 'legend', P('T_LEG_ZERO'), 'T_LEG_ZERO <- N_ZERO', x2 + 105, y, F('reg', 48), GRAY, 1200, 62)
    y += 80
    c.d.rounded_rectangle((M, y + 20, M + 80, y + 44), radius=6, fill=ACC)
    y = c.text('key.bar', 'legend', P('T_LEG_BAR'), 'T_LEG_BAR <- LARGEST', M + 105, y, F('reg', 48), GRAY, W - 2 * M - 105, 62)
    maj, mnr = strings_for_tiles()
    for side_id, rid, sids in (('side.maj', 'T_SIDE_MAJ', maj), ('side.min', 'T_SIDE_MIN', mnr)):
        y += 60
        y = c.text(side_id, 'label', P(rid), f'{rid} <- N_{rid[-3:]}', M, y, F('bold', 44), MUTE, W - 2 * M, 54, upper=True)
        c.d.line((M, y + 10, W - M, y + 10), fill='#E1DCD0', width=4)
        y += 34
        for k, sid in enumerate(sids):
            tile(c, sid, M + (k % COLS) * (TW + GAP), y + (k // COLS) * (TH + GAP))
        y += ((len(sids) + COLS - 1) // COLS) * (TH + GAP) - GAP
    y = c.text('allin', 'note', P('T_ALLIN'), 'T_ALLIN <- N_SEATS', M, y + 34, F('reg', 46), GRAY, W - 2 * M, 60)
    c.d.line((M, y + 40, W - M, y + 40), fill=LIGHT, width=4)
    y = c.text('foot1', 'required', P('T_FOOT1'), 'T_FOOT1', M, y + 76, F('bold', 50), INK, W - 2 * M, 64)
    y = c.text('foot2', 'required', P('T_FOOT2'), 'T_FOOT2', M, y + 4, F('bold', 50), INK, W - 2 * M, 64)
    y = c.text('foot3', 'foot', P('T_FOOT3'), 'T_FOOT3 <- PCT_2025', M, y + 16, F('reg', 46), GRAY, W - 2 * M, 62)
    y = c.text('source', 'source', P('T_SOURCE'), 'T_SOURCE', M, y + 16, F('reg', 44), MUTE, W - 2 * M, 60)
    return y + 100


def write_tsv(p, head, rows):
    with open(p, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(head)
        for r in rows:
            w.writerow([r.get(c, '') for c in head] if isinstance(r, dict) else r)


def main():
    probe = Canvas(9000)
    h = draw(probe)
    ELEMENTS.clear(); LOG.clear()
    c = Canvas(h)
    draw(c)
    with open(OUT / 'figure.png', 'xb') as fh:
        c.im.save(fh, format='PNG')
    write_tsv(OUT / 'elements.tsv', ['element_id', 'kind', 'text', 'source'], ELEMENTS)
    write_tsv(OUT / 'render_log.tsv', ['element_id', 'kind', 'text', 'x', 'y', 'extra'], LOG)
    print(f'figure.png {W}x{h}; elements {len(ELEMENTS)}; bars {sum(r["kind"] == "bar" for r in LOG)}')


if __name__ == '__main__':
    main()
