#!/usr/bin/env python3
"""Draw the cards of one result from the tables of this entry:
  card_MAIN_roster (the main set, "a government check": every member a row) and card_MAIN_40k (its members with $40,000
  or more, larger rows); and the two alternates on the wider set (with the FRONTIER Act): card_R (every member a row)
  and card_N (the members with $40,000 or more).
Also writes card_MAIN_*.html, elements_MAIN_*.tsv, views/card_MAIN_*_{1200,430,390}.png and contact_sheet_4.png
(the four cards, the main ones first, a caption under each).
Run from the entry's folder:  python3 -I build/build_cards.py [--root DIR]
Writes card_R.png, card_R.html, elements_R.tsv, card_N.png, card_N.html, elements_N.tsv, views/card_{R,N}_{1200,430,390}.png
and contact_sheet.png; and elements.tsv, the four cards' elements in one table (first column card). Reads tables/set_members.tsv, tables/money.tsv, tables/counts.json and the two crops of
Anthropic's page in anthropic_page/. Refuses a card taller than 1.25 times its width, a text under 70 px, or a text
wider than its column."""
import base64, csv, html, json, os, sys
from decimal import Decimal as D, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
P = lambda *a: os.path.join(ROOT, *a)

# ---- the look: colours and type in one table (LOOK.md sections 2 to 4)
C = dict(paper='#faf9f5', ink='#141413', ink2='#4a4843', ink3='#77736a', line='#e1dcd0', soft='#eeebe2',
         acc='#c96442', acc_t='#9a3e20', D='#275a82', R='#b04130', slate='#3b4a5e',
         kinds=['#c96442', '#3b4a5e', '#8fbab3'])   # employees: the accent; PAC: slate (the secondary ink); lobbyists: a light teal
# (the site's teal #31736b, lightened). Lightness L* 53.9, 31.0, 72.4; grey (PIL 'L') 126, 72, 172: told apart in grey
W, M = 3000, 135
MIN_PX = 70
AS_OF = None   # set in main() from tables/counts.json: the last update date of the bill status files read
AS_OF_MAIN = None
SINCE = 'Jan. 1, 2025'
FOOT_DATES = ("Gifts since Jan. 1, 2025: employees, reports received through Dec. 9, 2026; Anthropic's PAC, its gifts "
              "through Sept. 30, 2026; lobbyists, their reports through June 30, 2026.")
KIND_NAMES = ['Anthropic employees', "Anthropic's PAC", "Lobbyists on Anthropic's reports"]
KIND_COLS = ['employees', 'pac', 'lobbyists']
FIXED = 'build/build_cards.py (fixed text)'
PAGE_LABEL = 'Anthropic, “Expanding our safeguards on AI research,” Dec. 18, 2026 (anthropic.com)'


def usd(x):
    return '$' + f'{D(x).quantize(D(1), rounding=ROUND_HALF_UP):,}'


_fc = {}


def font(fam, size, wght):
    k = (fam, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, 'inter.woff2' if fam == 'sans' else 'newsreader.woff2'), size)
        f.set_variation_by_axes([min(32, max(14, size / 3)), wght] if fam == 'sans' else [wght, 72])
        _fc[k] = f
    return _fc[k]


