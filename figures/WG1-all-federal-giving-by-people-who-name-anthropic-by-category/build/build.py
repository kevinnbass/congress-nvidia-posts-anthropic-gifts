"""WG1: all federal giving by people who name Anthropic as employer, by category. Draws the card with PIL and the bundled Inter fonts.

  --elements   writes elements.tsv: every text of the card composed from record/categories.tsv and record/super_pac_top5.tsv
  --draw       reads elements.tsv and record/, lays the card out, writes figure.png (3000 px wide), figure.html (the same
               boxes, positioned, fonts written into the page) and layout.tsv (every text line and every bar: place, size)
  --outdir D   where --draw writes (default: the entry folder)
  --plant P    draws a fault for the checks to find: bar (one bar 5% long), small (one text at 60 px), overlap (a text over
               another), margin (a text past the edge), text (a drawn text that differs from its element), thinbar (the thin row
               drawn with a bar, as round 3 drew it: it has none; its dollars and share carry its size), tick (the thin row's
               bar drawn as a short tick under its label), spill (the big number's band too short for its text), footsmall (the date line drawn smaller than the posted TL1 card's foot)
Reads only this entry's folder.   --texts D    writes claim.txt, claim_numbers.tsv, walkthrough.txt, walkthrough_numbers.tsv, NOTES_DRAFT.txt into D
Usage: python3 -I -B build/build.py --elements | --draw [--outdir D] [--plant P] [--texts D]"""
import argparse, csv, html, sys
from base64 import b64encode
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_HALF_DOWN
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
E = HERE.parent
W, M = 3000, 80
PAPER, INK, MUTED, RED, TINT, RULE, GREY = '#f6f3ec', '#1c1d1b', '#4f524a', '#c8102e', '#f6dede', '#cfcabe', '#8a8a80'
FONTS = {400: 'Inter-Regular.otf', 700: 'Inter-Bold.otf', 800: 'Inter-ExtraBold.otf'}
LMAX = 1840          # the longest bar, in pixels: the largest category
BARH = 72            # every bar's height, the thin row's included
TL1_FOOT = 64        # the foot type of the posted TL1 card: 32 px on its 1500-px page, so 64 px on a 3000-px picture
FOOT_TRUE = 76       # the date line and what is not in the count: not smaller than TL1_FOOT; the other foot lines 70 px (9 px at 390)
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
def usd(x): return f'${D(x):,.2f}'
def B_plus(s): return D(s.replace('$', '').replace(',', '')) + 1
def day(s): y, m, d = s.split('-'); return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'
def about(n): return int((D(n) / 10).quantize(D(1), ROUND_HALF_DOWN)) * 10   # the nearest ten, the half going down: the names as filed are an upper bound on the people
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
def word(n): return WORDS[n] if 0 <= n < len(WORDS) else f'{n:,}'
def first_sentence(t):
    """The first sentence: up to the first '. ' that does not close an abbreviated month."""
    import re
    return re.split(r'(?<!\b(?:Jan|Feb|Aug|Oct|Nov|Dec))(?<!\bSept)\. ', t, maxsplit=1)[0].rstrip('.') + '.'


