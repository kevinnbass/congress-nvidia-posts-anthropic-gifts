#!/usr/bin/env python3
"""Checks every drawn number and string against the input tables by a second route, then runs planted faults.

Second route: the IF00 seat table is read with csv (as the build does) and summed in whole cents (no Decimal, no record.tsv);
expected strings are rebuilt here. They are compared with what the draw calls put on the canvas (render_log.tsv) and
with the pixels of figure.png (each tile's fill, each bar's length in the House color, the track's dot; the tick by its logged position).
Also: elements.tsv against render_log.tsv both ways; the committee's counts against summary.tsv and the all-committees
row; the cut of the place marks, by dollars and by the column tied_at_this_place; required wordings present and forbidden ones absent in the figure and in claims.tsv; straight quotes.

Usage: python3 -I -B build/check.py [--dir DIR] [--outdir DIR2]
  DIR holds figure.png, elements.tsv and render_log.tsv (default: this folder); the check writes check_output.txt and the
  planted copies (plants/<n>/) into DIR2 (default out/check in this folder), refusing any that exist. A plant whose run stops
  with an error is counted as not rejected. Exit 0 only on PASS.
       python3 -I -B build/check.py --list-plants   (prints the planted faults, one per line, and runs nothing)"""
import csv, io, re, shutil, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent   # this folder
OWN = ROOT / 'record'
_ARGS = [a for a in sys.argv[1:] if a not in ('--list-plants',)]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--dir', '--outdir') for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --dir DIR and --outdir DIR2, or --list-plants)')
_a = sys.argv[1:]
LIST = '--list-plants' in _a
DIR = Path(_a[_a.index('--dir') + 1]) if '--dir' in _a else ROOT
CHK = Path(_a[_a.index('--outdir') + 1]) if '--outdir' in _a else ROOT / 'out' / 'check'
REAL = dict(
    table=OWN / 'IF00_house-energy-and-commerce.tsv',
    summary=OWN / 'summary.tsv',
    largest=OWN / 'largest_figures.tsv',
    allc=OWN / 'gifts_by_committee.tsv',
    chambers=OWN / 'chambers.tsv',
    elements=DIR / 'elements.tsv', render=DIR / 'render_log.tsv', png=DIR / 'figure.png',
    claim=ROOT / 'claims.tsv',
)
HOUSE = (0xC9, 0x8A, 0x00); TINT = (0xF5, 0xE6, 0xC2); WHITE = (255, 255, 255)


def rows(p):
    return list(csv.DictReader(io.StringIO(Path(p).read_text(encoding='utf-8')), delimiter='\t'))


def cents(s):
    a, _, b = s.strip().partition('.')
    return int(a) * 100 + int((b + '00')[:2])