class Card:
    def __init__(self, name):
        self.name, self.el, self.ops, self.boxes = name, [], [], []

    def text(self, eid, x, y, s, fam, size, wght, colour, src, anchor='la', maxw=None):
        if size < MIN_PX:
            raise SystemExit(f'REFUSED: {eid} is {size} px, under {MIN_PX}')
        f = font(fam, size, wght)
        w = f.getlength(s)
        if maxw is not None and w > maxw + 0.5:
            raise SystemExit(f'REFUSED: {eid} "{s}" is {w:.0f} px wide, its column {maxw}')
        x0 = x - w if anchor == 'ra' else x
        l, t, r, b = f.getbbox(s, anchor='la')
        self.boxes.append((eid, x0 + l, y + t, x0 + r, y + b))
        self.ops.append(('text', x0, y, s, fam, size, wght, colour))
        self.el.append(dict(id=eid, kind='text', text=s, x=round(x0), y=round(y), w=round(w), h=size, size=size,
                            colour=colour, table=src[0], row=src[1], column=src[2]))
        return w

    def rect(self, eid, x0, y0, x1, y1, colour, src, kind='mark', text=''):
        self.ops.append(('rect', x0, y0, x1, y1, colour))
        self.el.append(dict(id=eid, kind=kind, text=text, x=round(x0), y=round(y0), w=round(x1 - x0), h=round(y1 - y0), size='',
                            colour=colour, table=src[0], row=src[1], column=src[2]))

    def image(self, eid, path, x, y, w, src):
        im = Image.open(path).convert('RGB')
        h = round(im.height * w / im.width)
        self.ops.append(('image', path, x, y, w, h))
        self.el.append(dict(id=eid, kind='image', text=os.path.relpath(path, ROOT), x=x, y=y, w=w, h=h, size='', colour='',
                            table=src[0], row=src[1], column=src[2]))
        return h

    def render(self, H):
        if H > 1.25 * W:
            raise SystemExit(f'REFUSED: card {self.name} would be {W} by {H}, taller than 1.25 times its width')
        bx = self.boxes
        for i in range(len(bx)):
            for j in range(i + 1, len(bx)):
                a, b = bx[i], bx[j]
                if a[1] < b[3] - 2 and b[1] < a[3] - 2 and a[2] < b[4] - 2 and b[2] < a[4] - 2:
                    raise SystemExit(f'REFUSED: text {a[0]} overlaps text {b[0]}')
            if bx[i][3] > W - M + 2 or bx[i][4] > H:
                raise SystemExit(f'REFUSED: text {bx[i][0]} runs past the margin or the foot')
        im = Image.new('RGB', (W, H), C['paper'])
        d = ImageDraw.Draw(im)
        for op in self.ops:
            if op[0] == 'text':
                _, x, y, s, fam, size, wght, col = op
                d.text((x, y), s, font=font(fam, size, wght), fill=col, anchor='la')
            elif op[0] == 'rect':
                _, x0, y0, x1, y1, col = op
                d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], fill=col)
            else:
                _, path, x, y, w, h = op
                im.paste(Image.open(path).convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
        return im

    def html(self, H):
        f64 = lambda p: base64.b64encode(open(os.path.join(FONTS, p), 'rb').read()).decode()
        out = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>card ' + self.name + '</title><style>',
               f"@font-face{{font-family:Inter;src:url(data:font/woff2;base64,{f64('inter.woff2')}) format('woff2');font-weight:100 900}}",
               f"@font-face{{font-family:Newsreader;src:url(data:font/woff2;base64,{f64('newsreader.woff2')}) format('woff2');font-weight:200 800}}",
               f'body{{margin:0;background:{C["paper"]}}} .c{{position:relative;width:{W}px;height:{H}px;background:{C["paper"]}}}',
               '.t{position:absolute;white-space:pre;line-height:1}</style></head><body><div class="c">']
        for e, op in zip(self.el, self.ops):
            if op[0] == 'text':
                fam = 'Inter' if op[4] == 'sans' else 'Newsreader'
                out.append(f'<div class="t" data-id="{e["id"]}" style="left:{e["x"]}px;top:{e["y"]}px;font-family:{fam};'
                           f'font-size:{op[5]}px;font-weight:{op[6]};color:{op[7]}">{html.escape(op[3])}</div>')
            elif op[0] == 'rect':
                out.append(f'<div data-id="{e["id"]}" style="position:absolute;left:{e["x"]}px;top:{e["y"]}px;width:{e["w"]}px;'
                           f'height:{e["h"]}px;background:{op[5]}"></div>')
            else:
                b64 = base64.b64encode(open(op[1], 'rb').read()).decode()
                out.append(f'<img data-id="{e["id"]}" alt="{html.escape(e["text"])}" style="position:absolute;left:{op[2]}px;'
                           f'top:{op[3]}px;width:{op[4]}px;height:{op[5]}px" src="data:image/png;base64,{b64}">')
        out.append('</div></body></html>')
        return '\n'.join(out)


