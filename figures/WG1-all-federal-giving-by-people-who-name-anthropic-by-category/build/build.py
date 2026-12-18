"""WG1: all federal giving by people who name Anthropic as employer, by category. Draws two squarish cards with PIL and the bundled
Newsreader and Inter fonts (build/fonts), in one look: every colour and type size is in the table LOOK below.

  --elements   writes elements.tsv: every text of the cards composed from record/categories.tsv and record/super_pac_top5.tsv, each with
               the picture it stands on (1: figure.png, card 1 of 2; 2: figure_2.png, card 2 of 2; empty: words carried by another element)
               and, for the few elements that are not the texts of the one picture of round 7, what they are (column round8)
  --draw       reads elements.tsv and record/, lays both cards out, writes figure.png and figure_2.png (3000 px wide, at most 3750 high),
               figure.html and figure_2.html (the same boxes, positioned, fonts written into the page) and layout.tsv (every text line,
               bar and rule: picture, place, size, font)
  --outdir D   where --draw writes (default: the entry folder)
  --plant P    draws a fault for the checks to find: bar (one bar of card 1 5% long), bar2 (one bar of card 2 5% long), small (one
               text at 60 px), overlap (a text over another), margin (a text past the edge), text (a drawn text that differs from its
               element), thinbar (the thin row drawn with a bar: it has none), tick (the thin row's bar drawn as a short tick under its
               label), spill (the accent bar beside the big number too short for its texts), footsmall (the date line drawn smaller than
               the posted TL1 card's foot)
  --texts D    writes claim.txt, claim_numbers.tsv, walkthrough.txt, walkthrough_numbers.tsv, NOTES_DRAFT.txt into D
Reads only this entry's folder.
Usage: python3 -I -B build/build.py --elements | --draw [--outdir D] [--plant P] [--texts D]"""
import argparse, csv, html, sys
from base64 import b64encode
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_HALF_DOWN
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
E = HERE.parent

# ---- THE ONE TABLE of colours and type (the look of the Frontier Ledger's cards; change here and rebuild) ----
LOOK = {
    'paper': '#faf9f5',        # the whole card
    'ink': '#141413',          # headlines, big numbers, row names and dollars
    'secondary': '#4a4843',    # sub-lines, the share and people of a row, the five gifts' dates and committees
    'muted': '#77736a',        # the kicker, the heads of the rows, the sources
    'hairline': '#e1dcd0',     # rules between rows and blocks
    'accent': '#c96442',       # the ONE accent: the bar beside each big number and the bar of the Members row
    'accent_text': '#9a3e20',  # the accent as text: the sum line of the five gifts
}
TYPE = {   # role: (family, weight, size in px at 3000 wide, line height)
    'kicker': ('inter', 600, 70, 1.2),
    'title': ('newsreader', 650, 92, 1.08),
    'big': ('newsreader', 650, 200, 1.0),
    'label': ('inter', 600, 80, 1.2),
    'body': ('inter', 400, 70, 1.2),
    'body_bold': ('inter', 600, 70, 1.2),
    'row_name': ('inter', 600, 80, 1.15),
    'row_usd': ('inter', 700, 80, 1.15),
    'gift_usd': ('inter', 700, 70, 1.2),
}
KICKER_SPACING = 4          # letter-spacing of the kicker, px
TNUM = {'row_usd', 'gift_usd'}   # roles set with tabular figures (and the share and people of each row)
FONT_FILES = {'newsreader': 'newsreader.woff2', 'inter': 'inter.woff2'}
FAMILY_CSS = {'newsreader': 'Card Newsreader', 'inter': 'Card Inter'}
W, M = 3000, 135            # width; margins (4.5 percent each side)
HMAX = 3750                 # the height a card may reach (1.25 times the width)
LMAX = 1840                 # card 1: the longest bar, in pixels: the largest category
LMAX2 = 1840                # card 2: the longest bar, in pixels: the largest of the five gifts
BARH = 44                   # every bar's height
RULE = 4                    # a hairline's thickness
ACC_W = 12                  # the accent bar beside a big number
TOP, BOTTOM = 88, 76        # space above the kicker and below the foot
ROW2 = 80                   # card 1: the height of a row's second line (its bar, its share and people)
ROWGAP = 28                 # card 1: the space between two rows (the hairline in its middle)
TL1_FOOT = 64               # the foot type of the posted TL1 card: 32 px on its 1500-px page, so 64 px on a 3000-px picture
FOOT_TRUE = 70              # the date line and what is not in the count: not smaller than TL1_FOOT (and 9 px at 390 wide)
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
C1_HEAD = '1 / 2'; C2_HEAD = '2 / 2'
C2_WHOSE = 'people who name Anthropic as employer'   # round 9: whose gifts; the words of the title of card 1, so that card 2 can be read alone
C2_TITLE = 'Super PACs and hybrid PACs: the five largest single gifts from people who name Anthropic as employer'   # the words of round 7's panel head, made a sentence by the row's name; round 9: and whose gifts they are
C2_WHOLE = 'of all federal giving on file'   # round 9: the whole that card 2's share is a share of (the big number of card 1)
C2_LAST = '(the last row of card 1)'   # round 9: where the row of card 2's note stands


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