def usd_c(c):                       # half-up to the dollar, from cents
    return '$' + format((c + 50) // 100, ',')


def pct_c(a, b):                    # one decimal, half-up, integers only
    q = (a * 2000 + b) // (2 * b)
    return f'{q // 10}.{q % 10}'


def near(a, b, tol):
    return abs(a - b) <= tol


def run(paths, out):
    fails = []
    def bad(code, msg):
        fails.append(code); out.append(f'  FAIL {code}: {msg}')
    ok = [0]
    def good():
        ok[0] += 1

    T = rows(paths['table'])
    counted = [r for r in T if r['in_the_count'] == 'yes']
    c = {r['seat_on_the_page']: cents(r['gifts_from_anthropic_employees_usd']) for r in T}
    n_gift = sum(1 for r in counted if c[r['seat_on_the_page']] > 0)
    total = sum(c[r['seat_on_the_page']] for r in counted)
    ch = [r for r in rows(paths['chambers']) if r['chamber'] == 'House' and r['basis'].startswith('as the Clerk')][0]
    h_n, h_g, h_c = int(ch['members']), int(ch['with_any_gift']), cents(ch['dollars'])
    S = [r for r in rows(paths['summary']) if r['code'] == 'IF00'][0]
    A = [r for r in rows(paths['allc']) if r['code'] == 'IF00'][0]
    LG_ALL = [r for r in rows(paths['largest']) if r['chamber'] == 'House']
    # the cut by a second route, from the dollar column in cents: the most places up to 15 whose last is above the next
    lc = sorted((cents(r['gifts_from_anthropic_employees_usd']) for r in LG_ALL), reverse=True)
    cut = max(k for k in range(1, 16) if k <= len(lc) and (k == len(lc) or lc[k - 1] > lc[k]))
    flag_cut = max(k for k in range(1, 16) if all(r.get('tied_at_this_place', '') == '' for r in LG_ALL if int(r['place']) <= k))
    if cut != flag_cut:
        bad('CUT', f'cut by dollars {cut}, by the tied_at_this_place column {flag_cut}')
    else:
        good()
    LG = [r for r in LG_ALL if int(r['place']) <= cut]

    # 1. the committee's counts by this route against the summary row and the all-committees row
    side = {s: [r for r in counted if r['side'] == s] for s in ('majority', 'minority')}
    party = {s: sorted({r['party'] for r in side[s]}) for s in side}
    split = '; '.join(f"{p}: {sum(1 for r in counted if r['party'] == p and c[r['seat_on_the_page']] > 0)} of {sum(1 for r in counted if r['party'] == p)}, ${sum(c[r['seat_on_the_page']] for r in counted if r['party'] == p) / 100:,.2f}"
                      for p in sorted({r['party'] for r in counted}))
    big = max(counted, key=lambda r: c[r['seat_on_the_page']])
    mine = dict(members_counted=str(len(counted)), with_a_gift=str(n_gift), with_10000_or_more=str(sum(1 for r in counted if c[r['seat_on_the_page']] >= 1000000)),
                dollars=f'{total / 100:.2f}', pct_with_a_gift=pct_c(n_gift, len(counted)), chamber_line=f'{h_g} of {h_n}', chamber_pct=pct_c(h_g, h_n),
                largest_member=big['name_in_the_study'], largest_member_usd=f"{c[big['seat_on_the_page']] / 100:.2f}", by_party_with_a_gift_of_members_and_dollars=split,
                seat_rows_on_the_page=str(len(T)))
    for k, v in mine.items():
        if S[k] != v:
            bad('SUMMARY', f'{k}: summary.tsv {S[k]!r}, recount {v!r}')
        else:
            good()
    for k, a in (('members_counted', 'members_counted'), ('with_a_gift', 'with_any_gift'), ('with_10000_or_more', 'with_10000_plus'), ('dollars', 'dollars')):
        if A[a] != mine[k]:
            bad('ALLC', f'{a}: all-committees row {A[a]!r}, recount {mine[k]!r}')
        else:
            good()
    out.append(f"  recount: {n_gift} of {len(counted)} with a gift; {mine['with_10000_or_more']} with $10,000 or more; ${total / 100:,.2f}; {split}; largest {mine['largest_member']} ${c[big['seat_on_the_page']] / 100:,.2f}")
    out.append(f"  summary.tsv:  {S['with_a_gift']} of {S['members_counted']}; {S['with_10000_or_more']}; ${float(S['dollars']):,.2f}; {S['by_party_with_a_gift_of_members_and_dollars']}; largest {S['largest_member']} ${float(S['largest_member_usd']):,.2f}")
    out.append(f"  all-committees row {A['rank_by_dollars']}: {A['with_any_gift']} of {A['members_counted']}; {A['with_10000_plus']}; ${float(A['dollars']):,.2f}")

    # 2. what was drawn (render_log) against expected strings from the table
    RL = rows(paths['render'])
    RD = {}
    for r in RL:
        RD.setdefault(r['element_id'], r)
    tiles = [r for r in RL if r['kind'] == 'tile']
    if len(tiles) != len(T):
        bad('TILES', f'{len(tiles)} tiles drawn for {len(T)} seat rows')
    for i, r in enumerate(T, 1):
        m = f'M{i:02d}'; s = r['seat_on_the_page']
        exp = {f'{m}.name': r['name_as_the_page_prints_it'], f'{m}.ps': f"{r['party']}-{r['state']}", f'{m}.usd': usd_c(c[s])}
        if r['title_as_printed']:
            exp[f'{m}.title'] = r['title_as_printed'].upper()
        elif f'{m}.title' in RD:
            bad('TITLE', f'{m}: a title drawn where the page prints none')
        for k, v in exp.items():
            if k not in RD or RD[k]['text'] != v:
                bad('TILE_TEXT', f"{k}: drawn {RD.get(k, {}).get('text')!r}, table {v!r}")
            else:
                good()
        t = [x for x in tiles if x['element_id'] == f'{m}.tile']
        want = 'gift' if c[s] > 0 else 'none'
        if not t or t[0]['text'] != want:
            bad('TILE_FILL_LOG', f'{m}: logged {t[0]["text"] if t else None}, table {want}')
        else:
            good()
    # order: tiles drawn left to right, top to bottom in the page's order, majority block before minority
    pos = [(int(float(x['y0'])), int(float(x['x0'])), x['element_id']) for x in tiles]
    if [p[2] for p in sorted(pos)] != [f'M{i:02d}.tile' for i in range(1, len(T) + 1)]:
        bad('ORDER', 'tiles are not in the page order')
    else:
        good()

    # 3. pixels: tile fill, bar length in the House color, track
    im = Image.open(paths['png']).convert('RGB'); px = im.load()
    filled = 0
    for i, r in enumerate(T, 1):
        m = f'M{i:02d}'; s = r['seat_on_the_page']
        t = [x for x in tiles if x['element_id'] == f'{m}.tile']
        b = [x for x in RL if x['element_id'] == f'{m}.bar']
        if not t or not b:
            bad('PIXEL', f'{m}: no tile or bar logged'); continue
        x0, y0, x1, y1 = (int(float(t[0][k])) for k in ('x0', 'y0', 'x1', 'y1'))
        sample = px[x0 + 10, y1 - 12]
        is_tint = all(abs(a - b2) <= 6 for a, b2 in zip(sample, TINT))
        is_white = all(abs(a - b2) <= 6 for a, b2 in zip(sample, WHITE))
        filled += is_tint
        if (c[s] > 0 and not is_tint) or (c[s] == 0 and not is_white):
            bad('PIXEL_FILL', f'{m}: pixel {sample} for a table figure of {usd_c(c[s])}')
        else:
            good()
        bx0, by0, bx1, by1 = (float(b[0][k]) for k in ('x0', 'y0', 'x1', 'y1'))
        full = float(b[0]['extra'].split('full=')[1])
        yy = int(by0 + 8); xs = int(bx0)
        run_ = 0
        while px[xs + run_, yy] == HOUSE:
            run_ += 1
        expect = c[s] / 15000000 * full          # one scale: $150,000 = the bar's full width (F.leg_bar)
        if c[s] == 0 and run_ != 0:
            bad('BAR', f'{m}: {run_} px of bar for $0')
        elif c[s] > 0 and not near(run_, max(expect, 3), 2.0):
            bad('BAR', f'{m}: bar {run_} px, expected {expect:.1f} px for {usd_c(c[s])}')
        else:
            good()
    out.append(f'  pixels: {filled} tiles filled in the tile color; the table has {n_gift} with a gift')
    if filled != n_gift:
        bad('PIXEL_COUNT', f'{filled} filled tiles against {n_gift}')
    dot = RD.get('TRACK.committee_dot'); tick = RD.get('TRACK.house_tick')
    if dot and tick:
        x0t = float(dot['extra'].split(';')[0].split('=')[1]); x1t = float(dot['extra'].split(';')[1].split('=')[1])
        if not near(float(dot['x0']), x0t + n_gift / len(counted) * (x1t - x0t), 1.0) or not near(float(tick['x0']), x0t + h_g / h_n * (x1t - x0t), 1.0):
            bad('TRACK', 'dot or tick not at its share')
        else:
            good()
        ty = int(float(dot['y0'])); cx = int(float(dot['x0']))
        if px[cx, ty] != HOUSE:
            bad('TRACK_PIXEL', f'no dot in the House color at the committee share ({px[cx, ty]})')
        else:
            good()
    else:
        bad('TRACK', 'track not logged')

    # 4. strip, headline, side labels: numbers rebuilt here
    maj, mnr = side['majority'], side['minority']
    need = {
        'F.headline': [f'{n_gift} of the {len(counted)} members of House Energy and Commerce', f'{h_g} of {h_n}', "gifts from Anthropic's employees"],
        'F.s1_num': [f'{n_gift} of {len(counted)}'],
        'F.s1_cap': [f'({pct_c(n_gift, len(counted))}%)', f"House's {h_g} of {h_n} ({pct_c(h_g, h_n)}%)"],
        'F.s2_num': [usd_c(total)],
        'F.s2_cap': ['together', f'{pct_c(len(counted), h_n)}%', f'{pct_c(total, h_c)}%', usd_c(h_c)],
        'F.s3_num': [usd_c(c[big['seat_on_the_page']])],
        'F.s3_cap': [big['name_as_the_page_prints_it'], 'largest figure of any House member'],
        'F.side_maj': [f"({'/'.join(party['majority'])})", f'{len(maj)} SEATS', f"{sum(1 for r in maj if c[r['seat_on_the_page']] > 0)} WITH A GIFT", usd_c(sum(c[r['seat_on_the_page']] for r in maj))],
        'F.side_min': [f"({'/'.join(party['minority'])})", f'{len(mnr)} SEATS', f"{sum(1 for r in mnr if c[r['seat_on_the_page']] > 0)} WITH A GIFT", usd_c(sum(c[r['seat_on_the_page']] for r in mnr))],
        'F.leg_bar': ['$150,000'],
        'F.leg_place': [f'among the {cut} largest figures of all House members'],
        'F.subtitle': ['Dec. 7, 2026', 'people who gave Anthropic as their employer'],
        'F.foot2': ['A record of gifts shows who received them, not why.'],
        'F.foot3': ['A roster shows who sits on a committee.'],
        'F.source': ["Counted by script from the filings and the chambers' committee pages. Sources:", 'Built '],
    }
    if LG[0]['name_in_the_study'] != big['name_in_the_study']:
        bad('LARGEST', 'the committee\'s largest is not first in the House')
    if 'F.top_mark' not in RD or LG[0]['name_in_the_study'] != big['name_in_the_study']:
        bad('TOP_MARK', 'mark missing')
    for k, subs in need.items():
        t = RD.get(k, {}).get('text', '')
        for sub in subs:
            if sub not in t:
                bad('STRING', f'{k}: {sub!r} not in {t!r}')
            else:
                good()
    if RD.get('F.foot2', {}).get('text') != 'A record of gifts shows who received them, not why.' or RD.get('F.foot3', {}).get('text') != 'A roster shows who sits on a committee.':
        bad('FOOT', 'a foot line is not exact')
    # every number drawn anywhere must be a number this route can produce
    allowed = {usd_c(v) for v in c.values()} | {usd_c(total), usd_c(h_c), '$150,000', usd_c(sum(c[r['seat_on_the_page']] for r in maj)), usd_c(sum(c[r['seat_on_the_page']] for r in mnr))}
    for r in RL:
        for mny in re.findall(r'\$[\d,]+(?! million)', r['text']):
            if mny not in allowed:
                bad('STRAY_AMOUNT', f"{r['element_id']}: {mny} is no amount of the table")

    # 4b. place marks from largest_figures.tsv; the ranking line from the all-committees table
    for i, r in enumerate(T, 1):
        m = f'M{i:02d}'
        pl = [x for x in LG if x['name_in_the_study'] == r['name_in_the_study'] and x['state'] == r['state']]
        if pl and pl[0]['place'] != '1':
            if RD.get(f'{m}.place', {}).get('text') != f"HOUSE NO. {pl[0]['place']}":
                bad('PLACE', f"{m}: drawn {RD.get(f'{m}.place', {}).get('text')!r}, House place {pl[0]['place']}")
            else:
                good()
        elif f'{m}.place' in RD:
            bad('PLACE', f'{m}: a place mark drawn for a member not among the {cut} (or the first, which carries the top mark)')
    ALL = rows(paths['allc'])
    h1m = [x['code'] for x in ALL if x['chamber'] == 'House' and cents(x['dollars']) > 100000000]
    rl = RD.get('F.rank_line', {}).get('text', '')
    for sub in (f'Of all {len(ALL)} full committees', f"row {A['rank_by_dollars']},"):
        if sub not in rl:
            bad('RANK_LINE', f'{sub!r} not in {rl!r}')
        else:
            good()
    if 'the only House committee' in rl and h1m != ['IF00']:
        bad('RANK_LINE', f'House committees past $1 million: {h1m}')

    # 5. elements.tsv and render_log.tsv agree both ways
    EL = {r['element_id']: r['text'] for r in rows(paths['elements'])}
    RT = {r['element_id']: r['text'] for r in RL if r['kind'] == 'text'}
    for k in set(EL) | set(RT):
        if EL.get(k) != RT.get(k):
            bad('ELEMENTS', f'{k}: elements.tsv {EL.get(k)!r}, drawn {RT.get(k)!r}')
    if set(EL) == set(RT):
        good()

    # 6. wording in the figure and the texts
    texts = {'figure': '\n'.join(RT.values()), 'claim': Path(paths['claim']).read_text(encoding='utf-8')}
    for name, t in texts.items():
        body = t
        for pat, code in ((r"from Anthropic(?!'s employees)", 'FORBID_FROM_ANTHROPIC'), (r'Anthropic gave', 'FORBID_ANTHROPIC_GAVE'), (r'\bbought\b', 'FORBID_BOUGHT'),
                          (r'to the committee', 'FORBID_TO_COMMITTEE'), (r'random draw|chance of', 'FORBID_CHANCE'), (r'jurisdiction|oversee|regulat', 'FORBID_JURISDICTION'),
                          (r'[‘’“”]', 'CURLY'), (r'\bverified\b|\bchecked by\b', 'FORBID_CHECK_CLAIM')):
            if re.search(pat, body, flags=re.I):
                bad(code, f'{name}: /{pat}/ found')
    for sub in (f'{n_gift} of the {len(counted)}', f'{h_g} of {h_n}', usd_c(total), usd_c(c[big['seat_on_the_page']])):
        if sub not in texts['claim']:
            bad('CLAIM', f'{sub!r} not in claim')
        else:
            good()
    return fails, ok[0]


def plant(n, base, what, fn):
    d = CHK / 'plants' / f'{n:02d}'
    d.mkdir(parents=True)
    p = dict(base)
    src = Path(base[what]); dst = d / src.name
    shutil.copyfile(src, dst)
    fn(dst)
    p[what] = dst
    return p


def sub_text(old, new, count=1):
    def f(path):
        t = path.read_text(encoding='utf-8')
        assert old in t, (path, old)
        path.write_text(t.replace(old, new, count), encoding='utf-8')
    return f


def paint_tile(path):
    RL = rows(REAL['render'])
    t = [x for x in RL if x['element_id'] == 'M05.tile'][0]
    im = Image.open(path).convert('RGB')
    x0, y0, x1, y1 = (int(float(t[k])) for k in ('x0', 'y0', 'x1', 'y1'))
    for x in range(x0 + 4, x0 + 30):
        for y in range(y1 - 20, y1 - 4):
            im.putpixel((x, y), WHITE)
    im.save(path)


def shorten_bar(path):
    RL = rows(REAL['render'])
    b = [x for x in RL if x['element_id'] == 'M19.bar'][0]
    im = Image.open(path).convert('RGB')
    x0, y0 = int(float(b['x0'])), int(float(b['y0']))
    for x in range(x0 + 60, x0 + 200):
        for y in range(y0, y0 + 16):
            im.putpixel((x, y), (0xEC, 0xE8, 0xE3))
    im.save(path)


def main():
    out = ['CHECK: House Energy and Commerce grid, every drawn number against the input tables by a second route', '', 'REAL FILES']
    PL = [
        ('one member\'s figure changed in the seat table (Richard Hudson 50000.00 -> 51000.00)', 'table', sub_text('\t50000.00\tyes\tyes\t50000.00', '\t51000.00\tyes\tyes\t51000.00'), {'TILE_TEXT', 'SUMMARY', 'ALLC', 'BAR'}),
        ('summary.tsv count changed (30 -> 31 with a gift)', 'summary', sub_text('\t54\t30\t22\t1014436.77', '\t54\t31\t22\t1014436.77'), {'SUMMARY'}),
        ('the House line changed in chambers.tsv (149 -> 150)', 'chambers', sub_text('431\t149\t93', '431\t150\t93'), {'STRING', 'CLAIM', 'TRACK'}),
        ('a drawn name changed in the render log', 'render', sub_text('\tLori Trahan\t', '\tLori Trahen\t'), {'TILE_TEXT', 'ELEMENTS'}),
        ('a tile logged as filled for a $0 member', 'render', sub_text('M02.tile\ttile\tnone', 'M02.tile\ttile\tgift'), {'TILE_FILL_LOG'}),
        ('a tile painted white in the PNG (Richard Hudson)', 'png', paint_tile, {'PIXEL_FILL', 'PIXEL_COUNT'}),
        ('a bar shortened in the PNG (Jay Obernolte)', 'png', shorten_bar, {'BAR'}),
        ('an element missing from elements.tsv', 'elements', lambda p: p.write_text(''.join(l for l in p.read_text(encoding='utf-8').splitlines(True) if not l.startswith('F.foot3\t')), encoding='utf-8'), {'ELEMENTS'}),
        ('"from Anthropic" without "employees" in claims.tsv', 'claim', sub_text("gifts from Anthropic's employees", 'gifts from Anthropic'), {'FORBID_FROM_ANTHROPIC'}),
        ('"to the committee" in claims.tsv', 'claim', sub_text('Its members together received', 'Gifts to the committee came to'), {'FORBID_TO_COMMITTEE'}),
        ('a curly quotation mark in claims.tsv', 'claim', sub_text("Anthropic's", 'Anthropic’s'), {'CURLY', 'FORBID_FROM_ANTHROPIC'}),
        ('the House line changed in claims.tsv (149 of 431 -> 148 of 431)', 'claim', sub_text('149 of 431', '148 of 431', 99), {'CLAIM'}),
        ('two tiles swapped in the render log order (M01 and M02 positions)', 'render', lambda p: p.write_text(swap_tiles(p.read_text(encoding='utf-8')), encoding='utf-8'), {'ORDER'}),
        ('a foot line dropped from the render log', 'render', lambda p: p.write_text(''.join(l for l in p.read_text(encoding='utf-8').splitlines(True) if not l.startswith('F.foot2\t')), encoding='utf-8'), {'STRING', 'FOOT', 'ELEMENTS'}),
        ('a place mark changed in the render log (HOUSE NO. 7 -> HOUSE NO. 6)', 'render', sub_text('HOUSE NO. 7', 'HOUSE NO. 6'), {'PLACE'}),
        ('a second House committee past $1 million in the all-committees table', 'allc', sub_text('\t514683.', '\t1514683.'), {'RANK_LINE'}),
        ("the legend's cut changed in the render log (14 -> 15)", 'render', sub_text('place among the 14 ', 'place among the 15 '), {'STRING'}),
        ('a mark HOUSE NO. 15 drawn for Richard Hudson (M05) in the render log', 'render', lambda p: p.write_text(p.read_text(encoding='utf-8') + 'M05.place\ttext\tHOUSE NO. 15\t0\t0\t1\t1\t\n', encoding='utf-8'), {'PLACE'}),
        ('the tie at place 15 broken in largest_figures.tsv (Tom Barrett 50000.00 -> 50000.01) while the column still says tied', 'largest', sub_text('\t50000.00\t1.4\t2\t', '\t50000.01\t1.4\t2\t'), {'CUT'}),
        ('"bought" in claims.tsv', 'claim', sub_text('Its members together received', 'Its members together bought'), {'FORBID_BOUGHT'}),
    ]
    if LIST:
        print('\n'.join(desc for desc, what, fn, codes in PL))
        return 0
    fails, oks = run(REAL, out)
    out.append(f'  real files: {oks} checks OK, {len(fails)} failures')
    out += ['', 'PLANTED FAULTS (each must fail for its own reason; a run that stops with an error is not counted)']
    caught = 0
    for n, (desc, what, fn, codes) in enumerate(PL, 1):
        p = plant(n, REAL, what, fn)
        sub = []
        try:
            f, _ = run(p, sub)
        except Exception as ex:
            out.append(f'  plant {n:02d} {desc}: CRASHED ({type(ex).__name__}), not counted as rejected')
            continue
        hit = codes & set(f)
        if hit:
            caught += 1
            out.append(f'  plant {n:02d} {desc}: rejected ({", ".join(sorted(hit))}; codes seen {sorted(set(f))})')
        else:
            out.append(f'  plant {n:02d} {desc}: NOT REJECTED for its reason (codes seen {sorted(set(f))})')
    verdict = 'PASS' if not fails and caught == len(PL) else 'FAIL'
    out += ['', f'{verdict}: real files {oks} OK and {len(fails)} failures; planted faults {caught} of {len(PL)} rejected for their own reason']
    text = '\n'.join(out) + '\n'
    CHK.mkdir(parents=True, exist_ok=True)
    with open(CHK / 'check_output.txt', 'x', encoding='utf-8') as fh:
        fh.write(text)
    print(text, end='')
    return 0 if verdict == 'PASS' else 1


def swap_tiles(t):
    lines = t.splitlines(True)
    i1 = [i for i, l in enumerate(lines) if l.startswith('M01.tile\t')][0]
    i2 = [i for i, l in enumerate(lines) if l.startswith('M02.tile\t')][0]
    a = lines[i1].split('\t'); b = lines[i2].split('\t')
    a[3:7], b[3:7] = b[3:7], a[3:7]
    lines[i1] = '\t'.join(a); lines[i2] = '\t'.join(b)
    return ''.join(lines)


if __name__ == '__main__':
    sys.exit(main())