def wrap(s, f, width):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def head(c, kicker, y=95, as_of=None):
    c.text('kicker', M, y, kicker, 'sans', 72, 600, C['ink3'], (FIXED, '-', 'kicker'))
    c.text('kicker_date', W - M, y, 'SPONSORS AS OF ' + (as_of or AS_OF).upper(), 'sans', 72, 600, C['ink3'], ('tables/counts.json', '-', 'as_of_main or as_of_wider (last update of the bill status files)'),
           anchor='ra')
    c.rect('kicker_rule', M, y + 105, W - M, y + 109, C['line'], (FIXED, '-', 'hairline'))
    return y + 150


def headline(c, y, plain, accent, size, src, accent_own_line=False):
    """accent_own_line: the accent clause (the money clause) starts a line of its own, so a line never ends inside the join."""
    f = font('serif', size, 650)
    words = [(w, C['ink']) for w in plain.split(' ') if w] + [(w, C['acc_t']) for w in accent.split(' ') if w]
    lines, cur, curw = [], [], 0
    sp = f.getlength(' ')
    first_acc = len([w for w in plain.split(' ') if w])
    for k, (w, col) in enumerate(words):
        ww = f.getlength(w)
        if cur and (curw + sp + ww > W - 2 * M or (accent_own_line and k == first_acc)):
            lines.append(cur); cur, curw = [], 0
        cur.append((w, col)); curw += (sp if len(cur) > 1 else 0) + ww
    lines.append(cur)
    for i, ln in enumerate(lines):
        x = M
        # runs of one colour are drawn as one text piece
        runs = []
        for w, col in ln:
            if runs and runs[-1][1] == col:
                runs[-1][0].append(w)
            else:
                runs.append([[w], col])
        for j, (ws, col) in enumerate(runs):
            s = ' '.join(ws) + (' ' if j < len(runs) - 1 else '')
            x += c.text(f'headline_{i + 1}_{j + 1}', x, y, s, 'serif', size, 650, col, src)
        y += round(size * 1.08)
    return y


def number_block(c, x, y, number, label, kinds, nsize, src_num, src_kinds, label_w):
    c.rect('number_bar', x, y + round(nsize * 0.12), x + 22, y + round(nsize * 0.80), C['acc'], src_num)
    c.text('number', x + 50, y, number, 'serif', nsize, 650, C['ink'], src_num)
    y += round(nsize * 0.86)
    for i, ln in enumerate(wrap(label, font('sans', 76, 400), label_w)):
        c.text(f'number_label_{i + 1}', x, y, ln, 'sans', 76, 400, C['ink2'], src_num)
        y += 92
    y += 18
    for i, (name, val, col) in enumerate(kinds):
        c.rect(f'kind_swatch_{i + 1}', x, y + 14, x + 44, y + 58, C['kinds'][i], src_kinds[i], text=name)
        w = c.text(f'kind_name_{i + 1}', x + 66, y, name, 'sans', 72, 400, C['ink2'], (FIXED, '-', 'kind name'))
        c.text(f'kind_value_{i + 1}', x + 66 + w + 24, y, val, 'sans', 72, 700, C['ink'], src_kinds[i])
        y += 90
    return y