def compose7():
    """Every text of round 7's one picture, with what it rests on, exactly as round 7 composed it. Numbers only from record/."""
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


ON_CARD2 = ('t5.', 'r.conduit.note')   # round 7's elements that stand on card 2 (the thin row's note moves there: card 1 cannot hold it)
NOT_DRAWN = {'t5.head': "its words are card 2's headline (c2.title)"}


def compose():
    """Round 7's elements, unchanged, each with its picture; then what round 8 adds: the two card numbers, card 2's headline, the
    bars of the five gifts, and on card 2 copies of round 7's texts (column round8 names the element copied)."""
    el7 = compose7(); S = {i: t for i, k, t, r in el7}
    out = []
    for i, k, t, r in el7:
        pic = '' if i in NOT_DRAWN else '2' if i.startswith(ON_CARD2) else '1'
        out.append((i, k, t, r, pic, ''))
    C = {r['key']: r for r in tsv(E / 'record/categories.tsv')}
    T5 = tsv(E / 'record/super_pac_top5.tsv')
    assert C2_WHOSE in S['title'], 'the title of card 1 no longer says whose gifts'
    head = f"{C['super_hybrid']['label']}: {S['t5.head'].lower().removesuffix(' in this row')} from {C2_WHOSE}"
    assert head == C2_TITLE, head
    sh, tot = C['super_hybrid'], C['total']
    assert S['r.super_hybrid.meta'] == f"{sh['share_pct']}% · {int(sh['givers']):,} people" and S['big.num'] == usd(tot['usd'])
    lab2 = f"{sh['share_pct']}% {C2_WHOLE} ({usd(tot['usd'])}) · {int(sh['givers']):,} people"   # round 9: the share with its whole
    con2 = f"{S['r.conduit.name']}, {S['r.conduit.usd']} {C2_LAST}"   # round 9: the row's name with its dollars and where it stands
    cp = lambda i, src, pic: out.append((i, 'text', S[src], next(r for j, _, _, r in el7 if j == src), pic, f'copy of {src}'))  # noqa: E731
    out.append(('kicker.n', 'text', C1_HEAD, 'the place of this picture in the set of two', '1', 'addition'))
    cp('c2.kicker', 'kicker', '2')
    out.append(('c2.kicker.n', 'text', C2_HEAD, 'the place of this picture in the set of two', '2', 'addition'))
    out.append(('c2.title', 'text', head, "round 7's r.super_hybrid.name and t5.head (record/categories.tsv super_hybrid label; record/super_pac_top5.tsv)", '2', 'addition'))
    cp('c2.big.num', 'r.super_hybrid.usd', '2')
    out.append(('c2.big.label', 'text', lab2, 'record/categories.tsv super_hybrid share_pct, givers; total usd (the whole: the big number of card 1)', '2', 'addition9: r.super_hybrid.meta with its whole'))
    for i, t in enumerate(T5, 1):
        out.append((f't5.{i}.bar', 'bar', f"{D(t['usd']):.2f}", f'record/super_pac_top5.tsv rank {i} usd; scale 0 to rank 1', '2', f'addition: the bar of t5.{i}.usd'))
    out.append(('c2.conduit.head', 'text', con2, 'record/categories.tsv conduit label, usd (r.conduit.name, r.conduit.usd)', '2', 'addition9: r.conduit.name with r.conduit.usd and its place'))
    for n in range(1, 5): cp(f'c2.foot.{n}', f'foot.{n}', '2')
    return out


