"""R-329 comparison card, round 5. ONE rebuild command.

python3 -I build/rebuild.py --table-dir <dir> --frozen <FROZEN.sha256> --limits <limits_by_employer.tsv>
    --facts <limits_facts.tsv> [--freeze-file <the freeze note>] [--out <folder>] [--no-draw]

Checks the checksums, reads the tables, recounts every drawn number, checks each against the ranking table of the freeze
note when it is given (any difference stops it, exit 2), counts the shared rank numbers, writes elements.tsv and the claims,
and draws every picture (PIL) with its .html twin and views. Fonts are read only from the fonts/ folder beside this file.
All paths are arguments or relative to this file.
"""
import argparse, hashlib, os, re, sys, csv, json
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, 'fonts')
FREEZE_SHA = 'f4a817233ca1bd9d69b93c3d987bab4935abff334530af9ea45c2cc62ef0013f'
LIMITS_SHA = 'bb070721b3a899bfdc0d9516b6170d03ca7d93c4cc3662bf69d3d581c3fb880f'
TABLES = ['by_employer_category.tsv', 'concentration.tsv', 'largest_lines.tsv']
W = H = 3000
MIN_FS = 70  # 70 * 390 / 3000 = 9.1 px at 390 wide

# ------------------------------------------------------------------ THE ONE COLOUR TABLE (the Frontier Ledger look)
PAPER = (0xfa, 0xf9, 0xf5)        # #faf9f5 paper
INK = (0x14, 0x14, 0x13)          # #141413 first sentence, row labels, other employers' bars
ACCENT = (0xc9, 0x64, 0x42)       # #c96442 Anthropic's bar
ACCENT_TEXT = (0x9a, 0x3e, 0x20)  # #9a3e20 the second sentence
MUTED = (0x77, 0x73, 0x6a)        # #77736a small and foot text, rank numbers, kicker
HAIRLINE = (0xe1, 0xdc, 0xd0)     # #e1dcd0 rules


def tint(c, a):
    return tuple(int(Decimal(p + a * (q - p)).quantize(Decimal('1'), ROUND_HALF_UP)) for p, q in zip(PAPER, c))


INK_TINT = tint(INK, Decimal('0.35'))        # super and hybrid PACs on the other employers' bars: ink at 35% on paper
ACCENT_TINT = tint(ACCENT, Decimal('0.45'))  # super and hybrid PACs on Anthropic's bar: the accent at 45% on paper
COLOURS = {'paper': PAPER, 'ink': INK, 'accent': ACCENT, 'accent_text': ACCENT_TEXT, 'muted': MUTED, 'hairline': HAIRLINE,
           'ink_tint_35': INK_TINT, 'accent_tint_45': ACCENT_TINT}
# ------------------------------------------------------------------

KICKER = 'POLITICAL GIVING BY EMPLOYER \u00b7 FEC FILINGS'
SHOW = {'openai': 'OpenAI', 'anthropic': 'Anthropic', 'google': 'Google', 'jpmorgan_chase': 'JPMorgan Chase',
        'boeing': 'Boeing', 'microsoft': 'Microsoft', 'lockheed_martin': 'Lockheed Martin', 'amazon': 'Amazon',
        'goldman_sachs': 'Goldman Sachs', 'walmart': 'Walmart', 'att': 'AT&T', 'apple': 'Apple', 'nvidia': 'Nvidia',
        'meta': 'Meta', 'comcast': 'Comcast', 'amd': 'AMD', 'pfizer': 'Pfizer', 'intel': 'Intel',
        'broadcom': 'Broadcom', 'qualcomm': 'Qualcomm', 'micron': 'Micron'}
FREEZE_COLS = ['ALL', 'names', 'members', 'candidates', 'party', 'joint_other', 'company_pac', 'other_pacs',
               'super_hybrid', 'thin']
FOOT = ("Federal gifts dated Jan. 1, 2025 or later, in filings received to Dec. 9, 2026, by people whose filing names "
        "the employer; each gift once; refunds out. Two independent counts agree. A row is what an employer's people "
        "gave, not what the company gave.")
FOOT_C = ("A gift to a member's campaign committee, leadership PAC or joint fundraising committee counts as a gift to "
          "members, unless the joint committee is shared with a candidate who is not in Congress; members serving on %s.")
FOOT_D = ("A name is a last name, first name, ZIP code and state as filed: one person filed under two spellings or from "
          "two ZIP codes counts twice, and two people of one name in one ZIP code count once.")
NAMES_DEF = 'A name counts when its gifts add to more than zero.'
LINE_B = 'Ordered by the darker part; bar length is the whole. Rows that share a number are too close to order.'
MARK_LEGEND = 'Marked: in the sum above'
SW_W, SW_H = 80, 60  # legend swatches: two tones side by side
PICS = ['ranked_all__google_and_jpmorgan', 'ranked_all__five_tech_companies', 'ranked_without_super_pacs',
        'ranked_members', 'givers']
LETTER = dict(zip(PICS, ['A1', 'A2', 'B', 'C', 'D']))
ONLY = None  # set by --only: the pictures written (the others are laid out, not written)
ENTRY = False  # set by --entry-layout: write the entry's own lay-out (figures/, claim at the top) and no build/ records


class Stop(Exception):
    pass


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def D(s):
    return Decimal(s.replace(',', ''))


def usd(d):
    return '$' + format(int(Decimal(d).quantize(Decimal('1'), ROUND_HALF_UP)), ',')