def rows_block(c, y, rows, M_, size, row_h, cols, show_head=True):
    """cols: name_x, bill_x, bill_w, bar_x, bar_w, val_r"""
    nx, bx, bw, barx, barw, valr = cols
    if show_head:
        for eid, x, s, a in [('head_member', M + 52, 'MEMBER', 'la'), ('head_bill', bx, 'BILL', 'la'),
                             ('head_anthropic', barx, "ANTHROPIC'S SIDE", 'la')]:
            c.text(eid, x, y, s, 'sans', 70, 400, C['ink3'], (FIXED, '-', 'column head'), anchor=a)
        y += 88
        c.rect('head_rule', M, y, W - M, y + 4, C['line'], (FIXED, '-', 'hairline'))
        y += 4
    vmax = max(D(M_[r['bioguide']]['total']) for r in rows)
    pad = (row_h - size) // 2
    for i, r in enumerate(rows, 1):
        m = M_[r['bioguide']]
        key = f"member={r['member']}"
        ty = y + pad - round(size * 0.06)
        c.rect(f'r{i}_party', M, y + row_h // 2 - 15, M + 30, y + row_h // 2 + 15, C[r['party']], ('tables/set_members.tsv', key, 'party'),
               text=r['party'])
        c.text(f'r{i}_ps', M + 52, ty, f"{r['party']}-{r['state']}", 'sans', size, 400, C['ink3'],
               ('tables/set_members.tsv', key, 'party, state'), maxw=nx - M - 52 - 14)
        c.text(f'r{i}_name', nx, ty, r['member'], 'sans', size, 600, C['ink'], ('tables/set_members.tsv', key, 'member'),
               maxw=bx - nx - 24)
        dag = '\u2020' if r['only_frontier'] == 'yes' else ''
        c.text(f'r{i}_bill', bx, ty, r['bill_card'] + dag, 'sans', size, 400, C['ink2'],
               ('tables/set_members.tsv', key, 'bill_card' + (', only_frontier' if dag else '')), maxw=bw)
        x = barx
        bh = round(row_h * 0.46)
        by = y + (row_h - bh) // 2
        c.rect(f'r{i}_track', barx, by, barx + barw, by + bh, C['soft'], (FIXED, '-', 'track: the scale, the largest total'))
        for k, col in enumerate(KIND_COLS):
            v = D(m[col])
            if v > 0:
                seg = float(v / vmax) * barw
                c.rect(f'r{i}_bar_{k + 1}', x, by, x + seg, by + bh, C['kinds'][k], ('tables/money.tsv', key, col), text=m[col])
                x += seg
        c.text(f'r{i}_value', valr, ty, usd(m['total']), 'sans', size, 700 if D(m['total']) > 0 else 400,
               C['ink'] if D(m['total']) > 0 else C['ink3'], ('tables/money.tsv', key, 'total'),
               anchor='ra', maxw=valr - (barx + barw) - 10)
        y += row_h
        if i < len(rows):
            c.rect(f'r{i}_rule', M, y - 2, W - M, y + 1, C['line'], (FIXED, '-', 'hairline'))
    return y


def frontier_note(c, y, of, total):
    """The note for the members who are on no bill of the set but the FRONTIER Act (H.R. 9925)."""
    # two sentences, each starting a line, so "Without them:" is never split from what it is the total of
    ss = ['\u2020 Only on H.R. 9925 (FRONTIER Act), which requires audits.', f'Without them: {of}, {usd(total)}.']
    for i, ln in enumerate([l for s in ss for l in wrap(s, font('sans', 70, 400), W - 2 * M)], 1):
        c.text(f'frontier_note_{i}', M, y, ln, 'sans', 70, 400, C['ink3'],
               ('tables/counts.json', '-', 'without the FRONTIER Act: count and total'))
        y += 84
    return y


def foot(c, y, lines):
    lines = [(ln, b) for s0, b in lines for ln in wrap(s0, font('sans', 70, 700 if b else 400), W - 2 * M)]
    for i, (s, bold) in enumerate(lines, 1):
        c.text(f'foot_{i}', M, y, s, 'sans', 70, 700 if bold else 400, C['ink'] if bold else C['ink3'], (FIXED, '-', 'foot'),
               maxw=W - 2 * M)
        y += 88
    return y