def compose():
    """Every text of the card, with what it rests on. Numbers only from record/."""
    C = {r['key']: r for r in tsv(E / 'record/categories.tsv')}
    T5 = tsv(E / 'record/super_pac_top5.tsv')
    tot = C['total']; total, givers = D(tot['usd']), int(tot['givers'])
    ab = about(givers)
    mem = D(C['members']['usd'])
    assert mem * 2 < total, 'members are not less than half'
    el = []
    a = lambda i, k, t, r: el.append((i, k, t, r))  # noqa: E731
    a('kicker', 'text', 'ALL FEDERAL GIFTS ON FILE SINCE JAN. 1, 2025, BY CATEGORY', 'record/categories.tsv; record/dates.tsv')
    a('title', 'text', f'About {ab} people who name Anthropic as employer gave ${total / 1000000:.1f} million in federal political gifts '
      f'since Jan. 1, 2025. Less than half went to committees linked to members of Congress.', f'categories total usd {total:.2f}, givers {givers} (about {ab}); members {mem:.2f} < half')
    a('big.num', 'text', usd(total), 'categories total usd')
    a('big.label', 'text', f'from about {ab} people', f'categories total givers {givers}')
    a('big.sub', 'text', 'federal gifts dated Jan. 1, 2025 or later, every category', 'record/wide_final.tsv: the four parts, period 2025 on, basis on the line, refunded money taken out and a campaign\'s share of a gift to its joint committee held on a second line taken out, cents of filed amounts in')
    a('rows.head', 'text', 'BY CATEGORY, LARGEST FIRST · BARS ON ONE SCALE', 'record/categories.tsv order')
    a('rows.right', 'text', 'DOLLARS · SHARE OF THE WHOLE · PEOPLE', 'record/categories.tsv usd, share_pct, givers')
    a('rows.note', 'text', 'A person can stand in several rows.', 'record/categories.tsv givers counted per row')
    for k in ('members', 'super_hybrid', 'candidates', 'party', 'joint_other', 'company_pac', 'other_pacs'):
        r = C[k]
        a(f'r.{k}.name', 'text', r['label'], f'record/categories.tsv {k} label; record/CATEGORY_MAP.tsv')
        a(f'r.{k}.usd', 'text', usd(r['usd']), f'record/categories.tsv {k} usd')
        a(f'r.{k}.meta', 'text', f"{r['share_pct']}% · {int(r['givers']):,} people", f'record/categories.tsv {k} share_pct, givers')
        a(f'r.{k}.bar', 'bar', f"{D(r['usd']):.2f}", f'record/categories.tsv {k} usd; scale 0 to members')
        if k == 'super_hybrid':
            a('r.super_hybrid.note', 'text', 'Committees that may take gifts of any size', 'record/CATEGORY_MAP.tsv super_hybrid what_it_holds')
            a('t5.head', 'text', 'THE FIVE LARGEST SINGLE GIFTS IN THIS ROW', 'record/super_pac_top5.tsv; record/super_pac_row_lines.tsv')
            for i, t in enumerate(T5, 1):
                a(f't5.{i}.name', 'text', t['name_on_card'], f'record/super_pac_top5.tsv rank {i}' + ('' if t['name_on_card'] == t['name_as_filed'] else f" (filed \"{t['name_as_filed']}\"; the same person by record/person_alias.tsv)"))
                a(f't5.{i}.date', 'text', day(t['date']), f'record/super_pac_top5.tsv rank {i}')
                a(f't5.{i}.cmte', 'text', t['committee_as_filed'], f'record/super_pac_top5.tsv rank {i} ({t["committee_id"]})')
                a(f't5.{i}.usd', 'text', usd(t['usd']), f'record/super_pac_top5.tsv rank {i}')
            s5 = sum(D(t['usd']) for t in T5)
            a('t5.sum', 'text', f"These five: {usd(s5)} of the row's {usd(r['usd'])}.", 'record/super_pac_top5.tsv usd summed; categories super_hybrid usd')
    c1, cn, c2, cc = C['conduit_members'], C['conduit_nominee'], C['conduit_unstated'], C['conduit']
    cu = D(cc['usd'])
    assert D(c1['usd']) + D(cn['usd']) + D(c2['usd']) == cu
    a('r.conduit.name', 'text', cc['label'], 'record/categories.tsv conduit label')
    a('r.conduit.usd', 'text', usd(cu), 'record/categories.tsv conduit usd (conduit_members + conduit_nominee + conduit_unstated)')
    a('r.conduit.meta', 'text', f"{cc['share_pct']}% · {int(cc['givers'])} people", 'record/categories.tsv conduit share_pct, givers (people recounted from the lines of the three parts)')
    a('r.conduit.note', 'text', f"{word(int(c1['lines'])).capitalize()} {c1['label'][0].lower() + c1['label'][1:]}, {usd(c1['usd'])}; "
      f"{word(int(cn['lines']))} {cn['label'][0].lower() + cn['label'][1:]}, {usd(cn['usd'])}; "
      f"{word(int(c2['lines']))} {c2['label'][0].lower() + c2['label'][1:]}, {usd(c2['usd'])}.", 'record/categories.tsv conduit_members, conduit_nominee, conduit_unstated (label, lines, usd)')
    DT = {r['field']: r['value'] for r in tsv(E / 'record/dates.tsv')}
    sc = DT['scope_sentence']
    assert 'dated Jan. 1, 2025 or later' in sc and DT['filings_phrase'] in sc and 'each gift once' in sc and 'refunded money out' in sc, sc
    f1 = f"Gifts dated Jan. 1, 2025 or later, {DT['filings_phrase']}" + (f"; refunds read also in reports received {DT['refunds_received']}" if DT['refunds_received'] else '') + '.'
    a('foot.1', 'text', f1, f"record/dates.tsv (the ruling, {DT['section']})")
    a('foot.2', 'text', 'Lines that name Anthropic as employer; each gift once; refunded money out.', "the study owner's ruling, words (record/dates.tsv scope_sentence)")
    a('foot.3', 'text', f"Not in the count: gifts under $200 given straight to a committee; state and local gifts; gifts in {DT['not_in_after']}.", "the study owner's ruling, what the table is short of; record/dates.tsv not_in_after")
    a('foot.4', 'text', "Sources: FEC filings (the FEC's bulk file of Nov. 22, 2026 and electronic filings). Rows, code and sources: the repository "
      'linked with this picture. Made by scripts and AI models; not checked by a person.', 'sources.tsv')
    return el