def names_join(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


# ------------------------------------------------------------------ fonts: only the files beside this script
_FC = {}
FONTS_USED = set()


def font(fs, fam='inter', wght=400):
    k = (fs, fam, wght)
    if k not in _FC:
        p = os.path.join(FONT_DIR, {'inter': 'inter.woff2', 'news': 'newsreader.woff2'}[fam])
        f = ImageFont.truetype(p, fs)
        vals = []
        for x in f.get_variation_axes():
            n = x['name'].decode() if isinstance(x['name'], bytes) else x['name']
            vals.append(wght if n == 'Weight' else (14 if fam == 'inter' else 36))
        f.set_variation_by_axes(vals)
        _FC[k] = f
        FONTS_USED.add(os.path.abspath(p))
    return _FC[k]


# ------------------------------------------------------------------ reading and recounting
def check_inputs(args, log):
    frozen = {}
    for ln in open(args.frozen):
        m = re.match(r'^([0-9a-f]{64})\s+(\S+)$', ln.strip())
        if m:
            frozen[os.path.basename(m.group(2))] = m.group(1)
    ftext = None
    if args.freeze_file:
        fs = sha(args.freeze_file)
        if fs != args.freeze_sha:
            raise Stop('freeze note sha256 %s is not %s' % (fs, args.freeze_sha))
        log.append(('freeze_note', args.freeze_file, fs))
        ftext = open(args.freeze_file).read()
    for t in TABLES:
        p = os.path.join(args.table_dir, t)
        h = sha(p)
        if frozen.get(t) != h:
            raise Stop('%s sha256 %s differs from %s (%s)' % (t, h, args.frozen, frozen.get(t)))
        if ftext is not None and '`%s` sha256 %s' % (t, h) not in ftext:
            raise Stop('%s sha256 %s is not the one the freeze note names' % (t, h))
        log.append((t, p, h))
    lh = sha(args.limits)
    if lh != args.limits_sha:
        raise Stop('limits table sha256 %s is not %s' % (lh, args.limits_sha))
    log.append(('limits_by_employer.tsv', args.limits, lh))
    log.append(('limits_facts.tsv', args.facts, sha(args.facts)))
    return ftext


def read_tables(d):
    cat = {}
    rows = list(csv.DictReader(open(os.path.join(d, 'by_employer_category.tsv')), delimiter='\t'))
    for i, r in enumerate(rows, start=2):  # line number in the file
        cat.setdefault(r['employer'], {})[r['category']] = (D(r['dollars']), int(r['names']), i)
    conc = {}
    for i, r in enumerate(csv.DictReader(open(os.path.join(d, 'concentration.tsv')), delimiter='\t'), start=2):
        conc[r['employer']] = (r, i)
    big = []
    for i, r in enumerate(csv.DictReader(open(os.path.join(d, 'largest_lines.tsv')), delimiter='\t'), start=2):
        r['_line'] = i
        big.append(r)
    return cat, conc, big


def read_limits(p):
    L = {}
    for i, r in enumerate(csv.DictReader(open(p), delimiter='\t'), start=2):
        r['_line'] = i
        L[r['employer']] = r
    return L


def read_facts(p):
    return {r['id']: r['value'] for r in csv.DictReader(open(p), delimiter='\t')}


def parse_freeze_ranking(ftext):
    rk = {}
    for ln in ftext.splitlines():
        m = re.match(r'^\|\s*(\d+)\s*\|\s*([a-z_]+)\s*\|(.*)\|\s*$', ln)
        if m:
            vals = [D(x.strip()) for x in m.group(3).split('|')]
            rk[m.group(2)] = dict(zip(FREEZE_COLS, vals), rank=int(m.group(1)))
    if len(rk) != 21:
        raise Stop('freeze note ranking has %d rows, not 21' % len(rk))
    return rk


def recount(cat, conc, fr):
    if fr is not None and set(cat) != set(fr):
        raise Stop('employers of the table differ from the freeze note')
    if len(cat) != 21:
        raise Stop('the table has %d employers, not 21' % len(cat))
    E = {}
    for e, c in cat.items():
        parts = [k for k in c if k != 'ALL']
        s = sum(c[k][0] for k in parts)
        if s != c['ALL'][0]:
            raise Stop('%s: categories add to %s, ALL row says %s' % (e, s, c['ALL'][0]))
        thin = c['conduit_self'][0] + c['not_mapped'][0] + c['not_in_master'][0]
        v = {'ALL': c['ALL'][0], 'names': Decimal(c['ALL'][1]), 'thin': thin}
        for k in FREEZE_COLS:
            if k not in v:
                v[k] = c[k][0]
        if fr is not None:
            for k in FREEZE_COLS:
                if v[k] != fr[e][k]:
                    raise Stop('%s %s: table %s, freeze note %s' % (e, k, v[k], fr[e][k]))
        if Decimal(conc[e][0]['total_dollars']) != v['ALL']:
            raise Stop('%s: concentration.tsv total differs' % e)
        E[e] = {'all': v['ALL'], 'super': v['super_hybrid'], 'rest': v['ALL'] - v['super_hybrid'],
                'members': v['members'], 'names': c['ALL'][1], 'line': c['ALL'][2], 'line_super': c['super_hybrid'][2],
                'line_members': c['members'][2]}
    order = sorted(E, key=lambda e: (-E[e]['all'], e))
    if fr is not None and [fr[e]['rank'] for e in order] != list(range(1, 22)):
        raise Stop('ranking drawn differs from the freeze note ranking')
    return E


def close_pairs(E, key):
    o = sorted(E, key=lambda e: (-E[e][key], e))
    out = []
    for a, b in zip(o, o[1:]):
        if E[a][key] > 0 and (E[a][key] - E[b][key]) / E[a][key] < Decimal('0.02'):
            out.append((a, b, E[a][key], E[b][key]))
    return out


def rank_numbers(E, L, key):
    """Neighbours share a number when their gap is smaller than the upper row's possible_doubles_bound plus its
    other_employer_filing_dollars (limits_by_employer.tsv); otherwise a row's number is its place."""
    o = sorted(E, key=lambda e: (-E[e][key], e))
    out = []
    for i, e in enumerate(o):
        if i == 0:
            out.append({'e': e, 'n': 1, 'upper': None, 'gap': None, 'bound': None, 'shared': False})
            continue
        u = o[i - 1]
        gap = E[u][key] - E[e][key]
        bound = Decimal(L[u]['possible_doubles_bound']) + Decimal(L[u]['other_employer_filing_dollars'])
        shared = gap < bound
        out.append({'e': e, 'n': out[-1]['n'] if shared else i + 1, 'upper': u, 'gap': gap, 'bound': bound, 'shared': shared})
    return out


def src_cat(e, col, E):
    line = {'ALL': E[e]['line'], 'members': E[e]['line_members'], 'super_hybrid': E[e]['line_super']}[col]
    return ('by_employer_category.tsv', '%s:line %d' % (e, line), col)


# ------------------------------------------------------------------ headlines
def headlines(E, ftext, big):
    H_ = {}
    a = E['anthropic']
    black_all = ('People who list Anthropic as their employer gave %s in federal political gifts since the start of 2025.'
                 % usd(a['all']))
    g_j = E['google']['all'] + E['jpmorgan_chase']['all']
    five = ['microsoft', 'amazon', 'apple', 'nvidia', 'meta']
    f5 = sum(E[e]['all'] for e in five)
    if not (a['all'] > g_j and a['all'] > f5):
        raise Stop('the comparisons of the second sentences no longer hold on this table')
    red_a1 = 'More than the employees of Google and JPMorgan Chase combined (%s).' % usd(g_j)
    red_a2 = 'More than the employees of Microsoft, Amazon, Apple, Nvidia and Meta combined (%s).' % usd(f5)
    op = [r for r in big if r['employer'] == 'openai'][:2]
    if not (len(op) == 2 and op[0]['name_as_filed'] == op[1]['name_as_filed']
            and op[0]['person_key'].split('|')[:2] == op[1]['person_key'].split('|')[:2]
            and op[0]['date'] == op[1]['date'] == '2025-09-12'
            and all(r['category'] == 'super_hybrid' for r in op)
            and D(op[0]['amount']) + D(op[1]['amount']) == Decimal('25000000.00')):
        raise Stop('the OpenAI line no longer rests on largest_lines.tsv')
    openai_line = "$25,000,000 of OpenAI's total is two gifts of one person to two super PACs on Sept. 12, 2025."
    if ftext is not None:
        flat = ' '.join(ftext.split())
        for s in (black_all, red_a1, openai_line):
            if '"%s"' % s not in flat:
                raise Stop('a sentence is not equal to the words of the freeze note: %s' % s)
        if 'of Microsoft, Amazon, Apple, Nvidia and Meta combined, %s' % usd(f5) not in flat:
            raise Stop('A2 second sentence not borne by the freeze note')
    H_['black_all'] = (black_all, [src_cat('anthropic', 'ALL', E)])
    H_['red_a1'] = (red_a1, [src_cat(e, 'ALL', E) for e in ('google', 'jpmorgan_chase')])
    H_['red_a2'] = (red_a2, [src_cat(e, 'ALL', E) for e in five])
    H_['_marks_a1'] = ['google', 'jpmorgan_chase']
    H_['_marks_a2'] = five
    H_['openai_line'] = (openai_line, [('largest_lines.tsv', 'openai:line %d' % r['_line'], 'amount') for r in op])
    # B: without super and hybrid PACs
    ob = sorted(E, key=lambda e: (-E[e]['rest'], e))
    if ob[0] != 'anthropic':
        raise Stop('B: Anthropic is not first without super and hybrid PACs')
    k = 0; acc = Decimal(0)
    for e in ob[1:]:
        if acc + E[e]['rest'] < a['rest']:
            acc += E[e]['rest']; k += 1
        else:
            break
    nxt = ob[1]
    H_['black_b'] = ('People who list Anthropic as their employer gave %s in federal political gifts since the start of 2025, '
                     '%s of it outside super PACs and hybrid PACs.' % (usd(a['all']), usd(a['rest'])),
                     [src_cat('anthropic', 'ALL', E), src_cat('anthropic', 'super_hybrid', E)])
    if k == 1:
        red_b = ('Outside super PACs and hybrid PACs, more than the employees of any other of the 21 employers; next is %s (%s).'
                 % (SHOW[nxt], usd(E[nxt]['rest'])))
    else:
        red_b = ('Outside super PACs and hybrid PACs, more than the employees of the next %d combined (%s).' % (k, usd(acc)))
    H_['red_b'] = (red_b, [s for e in ob[1:1 + max(k, 1)] for s in (src_cat(e, 'ALL', E), src_cat(e, 'super_hybrid', E))])
    H_['_b_k'] = k
    H_['_b_vals'] = (usd(a['all']), usd(a['rest']), SHOW[nxt], usd(E[nxt]['rest']))
    # C: members of Congress
    oc = sorted(E, key=lambda e: (-E[e]['members'], e))
    if oc[0] != 'anthropic':
        raise Stop('C: Anthropic is not first in gifts to members')
    k = 0; acc = Decimal(0)
    for e in oc[1:]:
        if acc + E[e]['members'] < a['members']:
            acc += E[e]['members']; k += 1
        else:
            break
    nxt = oc[1]
    times = int(a['members'] / E[nxt]['members'])
    words = {2: 'twice', 3: 'three times', 4: 'four times', 5: 'five times'}
    H_['black_c'] = ('People who list Anthropic as their employer gave %s in federal political gifts since the start of 2025, '
                     '%s of it to members of Congress.' % (usd(a['all']), usd(a['members'])),
                     [src_cat('anthropic', 'ALL', E), src_cat('anthropic', 'members', E)])
    H_['red_c'] = ('To members of Congress, more than %s what the employees of %s gave (%s).'
                   % (words.get(times, '%d times' % times), SHOW[nxt], usd(E[nxt]['members'])),
                   [src_cat('anthropic', 'members', E), src_cat(nxt, 'members', E)])
    H_['body_c'] = ('More than the next %s together: %s against %s (%s).'
                    % ({6: 'six', 5: 'five', 7: 'seven', 4: 'four'}.get(k, str(k)), usd(a['members']), usd(acc),
                       names_join([SHOW[e] for e in oc[1:1 + k]])),
                    [src_cat(e, 'members', E) for e in oc[:1 + k]])
    H_['_c_k'] = k
    # D: givers
    od = sorted(E, key=lambda e: (-E[e]['all'], e))[:6]
    pn = {e: E[e]['all'] / E[e]['names'] for e in od}
    H_['black_d'] = ('People who list Anthropic as their employer gave %s in federal political gifts since the start of 2025, '
                     'from %s names.' % (usd(a['all']), format(a['names'], ',')), [src_cat('anthropic', 'ALL', E)])
    H_['red_d'] = ('%s a name; at Google, %s a name.' % (usd(pn['anthropic']), usd(pn['google'])),
                   [src_cat('anthropic', 'ALL', E), src_cat('google', 'ALL', E)])
    return H_


# ------------------------------------------------------------------ drawing
MX = 135          # margins, 4.5 percent of the width
TOP = 72
BOTTOM = 76
HEAD_FS = 72
SMALL = 70


class Card:
    def __init__(s, pid, els, height=H):
        s.pid = pid; s.els = els; s.texts = []; s.bars = []; s.marks = []; s.rules = []; s.swatches = []
        s.im = Image.new('RGB', (W, height), PAPER); s.d = ImageDraw.Draw(s.im); s.rule_clear = []

    def wrap(s, txt, f, width):
        out, cur = [], ''
        for w in txt.split(' '):
            t = (cur + ' ' + w).strip()
            if s.d.textlength(t, font=f) <= width:
                cur = t
            else:
                out.append(cur); cur = w
        out.append(cur)
        return out

    def wrap_no_widow(s, txt, f, width):
        """Greedy wrap; when the last line would hold one word alone, the lines are balanced: the narrowest width that
        keeps the same number of lines (so the closing figure never stands alone on a line)."""
        out = s.wrap(txt, f, width)
        if len(out) < 2 or ' ' in out[-1]:
            return out
        lo, hi = int(width * 0.5), int(width)
        while lo < hi:
            mid = (lo + hi) // 2
            if len(s.wrap(txt, f, mid)) <= len(out) and all(s.d.textlength(l, font=f) <= mid for l in s.wrap(txt, f, mid)):
                hi = mid
            else:
                lo = mid + 1
        return s.wrap(txt, f, lo)

    def wrap_foot(s, txt, f, width, k=3):
        """Greedy wrap; when the last line holds fewer than k words, the widest width (in steps of 4 px) that keeps the same
        number of lines and puts at least k words on the last line, so the foot never ends on one or two words."""
        out = s.wrap(txt, f, width)
        if len(out) < 2 or len(out[-1].split()) >= k:
            return out
        wd = int(width)
        while wd > width * 0.6:
            wd -= 4
            t = s.wrap(txt, f, wd)
            if len(t) > len(out):
                break
            if len(t[-1].split()) >= k:
                return t
        return out

    def para(s, x, y, txt, fs, fam, wght, col, width, lead=1.18, el=None, no_widow=False, foot=False):
        f = font(fs, fam, wght)
        for ln in (s.wrap_foot if foot else s.wrap_no_widow if no_widow else s.wrap)(txt, f, width):
            s.d.text((x, y), ln, font=f, fill=col)
            bb = s.d.textbbox((x, y), ln, font=f)
            s.texts.append({'el': el, 'text': ln, 'fs': fs, 'fam': fam, 'wght': wght, 'col': list(col), 'x': x, 'y': y,
                            'w': s.d.textlength(ln, font=f), 'ink': list(bb)})
            y += int(fs * lead)
        return y

    def text(s, x, y, txt, fs, fam, wght, col, anchor='la', el=None):
        f = font(fs, fam, wght)
        s.d.text((x, y), txt, font=f, fill=col, anchor=anchor)
        bb = s.d.textbbox((x, y), txt, font=f, anchor=anchor)
        s.texts.append({'el': el, 'text': txt, 'fs': fs, 'fam': fam, 'wght': wght, 'col': list(col), 'x': bb[0], 'y': bb[1],
                        'w': bb[2] - bb[0], 'ink': list(bb)})
        return bb

    def tracked(s, x, y, txt, fs, wght, col, track, el=None):
        f = font(fs, 'inter', wght)
        x0 = x
        for ch in txt:
            s.d.text((x, y), ch, font=f, fill=col)
            x += s.d.textlength(ch, font=f) + track
        s.texts.append({'el': el, 'text': txt, 'fs': fs, 'fam': 'inter', 'wght': wght, 'col': list(col), 'x': x0, 'y': y,
                        'w': x - track - x0})
        return x

    def rule(s, y, x0=MX, x1=W - MX, width=4):
        s.d.line((x0, y, x1, y), fill=HAIRLINE, width=width)
        s.rules.append({'y': y, 'x0': x0, 'x1': x1, 'w': width})

    def el(s, eid, kind, value, src):
        for (table, row, col) in src:
            s.els.append(('%s.%s' % (s.pid, eid), s.pid, kind, value, table, row, col))
        if not src:
            s.els.append(('%s.%s' % (s.pid, eid), s.pid, kind, value, '', '', ''))

    def finish(s, out, content_bottom, foot_top):
        if content_bottom > foot_top:
            raise Stop('%s: content ends at %d, below the foot at %d' % (s.pid, content_bottom, foot_top))
        if s.im.size != (W, H):
            raise Stop('%s: canvas %s is not %dx%d' % (s.pid, s.im.size, W, H))
        p = os.path.join(out, s.pid + '.png')
        if ONLY is not None and s.pid not in ONLY:
            return p  # --only: this picture is laid out (A2 shares A1's row height) but not written
        if ENTRY:
            os.makedirs(os.path.join(out, 'figures'), exist_ok=True)
            p = os.path.join(out, 'figures', s.pid + '.png')
        s.im.save(p, optimize=False)
        for vw in (1200, 430, 390):
            s.im.resize((vw, vw), Image.LANCZOS).save(os.path.join(out, 'views', '%s__%d.png' % (s.pid, vw)))
        meta = {'picture': s.pid, 'size': [W, H], 'texts': s.texts, 'bars': s.bars, 'marks': s.marks, 'rules': s.rules,
                'swatches': s.swatches,
                'colours': {k: list(v) for k, v in COLOURS.items()}, 'fonts_used': sorted(FONTS_USED),
                'content_bottom': content_bottom, 'foot_top': foot_top}
        if not ENTRY:
            json.dump(meta, open(os.path.join(out, 'build', 'layout', s.pid + '.json'), 'w'), indent=1, default=str)
        html_twin(out, s.pid, meta)
        return p


def hexc(c):
    return '#%02x%02x%02x' % tuple(c)


def html_twin(out, pid, meta):
    rows = ['<!doctype html><meta charset="utf-8"><title>%s</title>' % pid,
            '<style>@font-face{font-family:Inter;src:url(build/fonts/inter.woff2)}'
            '@font-face{font-family:Newsreader;src:url(build/fonts/newsreader.woff2)}</style>',
            '<div style="position:relative;width:%dpx;height:%dpx;background:%s">' % (W, H, hexc(PAPER))]
    for r in meta['rules']:
        rows.append('<div style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>'
                    % (r['x0'], r['y'] - r['w'] // 2, r['x1'] - r['x0'], r['w'], hexc(HAIRLINE)))
    for b in meta['bars'] + meta['marks']:
        rows.append('<div data-el="%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s%s"></div>'
                    % (b['el'], b['x0'], b['y0'], b['x1'] - b['x0'], b['y1'] - b['y0'], hexc(b['col']),
                       ';border-radius:50%' if b.get('form') == 'dot' else ''))
    for b in meta.get('swatches', []):
        hw = (b['x1'] - b['x0']) // 2
        for i, col in enumerate(b['cols']):
            rows.append('<div data-el="%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>'
                        % (b['el'], b['x0'] + i * hw, b['y0'], hw, b['y1'] - b['y0'], hexc(col)))
    for t in meta['texts']:
        rows.append('<div data-el="%s" style="position:absolute;left:%dpx;top:%dpx;font-family:%s;font-weight:%d;font-size:%dpx;'
                    'color:%s;white-space:nowrap;font-variant-numeric:tabular-nums">%s</div>'
                    % (t['el'], t['x'], t['y'], 'Newsreader' if t['fam'] == 'news' else 'Inter', t['wght'], t['fs'],
                       hexc(t['col']), t['text'].replace('&', '&amp;').replace('<', '&lt;')))
    rows.append('</div>')
    if ENTRY:   # the page stands in figures/, beside the picture; the fonts are one folder up, in build/fonts
        open(os.path.join(out, 'figures', pid + '.html'), 'w').write(
            '\n'.join(rows).replace('url(build/fonts/', 'url(../build/fonts/') + '\n')
        return
    open(os.path.join(out, pid + '.html'), 'w').write('\n'.join(rows) + '\n')


def top(c):
    y = TOP
    c.tracked(MX, y, KICKER, SMALL, 600, MUTED, 9, el='kicker'); c.el('kicker', 'kicker', KICKER, [])
    y += SMALL + 26
    c.rule(y)
    return y + 38


def head(c, H_, y, kb, kr, extra=None):
    y = c.para(MX, y, H_[kb][0], HEAD_FS, 'news', 650, INK, W - 2 * MX, lead=1.06, el=kb, no_widow=True)
    c.el(kb, 'sentence_first', H_[kb][0], H_[kb][1])
    y += 10
    y = c.para(MX, y, H_[kr][0], HEAD_FS, 'news', 650, ACCENT_TEXT, W - 2 * MX, lead=1.06, el=kr, no_widow=True)
    c.el(kr, 'sentence_second', H_[kr][0], H_[kr][1])
    if extra:
        y += 12
        y = c.para(MX, y, H_[extra][0], SMALL + 2, 'inter', 600, INK, W - 2 * MX, lead=1.12, el=extra)
        c.el(extra, 'body_line', H_[extra][0], H_[extra][1])
    return y + 22


MARK_D = 36   # the mark's diameter: 36 px at 3000 (half of round 3's 72), 14.4 px at 1200, 4.7 px at 390


def dot(c, cx, cy, el, employer=None):
    r = MARK_D // 2
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
    m = {'el': el, 'x0': cx - r, 'x1': cx + r + 1, 'y0': cy - r, 'y1': cy + r + 1, 'col': list(INK), 'form': 'dot',
         'diameter': MARK_D}
    if employer:
        m['employer'] = employer
    c.marks.append(m)


def swatch(c, x, y, cols, sw=SW_W, h=SW_H):
    c.d.rectangle((x, y, x + sw // 2 - 1, y + h), fill=cols[0])
    c.d.rectangle((x + sw // 2, y, x + sw - 1, y + h), fill=cols[1])


def legend(c, y, sub, two=True, mark=False, items=None):
    if sub:
        y = c.para(MX, y, sub, SMALL, 'inter', 400, MUTED, W - 2 * MX, el='subtitle')
        c.el('subtitle', 'subtitle', sub, [])
    if not two and not mark:
        return y + 8
    x = MX
    f = font(SMALL, 'inter', 400)
    cy = y + SMALL // 2 + 6
    if two:
        for cols, lab, eid in (((ACCENT, INK), items[0], 'legend_rest'), ((ACCENT_TINT, INK_TINT), items[1], 'legend_super')):
            swatch(c, x, cy - SW_H // 2, cols)
            c.swatches.append({'el': eid + '.swatch', 'x0': x, 'x1': x + SW_W, 'y0': cy - SW_H // 2, 'y1': cy + SW_H // 2 + 1,
                               'cols': [list(cols[0]), list(cols[1])], 'form': 'two tones side by side'})
            c.text(x + SW_W + 18, cy, lab, SMALL, 'inter', 400, INK, anchor='lm', el=eid); c.el(eid, 'legend', lab, [])
            x += SW_W + 18 + c.d.textlength(lab, font=f) + 44
    if mark:
        if x + MARK_D + 18 + c.d.textlength(MARK_LEGEND, font=f) > W - MX:  # the mark's item on a line of its own
            x = MX; cy += SMALL + 22; y += SMALL + 22
        dot(c, x + MARK_D // 2, cy, 'legend_mark')
        c.text(x + MARK_D + 18, cy, MARK_LEGEND, SMALL, 'inter', 400, INK, anchor='lm', el='legend_mark')
        c.el('legend_mark', 'legend', MARK_LEGEND, [])
        x += MARK_D + 18 + c.d.textlength(MARK_LEGEND, font=f)
    if x > W - MX:
        raise Stop('%s: legend wider than the card' % c.pid)
    return y + SMALL + 22


def foot_height(c, paras):
    t = ' '.join(p for p, _ in paras)
    return len(c.wrap_foot(t, font(SMALL, 'inter', 400), W - 2 * MX)) * int(SMALL * 1.12) + 6


def foot_block(c, paras):
    """The foot sits on the bottom margin: a hairline, then its paragraphs. Returns the hairline's y."""
    top_y = H - BOTTOM - foot_height(c, paras)
    c.rule(top_y - 26)
    # the foot's sentences run on as one paragraph; each is its own element
    c.para(MX, top_y, ' '.join(p for p, _ in paras), SMALL, 'inter', 400, MUTED, W - 2 * MX, lead=1.12,
           el='+'.join(e for _, e in paras), foot=True)
    for (t, eid) in paras:
        c.el(eid, 'foot', t, [])
    return top_y - 26


def bars(c, E, ranks, y, key_main, two, scale_max, rh, val_fs, note=None, of_total=False, marks=(), L=None, rules='open'):
    """rules: 'open' (A1, A2, as round 4: the rows open at rows 5, 10, 15, 20 as far as the hairline needs); 'move' (B, C,
    round 5: the rows keep their height and the hairline is placed in the band the rows leave; c.rule_clear records each
    rule's paper above and below); 'off' (no hairline under rows 5, 10, 15, 20)."""
    lab_fs = MIN_FS
    fl = font(lab_fs, 'inter', 600)
    rank_x = MX + 70
    mark_cx = rank_x + 22 + MARK_D // 2       # the dot between the rank number and the label (A1, A2 only)
    lab_x = (mark_cx + MARK_D // 2 + 26) if marks else MX + 140
    bar_x = lab_x + max(c.d.textlength(SHOW[e], font=fl) for e in SHOW) + 36
    right = W - MX
    fv = font(val_fs, 'inter', 600); fv7 = font(val_fs, 'inter', 700); fv5 = font(val_fs, 'inter', 500)

    def vwidth(e):
        # the drawn extent of the value text: the advance of every part but the last, then the last part's ink box
        ps = vtext(e)
        return sum(c.d.textlength(t, font=f) for t, f, _ in ps[:-1]) + c.d.textbbox((0, 0), ps[-1][0], font=ps[-1][1],
                                                                                    anchor='lm')[2]

    def vtext(e):
        if of_total:
            return [(usd(E[e]['rest']), fv7, 700), (' of %s' % usd(E[e]['all']), fv5, 500)]
        return [(usd(E[e][key_main] if not two else E[e]['all']), fv, 600)]
    bh = int(rh * 0.56)
    # the scale: the longest bar plus its value text ends at the right margin
    span = min((right - 4 - bar_x - 24 - vwidth(e))
               / (float((E[e]['all'] if two else E[e][key_main])) / float(scale_max)) for e in SHOW
               if (E[e]['all'] if two else E[e][key_main]) > 0)
    # the highest ink of any row above its centre line: rank numbers, labels, values (from the fonts, not typed)
    top_off = max([-c.d.textbbox((0, 0), str(n), font=font(SMALL, 'inter', 600), anchor='lm')[1] for n in range(1, 22)] +
                  [-c.d.textbbox((0, 0), SHOW[x], font=fl, anchor='lm')[1] for x in SHOW] +
                  [-c.d.textbbox((0, 0), ''.join(t for t, _, _ in vtext(x)), font=fv7 if of_total else fv, anchor='lm')[1]
                   for x in SHOW] + [bh // 2])
    for i, r in enumerate(ranks, 1):
        e = r['e']
        t_start = len(c.texts)
        cy = int(round(y + rh / 2))
        is_a = e == 'anthropic'
        c.text(rank_x, cy, str(r['n']), SMALL, 'inter', 600, MUTED, anchor='rm', el='rank.%s' % e)
        src = [src_cat(e, 'members' if key_main == 'members' else 'ALL', E)]
        if of_total:
            src.append(src_cat(e, 'super_hybrid', E))
        if r['upper'] is not None:
            src.append(('limits_by_employer.tsv', '%s:line %d' % (r['upper'], L[r['upper']]['_line']),
                        'possible_doubles_bound+other_employer_filing_dollars'))
        c.el('rank.%s' % e, 'rank_number', str(r['n']), src)
        if e in marks:
            dot(c, mark_cx, cy, 'mark.%s' % e, employer=e)
            c.el('mark.%s' % e, 'row_mark', SHOW[e], [])
        c.text(lab_x, cy, SHOW[e], lab_fs, 'inter', 600, INK, anchor='lm', el='label.%s' % e)
        c.el('label.%s' % e, 'row_label', SHOW[e], [])
        if two:
            segs = [('rest', E[e]['rest'], ACCENT if is_a else INK), ('super', E[e]['super'], ACCENT_TINT if is_a else INK_TINT)]
        else:
            segs = [('main', E[e][key_main], ACCENT if is_a else INK)]
        acc = Decimal(0)
        x0 = bar_x
        for nm, v, col in segs:
            xa = bar_x + float(acc) / float(scale_max) * span
            acc += v
            xb = bar_x + float(acc) / float(scale_max) * span
            if xb - xa >= 0.5:
                c.d.rectangle((round(xa), cy - bh // 2, round(xb) - 1, cy + bh // 2), fill=col)
            c.bars.append({'el': 'bar.%s.%s' % (e, nm), 'employer': e, 'seg': nm, 'value': str(v), 'x0': round(xa),
                           'x1': round(xb), 'y0': cy - bh // 2, 'y1': cy + bh // 2, 'col': list(col),
                           'exact_x0': xa, 'exact_x1': xb})
            x0 = xb
        x = round(x0) + 24
        x_start = x
        whole = ''
        for t, f, wg in vtext(e):
            c.d.text((x, cy), t, font=f, fill=INK, anchor='lm')
            bb = c.d.textbbox((x, cy), t, font=f, anchor='lm')
            c.texts.append({'el': 'value.%s' % e, 'text': t, 'fs': val_fs, 'fam': 'inter', 'wght': wg,
                            'col': list(INK), 'x': bb[0], 'y': bb[1], 'w': bb[2] - bb[0], 'ink': list(bb)})
            x += c.d.textlength(t, font=f)
            whole += t
        if x_start + vwidth(e) > W - MX:
            raise Stop('%s: value of %s runs past the right margin' % (c.pid, e))
        vsrc = [src_cat(e, 'ALL', E), src_cat(e, 'super_hybrid', E)] if of_total else \
            [src_cat(e, 'members' if key_main == 'members' else 'ALL', E)]
        c.el('value.%s' % e, 'bar_value', whole, vsrc)
        y += rh
        if note and e == note[0]:
            y = c.para(bar_x, int(round(y)) - 4, note[1], SMALL, 'inter', 600, INK, right - bar_x, lead=1.12, el=note[2])
            c.el(note[2], 'row_note', note[1], note[3])
            y += 8
        if i % 5 == 0 and i < len(ranks):
            # the hairline under rows 5, 10, 15 and 20 sits in the middle of the clear band between this row's lowest ink
            # (descenders, commas) and the next row's highest ink; the rows open only as far as that band needs
            low = max(t['ink'][3] for t in c.texts[t_start:] if 'ink' in t)
            low = max([low] + [b['y1'] for b in c.bars if b['employer'] == e])
            if rules == 'open':
                gap = max(0.0, RULE_CLEAR * 2 + 3 - (y + rh / 2.0 - top_off - low))
                y += gap
                c.rule(int(round((low + (y + rh / 2.0 - top_off)) / 2.0)), width=3)
            elif rules == 'move':
                nxt_top = int(round(y + rh / 2.0)) - top_off   # the next row's highest possible ink
                ry = int(round((low + nxt_top) / 2.0))
                c.rule(ry, width=3)
                # the 3 px rule covers ry-1 .. ry+1; paper above it from low+1 and below it to nxt_top-1
                c.rule_clear.append((i, (ry - 1) - low - 1, nxt_top - (ry + 1) - 1))
    return int(round(y)) + 10


RULE_CLEAR = 4  # px of paper at least between a hairline (3 px) and any letter above or below it


def fit_ranked(build, rhs=tuple(range(110, 69, -1))):
    """Draws a ranked card with the tallest rows that fit above its foot."""
    last = None
    for rh in rhs:
        c, bottom, foot_top = build(rh)
        if bottom <= foot_top - 10:
            return c, bottom, foot_top, rh
        last = (rh, bottom, foot_top)
    raise Stop('no row height fits: %s' % (last,))


# Round 5 (the study's check of round 4): B and C take round 3's row heights again, read from round 3's build/summary.json
# (B 76, C 72.476; C's is the fraction round 3's fit reached: 76 - 74/21). The hairlines under rows 5, 10, 15 and 20 are
# moved into the band the rows leave when each clears every letter by RULE_CLEAR px above and below; if any one cannot, the
# four are left out on that card.
ROW_B = 76
ROW_C = 76 - 74 / 21.0


def fixed_rows(build, rh, name):
    c, y, ft = build(rh, 'move')
    rules = 'moved'
    if any(a < RULE_CLEAR or b < RULE_CLEAR for _, a, b in c.rule_clear):
        c, y, ft = build(rh, 'off')
        rules = 'left out'
    if y > ft - 10:
        raise Stop('%s does not fit at round 3\'s row height %.3f' % (name, rh))
    return c, y, ft, rules


B_VALUE_FS = 78  # B's "<outside> of <whole>" values: 78 px as in round 2 (the sizes stay), whatever B's row height


def vfs(rh, big=False):
    # values hold digits, $ and commas (no descenders); B's are fixed at round 2's size
    if big:
        return B_VALUE_FS
    return 74  # A1, A2 and C: round 2's 74 px (the sizes stay), whatever the row height


def draw_all(E, H_, L, facts, out):
    els = []
    os.makedirs(os.path.join(out, 'views'), exist_ok=True)
    if not ENTRY:
        os.makedirs(os.path.join(out, 'build', 'layout'), exist_ok=True)
    pics = {}; info = {}
    rk_all = rank_numbers(E, L, 'all'); rk_rest = rank_numbers(E, L, 'rest'); rk_mem = rank_numbers(E, L, 'members')
    order_all = [r['e'] for r in rk_all]
    smax = E[order_all[0]]['all']
    sub_all = "All federal giving by each employer's people, 21 employers."
    two_items = ('Everything else', 'Super PACs and hybrid PACs')
    foot_all = [(FOOT, 'foot')]

    def keep_others(pid):
        els[:] = [x for x in els if x[1] != pid]

    built = []
    for pid, kr, mk in (('ranked_all__google_and_jpmorgan', 'red_a1', '_marks_a1'),
                        ('ranked_all__five_tech_companies', 'red_a2', '_marks_a2')):
        def build(rh, pid=pid, kr=kr, mk=mk):
            keep_others(pid)
            c = Card(pid, els)
            y = top(c); y = head(c, H_, y, 'black_all', kr)
            y = legend(c, y, sub_all, items=two_items, mark=True)
            y = bars(c, E, rk_all, y, 'all', True, smax, rh, vfs(int(rh)), L=L, marks=H_[mk],
                     note=('openai', H_['openai_line'][0], 'openai_line', H_['openai_line'][1]))
            return c, y, foot_block(c, foot_all)
        built.append((pid, build) + fit_ranked(build))
    # A1 and A2: no empty band above the foot. Each card's rows take the tallest whole height that fits, then the space
    # left above the foot is shared out over its 21 rows (row heights in fractions of a pixel, positions rounded).
    for pid, build, c, y, ft, rh in built:
        rh_f = rh + (ft - 10 - y) / 21.0
        c, y, ft = build(rh_f)
        if y > ft - 10:
            rh_f -= 1.0 / 21
            c, y, ft = build(rh_f)
        if y > ft - 10:
            raise Stop('%s does not fit at row height %.3f' % (pid, rh_f))
        pics[pid] = c.finish(out, y, ft); info[pid] = {'row_height': round(rh_f, 3), 'value_fs': vfs(int(rh_f)),
                                                       'band_above_foot': ft - y}
    pid = 'ranked_without_super_pacs'

    def build_b(rh, rules='move'):
        keep_others(pid)
        c = Card(pid, els)
        y = top(c); y = head(c, H_, y, 'black_b', 'red_b')
        y = legend(c, y, LINE_B, items=('Outside super PACs and hybrid PACs', 'Super PACs and hybrid PACs'))
        y = bars(c, E, rk_rest, y, 'all', True, smax, rh, vfs(int(rh), True), of_total=True, L=L, rules=rules,
                 note=('openai', H_['openai_line'][0], 'openai_line', H_['openai_line'][1]))
        return c, y, foot_block(c, foot_all)
    c, y, ft, rules = fixed_rows(build_b, ROW_B, 'B')
    pics[pid] = c.finish(out, y, ft); info[pid] = {'row_height': ROW_B, 'value_fs': vfs(ROW_B, True), 'rules': rules,
                                                   'rule_clear': c.rule_clear, 'band_above_foot': ft - y}
    pid = 'ranked_members'
    foot_c = [(FOOT_C % facts['roster_date'], 'foot_members_rule'), (FOOT, 'foot')]

    def build_c(rh, rules='move'):
        keep_others('ranked_members')
        c = Card('ranked_members', els)
        y = top(c); y = head(c, H_, y, 'black_c', 'red_c', extra='body_c')
        y = legend(c, y, 'Gifts to members of Congress only, 21 employers.', two=False)
        y = bars(c, E, rk_mem, y, 'members', False, E[rk_mem[0]['e']]['members'], rh, vfs(int(rh)), L=L, rules=rules)
        return c, y, foot_block(c, foot_c)
    c, y, ft, rules = fixed_rows(build_c, ROW_C, 'C')
    pics[pid] = c.finish(out, y, ft); info[pid] = {'row_height': round(ROW_C, 3), 'value_fs': vfs(int(ROW_C)), 'rules': rules,
                                                   'rule_clear': c.rule_clear, 'band_above_foot': ft - y}
    # D
    pid = 'givers'
    c = Card(pid, els)
    y = top(c); y = head(c, H_, y, 'black_d', 'red_d')
    sub_d = ('The six largest of the 21 employers compared, by all federal giving, in that order: all giving, how many '
             'names gave, and dollars per name.')
    y = c.para(MX, y, sub_d, SMALL, 'inter', 400, MUTED, W - 2 * MX, el='subtitle'); c.el('subtitle', 'subtitle', sub_d, [])
    y += 40
    od = order_all[:6]
    fv = font(80, 'inter', 600)
    lab_w = max(c.d.textlength(SHOW[e], font=fv) for e in od) + 50
    x_all_r = MX + lab_w + c.d.textlength('$26,564,391', font=fv)
    colw = int((W - MX - (x_all_r + 90)) // 2)
    xA = int(x_all_r + 90); xB = xA + colw
    for eid, t, x, an in (('colhead.all', 'All giving', x_all_r, 'ra'), ('colhead.names', 'Names as filed', xA, 'la'),
                          ('colhead.per', 'Per name', xB, 'la')):
        c.text(x, y, t, SMALL, 'inter', 600, MUTED, anchor=an, el=eid); c.el(eid, 'column_head', t, [])
    y += SMALL + 26
    c.rule(y, width=3)
    foot_d = [(FOOT_D, 'foot_name'), (NAMES_DEF, 'names_def'), (FOOT, 'foot')]
    ft_top = H - BOTTOM - foot_height(c, foot_d) - 26
    note_h = len(c.wrap(H_['openai_line'][0], font(SMALL, 'inter', 600), W - 2 * MX)) * int(SMALL * 1.12) - 24 + 30
    rh = int((ft_top - 30 - y - note_h) // 6)
    nmax = max(E[e]['names'] for e in od); pmax = max(E[e]['all'] / E[e]['names'] for e in od)
    numw = max(c.d.textlength(t, font=fv) for t in ['12,912', '$107,548'])
    for e in od:
        cy = y + rh // 2
        isa = e == 'anthropic'
        c.text(MX, cy, SHOW[e], 80, 'inter', 600, INK, anchor='lm', el='label.%s' % e)
        c.el('label.%s' % e, 'row_label', SHOW[e], [])
        t_all = usd(E[e]['all'])
        c.text(x_all_r, cy, t_all, 80, 'inter', 600, INK, anchor='rm', el='value.%s.all' % e)
        c.el('value.%s.all' % e, 'number', t_all, [src_cat(e, 'ALL', E)])
        for (xx, v, mx, txt, eid) in ((xA, Decimal(E[e]['names']), Decimal(nmax), format(E[e]['names'], ','), 'names'),
                                       (xB, E[e]['all'] / E[e]['names'], pmax, usd(E[e]['all'] / E[e]['names']), 'per')):
            span = colw - 60 - numw - 24
            x1 = xx + float(v) / float(mx) * span
            c.d.rectangle((xx, cy - 36, round(x1) - 1, cy + 36), fill=ACCENT if isa else INK)
            c.bars.append({'el': 'bar.%s.%s' % (e, eid), 'employer': e, 'seg': eid, 'value': str(v), 'x0': xx, 'x1': round(x1),
                           'y0': cy - 36, 'y1': cy + 36, 'col': list(ACCENT if isa else INK), 'exact_x0': xx, 'exact_x1': x1,
                           'scale': [str(mx), span]})
            c.text(round(x1) + 24, cy, txt, 80, 'inter', 600, INK, anchor='lm', el='value.%s.%s' % (e, eid))
            c.el('value.%s.%s' % (e, eid), 'number', txt, [src_cat(e, 'ALL', E)] if eid == 'per' else
                 [('by_employer_category.tsv', '%s:line %d' % (e, E[e]['line']), 'names')])
        y += rh
        if e == 'openai':
            y = c.para(MX, y - 24, H_['openai_line'][0], SMALL, 'inter', 600, INK, W - 2 * MX, lead=1.12, el='openai_line')
            c.el('openai_line', 'row_note', H_['openai_line'][0], H_['openai_line'][1])
            y += 30
        if e != od[-1]:
            c.rule(y, width=3)
    ft = foot_block(c, foot_d)
    pics[pid] = c.finish(out, y, ft); info[pid] = {'row_height': rh, 'value_fs': 80}
    return pics, els, info, {'all': rk_all, 'rest': rk_rest, 'members': rk_mem}


SHEET_LINES = {'ranked_all__google_and_jpmorgan': 'A1. By all federal giving; second sentence: Google and JPMorgan Chase.',
               'ranked_all__five_tech_companies': 'A2. By all federal giving; second sentence: five tech companies.',
               'ranked_without_super_pacs': 'B. By all giving except super and hybrid PACs.',
               'ranked_members': 'C. By gifts to members of Congress only.',
               'givers': ("D. Six largest by all giving: names, dollars per name. Caution: a name is counted once for each ZIP "
                          "code it is filed from: %s for Anthropic, %s without the ZIP code; the study's own count of the same "
                          "giving finds %s names.")}
SHEET_NOTE = ('Pick one: A1, A2, B, C or D. A1 and A2 differ in the second sentence and the rows it marks. Each picture is 3000 by 3000; '
              'every figure is read from the frozen count of Dec. 18, 2026.')


def contact_sheet(pics, facts, E, out, els):
    tw, gap = 940, 30
    cap_w = tw - 70  # captions stop 70 px short of the thumbnail's right edge: 100 px of paper between neighbouring captions
    f = font(36, 'inter', 600); fb = font(48, 'inter', 700)
    tmp = Card('contact_sheet', els, height=10)
    lines = dict(SHEET_LINES)
    lines['givers'] = lines['givers'] % (format(E['anthropic']['names'], ','),
                                         format(int(facts['anthropic_names_without_zip']), ','), facts['own_names_anthropic'])
    n_lines = max(len(tmp.wrap(lines[p], f, cap_w)) for p in PICS)
    if n_lines > 6:
        raise Stop('contact sheet caption longer than six lines')
    sheet_h = 40 + 2 * tw + 230 + 14 + n_lines * 46 + 40  # the sheet grows with its longest caption
    cs = Image.new('RGB', (3000, sheet_h), PAPER); dd = ImageDraw.Draw(cs)
    texts = []
    for i, p in enumerate(PICS):
        x = MX - 75 + (i % 3) * (tw + gap); yy = 40 + (i // 3) * (tw + 230)
        cs.paste(Image.open(pics[p]).resize((tw, tw), Image.LANCZOS), (x, yy))
        wl = tmp.wrap(lines[p], f, cap_w)
        ty = yy + tw + 14
        for ln in wl:
            dd.text((x, ty), ln, font=f, fill=INK); texts.append({'el': 'caption.' + p, 'text': ln, 'fs': 36, 'x': x, 'y': ty})
            ty += 46
        els.append(('contact_sheet.caption.%s' % LETTER[p], 'contact_sheet', 'caption', lines[p], '', '', ''))
    x = MX - 75 + 2 * (tw + gap); yy = 40 + tw + 230 + 60
    for ln in tmp.wrap(SHEET_NOTE, fb, tw):
        dd.text((x, yy), ln, font=fb, fill=INK); texts.append({'el': 'note', 'text': ln, 'fs': 48, 'x': x, 'y': yy})
        yy += 62
    els.append(('contact_sheet.note', 'contact_sheet', 'note', SHEET_NOTE, '', '', ''))
    cs.save(os.path.join(out, 'contact_sheet.png'))
    json.dump({'picture': 'contact_sheet', 'texts': texts, 'fonts_used': sorted(FONTS_USED)},
              open(os.path.join(out, 'build', 'layout', 'contact_sheet.json'), 'w'), indent=1)
    return os.path.join(out, 'contact_sheet.png')


CLAIM_B = ('People who list Anthropic as their employer gave %s in federal political gifts since the start of 2025, %s of it '
           'outside super and hybrid PACs. Outside super and hybrid PACs, more than the employees of any other of the 21 '
           'employers; next is %s (%s).')


def claims(H_):
    """Each claim is two whole sentences; none is shortened. B's claim is the wording ruled for the claim (its sentences say
    "super and hybrid PACs"); its figures are the card's, read from the table."""
    if H_['_b_k'] != 1:
        raise Stop('B: the claim of B names the next employer only; on this table the second sentence names %d' % H_['_b_k'])
    claim_b = CLAIM_B % H_['_b_vals']
    return {'A1': [H_['black_all'][0], H_['red_a1'][0]], 'A2': [H_['black_all'][0], H_['red_a2'][0]],
            'B': [claim_b], 'C': [H_['black_c'][0], H_['red_c'][0]],
            'D': [H_['black_d'][0], H_['red_d'][0]]}


def check_claims(H_):
    for k, parts in claims(H_).items():
        t = ' '.join(parts)
        if len(t) > 280:
            raise Stop('claim %s is %d characters, more than 280' % (k, len(t)))


def write_claims(H_, out, only=None):
    if not ENTRY:
        os.makedirs(os.path.join(out, 'texts'), exist_ok=True)
    for k, parts in claims(H_).items():
        if only is not None and k != only:
            continue
        # --entry-layout: the claim stands at the top of the entry, beside README.md
        open(os.path.join(out, 'claim_%s.txt' % k) if ENTRY else os.path.join(out, 'texts', 'claim_%s.txt' % k), 'w').write(
            ' '.join(parts) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--table-dir', required=True)
    ap.add_argument('--frozen', required=True)
    ap.add_argument('--limits', required=True, help='limits_by_employer.tsv')
    ap.add_argument('--facts', required=True, help='limits_facts.tsv')
    ap.add_argument('--freeze-file', default=None, help='the freeze note; when given, every figure is checked against it')
    ap.add_argument('--freeze-sha', default=FREEZE_SHA)
    ap.add_argument('--limits-sha', default=LIMITS_SHA)
    ap.add_argument('--out', default=os.path.dirname(HERE))
    ap.add_argument('--no-draw', action='store_true', help='check and recount only')
    ap.add_argument('--only', default=None, choices=['A1', 'A2', 'B', 'C', 'D'],
                    help='write only this picture, its .html, views, elements and claim (no contact sheet)')
    ap.add_argument('--entry-layout', action='store_true',
                    help='with --only: write the entry\'s own lay-out (figures/, views/, elements.tsv, claim at the top) and '
                         'no build/ records (inputs.sha256, layout, summary.json)')
    a = ap.parse_args(argv)
    global ONLY, ENTRY
    ONLY = None if a.only is None else {p for p in PICS if LETTER[p] == a.only}
    ENTRY = bool(a.entry_layout)
    if ENTRY and ONLY is None:
        print('STOP: --entry-layout needs --only', file=sys.stderr)
        return 2
    log = []
    try:
        ftext = check_inputs(a, log)
        cat, conc, big = read_tables(a.table_dir)
        fr = parse_freeze_ranking(ftext) if ftext is not None else None
        E = recount(cat, conc, fr)
        L = read_limits(a.limits)
        facts = read_facts(a.facts)
        if set(L) != set(E):
            raise Stop('the limits table names other employers')
        for e in E:
            if Decimal(L[e]['total']) != E[e]['all']:
                raise Stop('%s: limits table total %s, count %s' % (e, L[e]['total'], E[e]['all']))
        H_ = headlines(E, ftext, big)
        check_claims(H_)
    except Stop as ex:
        print('STOP: %s' % ex, file=sys.stderr)
        return 2
    summary = {'close_all': close_pairs(E, 'all'), 'close_rest': close_pairs(E, 'rest'),
               'close_members': close_pairs(E, 'members'),
               'headlines': {k: v[0] for k, v in H_.items() if not k.startswith('_')}, 'b_k': H_['_b_k'], 'c_k': H_['_c_k'],
               'freeze_note_checked': ftext is not None}
    if a.no_draw:
        summary['ranks'] = {k: [(r['e'], r['n']) for r in rank_numbers(E, L, k)] for k in ('all', 'rest', 'members')}
        print(json.dumps(summary, default=str, indent=1))
        return 0
    try:
        pics, els, info, ranks = draw_all(E, H_, L, facts, a.out)
        if ONLY is None:
            pics['contact_sheet'] = contact_sheet(pics, facts, E, a.out, els)
        else:
            pics = {k: v for k, v in pics.items() if k in ONLY}
            els = [r for r in els if r[1] in ONLY]
    except Stop as ex:
        print('STOP: %s' % ex, file=sys.stderr)
        return 2
    with open(os.path.join(a.out, 'elements.tsv'), 'w') as f:
        f.write('element\tpicture\tkind\ttext_or_value\ttable\trow\tcolumn\n')
        for r in els:
            f.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
    summary['ranks'] = {k: [(r['e'], r['n'], str(r['gap']), str(r['bound']), r['shared']) for r in v] for k, v in ranks.items()}
    summary['layout'] = info
    summary['colours'] = {k: hexc(v) for k, v in COLOURS.items()}
    if not ENTRY:
        json.dump(summary, open(os.path.join(a.out, 'build', 'summary.json'), 'w'), default=str, indent=1)
    write_claims(H_, a.out, a.only)
    if not ENTRY:
        with open(os.path.join(a.out, 'build', 'inputs.sha256'), 'w') as f:
            for (n, p, h) in log:
                f.write('%s  %s\n' % (h, os.path.basename(p)))
    for p in sorted(pics.values()):
        print('drew %s %s' % (os.path.basename(p), sha(p)))
    print('rebuild: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