def build(which, rows, M_, cnt):
    c = Card(which)
    src_cnt = ('tables/counts.json', '-', 'set_count' if which == 'R' else 'n_40000')
    if which == 'R':
        n, total = cnt['set_count'], cnt['total_printed']
        kinds_tot = [cnt['total_employees'], cnt['total_pac'], cnt['total_lobbyists']]
        kcols = ['total_employees', 'total_pac', 'total_lobbyists']
        y = head(c, WIDER_KICKER)
        y = headline(c, y, f'{n} members of Congress back bills that would make AI companies', 'test or audit their models.', 124,
                     src_cnt)
        y += 20
        top = y
        yl = number_block(c, M, y, usd(total), f"from Anthropic's side to these {n} since {SINCE}",
                          [(KIND_NAMES[i], usd(kinds_tot[i]), None) for i in range(3)], 250,
                          ('tables/counts.json', '-', 'total_printed'), [('tables/counts.json', '-', k) for k in kcols], 1280)
        cx, cw = 1640, W - M - 1640
        crop = P('anthropic_page', 'crop_480.png')
        h = c.image('crop', crop, cx, top + 10, cw, ('anthropic_page/crop_480.json', '-', 'marked'))
        yy = top + 10 + h + 22
        for i, ln in enumerate(wrap(PAGE_LABEL, font('sans', 70, 400), cw), 1):
            c.text(f'crop_label_{i}', cx, yy, ln, 'sans', 70, 400, C['ink3'], ('anthropic_page/INDEX.tsv', 'anthropic_expanding_safeguards_ai_research', 'address'))
            yy += 84
        y = max(yl, yy) + 12
        y = rows_block(c, y, rows, M_, 70, 72, (400, 1180, 620, 1840, 640, W - M))
        y += 22
        y = frontier_note(c, y, f"the {cnt['set_count_without_frontier_act']} members of the main set", cnt['total_without_frontier_act'])
        y += 14
        y = foot(c, y, [("A person's gift is that person's own money.", True),
                        (f'Sponsors and cosponsors as of {AS_OF}. ' + FOOT_DATES, False)])
    else:
        n, total = cnt['n_40000'], cnt['total_40000']
        kinds_tot = [cnt['employees_40000'], cnt['pac_40000'], cnt['lobbyists_40000']]
        kcols = ['employees_40000', 'pac_40000', 'lobbyists_40000']
        y = head(c, WIDER_KICKER)
        y = headline(c, y, f"{n} of the {cnt['set_count']} members of Congress who back bills to make AI companies test or audit their models",
                     "got $40,000 or more each from Anthropic's side.", 112, src_cnt, accent_own_line=True)
        y += 40
        yl = number_block(c, M, y, usd(total), f"from Anthropic's side to these {n} since {SINCE}",
                          [(KIND_NAMES[i], usd(kinds_tot[i]), None) for i in range(3)], 250,
                          ('tables/counts.json', '-', 'total_40000'), [('tables/counts.json', '-', k) for k in kcols], 1300)
        y = yl + 40
        crop = P('anthropic_page', 'crop_1200.png')
        c.rect('crop_panel', M - 10, y - 10, W - M + 10, y + 10 + round(Image.open(crop).height * (W - 2 * M) / Image.open(crop).width),
               C['soft'], (FIXED, '-', 'the crop’s mat'))
        h = c.image('crop', crop, M, y, W - 2 * M, ('anthropic_page/crop_1200.json', '-', 'marked'))
        y += h + 30
        c.text('crop_label_1', M, y, PAGE_LABEL, 'sans', 70, 400, C['ink3'],
               ('anthropic_page/INDEX.tsv', 'anthropic_expanding_safeguards_ai_research', 'address'), maxw=W - 2 * M)
        y += 130
        y = rows_block(c, y, rows, M_, 76, 128, (410, 1180, 640, 1860, 540, W - M))
        y += 30
        y = frontier_note(c, y, f"the {cnt['n_40000_without_frontier_act']} members of the main set at $40,000 or more", cnt['total_40000_without_frontier_act'])
        y += 26
        y = foot(c, y, [("A person's gift is that person's own money.", True),
                        (f'Sponsors and cosponsors as of {AS_OF}. ' + FOOT_DATES, False)])
    H = y + 40
    return c, H


MAIN_KICKER = "A GOVERNMENT CHECK ON AI MODELS"
# the wider set's kicker: its left part is cut to the set's name so that "SPONSORS AS OF DEC. 15, 2026" fits on its right (the keeper's points of Dec. 19, 2026)
WIDER_KICKER = "BILLS TO TEST AI MODELS"