_F = {}
def font(w, s):
    if (w, s) not in _F: _F[(w, s)] = ImageFont.truetype(str(HERE / 'fonts' / FONTS[w]), s)
    return _F[(w, s)]


GLUE = ('every category', 'Jan. 1, 2025 or later', 'Jan. 1, 2025', 'members of', 'members\' committees', 'ActBlue itself') + tuple(f'{m} ' for m in MONTHS)


def wrap(t, w, s, width):
    """Breaks at spaces only, never inside a phrase of GLUE."""
    for g in GLUE: t = t.replace(g, g.replace(' ', '\u00a0'))
    f, out, cur = font(w, s), [], ''
    for word in t.split(' '):
        word = word.replace('\u00a0', ' ')
        nxt = (cur + ' ' + word).strip()
        if cur and f.getlength(nxt) > width: out.append(cur); cur = word
        else: cur = nxt
    out.append(cur)
    return out


class Card:
    def __init__(s): s.items = []   # (kind, el, x, y, w, h, size, weight, color, text, align)
    def text(s, el, t, x, y, size, weight=400, color=INK, width=None, align='left', lh=1.22):
        lines = wrap(t, weight, size, width) if width else [t]
        f = font(weight, size)
        for i, ln in enumerate(lines):
            lw = f.getlength(ln)
            xx = x - lw if align == 'right' else x
            s.items.append(('text', el, round(xx), round(y + i * size * lh), round(lw), round(size * lh), size, weight, color, ln, i))
        return y + len(lines) * size * lh
    def box(s, el, x, y, w, h, color, kind='bar'):
        s.items.append((kind, el, round(x), round(y), round(w), round(h), 0, 0, color, '', 0))