_F = {}
def font(role, size=None, weight=None):
    fam, wt, sz, _ = TYPE[role]; sz = size or sz; wt = weight or wt
    if (fam, wt, sz) not in _F:
        f = ImageFont.truetype(str(HERE / 'fonts' / FONT_FILES[fam]), sz)
        f.set_variation_by_axes([wt, 72] if fam == 'newsreader' else [14, wt])   # Newsreader: weight, optical size; Inter: optical size, weight
        _F[(fam, wt, sz)] = f
    return _F[(fam, wt, sz)]


def feats(role): return ['tnum'] if role in TNUM else None
def length(role, t, size=None, spacing=0):
    f = font(role, size)
    return f.getlength(t, features=feats(role)) + spacing * max(len(t) - 1, 0)


GLUE = ('every category', 'Jan. 1, 2025 or later', 'Jan. 1, 2025', 'members of', 'members\' committees', 'ActBlue itself') + tuple(f'{m} ' for m in MONTHS)


def wrap(t, role, width, size=None):
    """Breaks at spaces only, never inside a phrase of GLUE."""
    for g in GLUE: t = t.replace(g, g.replace(' ', '\u00a0'))
    out, cur = [], ''
    for wd in t.split(' '):
        wd = wd.replace('\u00a0', ' ')
        nxt = (cur + ' ' + wd).strip()
        if cur and length(role, nxt, size) > width: out.append(cur); cur = wd
        else: cur = nxt
    out.append(cur)
    return out


class Card:
    def __init__(s, pic): s.pic = pic; s.items = []   # (kind, el, x, y, w, h, size, weight, color, text, line, family, picture)
    def text(s, el, t, x, y, role, color, width=None, align='left', size=None, spacing=0):
        fam, wt, sz, lh = TYPE[role]; sz = size or sz
        lines = wrap(t, role, width, size) if width else [t]
        for i, ln in enumerate(lines):
            lw = length(role, ln, size, spacing)
            xx = x - lw if align == 'right' else x
            s.items.append(('text', el, round(xx), round(y + i * sz * lh), round(lw), round(sz * lh), sz, wt, color, ln, i, f'{fam}:{role}:{spacing}', s.pic))
        return y + len(lines) * sz * lh
    def box(s, el, x, y, w, h, color, kind='bar'):
        s.items.append((kind, el, round(x), round(y), round(w), round(h), 0, 0, color, '', 0, '', s.pic))


def head(c, S, kid, nid, tid, y, ts):
    """The kicker with the card's number at the right, a hairline, the headline."""
    c.text(kid, S[kid], M, y, 'kicker', LOOK['muted'], spacing=KICKER_SPACING)
    c.text(nid, S[nid], W - M, y, 'kicker', LOOK['muted'], align='right', spacing=KICKER_SPACING)
    y += TYPE['kicker'][2] * TYPE['kicker'][3] + 30
    c.box('rule.kicker' if c.pic == '1' else 'c2.rule.kicker', M, y, W - 2 * M, RULE, LOOK['hairline'], 'rule'); y += RULE + 62
    return c.text(tid, S[tid], M, y, 'title', LOOK['ink'], width=W - 2 * M, size=ts) + 66