def main_rows(c, y, rows, M_, name_size, sub_size, row_h, cols):
    """Two lines a row: the name, and under it party-state and the bill; the bar and the dollars."""
    barx, barw, valr = cols
    for eid, x, s_, a in [('head_member', M + 52, 'MEMBER · BILL', 'la'), ('head_anthropic', barx, "ANTHROPIC'S SIDE", 'la')]:
        c.text(eid, x, y, s_, 'sans', 70, 400, C['ink3'], (FIXED, '-', 'column head'), anchor=a)
    y += 88
    c.rect('head_rule', M, y, W - M, y + 4, C['line'], (FIXED, '-', 'hairline'))
    y += 4
    vmax = max(D(M_[r['bioguide']]['total']) for r in rows)
    gap = round(sub_size * 0.2) - 4   # 10 px at 70: the two lines centred with about 9 px clear of each rule
    for i, r in enumerate(rows, 1):
        m = M_[r['bioguide']]
        key = f"member={r['member']}"
        # centre the letters, not the font boxes: from the name's cap top to the second line's baseline
        ct = font('sans', name_size, 600).getbbox('M', anchor='la')[1]
        sb = font('sans', sub_size, 400).getbbox('M', anchor='la')[3]
        block = name_size + gap + sb - ct
        ty = y + (row_h - block) // 2 - ct
        c.rect(f'r{i}_party', M, ty + name_size // 2 - 15, M + 30, ty + name_size // 2 + 15, C[r['party']],
               ('tables/set_members.tsv', key, 'party'), text=r['party'])
        c.text(f'r{i}_name', M + 52, ty, r['member'], 'sans', name_size, 600, C['ink'], ('tables/set_members.tsv', key, 'member'),
               maxw=barx - M - 52 - 40)
        sy = ty + name_size + gap
        w = c.text(f'r{i}_ps', M + 52, sy, f"{r['party']}-{r['state']} ·", 'sans', sub_size, 400, C['ink3'],
                   ('tables/set_members.tsv', key, 'party, state'))
        c.text(f'r{i}_bill', M + 52 + w + 20, sy, r['bill_checks_models'], 'sans', sub_size, 400, C['ink2'],
               ('tables/set_members.tsv', key, 'bill_checks_models'), maxw=barx - (M + 52 + w + 20) - 40)
        bh = round(row_h * 0.36)
        by = y + (row_h - bh) // 2
        c.rect(f'r{i}_track', barx, by, barx + barw, by + bh, C['soft'], (FIXED, '-', 'track: the scale, the largest total'))
        x = barx
        for k, col in enumerate(KIND_COLS):
            v = D(m[col])
            if v > 0:
                seg = float(v / vmax) * barw
                c.rect(f'r{i}_bar_{k + 1}', x, by, x + seg, by + bh, C['kinds'][k], ('tables/money.tsv', key, col), text=m[col])
                x += seg
        vy = y + (row_h - name_size) // 2 - round(name_size * 0.06)
        c.text(f'r{i}_value', valr, vy, usd(m['total']), 'sans', name_size, 700 if D(m['total']) > 0 else 400,
               C['ink'] if D(m['total']) > 0 else C['ink3'], ('tables/money.tsv', key, 'total'),
               anchor='ra', maxw=valr - (barx + barw) - 10)
        y += row_h
        if i < len(rows):
            c.rect(f'r{i}_rule', M, y - 2, W - M, y + 1, C['line'], (FIXED, '-', 'hairline'))
    return y


def main_foot(c, y, cnt, first):
    # the FRONTIER sentence and the dates run as one wrapped paragraph (one line shorter than two blocks), so the
    # roster's rows keep their full line gap within 1.25 times the width
    rest = (f"Not counted here: {cnt['frontier_only_count']} more members, on the FRONTIER Act, which requires audits and would bar new "
            f"State rules. Sponsors and cosponsors as of {AS_OF_MAIN}. " + FOOT_DATES)
    lines = [(first, True)] + [(ln, False) for ln in wrap(rest, font('sans', 70, 400), W - 2 * M)]
    for i, (s_, bold) in enumerate(lines, 1):
        c.text(f'foot_{i}', M, y, s_, 'sans', 70, 700 if bold else 400, C['ink'] if bold else C['ink3'],
               ('tables/counts.json', '-', 'frontier_only_count') if i in (2, 3) else (FIXED, '-', 'foot'), maxw=W - 2 * M)
        y += 88
    return y