def layout(S, B, plant=''):
    c = Card(); y = 70
    y = c.text('kicker', S['kicker'], M, y, 70, 700, RED, width=W - 2 * M) + 24
    ts = 112
    while len(wrap(S['title'], 800, ts, W - 2 * M)) > 3: ts -= 2
    y = c.text('title', S['title'], M, y, ts, 800, INK, width=W - 2 * M, lh=1.14) + 40
    nx = M + 50 + font(800, 220).getlength(S['big.num']) + 70
    nsub = len(wrap(S['big.sub'], 400, 72, W - M - 40 - nx))
    BH = 380 if plant == 'spill' else max(380, round(180 + nsub * 72 * 1.22 + 50))   # the band holds every line of its text
    c.box('big.box', M, y, W - 2 * M, BH, TINT, 'tint')
    c.text('big.num', S['big.num'], M + 50, y + (BH - 270) / 2 + 10, 220, 800, RED)
    c.text('big.label', S['big.label'], nx, y + 70, 84, 700, INK)
    c.text('big.sub', S['big.sub'], nx, y + 180, 72, 400, INK, width=W - M - 40 - nx)
    y += BH + 60
    c.box('rule.top', M, y, W - 2 * M, 8, INK, 'rule'); y += 34
    c.text('rows.head', S['rows.head'], M, y, 70, 700, MUTED); y += 90
    c.text('rows.note', S['rows.note'], M, y, 70, 400, MUTED)
    c.text('rows.right', S['rows.right'], W - M, y, 70, 700, MUTED, align='right'); y += 120
    top = D(B['r.members.bar'])
    order = ['members', 'super_hybrid', 'candidates', 'party', 'joint_other', 'company_pac', 'other_pacs', 'conduit']
    for k in order:
        c.box(f'rule.{k}', M, y - 26, W - 2 * M, 3, RULE, 'rule')
        y2 = c.text(f'r.{k}.name', S[f'r.{k}.name'], M, y, 84, 700, INK, width=W - 2 * M - font(700, 84).getlength(S[f'r.{k}.usd']) - 60)
        c.text(f'r.{k}.usd', S[f'r.{k}.usd'], W - M, y, 84, 700, INK, align='right')
        by = max(y2, y + 84 * 1.22) + 14
        # the thin row has no bar (the owner, round 4): on the common scale it is a hairline that reads as a stray stroke; its
        # dollars and share carry its size. The planted faults draw one, to show that the checks refuse it.
        L = float(D(B[f'r.{k}.bar'] if f'r.{k}.bar' in B else S[f'r.{k}.usd'].replace('$', '').replace(',', '')) / top) * LMAX
        if plant == 'bar' and k == 'candidates': L *= 1.05
        if plant == 'tick' and k == 'conduit': c.box(f'r.{k}.bar', M, y2 - 40, L, 30, INK)
        elif plant == 'thinbar' and k == 'conduit': c.box(f'r.{k}.bar', M, by, L, BARH, INK)
        elif f'r.{k}.bar' in B: c.box(f'r.{k}.bar', M, by, L, BARH, RED if k == 'members' else INK)
        c.text(f'r.{k}.meta', S[f'r.{k}.meta'], W - M, by - 2, 76, 400, INK, align='right')
        y = by + BARH + 60
        if k == 'conduit':
            y = c.text('r.conduit.note', S['r.conduit.note'], M, y - 30, 70, 400, MUTED, width=W - 2 * M) + 20
        if k == 'super_hybrid':
            y = c.text('r.super_hybrid.note', S['r.super_hybrid.note'], M, y - 30, 70, 400, MUTED) + 20
            bx = M; th = 70 * 1.22
            c.box('t5.box', bx, y, W - 2 * M, 90 + 5 * (th + 14) + 130, TINT, 'tint')
            c.text('t5.head', S['t5.head'], bx + 40, y + 30, 70, 700, MUTED)
            ty = y + 30 + 100
            for i in range(1, 6):
                c.text(f't5.{i}.name', S[f't5.{i}.name'], bx + 40, ty, 70, 700, INK)
                c.text(f't5.{i}.date', S[f't5.{i}.date'], bx + 900, ty, 70, 400, INK)
                c.text(f't5.{i}.cmte', S[f't5.{i}.cmte'], bx + 1480, ty, 70, 400, INK)
                c.text(f't5.{i}.usd', S[f't5.{i}.usd'], W - M - 40, ty, 70, 700, INK, align='right')
                ty += th + 14
            c.text('t5.sum', S['t5.sum'], bx + 40, ty + 10, 70, 700, RED)
            y = y + 90 + 5 * (th + 14) + 130 + 70
    y += 10
    c.box('rule.foot', M, y, W - 2 * M, 8, INK, 'rule'); y += 40
    for i in range(1, 5):
        fs = FOOT_TRUE if i in (1, 3) else 70
        if plant == 'footsmall' and i == 1: fs = TL1_FOOT - 2
        y = c.text(f'foot.{i}', S[f'foot.{i}'], M, y, fs, 700 if i < 4 else 400, INK if i < 4 else MUTED, width=W - 2 * M) + 14
    H = int(y + 60)
    if plant == 'small': c.items.append(('text', 'foot.4', M, H - 50, 300, 40, 60, 400, MUTED, 'Rows, code', 9))
    if plant == 'overlap': c.items.append(('text', 'r.party.usd', M + 20, c.items[1][3], 400, 100, 84, 700, INK, S['r.party.usd'], 9))
    if plant == 'margin': c.items.append(('text', 'r.party.usd', W - 60, 900, 500, 100, 84, 700, INK, S['r.party.usd'], 9))
    if plant == 'text':
        i = next(j for j, it in enumerate(c.items) if it[1] == 'r.party.usd')
        it = list(c.items[i]); it[9] = usd(B_plus(it[9])); c.items[i] = tuple(it)
    return c, H