def big(c, S, nid, lid, sid, y, plant=''):
    """THE NUMBER with its accent bar; its label (and sub-lines) beside it."""
    nx = M + ACC_W + 52; nw = length('big', S[nid]); lx = nx + nw + 80
    lrole = 'label' if length('label', S[lid]) <= W - M - lx else 'body_bold'   # round 9: a label too long for one line is set in the smaller bold type and wrapped
    hl = TYPE[lrole][2] * TYPE[lrole][3] * len(wrap(S[lid], lrole, W - M - lx))
    nsub = len(wrap(S[sid], 'body', W - M - lx)) if sid else 0
    bh = max(round(TYPE['big'][2] * 1.02), round(hl + 8 + nsub * TYPE['body'][2] * TYPE['body'][3]))
    ny = y + (bh - TYPE['big'][2] * 0.96) / 2 - TYPE['big'][2] * 0.05
    c.text(nid, S[nid], nx, ny, 'big', LOOK['ink'])
    ly = y + (bh - hl - 8 - nsub * TYPE['body'][2] * TYPE['body'][3]) / 2
    c.text(lid, S[lid], lx, ly, lrole, LOOK['ink'], width=W - M - lx)
    if sid: c.text(sid, S[sid], lx, ly + hl + 8, 'body', LOOK['secondary'], width=W - M - lx)
    c.box(('' if c.pic == '1' else 'c2.') + 'big.accent', M, y, ACC_W, bh * 0.6 if plant == 'spill' else bh, LOOK['accent'], 'accent')
    return y + bh + 56


def foot(c, S, ids, y, plant=''):
    c.box('rule.foot' if c.pic == '1' else 'c2.rule.foot', M, y, W - 2 * M, RULE, LOOK['hairline'], 'rule'); y += RULE + 44
    for n, i in enumerate(ids, 1):
        role, col = ('body_bold', LOOK['ink']) if n < 4 else ('body', LOOK['muted'])
        size = TL1_FOOT - 2 if plant == 'footsmall' and n == 1 else FOOT_TRUE if n in (1, 3) else None
        y = c.text(i, S[i], M, y, role, col, width=W - 2 * M, size=size) + (8 if n < 3 else 14)
    return y