def build_main(which, rows, M_, cnt):
    c = Card(which)
    if which == 'MAIN_roster':
        n, total = cnt['main_count'], cnt['main_total']
        kcols = ['main_employees', 'main_pac', 'main_lobbyists']
        src_cnt = ('tables/counts.json', '-', 'main_count')
        y = head(c, MAIN_KICKER, as_of=AS_OF_MAIN)
        y = headline(c, y, f'{n} members of Congress back bills that would put AI models',
                     'through a government check.', 124, src_cnt)
        y += 20
        top = y
        yl = number_block(c, M, y, usd(total), f"from Anthropic's side to these {n} since {SINCE}",
                          [(KIND_NAMES[i], usd(cnt[kcols[i]]), None) for i in range(3)], 220,
                          ('tables/counts.json', '-', 'main_total'), [('tables/counts.json', '-', k) for k in kcols], 1280)
        cx, cw = 1800, W - M - 1800
        h = c.image('crop', P('anthropic_page', 'crop_480.png'), cx, top + 10, cw, ('anthropic_page/crop_480.json', '-', 'marked'))
        yy = top + 10 + h + 22
        for i, ln in enumerate(wrap(PAGE_LABEL, font('sans', 70, 400), cw), 1):
            c.text(f'crop_label_{i}', cx, yy, ln, 'sans', 70, 400, C['ink3'], ('anthropic_page/INDEX.tsv', 'anthropic_expanding_safeguards_ai_research', 'address'))
            yy += 84
        y = max(yl, yy) + 12
        y = main_rows(c, y, rows, M_, 88, 70, 163, (1640, 720, W - M))
        first = "A person's gift is that person's own money."
    else:
        n, total = cnt['main_n_40000'], cnt['main_total_40000']
        kcols = ['main_employees_40000', 'main_pac_40000', 'main_lobbyists_40000']
        src_cnt = ('tables/counts.json', '-', 'main_n_40000')
        y = head(c, MAIN_KICKER, as_of=AS_OF_MAIN)
        y = headline(c, y, f"{n} of the {cnt['main_count']} members of Congress who back bills that would put AI models through a government check",
                     "got $40,000 or more each from Anthropic's side.", 104, src_cnt, accent_own_line=True)
        y += 20
        yl = number_block(c, M, y, usd(total), f"from Anthropic's side to these {n} since {SINCE}",
                          [(KIND_NAMES[i], usd(cnt[kcols[i]]), None) for i in range(3)], 250,
                          ('tables/counts.json', '-', 'main_total_40000'), [('tables/counts.json', '-', k) for k in kcols], 1300)
        y = yl + 40
        crop = P('anthropic_page', 'crop_1200.png')
        c.rect('crop_panel', M - 10, y - 10, W - M + 10, y + 10 + round(Image.open(crop).height * (W - 2 * M) / Image.open(crop).width),
               C['soft'], (FIXED, '-', 'the crop’s mat'))
        h = c.image('crop', crop, M, y, W - 2 * M, ('anthropic_page/crop_1200.json', '-', 'marked'))
        y += h + 30
        c.text('crop_label_1', M, y, PAGE_LABEL, 'sans', 70, 400, C['ink3'],
               ('anthropic_page/INDEX.tsv', 'anthropic_expanding_safeguards_ai_research', 'address'), maxw=W - 2 * M)
        y += 140   # more room under the crop's label (the keeper, Dec. 19, 2026)
        y = main_rows(c, y, rows, M_, 100, 76, 200, (1660, 700, W - M))
        first = "A person's gift is that person's own money."
    y += 10
    y = main_foot(c, y, cnt, first)
    return c, y + 40


def write_elements(c, path):
    keys = ['id', 'kind', 'text', 'x', 'y', 'w', 'h', 'size', 'colour', 'table', 'row', 'column']
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(keys)
        for e in c.el:
            w.writerow([e[k] for k in keys])