def draw(c, H, out):
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    for kind in ('tint', 'rule', 'bar', 'text'):
        for it in c.items:
            k, el, x, y, w, h, size, wt, col, t, _ = it
            if k != kind: continue
            if k == 'text': d.text((x, y), t, font=font(wt, size), fill=col)
            else: d.rectangle([x, y, x + max(w, 1) - 1, y + h - 1], fill=col)
    im.save(out / 'figure.png', optimize=True)
    with open(out / 'layout.tsv', 'w', encoding='utf-8') as f:
        f.write('kind\telement_id\tx\ty\tw\th\tsize\tweight\tcolor\ttext\tline\n')
        for it in c.items: f.write('\t'.join(str(v) for v in it) + '\n')
    ff = '\n'.join(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b64encode((HERE / "fonts" / n).read_bytes()).decode()}) format("opentype")}}' for w, n in FONTS.items())
    parts = []
    for k, el, x, y, w, h, size, wt, col, t, ln in c.items:
        if k == 'text':
            parts.append(f'<div class="t" data-el="{el}" data-line="{ln}" style="left:{x}px;top:{y}px;font-size:{size}px;font-weight:{wt};color:{col}">{html.escape(t)}</div>')
        else:
            parts.append(f'<div class="{k}" data-el="{el}" style="left:{x}px;top:{y}px;width:{max(w, 1)}px;height:{h}px;background:{col}"></div>')
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>All federal giving by people who name Anthropic as employer, by category</title>'
            f'<style>{ff}\nbody{{margin:0;background:{PAPER}}}#card{{position:relative;width:{W}px;height:{H}px;background:{PAPER};font-family:"Card Inter",Inter,sans-serif}}'
            f'#card>div{{position:absolute}}.t{{white-space:pre;line-height:1.22;font-kerning:normal}}</style></head>'
            f'<body><div id="card">\n' + '\n'.join(parts) + '\n</div></body></html>\n')
    (out / 'figure.html').write_text(page, encoding='utf-8')