def layout1(S, B, plant=''):
    c = Card('1'); y = TOP
    ts = TYPE['title'][2]
    while len(wrap(S['title'], 'title', W - 2 * M, ts)) > 3: ts -= 2
    y = head(c, S, 'kicker', 'kicker.n', 'title', y, ts)
    y = big(c, S, 'big.num', 'big.label', 'big.sub', y, plant)
    c.box('rule.top', M, y, W - 2 * M, RULE, LOOK['hairline'], 'rule'); y += RULE + 34
    c.text('rows.head', S['rows.head'], M, y, 'body_bold', LOOK['muted']); y += 84
    c.text('rows.note', S['rows.note'], M, y, 'body', LOOK['secondary'])
    c.text('rows.right', S['rows.right'], W - M, y, 'body_bold', LOOK['muted'], align='right'); y += 84 + ROWGAP
    top = D(B['r.members.bar'])
    for n, k in enumerate(['members', 'super_hybrid', 'candidates', 'party', 'joint_other', 'company_pac', 'other_pacs', 'conduit']):
        if n: c.box(f'rule.{k}', M, y - ROWGAP // 2 - 2, W - 2 * M, 3, LOOK['hairline'], 'rule')
        uw = length('row_usd', S[f'r.{k}.usd'])
        y2 = c.text(f'r.{k}.name', S[f'r.{k}.name'], M, y, 'row_name', LOOK['ink'], width=W - 2 * M - uw - 60)
        c.text(f'r.{k}.usd', S[f'r.{k}.usd'], W - M, y, 'row_usd', LOOK['ink'], align='right')
        by = max(y2, y + 80 * 1.15) + 2
        L = float(D(B[f'r.{k}.bar'] if f'r.{k}.bar' in B else S[f'r.{k}.usd'].replace('$', '').replace(',', '')) / top) * LMAX
        if plant == 'bar' and k == 'candidates': L *= 1.05
        bt = by + (ROW2 - BARH) / 2
        if plant == 'tick' and k == 'conduit': c.box(f'r.{k}.bar', M, y2 - 40, L, 30, LOOK['ink'])
        elif plant == 'thinbar' and k == 'conduit': c.box(f'r.{k}.bar', M, bt, L, BARH, LOOK['ink'])
        elif f'r.{k}.bar' in B: c.box(f'r.{k}.bar', M, bt, L, BARH, LOOK['accent'] if k == 'members' else LOOK['ink'])
        c.text(f'r.{k}.meta', S[f'r.{k}.meta'], W - M, by, 'body', LOOK['secondary'], align='right')
        y = by + ROW2 + ROWGAP
        if k == 'super_hybrid':
            y = c.text('r.super_hybrid.note', S['r.super_hybrid.note'], M, y - ROWGAP + 6, 'body', LOOK['secondary']) + ROWGAP
    y = foot(c, S, ['foot.1', 'foot.2', 'foot.3', 'foot.4'], y - ROWGAP + 24, plant)
    return c, int(y + BOTTOM)


def layout2(S, B, ts, plant=''):
    c = Card('2'); y = TOP
    y = head(c, S, 'c2.kicker', 'c2.kicker.n', 'c2.title', y, ts)
    y = big(c, S, 'c2.big.num', 'c2.big.label', '', y, plant)
    c.box('c2.rule.top', M, y, W - 2 * M, RULE, LOOK['hairline'], 'rule'); y += RULE + 48
    top = D(B['t5.1.bar'])
    for i in range(1, 6):
        if i > 1: c.box(f'c2.rule.{i}', M, y - 30, W - 2 * M, 3, LOOK['hairline'], 'rule')
        c.text(f't5.{i}.name', S[f't5.{i}.name'], M, y, 'body_bold', LOOK['ink'])
        c.text(f't5.{i}.date', S[f't5.{i}.date'], M + 760, y, 'body', LOOK['secondary'])
        c.text(f't5.{i}.cmte', S[f't5.{i}.cmte'], M + 1340, y, 'body', LOOK['secondary'])
        c.text(f't5.{i}.usd', S[f't5.{i}.usd'], W - M, y, 'gift_usd', LOOK['ink'], align='right')
        L = float(D(B[f't5.{i}.bar']) / top) * LMAX2
        if plant == 'bar2' and i == 3: L *= 1.05
        c.box(f't5.{i}.bar', M, y + 84 + 18, L, BARH, LOOK['ink'])
        y += 84 + 18 + BARH + 60
    y = c.text('t5.sum', S['t5.sum'], M, y - 4, 'body_bold', LOOK['accent_text'], width=W - 2 * M) + 70
    c.box('c2.rule.conduit', M, y, W - 2 * M, RULE, LOOK['hairline'], 'rule'); y += RULE + 44
    y = c.text('c2.conduit.head', S['c2.conduit.head'], M, y, 'row_name', LOOK['ink']) + 8
    y = c.text('r.conduit.note', S['r.conduit.note'], M, y, 'body', LOOK['secondary'], width=W - 2 * M) + 60
    y = foot(c, S, ['c2.foot.1', 'c2.foot.2', 'c2.foot.3', 'c2.foot.4'], y, plant)
    return c, int(y + BOTTOM)


def layout(S, B, plant=''):
    """Both cards: [(Card, height)]; the plants that need one card draw on card 1."""
    c1, h1 = layout1(S, B, plant)
    ts = next(int(r[6]) for r in c1.items if r[1] == 'title')
    c2, h2 = layout2(S, B, ts, plant)
    T = lambda c, el: next(j for j, it in enumerate(c.items) if it[1] == el)  # noqa: E731
    if plant == 'small': c1.items.append(('text', 'foot.4', M, h1 - 70, 300, 60, 60, 400, LOOK['muted'], 'Rows, code', 9, 'inter:body:0', '1'))
    if plant == 'overlap': c1.items.append(('text', 'r.party.usd', M + 20, c1.items[T(c1, 'title')][3], 400, 100, 80, 700, LOOK['ink'], S['r.party.usd'], 9, 'inter:row_usd:0', '1'))
    if plant == 'margin': c1.items.append(('text', 'r.party.usd', W - 60, 900, 500, 100, 80, 700, LOOK['ink'], S['r.party.usd'], 9, 'inter:row_usd:0', '1'))
    if plant == 'text':
        i = T(c1, 'r.party.usd'); it = list(c1.items[i]); it[9] = usd(B_plus(it[9])); c1.items[i] = tuple(it)
    return [(c1, h1), (c2, h2)]


def draw_one(c, H, png, page, title):
    im = Image.new('RGB', (W, H), LOOK['paper']); d = ImageDraw.Draw(im)
    for kind in ('rule', 'accent', 'bar', 'text'):
        for it in c.items:
            k, el, x, y, w, h, size, wt, col, t, _, fam, _p = it
            if k != kind: continue
            if k == 'text':
                f_, role, sp = fam.split(':'); sp = int(sp); f = font(role, size, wt)
                if sp:
                    xx = x
                    for ch in t: d.text((xx, y), ch, font=f, fill=col); xx += f.getlength(ch) + sp
                else: d.text((x, y), t, font=f, fill=col, features=feats(role))
            else: d.rectangle([x, y, x + max(w, 1) - 1, y + h - 1], fill=col)
    im.save(png, optimize=True)
    css = '\n'.join(f'@font-face{{font-family:"{FAMILY_CSS[k]}";font-weight:100 900;src:url(data:font/woff2;base64,{b64encode((HERE / "fonts" / n).read_bytes()).decode()}) format("woff2")}}' for k, n in FONT_FILES.items())
    parts = []
    for k, el, x, y, w, h, size, wt, col, t, ln, fam, _p in c.items:
        if k == 'text':
            f_, role, sp = fam.split(':')
            extra = (f';letter-spacing:{sp}px' if int(sp) else '') + (';font-feature-settings:"tnum"' if role in TNUM else '') + (';font-variation-settings:"opsz" 72' if f_ == 'newsreader' else '')
            parts.append(f'<div class="t" data-el="{el}" data-line="{ln}" style="left:{x}px;top:{y}px;font-family:\'{FAMILY_CSS[f_]}\';font-size:{size}px;font-weight:{wt};line-height:{h}px;color:{col}{extra}">{html.escape(t)}</div>')
        else:
            parts.append(f'<div class="{k}" data-el="{el}" style="left:{x}px;top:{y}px;width:{max(w, 1)}px;height:{h}px;background:{col}"></div>')
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
           f'<style>{css}\nbody{{margin:0;background:{LOOK["paper"]}}}#card{{position:relative;width:{W}px;height:{H}px;background:{LOOK["paper"]}}}'
           f'#card>div{{position:absolute}}.t{{white-space:pre;font-kerning:normal}}</style></head>'
           f'<body><div id="card">\n' + '\n'.join(parts) + '\n</div></body></html>\n')
    page.write_text(doc, encoding='utf-8')