def main():
    rd = lambda p: list(csv.DictReader(open(P(p), encoding='utf-8'), delimiter='\t'))
    rows = rd('tables/set_members.tsv')
    M_ = {m['bioguide']: m for m in rd('tables/money.tsv')}
    cnt = json.load(open(P('tables', 'counts.json'), encoding='utf-8'))
    global AS_OF, AS_OF_MAIN
    AS_OF, AS_OF_MAIN = day(cnt['as_of_wider']), day(cnt['as_of_main'])
    os.makedirs(P('views'), exist_ok=True)
    made, allel = {}, []
    main_set_rows = [r for r in rows if r['main_set'] == 'yes']
    for which, rs in [('MAIN_roster', main_set_rows), ('MAIN_40k', [r for r in main_set_rows if D(M_[r['bioguide']]['total']) >= 40000]),
                      ('R', rows), ('N', [r for r in rows if D(M_[r['bioguide']]['total']) >= 40000])]:
        c, H = (build_main if which.startswith('MAIN') else build)(which, rs, M_, cnt)
        im = c.render(H)
        im.save(P(f'card_{which}.png'), optimize=True)
        open(P(f'card_{which}.html'), 'w', encoding='utf-8').write(c.html(H))
        write_elements(c, P(f'elements_{which}.tsv'))
        for vw in (1200, 430, 390):
            im.resize((vw, round(H * vw / W)), Image.LANCZOS).save(P('views', f'card_{which}_{vw}.png'), optimize=True)
        made[which] = im
        allel.extend(dict(e, card=which) for e in c.el)
        print(f'card_{which}: {W} x {H} ({H / W:.3f}), {len(c.el)} elements')
    # elements.tsv: the four cards' elements in one table, a first column card (the four elements_*.tsv stay beside it)
    keys = ['card', 'id', 'kind', 'text', 'x', 'y', 'w', 'h', 'size', 'colour', 'table', 'row', 'column']
    with open(P('elements.tsv'), 'w', encoding='utf-8', newline='') as f:
        w_ = csv.writer(f, delimiter='\t', lineterminator='\n')
        w_.writerow(keys)
        for e in allel:
            w_.writerow([e[k] for k in keys])
    # contact sheet: the two ways side by side, wider than tall
    a, b = made['R'], made['N']
    s = 0.4
    sheet = Image.new('RGB', (round((a.width + b.width) * s) + 180, round(max(a.height, b.height) * s) + 120), C['paper'])
    sheet.paste(a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS), (60, 60))
    sheet.paste(b.resize((round(b.width * s), round(b.height * s)), Image.LANCZOS), (120 + round(a.width * s), 60))
    sheet.save(P('contact_sheet.png'), optimize=True)
    # contact sheet of the four: the main cards first, a caption under each
    caps = [('MAIN_roster', f"MAIN · every member of the main set: {cnt['main_count']}"),
            ('MAIN_40k', f"MAIN · those at $40,000 or more: {cnt['main_n_40000']}"),
            ('R', f"ALTERNATE · the wider set (with the FRONTIER Act): {cnt['set_count']}"),
            ('N', f"ALTERNATE · the wider set at $40,000 or more: {cnt['n_40000']}")]
    s = 0.3
    cw, chh = round(W * s), round(max(im.height for im in made.values()) * s)
    gap, caph = 60, 120
    sheet = Image.new('RGB', (gap + 4 * (cw + gap), gap + chh + caph + gap), C['paper'])
    d = ImageDraw.Draw(sheet)
    for i, (k, cap) in enumerate(caps):
        im = made[k]
        x = gap + i * (cw + gap)
        sheet.paste(im.resize((cw, round(im.height * s)), Image.LANCZOS), (x, gap))
        d.text((x, gap + chh + 30), cap, font=font('sans', 30, 600), fill=C['ink2'], anchor='la')
    sheet.save(P('contact_sheet_4.png'), optimize=True)


def day(iso):
    y, m, d_ = iso.split('-')
    mon = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(m) - 1]
    return f'{mon} {int(d_)}, {y}'


if __name__ == '__main__':
    main()