def texts(out):
    """claim.txt, claim_numbers.tsv, walkthrough.txt, walkthrough_numbers.tsv and NOTES_DRAFT.txt, made from elements.tsv and record/ only."""
    import re
    S = {r['element_id']: r['text'] for r in tsv(E / 'elements.tsv')}
    C = {r['key']: r for r in tsv(E / 'record/categories.tsv')}
    LF = {r['figure']: r for r in tsv(E / 'record/limits_figures.tsv')}
    DT = {r['field']: r['value'] for r in tsv(E / 'record/dates.tsv')}
    T5 = tsv(E / 'record/super_pac_top5.tsv')
    first = first_sentence(S['title'])
    claim = (f"{first} Less than half went to committees linked to members of Congress: {C['members']['share_pct']}%. Super PACs and hybrid PACs, "
             f"committees that may take gifts of any size, took {C['super_hybrid']['share_pct']}%.")
    assert len(claim) <= 280, len(claim)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'claim.txt').write_text(claim + '\n', encoding='utf-8')
    rows = ['digits\tin_claim\tcard_element\tcard_text']
    for m in re.finditer(r'\$?[0-9][0-9,.]*[0-9]%?', claim):
        hit = next((k for k, v in S.items() if m.group(0) in v and k != 'title') if m.start() > len(first) else (k for k in ['title'] if m.group(0) in S['title']), None)
        assert hit, m.group(0)
        rows.append(f'{m.group(0)}\t{claim[max(0, m.start() - 20):m.end() + 10]}\t{hit}\t{S[hit]}')
    (out / 'claim_numbers.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    # the walkthrough: the finding, how it was counted, the numbers largest first, the finding again
    rk = [k for k in ('members', 'super_hybrid', 'candidates', 'party', 'joint_other', 'company_pac', 'other_pacs')]
    rk.sort(key=lambda k: -D(C[k]['usd']))
    assert rk[0] == 'members' and D(C['members']['usd']) * 2 < D(C['total']['usd']), 'the finding does not hold'
    rest = rk[4:]
    mx = max(rest, key=lambda k: D(C[k]['usd']))
    ab = about(C['total']['givers'])
    nums = []   # (digits as written, card element)
    def n(txt, el): nums.append((txt, el)); return txt
    paras = [
        "Less than half of the federal political gifts from people who name Anthropic as employer went to committees linked to members of Congress.",
        f"I counted every federal gift dated Jan. {n('1, 2025', 'foot.1')} or later, in filings received to {n(DT['cutoff'], 'foot.1')}, on lines that name Anthropic as employer. Each gift once, refunded money out."
        if DT['filings_phrase'].startswith('in filings received') else None,
        f"Then I sorted each gift by where it went. About {n(str(ab), 'big.label')} people gave {n('$' + S['title'].split('$')[1].split(' ')[0], 'title')} million.",
        f"Committees linked to members of Congress got {n(C['members']['share_pct'] + '%', 'r.members.meta')}.",
        f"Super PACs and hybrid PACs got {n(C['super_hybrid']['share_pct'] + '%', 'r.super_hybrid.meta')}. Those committees may take gifts of any size.",
        f"The largest single gift in that row was {n(usd(T5[0]['usd']), 't5.1.usd')}.",
        f"{C[rk[2]]['label']} got {n(C[rk[2]]['share_pct'] + '%', f'r.{rk[2]}.meta')}. {C[rk[3]]['label']} got {n(C[rk[3]]['share_pct'] + '%', f'r.{rk[3]}.meta')}.",
        f"The other rows got {n(C[mx]['share_pct'] + '%', f'r.{mx}.meta')} or less each. Committees linked to members of Congress got the largest share of the money, and still less than half of it.",
    ]
    assert rk[1] == 'super_hybrid' and None not in paras
    walk = '\n\n'.join(paras)
    assert 500 <= len(walk) <= 800, len(walk)
    (out / 'walkthrough.txt').write_text(walk + '\n', encoding='utf-8')
    wr = ['digits\tin_text\tcard_element\tcard_text']
    pos = 0
    for txt, el in nums:
        i = walk.index(txt, pos); pos = i + len(txt)
        assert txt in S[el], (txt, el)
        ctx = walk[max(0, i - 25):i + len(txt) + 10].replace('\n', ' ')
        wr.append(f'{txt}\t{ctx}\t{el}\t{S[el]}')
    (out / 'walkthrough_numbers.tsv').write_text('\n'.join(wr) + '\n', encoding='utf-8')
    ol, st, em, mr, ld = LF['other_lines'], LF['state'], LF['em13_members'], LF['members_row'], LF['leads']
    SH = list(csv.DictReader(open(E / 'record/shares_held_twice.tsv', encoding='utf-8', newline=''), delimiter='\t'))
    sh_tot = sum((D(r['usd_out']) for r in SH), D(0))
    assert sh_tot == D(LF['shares_out']['usd']) and len(SH) == int(LF['shares_out']['people']), 'the seven shares differ from the printed totals'
    lv, cc = D(LF['levin_out']['usd']), D(LF['conduit_copy_out']['usd'])
    kept_less = D(LF['late_lines_sum']['usd']) - D(LF['late_in']['usd'])
    late_less = f" (one campaign's share of {usd(kept_less)} held twice taken out of one of those lines)" if kept_less else ''
    shares_bullet = (f"- The entry as first published (commit 4e5aa067b7f4) overstated the whole by {usd(sh_tot + lv + cc)}, in three kinds: {word(len(SH))} campaigns' shares of gifts to joint committees, "
                     f"held twice ({usd(sh_tot)}; record/shares_held_twice.tsv); {word(int(LF['levin_out']['people']))} late lines on a state party's Levin account, not federal money ({usd(lv)}; record/late_lines_levin_account.tsv); "
                     f"{word(int(LF['conduit_copy_out']['people']))} conduit {'line' if int(LF['conduit_copy_out']['people']) == 1 else 'lines'} in the record beside the committee's own line of the same gift, out whole or in part ({usd(cc)}; record/conduit_copies_in_the_record.tsv). LIMITS.md item 11 gives the figures before and after.")
    found_bullet = (f"- The entry as published at commit 407389c was too low. A line-by-line match with a one-method count found {LF['s19_added']['people']} lines naming Anthropic that the tables lacked ({usd(LF['s19_added']['usd'])}; record/section19_found_lines.tsv), "
                    f"mostly small gifts that stand only on the conduit's report; refunds of {word(int(LF['s19_refunds_of_added']['people']))} of those gifts ({usd(LF['s19_refunds_of_added']['usd'])}), one refund netted on its line, one refund not taken, one line of a replaced report and cents were settled in the same correction. LIMITS.md item 12 gives the figures before and after.")
    notes = [
        'What cuts against, first.',
        f"- The count is of people who name Anthropic as employer on the line, not of the company. A person's gift is that person's own money.",
        f"- \"About {ab}\" is not an exact count of people: {C['total']['givers']} names as filed. People who stood under two keys or two names count once (record/person_alias.tsv, record/outside_alias.tsv); a few more may still be one person filed two ways.",
        f"- The five-gift table prints {T5[3]['name_on_card']} for the filing \"{T5[3]['name_as_filed']}\": the filing gives the two name words in the other order (record/person_alias.tsv, with the proof)." if T5[3]['name_on_card'] != T5[3]['name_as_filed'] else '- The five-gift table prints the names as filed.',
        f"- The thin row, {C['conduit']['label']}: {word(int(C['conduit_members']['lines']))} gifts sent through a conduit for members' committees, not in the Members row ({usd(C['conduit_members']['usd'])}); {word(int(C['conduit_nominee']['lines']))} gifts earmarked for a party's nominee, held by the conduit ({usd(C['conduit_nominee']['usd'])}); and {word(int(C['conduit_unstated']['lines']))} gifts to the conduit ActBlue itself ({usd(C['conduit_unstated']['usd'])}). The FEC's committee file lists ActBlue as a hybrid PAC; these small gifts stay out of the super PAC row (the owner's ruling).",
        f"- Members-only figures on cards already published are a different count: the study's one-method count for comparing thirteen companies is {usd(em['usd'])} from {em['people']} donors; this card's Members row is {usd(mr['usd'])} from {mr['people']} people. The study's public table of members' gifts still counts four refunded gifts ({usd(LF['members_refunds_out']['usd'])}, out of this card) and lacks the {usd(LF['members_late_in']['usd'])} to members' committees first filed in the late reports (in this card). Never added to each other.",
        '- The other twelve companies are not counted on this basis, so nothing here compares companies.',
        f"- State gifts are held apart: {usd(st['usd'])} from {st['people']} donors of the record, not all states searchable. Not in the total.",
        f"- The same people's lines that name no employer or another employer: {usd(ol['usd'])}, apart and not in the total. Leads, never added: {usd(ld['usd'])}.",
        f"- {S['foot.1']} {S['foot.3']}",
        f"- Refunded money taken out: {usd(LF['refunds_out']['usd'])} in {LF['refunds_out']['people']} cases; gifts first filed in the late reports put in: {usd(LF['late_in']['usd'])} in {LF['late_in']['people']} lines{late_less}. Fifteen conduit refund lines that name no committee are matched to no gift (the owner's ruling).",
        found_bullet,
        shares_bullet,
        "- People outside the study's record are told apart by name, city and state as filed only.",
    ]
    (out / 'NOTES_DRAFT.txt').write_text('\n'.join(notes) + '\n', encoding='utf-8')
    print('texts written:', out, 'walkthrough', len(walk), 'characters')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--elements', action='store_true'); ap.add_argument('--draw', action='store_true')
    ap.add_argument('--outdir', default=str(E)); ap.add_argument('--plant', default=''); ap.add_argument('--texts', default='')
    a = ap.parse_args()
    if a.elements:
        with open(E / 'elements.tsv', 'w', encoding='utf-8') as f:
            f.write('element_id\tkind\ttext\trests_on\n')
            for r in compose(): f.write('\t'.join(r) + '\n')
    if a.draw:
        el = tsv(E / 'elements.tsv')
        S = {r['element_id']: r['text'] for r in el if r['kind'] == 'text'}
        B = {r['element_id']: r['text'] for r in el if r['kind'] == 'bar'}
        c, H = layout(S, B, a.plant)
        out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
        draw(c, H, out)
        print(f'drew {W} by {H}: {out}')
    if a.texts: texts(Path(a.texts))


if __name__ == '__main__':
    main()