NAMES = {'1': ('figure.png', 'figure.html', 'All federal giving by people who name Anthropic as employer, by category (1 / 2)'),
         '2': ('figure_2.png', 'figure_2.html', C2_TITLE + ' (2 / 2)')}


def draw(cards, out):
    with open(out / 'layout.tsv', 'w', encoding='utf-8') as f:
        f.write('kind\telement_id\tx\ty\tw\th\tsize\tweight\tcolor\ttext\tline\tfont\tpicture\n')
        for c, H in cards:
            for it in c.items: f.write('\t'.join(str(v) for v in it) + '\n')
    for c, H in cards:
        png, page, title = NAMES[c.pic]
        draw_one(c, H, out / png, out / page, title)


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
        "- Two pictures: attach card 1 (figure.png, \"1 / 2\") first; card 2 (figure_2.png, \"2 / 2\") is the second picture.",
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
            f.write('element_id\tkind\ttext\trests_on\tpicture\tround8\n')
            for r in compose(): f.write('\t'.join(r) + '\n')
    if a.draw:
        el = tsv(E / 'elements.tsv')
        S = {r['element_id']: r['text'] for r in el if r['kind'] == 'text'}
        B = {r['element_id']: r['text'] for r in el if r['kind'] == 'bar'}
        cards = layout(S, B, a.plant)
        out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
        draw(cards, out)
        print('drew ' + '; '.join(f'card {c.pic}: {W} by {H}' for c, H in cards) + f': {out}')
    if a.texts: texts(Path(a.texts))


if __name__ == '__main__':
    main()
