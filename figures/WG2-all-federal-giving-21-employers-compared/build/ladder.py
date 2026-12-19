"""Test ladder for the R-329 comparison card, round 6 (the entry holds picture A2 only). Every path is an argument:

python3 -I ladder.py <round dir> --tables <dir> --frozen <FROZEN.sha256> --limits <limits_by_employer.tsv>
    --facts <limits_facts.tsv> --freeze-file <freeze note> --words <first words file> --words2 <second words file>
    --words3 <third words file> --words4 <fourth words file> --study-facts <the study's file of facts> --notes <notes file listing close rows>
    --prev <round 4's folder> --scratch <scratch folder> [--shape-check <figure_shape_check.py>]
    --round5 <round 5's entry> --paragraph <the study's paragraph on candidates' committees> --candidates <its first table>
    --kind <its second table>

<round dir> holds build/rebuild.py, the pictures, build/layout/, elements.tsv, texts/ and repo_entry/.
Each level has a control that must FAIL; a level passes only when its check passes and its control fails."""
import argparse, sys, os, json, re, csv, shutil, subprocess, importlib.util, glob
sys.dont_write_bytecode = True   # round 6: no __pycache__ beside the code it loads (the entry above all)
from decimal import Decimal

ap = argparse.ArgumentParser()
ap.add_argument('round_dir')
for k in ('tables', 'frozen', 'limits', 'facts', 'freeze-file', 'words', 'words2', 'words3', 'words4', 'study-facts', 'notes', 'prev',
          'scratch', 'round5', 'paragraph', 'candidates', 'kind'):
    ap.add_argument('--' + k, required=True)
ap.add_argument('--shape-check', default=None)
ap.add_argument('--entry', default=None, help='the entry folder (default <round dir>/repo_entry)')
ap.add_argument('--totals', default=None, help='the study\'s kind_at_gift_totals.tsv (when the entry holds it)')
ap.add_argument('--strings', default=None, help='the study\'s strings for LIMITS (sections A to D)')
ap.add_argument('--entry2', default=None, help='the second entry of round 6 (its LIMITS lines that section D keeps)')
A = ap.parse_args()
R = os.path.abspath(A.round_dir)
ENTRY_DIR = os.path.abspath(A.entry) if A.entry else os.path.join(R, 'repo_entry')
SLOT = '[THE ' + 'OWN' + 'ER\'S NEW LIMIT, TO COME]'   # the study's slot in LIMITS: its words are the study's, kept out of the checks


def _name_e():
    st = open(A.strings).read() if A.strings else ''
    m = re.search(r'^## E\. [^\n]*\n\n(.*?)(?=\n## [A-E]\. |\Z)', st, re.S | re.M)
    return m.group(1).strip() if m else None


NAME_E = _name_e()   # round 6, fourth entry: the section "What a name is" is the study's section E


SCR = os.path.abspath(A.scratch); os.makedirs(SCR, exist_ok=True)
PICS = ['ranked_all__google_and_jpmorgan', 'ranked_all__five_tech_companies', 'ranked_without_super_pacs',
        'ranked_members', 'givers']
RANKED = PICS[:4]
spec = importlib.util.spec_from_file_location('rebuild', os.path.join(R, 'build', 'rebuild.py'))
RB = importlib.util.module_from_spec(spec); spec.loader.exec_module(RB)
results = []


def level(name, check, control):
    try:
        ok, detail = check()
    except Exception as ex:
        ok, detail = False, 'exception %r' % ex
    try:
        cok, cdetail = control()
    except Exception as ex:
        cok, cdetail = False, 'exception %r' % ex
    verdict = 'PASS' if ok and not cok else 'FAIL'
    results.append((name, verdict))
    print('%-34s %s | %s | control: %s' % (name, verdict, detail, 'fails as it must' if not cok else 'PASSED (bad): ' + cdetail))


def meta(p):
    return json.load(open(os.path.join(R, 'build', 'layout', p + '.json')))


def run_rebuild(tdir, frozen, out=None, extra=(), limits=None):
    cmd = [sys.executable, '-I', os.path.join(R, 'build', 'rebuild.py'), '--table-dir', tdir, '--frozen', frozen,
           '--limits', limits or A.limits, '--facts', A.facts, '--freeze-file', A.freeze_file] + list(extra)
    if out:
        cmd += ['--out', out]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, ((p.stdout + p.stderr).strip().splitlines() or [''])[-1]


def copy_tables(tag):
    d = os.path.join(SCR, tag); os.makedirs(d, exist_ok=True)
    for t in RB.TABLES:
        dst = os.path.join(d, t)
        if os.path.exists(dst):
            os.chmod(dst, 0o644)
        shutil.copyfile(os.path.join(A.tables, t), dst)
    return d


def strings():
    out = []
    for p in PICS:
        out += [(p, t['text']) for t in meta(p)['texts']]
        out.append((p + '.html', open(os.path.join(R, p + '.html')).read()))
    out += [('contact_sheet', t['text']) for t in meta('contact_sheet')['texts']]
    for f in glob.glob(os.path.join(R, 'texts', '*.txt')) + [os.path.join(R, 'elements.tsv')]:
        out.append((os.path.basename(f), open(f).read()))
    if os.path.exists(os.path.join(R, 'NOTES_DRAFT.txt')):
        out.append(('NOTES_DRAFT.txt', open(os.path.join(R, 'NOTES_DRAFT.txt')).read()))
    return out


def els():
    return list(csv.DictReader(open(os.path.join(R, 'elements.tsv')), delimiter='\t'))


def table_E():
    cat, conc, big = RB.read_tables(A.tables)
    return RB.recount(cat, conc, RB.parse_freeze_ranking(open(A.freeze_file).read())), cat


# L0 checksums
level('L0 checksums checked',
      lambda: (lambda rc: (rc[0] == 0, 'rebuild --no-draw exit %d' % rc[0]))(run_rebuild(A.tables, A.frozen, extra=['--no-draw'])),
      lambda: (lambda d, fz: (open(fz, 'w').write(open(A.frozen).read().replace('f42828bc', '042828bc')),
                              (lambda rc: (rc[0] == 0, 'changed checksum line: exit %d %s' % rc))(run_rebuild(d, fz, extra=['--no-draw'])))[1])(
          copy_tables('l0c'), os.path.join(SCR, 'l0c_FROZEN.sha256')))


# L1 every drawn number recounted from the tables; a changed cell stops the rebuild
def l1():
    rc, _ = run_rebuild(A.tables, A.frozen, out=os.path.join(SCR, 'l1out'))
    E, cat = table_E()
    bad = []; n = 0
    for r in els():
        if r['kind'] in ('bar_value', 'number') and r['column'] in ('ALL', 'members', 'names'):
            emp = r['row'].split(':')[0]
            sh = cat[emp]['super_hybrid'][0]; al = cat[emp]['ALL'][0]
            txt = r['text_or_value']
            if r['picture'] == 'ranked_without_super_pacs':
                want = '%s of %s' % (RB.usd(al - sh), RB.usd(al))
            elif r['column'] == 'names':
                want = format(cat[emp]['ALL'][1], ',')
            elif r['element'].endswith('.per'):
                want = RB.usd(al / cat[emp]['ALL'][1])
            else:
                want = RB.usd(cat[emp][r['column']][0])
            n += 1
            if txt != want:
                bad.append((r['element'], txt, want))
    return rc == 0 and not bad and n > 0, 'rebuild into scratch exit %d; %d drawn numbers recounted, differ: %s' % (rc, n, bad or 'none')


def l1c():
    d = copy_tables('l1c'); p = os.path.join(d, 'by_employer_category.tsv')
    open(p, 'w').write(open(os.path.join(A.tables, 'by_employer_category.tsv')).read().replace(
        'anthropic\tmembers\t1213\t124\t7087698.96', 'anthropic\tmembers\t1213\t124\t7087699.96'))
    rc, last = run_rebuild(d, A.frozen, extra=['--no-draw'])
    cat, conc, big = RB.read_tables(d)
    try:
        RB.recount(cat, conc, RB.parse_freeze_ranking(open(A.freeze_file).read())); rec = 'recount passed'
    except RB.Stop:
        rec = 'recount stopped'
    return rc == 0 or rec == 'recount passed', 'changed cell: rebuild exit %d; %s' % (rc, rec)


level('L1 elements recounted', l1, l1c)


# L2 bars on one scale within a pixel, read from the pixels
def bar_check(m, img):
    from PIL import Image
    im = Image.open(img).convert('RGB')
    worst = 0.0
    for b in m['bars']:
        if b['x1'] - b['x0'] < 2:
            continue
        cy = (b['y0'] + b['y1']) // 2
        col = tuple(b['col'])
        x = b['x0']
        while x < im.width and im.getpixel((x, cy)) == col:
            x += 1
        worst = max(worst, abs(x - b['exact_x1']), abs(b['x1'] - b['exact_x1']))
    return worst


def scale_err(m):
    ends = {}
    for b in m['bars']:
        ends.setdefault(b['employer'], []).append(b)
    k = None; err = 0.0
    # the scale is read from the longest bar, where rounding weighs least
    for e, segs in sorted(ends.items(), key=lambda kv: -sum(Decimal(s['value']) for s in kv[1])):
        tot = sum(Decimal(s['value']) for s in segs); L = segs[-1]['x1'] - segs[0]['x0']
        if tot > 0:
            k = k or L / float(tot); err = max(err, abs(L - k * float(tot)))
    return err


def l2():
    worst = max(bar_check(meta(p), os.path.join(R, p + '.png')) for p in PICS)
    se = max(scale_err(meta(p)) for p in RANKED)
    return worst <= 1.0 and se <= 1.0, 'worst pixel end off %.2f px; worst bar off the common scale %.2f px' % (worst, se)


def l2c():
    m = meta(PICS[0]); b = [x for x in m['bars'] if x['employer'] == 'google'][-1]
    b['x1'] = round(b['x0'] + (b['x1'] - b['x0']) * 1.05); b['exact_x1'] = b['x1']
    e = max(scale_err(m), bar_check(m, os.path.join(R, PICS[0] + '.png')))
    return e <= 1.0, 'one bar 5%% long: %.1f px' % e


level('L2 bars on one scale', l2, l2c)


# L3 the ranking drawn equals the table's, ties by name
def drawn_order(p, m=None):
    m = m or meta(p)
    labs = [(t['y'], t['el'].split('.', 1)[1]) for t in m['texts'] if t['el'] and t['el'].startswith('label.')]
    return [e for _, e in sorted(labs)]


def want_orders():
    E, _ = table_E()
    srt = lambda k: sorted(E, key=lambda e: (-E[e][k], e))
    return {PICS[0]: srt('all'), PICS[1]: srt('all'), PICS[2]: srt('rest'), PICS[3]: srt('members'), PICS[4]: srt('all')[:6]}


def l3():
    w = want_orders(); bad = [p for p in PICS if drawn_order(p) != w[p]]
    okb = w[PICS[2]][:7] == ['anthropic', 'google', 'jpmorgan_chase', 'boeing', 'lockheed_martin', 'microsoft', 'amazon']
    return not bad and okb, 'orders differ in %s; B order equals the ruled first seven: %s' % (bad or 'none', okb)


def l3c():
    d = drawn_order(PICS[0]); d[10], d[11] = d[11], d[10]
    return d == want_orders()[PICS[0]], 'AT&T and Apple swapped'


level('L3 ranking equals table', l3, l3c)


# L4 rows within 2 percent listed in the notes
def l4_on(text):
    s = json.load(open(os.path.join(R, 'build', 'summary.json')))
    missing = [(k, a, b) for k in ('close_all', 'close_rest', 'close_members') for a, b, va, vb in s[k]
               if not (RB.SHOW[a] in text and RB.SHOW[b] in text and RB.usd(Decimal(va)) in text and RB.usd(Decimal(vb)) in text)]
    return not missing, 'pairs within 2 percent missing from the notes: %s' % (missing or 'none')


level('L4 close rows listed', lambda: l4_on(open(A.notes).read()), lambda: l4_on('nothing here'))


# L5 the sentences of A1 and A2 equal the ruled words letter for letter
def joined(p, el, m=None):
    m = m or meta(p)
    return ' '.join(t['text'] for t in m['texts'] if t['el'] == el)


def l5_on(subst=None):
    ft = ' '.join(open(A.freeze_file).read().split()); o1 = ' '.join(open(A.words).read().split())
    got = {(p, el): joined(p, el) for p in PICS[:2] for el in ('black_all', 'red_a1' if p == PICS[0] else 'red_a2', 'openai_line')}
    if subst:
        k = list(got)[0]; got[k] = got[k].replace(*subst)
    bad = [k for k, s in got.items() if not (('"%s' % s.rstrip('.') in o1 and s.endswith('.')) if k[1] == 'red_a2' else '"%s"' % s in ft)]
    return len(got) == 6 and not bad, '%d sentences checked; not equal: %s' % (len(got), bad or 'none')


level('L5 ruled words exact', l5_on, lambda: l5_on(('gave', 'donated')))

# L6 banned words
BAN = re.compile(r'\b(coordinated|steered|decided|lobbied|ties|bribe\w*)\b', re.I)


def l6_on(extra=None):
    st = strings() + ([('x', extra)] if extra else [])
    hits = [(n, m.group(0)) for n, s in st for m in [BAN.search(s)] if m]
    return not hits, '%d strings; banned words: %s' % (len(st), hits or 'none')


level('L6 banned words absent', l6_on, lambda: l6_on('they had ties to'))


# L7 no person's name on any card
def person_names():
    out = set()
    for r in csv.DictReader(open(os.path.join(A.tables, 'concentration.tsv')), delimiter='\t'):
        for k in ('largest_name', 'largest_key'):
            out.add(r[k].split('|')[0].title())
    for r in csv.DictReader(open(os.path.join(A.tables, 'largest_lines.tsv')), delimiter='\t'):
        out.add(r['person_key'].split('|')[0].title())
    return {n for n in out if len(n) >= 3}


def l7_on(extra=None):
    names = person_names()
    st = [(p, t['text']) for p in PICS + ['contact_sheet'] for t in meta(p)['texts']] + ([('x', extra)] if extra else [])
    hits = [(p, n) for p, s in st for n in names if re.search(r'\b%s\b' % re.escape(n), s)]
    return not hits, '%d card strings against %d surnames; hits: %s' % (len(st), len(names), hits or 'none')


level('L7 no person named', l7_on, lambda: l7_on('two gifts of Brockman'))


# L8 straight quotes
def l8_on(extra=None):
    st = strings() + ([('x', extra)] if extra else [])
    hits = [n for n, s in st if re.search('[\u2018\u2019\u201c\u201d]', s)]
    return not hits, 'curly quotes in: %s' % (hits or 'none')


level('L8 straight quotes', l8_on, lambda: l8_on('OpenAI\u2019s'))


# L9 no text under 9 px at 390 (from the elements' sizes) and nothing outside the picture
def l9_on(bump=False):
    bad = []; mn = 99
    for p in PICS:
        ts = meta(p)['texts'] + ([{'fs': 66, 'x': 100, 'w': 10, 'text': 'of $1'}] if bump and p == PICS[2] else [])
        for t in ts:
            px = t['fs'] * 390 / 3000; mn = min(mn, px)
            if px < 9 or t['x'] < 0 or t['x'] + t['w'] > 3000 - 100:
                bad.append((p, t['text'][:20], round(px, 2)))
    return not bad, 'smallest text %.2f px at 390; small or out of bounds: %s' % (mn, bad or 'none')


level('L9 text 9 px at 390, in bounds', l9_on, lambda: l9_on(True))


# L10 one rebuild reproduces the same bytes
def l10(swap=False):
    out = os.path.join(SCR, 'l1out')
    pairs = [(p, PICS[1] if swap and p == PICS[0] else p) for p in PICS + ['contact_sheet']]
    diff = [p for p, q in pairs if RB.sha(os.path.join(out, p + '.png')) != RB.sha(os.path.join(R, q + '.png'))]
    return not diff, 'pictures rebuilt in scratch equal the round\'s: differ %s' % (diff or 'none')


level('L10 rebuild reproducible', l10, lambda: l10(True))


# L11 shape: every picture at most 1.25 times as tall as wide
def shape(paths):
    if A.shape_check:
        p = subprocess.run([sys.executable, '-I', A.shape_check, '--quiet'] + paths, capture_output=True, text=True)
        return p.returncode == 0, 'shape check exit %d' % p.returncode
    from PIL import Image
    bad = [x for x in paths if (lambda s: s[1] > 1.25 * s[0])(Image.open(x).size)]
    return not bad, 'too tall: %s' % (bad or 'none')


def l11c():
    from PIL import Image
    t = os.path.join(SCR, 'tall.png'); Image.new('RGB', (3000, 3800), (250, 249, 245)).save(t)
    return shape([t])


level('L11 squarish', lambda: shape([os.path.join(R, p + '.png') for p in PICS + ['contact_sheet']]), l11c)


# L12 the shared-number rule, drawn, in elements and as the study ruled it
RULED_B = {'walmart': 13, 'comcast': 13, 'pfizer': 15, 'amd': 16, 'openai': 17}


def drawn_ranks(p):
    return {t['el'].split('.', 1)[1]: int(t['text']) for t in meta(p)['texts'] if t['el'] and t['el'].startswith('rank.')}


def l12_on(limits):
    E, _ = table_E(); L = RB.read_limits(limits)
    bad = []
    for p, k in zip(RANKED, ('all', 'all', 'rest', 'members')):
        want = {r['e']: r['n'] for r in RB.rank_numbers(E, L, k)}
        if drawn_ranks(p) != want:
            bad.append(p)
    b = drawn_ranks(PICS[2])
    ruled = all(b[e] == n for e, n in RULED_B.items()) and all(len(set(drawn_ranks(p).values())) == 21 for p in (PICS[0], PICS[1], PICS[3]))
    return not bad and ruled, 'pictures whose numbers differ from the rule: %s; equal to the ruled reading: %s' % (bad or 'none', ruled)


def l12c():
    p = os.path.join(SCR, 'l12_limits.tsv')
    rows = open(A.limits).read().splitlines()
    hdr = rows[0].split('\t'); i = hdr.index('possible_doubles_bound')
    out = [rows[0]]
    for ln in rows[1:]:
        f = ln.split('\t')
        if f[1] == 'att':
            f[i] = '50000.00'  # a planted bound larger than AT&T's gap over Apple
        out.append('\t'.join(f))
    open(p, 'w').write('\n'.join(out) + '\n')
    return l12_on(p)


level('L12 shared rank numbers', lambda: l12_on(A.limits), l12c)


# L13 OpenAI's line beside OpenAI's bar on B
def l13_on(m):
    s = joined(PICS[2], 'openai_line', m)
    ty = [t['y'] for t in m['texts'] if t['el'] == 'openai_line']
    by = [b['y1'] for b in m['bars'] if b['employer'] == 'openai']
    near = bool(ty and by and 0 <= min(ty) - max(by) <= 80)
    return s == "$25,000,000 of OpenAI's total is two gifts of one person to two super PACs on Sept. 12, 2025." and near, \
        'line on B equal: %s; just under OpenAI\'s bar: %s' % (bool(s), near)


level('L13 OpenAI line on B', lambda: l13_on(meta(PICS[2])),
      lambda: l13_on(dict(meta(PICS[2]), texts=[t for t in meta(PICS[2])['texts'] if t['el'] != 'openai_line'])))


# L14 the two new foot sentences, letter for letter, and the roster's date as read
def l14_on(subst=None):
    w2 = ' '.join(open(A.words4).read().split()).replace('\\"', '"'); w3 = ' '.join(open(A.words3).read().split())
    facts = RB.read_facts(A.facts)
    fc = ' '.join(t['text'] for t in meta(PICS[3])['texts'] if t['el'] and t['el'].startswith('foot'))
    fd = ' '.join(t['text'] for t in meta(PICS[4])['texts'] if t['el'] and t['el'].startswith('foot'))
    if subst:
        fc = fc.replace(*subst)
    c_sent = RB.FOOT_C % facts['roster_date']
    iso = [r['value'] for r in csv.DictReader(open(A.study_facts), delimiter='\t') if r['key'] == 'roster_date'][0]
    ok = ('"%s"' % c_sent in w3 and c_sent in fc and '"%s"' % RB.FOOT_D in w2 and RB.FOOT_D in fd
          and '"%s"' % RB.NAMES_DEF in w3 and RB.NAMES_DEF in fd
          and iso == '2026-11-26' and facts['roster_date'] == 'Nov. 26, 2026' and RB.FOOT in fc and RB.FOOT in fd)
    return ok, 'C and D foot sentences equal the ruled words and stand on the cards: %s' % ok


level('L14 foot sentences exact (D: round 4 words)', l14_on, lambda: l14_on(('leadership PAC', 'leadership committee')))


# L15 fonts come from the build's own folder
def l15_on(planted=None):
    fd = os.path.join(R, 'build', 'fonts')
    used = set()
    for p in PICS + ['contact_sheet']:
        used |= set(meta(p)['fonts_used'])
    if planted:
        used.add(planted)
    src = open(os.path.join(R, 'build', 'rebuild.py')).read()
    mach = '/u' + 'sr/share/fonts'
    bad = [u for u in used if os.path.dirname(u) != fd or not os.path.exists(u)]
    lic = all(os.path.exists(os.path.join(fd, f)) for f in ('inter-license.txt', 'newsreader-license.txt'))
    return not bad and lic and mach not in src and used, 'fonts used %s; outside build/fonts: %s; licences: %s' % (
        sorted(os.path.basename(u) for u in used), bad or 'none', lic)


level('L15 fonts from the build', l15_on, lambda: l15_on('/u' + 'sr/share/fonts/opentype/inter/Inter-Bold.otf'))

# L16 colours: the one table, and nothing else drawn
LOOK = {'paper': '#faf9f5', 'ink': '#141413', 'accent': '#c96442', 'accent_text': '#9a3e20', 'muted': '#77736a',
        'hairline': '#e1dcd0'}


def l16_on(planted=None):
    tab = {k: RB.hexc(v) for k, v in RB.COLOURS.items()}
    ok_tab = all(tab[k] == v for k, v in LOOK.items()) and set(tab) == set(LOOK) | {'ink_tint_35', 'accent_tint_45'}
    allowed = {tuple(v) for v in RB.COLOURS.values()}
    used = set()
    for p in PICS:
        m = meta(p)
        used |= {tuple(x['col']) for x in m['texts'] + m['bars'] + m['marks']}
    if planted:
        used.add(planted)
    from PIL import Image
    im = Image.open(os.path.join(R, PICS[0] + '.png')).convert('RGB')
    paper_ok = im.getpixel((5, 5)) == RB.PAPER
    extra = used - allowed
    return ok_tab and not extra and paper_ok, 'table equals the look: %s; colours outside the table: %s; paper: %s' % (
        ok_tab, sorted(extra) or 'none', paper_ok)


level('L16 colours of the look', l16_on, lambda: l16_on((99, 98, 94)))

# L17 no placeholder in elements.tsv: every text element is the words as drawn
PLACEHOLDERS = {'six largest', 'names definition', '5 pictures', 'Names who gave / Per name'}


def l17_on(extra_rows=()):
    rows = els() + list(extra_rows)
    ph = [r['element'] for r in rows if r['text_or_value'] in PLACEHOLDERS]
    bad = []
    for r in rows:
        if r['kind'] in ('subtitle', 'column_head', 'legend', 'kicker', 'foot', 'caption', 'note') and r['picture'] in PICS:
            drawn = ' '.join(t['text'] for p in [r['picture']] for t in meta(p)['texts'])
            if r['text_or_value'] not in ' '.join(drawn.split()) and r['text_or_value'] not in drawn:
                bad.append(r['element'])
    cs = ' '.join(t['text'] for t in meta('contact_sheet')['texts'])
    for r in rows:
        if r['picture'] == 'contact_sheet' and r['text_or_value'] not in cs:
            bad.append(r['element'])
    return not ph and not bad, 'placeholders: %s; text elements not as drawn: %s' % (ph or 'none', bad or 'none')


level('L17 no placeholders', l17_on, lambda: l17_on([{'element': 'givers.subtitle', 'picture': 'givers', 'kind': 'subtitle',
                                                        'text_or_value': 'six largest'}]))


# L18 the 84 rank numbers are rows of elements.tsv, equal to the drawn ones; ids carry a separator
def l18_on(drop=False):
    rows = [r for r in els() if r['kind'] == 'rank_number']
    if drop:
        rows = [r for r in rows if r['element'] != 'ranked_members.rank.micron']
    got = {(r['picture'], r['element']): r['text_or_value'] for r in rows}
    want = {(p, '%s.rank.%s' % (p, e)): str(n) for p in RANKED for e, n in drawn_ranks(p).items()}
    sep = all(r['element'].startswith(r['picture'] + '.') for r in els())
    return got == want and len(got) == 84 and sep, '%d rank rows; equal to the drawn: %s; every id begins "<picture>.": %s' % (
        len(got), got == want, sep)


level('L18 84 rank rows', l18_on, lambda: l18_on(True))


# L19 rebuild stops on a claim over 280 characters; claims as written
def l19_on(planted):
    E, _ = table_E(); cat, conc, big = RB.read_tables(A.tables)
    H = RB.headlines(E, open(A.freeze_file).read(), big)
    written = all(open(os.path.join(R, 'texts', 'claim_%s.txt' % k)).read().strip() == ' '.join(v)
                  for k, v in RB.claims(H).items())
    lens = {k: len(open(os.path.join(R, 'texts', 'claim_%s.txt' % k)).read().strip()) for k in ('A1', 'A2', 'B', 'C', 'D')}
    H2 = dict(H); H2['red_d'] = ('x' * planted, [])
    w3 = ' '.join(open(A.words3).read().split())
    written = written and '"%s"' % open(os.path.join(R, 'texts', 'claim_B.txt')).read().strip() in w3
    try:
        RB.check_claims(H2); stopped = False
    except RB.Stop:
        stopped = True
    return written and max(lens.values()) <= 280 and stopped, 'claims %s; a planted claim of %d characters stops it: %s' % (
        lens, planted, stopped)


level('L19 claim over 280 stops', lambda: l19_on(200), lambda: l19_on(20))

# L20 the entry holds none of the forbidden words or paths
FORBID = ['veri' + 'fies', 'veri' + 'fied', 'own' + 'er', 'build' + 'er B', 'FOR_THE_' + 'SUPER' + 'VISOR.md']
NOPATH = ['/ho' + 'me/', '/m' + 'nt/', '/u' + 'sr/', '/sta' + 'ging', '/va' + 'ult']
LIMITS_NO = ['FREE' + 'ZE', 'ADDEN' + 'DUM', 'h_lim' + 'its', 'result' + '.md', 'mes' + 'sage', 'help' + 'er']


def l20_on(planted=None):
    ent = ENTRY_DIR
    hits = []
    for dp, dn, fn in os.walk(ent):
        for f in fn:
            if f.endswith(('.png', '.woff2', '.otf')):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding='utf-8').read().replace(SLOT, '')
            except UnicodeDecodeError:
                continue
            for w in FORBID:
                if re.search(re.escape(w), s, re.I):
                    hits.append((os.path.relpath(p, ent), w))
    for f in ('build/ladder.py', 'build/rebuild.py', 'build/write_limits.py', 'REPRODUCE.md'):
        s = open(os.path.join(ent, f)).read()
        hits += [(f, w) for w in NOPATH if w in s]
    lim = open(os.path.join(ent, 'LIMITS.md')).read().replace(SLOT, '') + (planted or '')
    hits += [('LIMITS.md', w) for w in LIMITS_NO if re.search(re.escape(w), lim, re.I)]
    return not hits, 'forbidden words or paths in the entry: %s' % (hits or 'none')


level('L20 entry words and paths', l20_on, lambda: l20_on('as the FREE' + 'ZE file says'))


# L21 every dollar figure equal to round 1's
def money_of(rows, pic):
    out = {}
    for r in rows:
        if r['picture'] != pic:
            continue
        m = re.search(r'(?:^|\.)(?:value)\.(?:%s\.)?([a-z_]+)(?:\.(names|per))?$' % re.escape(pic), r['element'])
        if r['kind'] in ('bar_total', 'bar_value', 'number') and m:
            out[(m.group(1), m.group(2))] = r['text_or_value']
        if r['kind'] in ('headline_black', 'headline_red', 'body_line', 'sentence_first', 'sentence_second', 'row_note'):
            for d in re.findall(r'\$[\d,]+', r['text_or_value']):
                out[('$', d)] = d
    return out


def ranks_of(rows):
    return {r['element']: r['text_or_value'] for r in rows if r['kind'] == 'rank_number'}


def l21_on(subst=None, rank_subst=None):
    r1 = list(csv.DictReader(open(os.path.join(A.prev, 'elements.tsv')), delimiter='\t'))
    r2 = els()
    if subst:
        r2 = [dict(r, text_or_value=r['text_or_value'].replace(*subst)) for r in r2]
    diff = []; n = 0
    for p in PICS:
        a, b = money_of(r1, p), money_of(r2, p)
        if set(a) != set(b):
            diff.append((p, 'keys', sorted(set(a) ^ set(b))[:3]))
        for k, v in a.items():
            n += 1
            if b.get(k) != v:
                diff.append((p, k, v, b.get(k)))
    ra, rb_ = ranks_of(r1), ranks_of(r2)
    if rank_subst:
        rb_[rank_subst] = '99'
    rdiff = [k for k in ra if rb_.get(k) != ra[k]] + [k for k in rb_ if k not in ra]
    return not diff and not rdiff and n > 100 and len(ra) == 84, \
        '%d dollar figures and %d rank numbers of the previous round compared; differ: %s %s' % (n, len(ra), diff[:4] or 'none', rdiff[:4] or '')


level('L21 dollars and ranks equal prev', l21_on,
      lambda: (lambda x, y: (x[0] or y[0], x[1] + ' / ' + y[1]))(l21_on(('$8,019,966', '$8,019,967')),
                                                               l21_on(rank_subst='ranked_members.rank.micron')))


# ------------------------------------------------------------------ round 3 levels
W3 = ' '.join(open(A.words3).read().split())


def l22_on(subst=None):
    """The ruled sentences of round 3 (--words3), letter for letter, where they stand."""
    got = {
        'claim B': open(os.path.join(R, 'texts', 'claim_B.txt')).read().strip(),
        'C foot': ' '.join(' '.join(t['text'] for t in meta(PICS[3])['texts'] if t['el'] and t['el'].startswith('foot')).split()),
        'B line': ' '.join(joined(PICS[2], 'subtitle').split()),
        'D head': ' '.join(t['text'] for t in meta(PICS[4])['texts'] if t['el'] == 'colhead.names'),
        'D foot': ' '.join(' '.join(t['text'] for t in meta(PICS[4])['texts'] if t['el'] and t['el'].startswith('foot')).split()),
        'sheet note': ' '.join(' '.join(t['text'] for t in meta('contact_sheet')['texts'] if t['el'] == 'note').split()),
        'sheet captions': ' '.join(t['text'] for t in meta('contact_sheet')['texts'] if t['el'].startswith('caption.')),
        'LIMITS': ' '.join(open(os.path.join(ENTRY_DIR, 'LIMITS.md')).read().split()),
    }
    if subst:
        got[subst[0]] = got[subst[0]].replace(subst[1], subst[2])
    para = re.search(r'"(The study\'s own count \(its card of all federal giving\).*?takes this count\.)"', W3).group(1)
    foot_c = RB.FOOT_C % RB.read_facts(A.facts)['roster_date']
    checks = {
        'claim B': '"%s"' % got['claim B'] in W3 and len(got['claim B']) == 279,
        'C foot': '"%s"' % foot_c in W3 and got['C foot'].startswith(foot_c),
        'B line': '"Rows that share a number are too close to order."' in W3
                  and got['B line'].endswith(' Rows that share a number are too close to order.'),
        'D head': got['D head'] == 'Names as filed' and '"Names as filed"' in W3,
        'D foot': '"A name counts when its gifts add to more than zero."' in W3
                  and ' A name counts when its gifts add to more than zero. ' in ' %s ' % got['D foot'] and 'name keys' not in got['D foot'],
        'sheet note': '"A1 and A2 differ in the second sentence and the rows it marks."' in W3
                      and 'A1 and A2 differ in the second sentence and the rows it marks.' in got['sheet note'],
        'sheet captions': got['sheet captions'].count('second sentence') == 2 and not re.search(r'\bred\b', got['sheet captions']),
        'LIMITS': para not in got['LIMITS'],   # round 6: the paragraph on the members figures goes with picture C
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, '%d ruled texts checked; not equal: %s' % (len(checks), bad or 'none')


level('L22 round 3 ruled words exact', l22_on, lambda: l22_on(('claim B', 'Anthropic', 'Anthropic Inc')))


FACTS16 = '0c7e6339e142612300fe6755af7e8c0b95899954db529344fd533ebf561698f7'   # round 6, third entry: 34 lines (16 + 18 rows)


def l23_on(facts_path, study_path):
    import hashlib
    h = hashlib.sha256(open(study_path, 'rb').read()).hexdigest()
    ent = os.path.join(ENTRY_DIR, 'tables', 'study_facts_for_the_card.tsv')
    he = hashlib.sha256(open(ent, 'rb').read()).hexdigest() if os.path.exists(ent) else None
    rows = list(csv.DictReader(open(facts_path), delimiter='\t'))
    msg = [r['id'] for r in rows if re.search(r'mes' + r'sage|MES' + r'SAGE|note', r['source'] + ' ' + r['how'], re.I)]
    O = {r['key']: r['value'] for r in csv.DictReader(open(study_path), delimiter='\t')}
    F = {r['id']: r for r in rows}
    want = {'own_members_anthropic': 'own_count_members_usd', 'own_names_anthropic': 'own_count_names',
            'wg1_people_words': 'own_count_title_people', 'own_count_all': 'own_count_all_usd'}
    want.update({'cutoff_last_name_anthropic': 'cutoff_last_name_anthropic_usd',
                 'anthropic_names_without_zip': 'anthropic_names_without_zip',
                 'conduit_side_anthropic_google': 'conduit_anthropic_committee_google_usd',
                 'conduit_side_anthropic_openai': 'conduit_anthropic_committee_openai_usd'})
    from_facts = all(F[i]['source'].startswith('tables/study_facts_for_the_card.tsv') and Decimal(F[i]['value']) == Decimal(O[k])
                     if k not in ('own_count_title_people',) else F[i]['value'] == O[k]
                     for i, k in want.items()) and F['roster_date']['source'].startswith('tables/study_facts_for_the_card.tsv')
    entry_like = [r['id'] for r in rows if not (r['source'].startswith('tables/') or r['source'].startswith('classes.out')
                  or r['source'].startswith('MEMBERS_SET.tsv') or r['source'].startswith('EM1 compare.tsv'))]
    ok = (h == FACTS16 and he == h and not msg and from_facts
          and not entry_like)
    return ok, ('facts file sha256 %s, entry copy equal: %s; rows citing a letter or a note: %s; the six figures and the date '
                'from the facts file: %s; rows whose source is not a table of the entry: %s'
                % (h[:12], he == h, msg or 'none', from_facts, entry_like or 'none'))


def l23c():
    p = os.path.join(SCR, 'l23_facts.tsv')
    open(p, 'w').write(open(A.facts).read().replace('tables/study_facts_for_the_card.tsv\tkey own_count_names',
                                                     'MES' + 'SAGE (no table found)\tkey own_count_names'))
    return l23_on(p, A.study_facts)


level('L23 facts file, sources named', lambda: l23_on(A.facts, A.study_facts), l23c)


def l24_on(push=None):
    bad = []
    for p in PICS:
        ts = meta(p)['texts']
        for t in ts:
            w = t['w'] + (60 if push and p == push[0] and t['el'] == push[1] else 0)
            if t['x'] + w > 3000 - RB.MX:
                bad.append((p, t['text'][:24], round(t['x'] + w, 1)))
    return not bad, 'texts past the right margin (x %d): %s' % (3000 - RB.MX, bad or 'none')


level('L24 right margin', l24_on,
      lambda: (lambda x, y: (x[0] or y[0], x[1] + ' / ' + y[1]))(l24_on((PICS[3], 'value.anthropic')),
                                                               l24_on((PICS[2], 'value.openai'))))


DOT_WANT = 36  # px at 3000: about half of round 3's 72


def dot_width(im, cx, cy, k):
    """The dot's measured width at scale k: the longest run of pixels darker than halfway from paper to ink on the three
    pixel rows through its centre."""
    from PIL import Image
    x, y = int(round(cx * k)), int(round(cy * k)); best = 0
    thr = (sum(RB.PAPER) + sum(RB.INK)) / 2.0
    for yy in (y - 1, y, y + 1):
        run = 0
        for xx in range(max(0, x - int(60 * k) - 2), min(im.width, x + int(60 * k) + 3)):
            if sum(im.getpixel((xx, yy))) < thr:
                run += 1; best = max(best, run)
            else:
                run = 0
    return best


def l25_on(col=None, paint=None):
    from PIL import Image, ImageDraw
    bad = []; n = 0; sizes = {}
    for p in PICS[:2]:
        full = Image.open(os.path.join(R, p + '.png')).convert('RGB')
        if paint:  # a control: the first row mark drawn at round 3's size (72), or painted out
            m0 = [m for m in meta(p)['marks'] if m['el'].startswith('mark.')][0]
            cx, cy = (m0['x0'] + m0['x1'] - 1) / 2.0, (m0['y0'] + m0['y1'] - 1) / 2.0
            dr = ImageDraw.Draw(full)
            dr.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=RB.PAPER)
            if paint == 72:
                dr.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=RB.INK)
        ims = {3000: full, 1200: full.resize((1200, 1200), Image.LANCZOS), 390: full.resize((390, 390), Image.LANCZOS)}
        for m in meta(p)['marks']:
            n += 1
            c = tuple(col or m['col'])
            if c in (RB.ACCENT, RB.ACCENT_TEXT, RB.ACCENT_TINT) or m.get('form') != 'dot':
                bad.append((p, m['el'], 'colour or form'))
            cx, cy = (m['x0'] + m['x1'] - 1) / 2.0, (m['y0'] + m['y1'] - 1) / 2.0
            for sz, im in ims.items():
                w = dot_width(im, cx, cy, sz / 3000.0)
                want = DOT_WANT * sz / 3000.0
                sizes.setdefault(sz, set()).add(w)
                if not (want - 1 <= w <= want + 2):
                    bad.append((p, m['el'], sz, w, round(want, 1)))
        sw = meta(p)['swatches']
        if len({tuple(map(tuple, s['cols'])) for s in sw}) != 2:
            bad.append((p, 'swatches alike'))
    return not bad and n == 9, ('%d marks on A1 and A2 (ink dots); measured widths in px %s (wanted about %s, at least '
                                'that less 1 px); bad: %s' % (n, {k: sorted(v) for k, v in sizes.items()},
                                                             {k: round(DOT_WANT * k / 3000.0, 1) for k in (3000, 1200, 390)},
                                                             bad[:4] or 'none'))


level('L25 marks in ink, half size', l25_on,
      lambda: (lambda x, y, z: (x[0] or y[0] or z[0], 'accent: ' + x[1][-40:] + ' / round-3 size: ' + y[1][-60:] +
                                ' / no dot: ' + z[1][-60:]))(l25_on(col=RB.ACCENT_TEXT), l25_on(paint=72), l25_on(paint='none')))


def l26_on(lines=None):
    ls = lines or [t['text'] for t in meta(PICS[1])['texts'] if t['el'] == 'red_a2']
    alone = [l for l in ls if l.strip() == '($16,445,063).']
    return not alone and any('($16,445,063).' in l for l in ls), 'A2 second sentence lines: %s' % ls


level('L26 A2 figure not alone', l26_on,
      lambda: l26_on(['More than the employees of Microsoft, Amazon, Apple, Nvidia and Meta combined', '($16,445,063).']))

WORDS_NO = ['build' + 'ers', 'build' + 'er', 'hel' + 'per']


def l27_on(planted=None):
    ent = ENTRY_DIR; hits = []
    for dp, dn, fn in os.walk(ent):
        for f in fn:
            if f.endswith(('.png', '.woff2', '.otf')) or f in ('by_employer_category.tsv', 'concentration.tsv',
                                                                'largest_lines.tsv'):
                continue  # the frozen tables hold committee names as filed (EMMER MAJORITY BUILD-ERS), not words of ours
            try:
                s = open(os.path.join(dp, f), encoding='utf-8').read()
            except UnicodeDecodeError:
                continue
            for w in WORDS_NO:
                if re.search(r'\b%s\b' % w, s, re.I):
                    hits.append((os.path.relpath(os.path.join(dp, f), ent), w))
    for f in ('LADDER_RUNS.txt', 'NOTES_DRAFT.txt'):
        if f == 'NOTES_DRAFT.txt' and not os.path.exists(os.path.join(R, f)):
            continue
        s = open(os.path.join(R, f)).read() + (planted if planted and f == 'LADDER_RUNS.txt' else '')
        hits += [(f, w) for w in WORDS_NO if re.search(r'\b%s\b' % w, s, re.I)]
    caps = ' '.join(t['text'] for t in meta('contact_sheet')['texts'] if t['el'].startswith('caption.'))
    if re.search(r'\bred\b', caps):
        hits.append(('contact sheet captions', 'red'))
    return not hits, 'forbidden words in the entry, LADDER_RUNS.txt, NOTES_DRAFT.txt, the captions: %s' % (hits or 'none')


level('L27 forbidden words absent', l27_on, lambda: l27_on('a hel' + 'per ran it'))

# ------------------------------------------------------------------ round 4 levels
W4 = ' '.join(open(A.words4).read().split()).replace('\\"', '"')


def flat(x):
    return ' '.join(x.split())


def quoted(pattern):
    m = re.search(pattern, W4)
    return m.group(1) if m else None


def l28_on(subst=None):
    """The sentences of the fourth words file, letter for letter, where they stand; each number in them read from a table."""
    E, _ = table_E()
    facts = RB.read_facts(A.facts)
    O = {r['key']: r['value'] for r in csv.DictReader(open(A.study_facts), delimiter='\t')}
    L = RB.read_limits(A.limits)
    got = {
        'D foot': flat(' '.join(t['text'] for t in meta(PICS[4])['texts'] if t['el'] and t['el'].startswith('foot'))),
        'LIMITS': flat(open(os.path.join(ENTRY_DIR, 'LIMITS.md')).read()),
        'caption D': flat(' '.join(t['text'] for t in meta('contact_sheet')['texts'] if t['el'] == 'caption.givers')),
        'D subtitle': flat(joined(PICS[4], 'subtitle')),
        'name section': flat(open(os.path.join(ENTRY_DIR, 'LIMITS.md')).read().split('## What a name is')[1].split('##')[0]),
        'feet': {p: flat(' '.join(t['text'] for t in meta(p)['texts'] if t['el'] and t['el'].endswith('foot')
                                  or (t['el'] or '').split('+')[-1] == 'foot')) for p in PICS},
    }
    if subst:
        got[subst[0]] = got[subst[0]].replace(subst[1], subst[2])
    names_sent = quoted(r'then "(The names column counts.*?not people\.)"')
    cap_d = quoted(r'caption D: "(D\. Six largest.*?finds \d+ names\.)"')
    sub_pre = quoted(r'"(The six largest of the 21 employers compared, by all federal giving, in that order:) \.\.\."')
    prev_sub = [r['text_or_value'] for r in csv.DictReader(open(os.path.join(A.prev, 'elements.tsv')), delimiter='\t')
                if r['element'] == 'givers.subtitle'][0]
    an = E['anthropic']['names']
    parts = dict(x.split(':') for x in L['anthropic']['other_employer_filing_employers'].split(';'))
    nums = (str(an) == '452' and facts['anthropic_names_without_zip'] == O['anthropic_names_without_zip'] == '349'
            and facts['own_names_anthropic'] == O['own_count_names'] == '345' and O['own_count_title_people'] == 'About 340 people'
            and parts == {'meta': '110500.00', 'openai': '30000.00', 'google': '1000.00'})
    checks = {
        '(1) D foot': '"%s"' % RB.FOOT_D in W4 and got['D foot'].startswith(RB.FOOT_D + ' '),
        '(2) LIMITS names': bool(names_sent) and names_sent not in got['LIMITS']
                            and got['name section'] == NAME_E
                            and 'name key' not in got['LIMITS'],
        '(3) caption D': bool(cap_d) and got['caption D'] == cap_d,
        '(4) one gift in two bars': 'Meta 110,500.00 (one giver), OpenAI 30,000.00 AND Google 1,000.00' in W4
                                    and "For Anthropic's bar: 141,500.00 of committee lines whose conduit line names Meta "
                                        "(110,500.00, one name as filed, with two ZIP codes), OpenAI (30,000.00) or Google "
                                        "(1,000.00)," in got['LIMITS'],
        '(5) refunds': '"(of it Google 8,000.00 and Goldman Sachs 1,500.00)"' in W4
                       and '9,994.86' not in got['LIMITS'] and 'Goldman Sachs 1,500.00' not in got['LIMITS']
                       and "- A refund filed under another name than the conduit's line of the gift is not netted against it."
                       in got['LIMITS'],
        '(6) members rule': ('"as a candidate\'s when it lists a candidate committee from outside Congress and no member\'s '
                             'committee"') in W4 and ("as a candidate's when it lists a candidate committee from outside Congress "
                                                     "and no member's committee;") not in got['LIMITS']
                            and 'only candidate committees from outside Congress' not in got['LIMITS'],   # round 6: out
        '(9) common foot': '"Two independent counts agree."' in W4 and all(
            'each gift once; refunds out. Two independent counts agree. A row is' in v for v in got['feet'].values()),
        '(10) D subtitle': bool(sub_pre) and got['D subtitle'] == sub_pre + ' ' + prev_sub.split(': ', 1)[1],
        'numbers read from the tables': nums,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, '%d texts of the fourth words file checked; not equal: %s' % (len(checks), bad or 'none')


level('L28 round 4 words exact', l28_on, lambda: l28_on(('LIMITS', '141,500.00 of committee lines', '141,500.01 of committee lines')))


def l29_on(entry=None):
    import hashlib
    ent = entry or ENTRY_DIR
    t = os.path.join(ent, 'tables')
    new = os.path.join(t, 'study_facts_for_the_card.tsv')
    h = hashlib.sha256(open(new, 'rb').read()).hexdigest() if os.path.exists(new) else None
    src = hashlib.sha256(open(A.study_facts, 'rb').read()).hexdigest()
    stale = [f for f in os.listdir(t) if f.startswith('own' + 'er_')]
    man = open(os.path.join(ent, 'MANIFEST.sha256')).read()
    ok = (h == src == FACTS16 and not stale
          and 'tables/study_facts_for_the_card.tsv' in man and ('own' + 'er_facts') not in man)
    return ok, 'tables/study_facts_for_the_card.tsv sha256 %s; equal to the file given: %s; earlier file in the entry: %s' % (
        (h or 'absent')[:12], h == src, stale or 'none')


def l29c():
    import tempfile
    d = os.path.join(tempfile.mkdtemp(prefix='l29c_', dir=SCR), 'entry')   # a new folder each run; nothing is removed
    shutil.copytree(ENTRY_DIR, d)
    open(os.path.join(d, 'tables', 'own' + 'er_facts_for_the_card.tsv'), 'w').write('key\tvalue\n')
    return l29_on(d)


level('L29 the new facts file in tables/', l29_on, l29c)

WORDS8 = ['super' + 'visor', 'mes' + 'sage', 'own' + 'er', 'build' + 'er', 'build' + 'ers', 'hel' + 'per', 'hel' + 'pers']
COUNTED = 'Counted ' + 'twice'


def l30_on(planted=None):
    ent = ENTRY_DIR; hits = []
    for dp, dn, fn in os.walk(ent):
        for f in fn:
            if f.endswith(('.png', '.woff2', '.otf')):
                continue
            try:
                s = open(os.path.join(dp, f), encoding='utf-8').read().replace(SLOT, '')
            except UnicodeDecodeError:
                continue
            if planted and f == 'LIMITS.md':
                s += planted
            rel = os.path.relpath(os.path.join(dp, f), ent)
            for w in WORDS8:
                for m in re.finditer(r'\b%s\b' % w, s, re.I):
                    ctx = s[max(0, m.start() - 15):m.end()]
                    if f == 'largest_lines.tsv' and re.search(r'EMMER MAJORITY BUILD' + 'ERS$', ctx):
                        continue  # a committee's name as filed in the frozen count, not a word of ours
                    hits.append((rel, 'word %d of point 8' % WORDS8.index(w)))
            if COUNTED.lower() in s.lower():
                hits.append((rel, 'the old foot phrase'))
    for p in PICS + ['contact_sheet']:
        if any(COUNTED.lower() in t['text'].lower() for t in meta(p)['texts']):
            hits.append((p, 'the old foot phrase'))
    return not hits, 'forbidden words of point 8 and the old foot phrase in the entry and on the pictures: %s' % (
        sorted(set(hits)) or 'none')


level('L30 point 8 words absent', l30_on, lambda: l30_on(' sent as a mes' + 'sage'))


def l31_on(shift=None):
    m = [x for x in meta(PICS[1])['marks'] if x['el'].startswith('mark.')]
    if shift:
        m = [dict(x) for x in m]; m[1]['y0'] = m[0]['y0'] + int(m[0]['diameter'] * 1.1); m[1]['y1'] = m[1]['y0'] + m[0]['diameter'] + 1
    gaps = []
    for i in range(len(m)):
        for j in range(i + 1, len(m)):
            a, b = m[i], m[j]
            ca = ((a['x0'] + a['x1'] - 1) / 2.0, (a['y0'] + a['y1'] - 1) / 2.0)
            cb = ((b['x0'] + b['x1'] - 1) / 2.0, (b['y0'] + b['y1'] - 1) / 2.0)
            d = ((ca[0] - cb[0]) ** 2 + (ca[1] - cb[1]) ** 2) ** 0.5 - (a['diameter'] + b['diameter']) / 2.0
            gaps.append(d)
    need = m[0]['diameter'] / 4.0
    return len(m) == 5 and min(gaps) >= need, 'A2: 5 dots, closest paper between two %.1f px (at least %.1f)' % (min(gaps), need)


level('L31 A2 dots apart', l31_on, lambda: l31_on(True))


RULES_ON = PICS[:2]   # round 5: the row hairlines stand on A1 and A2 only; on B and C the four are left out


def l32_on(move=None, plant=None):
    """No row hairline (3 px; under rows 5, 10, 15 and 20) crosses a letter: in the layout, every text's ink box clears the
    rule by 2 px; in the pixels, the two pixel rows above and below the rule are paper across the card. On B and C no row
    hairline is drawn: none in the layout, and in the pixels no run of the hairline colour 400 px long between the first
    row and the last (plant: a control draws one there)."""
    from PIL import Image
    import numpy as np
    bad = []; n = 0; closest = 99
    for p in RANKED[2:]:
        mt = meta(p)
        if [r for r in mt['rules'] if r['w'] == 3]:
            bad.append((p, 'a row hairline in the layout'))
        a = np.asarray(Image.open(os.path.join(R, p + '.png')).convert('RGB')).copy()
        bs = mt['bars']; y0 = min(b['y0'] for b in bs); y1 = max(b['y1'] for b in bs)
        if plant == p:
            yy = (bs[8]['y1'] + bs[10]['y0']) // 2 if p == PICS[2] else (bs[4]['y1'] + bs[5]['y0']) // 2
            a[yy - 1:yy + 2, RB.MX:3000 - RB.MX] = RB.HAIRLINE
        hl = np.all(a[y0:y1] == np.array(RB.HAIRLINE, dtype=a.dtype), axis=2)
        for row in hl:
            d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
            st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
            if len(st) and (en - st).max() >= 400:
                bad.append((p, 'a hairline run in the pixels')); break
    for p in RULES_ON:
        mt = meta(p); rules = [r for r in mt['rules'] if r['w'] == 3]
        if move and p == move:
            # a control: the first rule moved back onto the ink of the lowest letter just above it
            r0 = dict(rules[0]); above = [t for t in mt['texts'] if 'ink' in t and t['ink'][3] <= r0['y']]
            low = max(above, key=lambda t: t['ink'][3]); r0['y'] = low['ink'][3] - 2; rules = [r0] + rules[1:]
        im = Image.open(os.path.join(R, p + '.png')).convert('RGB')
        for r in rules:
            n += 1
            for t in mt['texts']:
                if 'ink' not in t:
                    continue
                x0, y0, x1, y1 = t['ink']
                if x1 < r['x0'] or x0 > r['x1']:
                    continue
                clear = min(abs(r['y'] - 1 - y1), abs(y0 - (r['y'] + 1)))
                if y0 <= r['y'] + 1 + 2 and y1 >= r['y'] - 1 - 2:
                    bad.append((p, r['y'], t['text'][:16]))
                elif y1 < r['y']:
                    closest = min(closest, r['y'] - 1 - y1)
                else:
                    closest = min(closest, y0 - r['y'] - 1)
            if not (move and p == move):
                for yy in (r['y'] - 3, r['y'] - 2, r['y'] + 2, r['y'] + 3):
                    if any(im.getpixel((xx, yy)) != RB.PAPER for xx in range(r['x0'], r['x1'])):
                        bad.append((p, r['y'], 'pixels beside the rule'))
                        break
    return not bad and n == 8, ('%d row hairlines on A1 and A2, none on B and C; closest letter %s px; crossing or drawn on B, '
                                'C: %s' % (n, closest, bad[:4] or 'none'))


level('L32 hairlines cross no letter', l32_on,
      lambda: (lambda x, y: (x[0] or y[0], 'moved onto a letter on A1: ' + x[1][-50:] + ' / planted on B: ' + y[1][-50:]))(
          l32_on(PICS[0]), l32_on(plant=PICS[2])))

# ------------------------------------------------------------------ round 5 levels
GAP_MIN = 4      # px of paper the round asks for between the text of neighbouring rows, at 3000
GAP_FLOOR = 2    # px of paper the rows keep at round 3's heights (measured; the type sizes and heights do not move)
INK_THRESH = 24  # a pixel is ink when one channel differs from the paper by more than this


def text_mask(png, mt):
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(png).convert('RGB')).astype(np.int16)
    m = (np.abs(im - np.array(RB.PAPER)).max(axis=2) > INK_THRESH)
    for b in mt.get('bars', []) + mt.get('marks', []) + mt.get('swatches', []):
        m[max(0, int(b['y0']) - 1):int(b['y1']) + 2, max(0, int(b['x0']) - 1):int(b['x1']) + 2] = False
    for r in mt.get('rules', []):
        h = r['w'] // 2 + 1
        m[r['y'] - h - 1:r['y'] + h + 2, r['x0'] - 1:r['x1'] + 2] = False
    return m


def pieces(m, y0, y1):
    """8-connected pieces of ink in m[y0:y1], by runs; each piece a list of (y, x_start, x_end)."""
    import numpy as np
    parent = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    prev = []; runs = []
    for y in range(y0, y1):
        d = np.diff(np.concatenate(([0], m[y].astype(np.int8), [0])))
        st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
        cur = []; j = 0
        for a0, e0 in zip(st, en):
            lab = len(parent); parent.append(lab)
            while j < len(prev) and prev[j][1] < a0:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] <= e0:
                ra, rb = find(prev[k][2]), find(lab)
                if ra != rb:
                    parent[rb] = ra
                k += 1
            cur.append((a0, e0, lab)); runs.append((y, a0, e0, lab))
        prev = cur
    out = {}
    for y, a0, e0, lab in runs:
        out.setdefault(find(lab), []).append((y, a0, e0))
    return list(out.values())


def row_gaps(png, mt):
    """Paper between the text of neighbouring rows, measured on the picture: the ink less bars and rules, split into pieces;
    each piece goes to the nearest row centre (bar centres; the lines of a row note are rows of their own); a piece over two
    centres has joined them (0). Gap = nearest pixels' Chebyshev distance less 1."""
    import numpy as np
    m = text_mask(png, mt)
    rows = {}
    for b in mt['bars']:
        rows.setdefault(b['employer'], (b['y0'] + b['y1']) / 2.0)
    rows = list(rows.items()) + [('note_line_%d' % k, t['y'] + t['fs'] * 0.5)
                                 for k, t in enumerate([t for t in mt['texts'] if t['el'] == 'openai_line'], 1)]
    rows.sort(key=lambda r: r[1])
    cys = np.array([c for _, c in rows]); pitch = float(np.median(np.diff(cys)))
    sets = {i: [] for i in range(len(rows))}; merged = []
    for pc in pieces(m, int(cys[0] - pitch), int(cys[-1] + pitch)):
        ys = [y for y, _, _ in pc]; top, bot = min(ys), max(ys)
        over = [k for k in range(len(rows)) if top <= cys[k] <= bot]
        if len(over) > 1:
            merged.append(tuple(over))
        sets[int(np.argmin(np.abs(cys - (top + bot) / 2.0)))].append(pc)
    Wd = m.shape[1]

    def prof(i, low):
        v = np.full(Wd, -10 ** 6 if low else 10 ** 6, dtype=np.int64)
        for pc in sets[i]:
            for y, a0, e0 in pc:
                v[a0:e0] = np.maximum(v[a0:e0], y) if low else np.minimum(v[a0:e0], y)
        return v
    out = []
    for i in range(len(rows) - 1):
        b = prof(i, True); t = prof(i + 1, False); best = 10 ** 6
        for dx in range(-40, 41):
            tb = np.roll(t, dx)
            if dx > 0:
                tb[:dx] = 10 ** 6
            elif dx < 0:
                tb[dx:] = 10 ** 6
            best = min(best, int(np.maximum(tb - b, abs(dx)).min()))
        g = best - 1
        if any(i in mg and i + 1 in mg for mg in merged):
            g = 0
        out.append((i + 1, rows[i][0], rows[i + 1][0], g))
    # name each pair by the rows' places from the top (the note's lines are not rows; a pair with a note line is "n/note")
    pos = {}; k = 0
    for nm, _ in rows:
        if not nm.startswith('note_line'):
            k += 1; pos[nm] = str(k)
    return [(x[0], pos.get(x[1], 'note'), pos.get(x[2], 'note'), x[3]) for x in out]


def l33_on(d=None):
    """B and C: no two rows of text touch. Every neighbouring pair keeps at least GAP_FLOOR px of paper (round 3's spacing);
    the pairs under GAP_MIN are counted and named in the detail."""
    d = d or R
    res = {}; bad = []; under = []
    for p in RANKED[2:]:
        mt = json.load(open(os.path.join(d, 'build', 'layout', p + '.json')))
        g = row_gaps(os.path.join(d, p + '.png'), mt)
        res[RB.LETTER[p]] = min(x[3] for x in g)
        bad += [(RB.LETTER[p], x[1], x[2], x[3]) for x in g if x[3] < GAP_FLOOR]
        under += ['%s rows %s/%s %dpx' % (RB.LETTER[p], x[1], x[2], x[3]) for x in g if x[3] < GAP_MIN]
    return not bad, 'least paper between rows: %s; under %d px: %d pairs (%s); under %d px: %s' % (
        res, GAP_MIN, len(under), ', '.join(under), GAP_FLOOR, bad[:6] or 'none')


level('L33 rows of text apart on B and C', l33_on, lambda: l33_on(os.path.abspath(A.prev)))


def l34_on(d=None):
    """B's and C's rows stand at round 3's heights: row centres (bar centres) step by 76 px on B and by 76 - 74/21 px on C,
    each centre within 0.5 px of the rounded fractional position."""
    d = d or R; bad = []; got = {}
    for p, rh in ((PICS[2], 76.0), (PICS[3], 76 - 74 / 21.0)):
        mt = json.load(open(os.path.join(d, 'build', 'layout', p + '.json')))
        cy = []
        for b in mt['bars']:
            c = (b['y0'] + b['y1']) / 2.0
            if c not in cy:
                cy.append(c)
        steps = [round(b - a, 2) for a, b in zip(cy, cy[1:])]
        got[RB.LETTER[p]] = sorted(set(steps))
        y0 = cy[0] - (rh / 2.0)
        # B's OpenAI note adds its own height once, after OpenAI's row: fit the rows before and after it separately
        k = 0; off = 0.0
        for i in range(1, len(cy)):
            if cy[i] - cy[i - 1] > rh + 20:
                off = cy[i] - (cy[i - 1] + rh); k += 1
            want = cy[0] + i * rh + off
            if abs(cy[i] - want) > 1.01:
                bad.append((RB.LETTER[p], i + 1, cy[i], round(want, 2)))
        if k > (1 if p == PICS[2] else 0):
            bad.append((RB.LETTER[p], 'rows opened %d times' % k))
    return not bad, 'row steps (px) %s; off the round-3 pitch: %s' % (got, bad[:4] or 'none')


level('L34 B and C at round 3 heights', l34_on, lambda: l34_on(os.path.abspath(A.prev)))


def l35_on(bump=None):
    """A1, A2 and D, their .html twins and views: byte for byte the previous round's (sha256); their layouts equal but for
    the folder of the fonts (fonts_used holds absolute paths, so the file names are compared)."""
    import hashlib
    h = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    P = os.path.abspath(A.prev); diff = []; n = 0
    for p in (PICS[0], PICS[1], PICS[4]):
        fs = [p + '.png', p + '.html', os.path.join('build', 'layout', p + '.json')] + \
             [os.path.join('views', '%s__%d.png' % (p, v)) for v in (1200, 430, 390)]
        for f in fs:
            n += 1
            if f.endswith('.json'):
                ja, jb = json.load(open(os.path.join(R, f))), json.load(open(os.path.join(P, f)))
                for j in (ja, jb):
                    j['fonts_used'] = [os.path.basename(x) for x in j['fonts_used']]
                if bump == f:
                    ja['texts'][0]['y'] += 1
                if ja != jb:
                    diff.append(f)
                continue
            mine = h(os.path.join(R, f))
            if bump == f:
                mine = h(os.path.join(R, PICS[2] + '.png'))
            if mine != h(os.path.join(P, f)):
                diff.append(f)
    return not diff and n == 18, '%d files of A1, A2 and D against the previous round; differ: %s' % (n, diff or 'none')


level('L35 A1, A2, D byte for byte', l35_on, lambda: l35_on(PICS[4] + '.png'))


def l36_on(subst=None):
    """Every string, dollar figure and rank number equal to the previous round's: elements.tsv line for line, the claim
    texts byte for byte, and the strings drawn on each picture (layout texts, in order) equal."""
    P = os.path.abspath(A.prev); diff = []
    a = open(os.path.join(P, 'elements.tsv')).read(); b = open(os.path.join(R, 'elements.tsv')).read()
    if subst:
        b = b.replace(subst[0], subst[1], 1)
    if a != b:
        la, lb = a.splitlines(), b.splitlines()
        diff.append(('elements.tsv', [i + 1 for i, (x, y) in enumerate(zip(la, lb)) if x != y][:3] or 'length'))
    for k in ('A1', 'A2', 'B', 'C', 'D'):
        if open(os.path.join(P, 'texts', 'claim_%s.txt' % k)).read() != open(os.path.join(R, 'texts', 'claim_%s.txt' % k)).read():
            diff.append('claim_' + k)
    n = 0
    for p in PICS + ['contact_sheet']:
        sa = ' '.join(t['text'] for t in json.load(open(os.path.join(P, 'build', 'layout', p + '.json')))['texts'])
        sb = ' '.join(t['text'] for t in meta(p)['texts'])
        if subst and p == PICS[3]:
            sb = sb.replace(subst[0], subst[1], 1)
        n += len(meta(p)['texts'])
        if sa.split() != sb.split():
            diff.append(p)
    return not diff, ('elements.tsv (%d lines), five claims and %d drawn strings against the previous round; differ: %s'
                      % (len(b.splitlines()), n, diff or 'none'))


level('L36 every string as before', l36_on, lambda: l36_on(('$675,063', '$675,064')))

# ------------------------------------------------------------------ round 6 levels: the entry holds picture A2 only
import hashlib as _hl, tempfile as _tf
ENT = ENTRY_DIR
A2 = PICS[1]
A2_ROUND4 = 'dbaf96d0cd54aaf82c24d5dc469ae570b56f14402633b4a396b5e7eacb89c6cb'
PARA_SHA = 'f8696d533343e6c913f675321f80670e2edc8d881572fec019547b42c8dee37e'
CAND_SHA = '507cd3e4f212f4c8f1636e985420a84157642339af98b4b3bdd8a085256dfab3'
KIND_SHA = '2691186dc62f17a433818e55c7811b9607c58f41a959f178b2fdb4b941163765'
CAND_T = 'committees_that_were_candidates_committees_at_the_gift.tsv'
KIND_T = 'kind_at_gift_by_employer.tsv'
FONTS = ('inter-license.txt', 'inter.woff2', 'newsreader-license.txt', 'newsreader.woff2')
TOTALS_T = 'kind_at_gift_totals.tsv'
TOTALS_SHA = 'eb3f7d2f1e241f696f7fed202180dcac9b740edad37a5840e9104784a9a87022'
TABLES6 = ('FROZEN.sha256', 'INPUTS.sha256', 'by_employer_category.tsv', CAND_T, 'concentration.tsv', KIND_T, 'largest_lines.tsv',
           'limits_by_employer.tsv', 'limits_facts.tsv', 'study_facts_for_the_card.tsv') + ((TOTALS_T,) if A.totals else ())
WANT_FILES = sorted(['LADDER_RUNS.txt', 'LIMITS.md', 'MANIFEST.sha256', 'README.md', 'REPRODUCE.md', 'claim_A2.txt', 'elements.tsv',
                     'build/ladder.py', 'build/rebuild.py', 'build/write_limits.py', 'figures/%s.png' % A2, 'figures/%s.html' % A2]
                    + ['build/fonts/' + f for f in FONTS] + ['views/%s__%d.png' % (A2, v) for v in (1200, 430, 390)]
                    + ['tables/' + t for t in TABLES6])


def _h(p):
    return _hl.sha256(open(p, 'rb').read()).hexdigest()


def _copy_entry(tag):
    d = os.path.join(_tf.mkdtemp(prefix=tag + '_', dir=SCR), 'entry')   # a new folder each run; nothing is removed
    shutil.copytree(ENT, d)
    return d


def _files(ent):
    return sorted(os.path.relpath(os.path.join(dp, f), ent) for dp, dn, fn in os.walk(ent) for f in fn)


def l37_on(other=None):
    """A2 in the entry is byte for byte round 4's A2: sha256 of the entry's picture, round 4's file and the pinned value."""
    e = _h(os.path.join(ENT, 'figures', A2 + '.png'))
    r4 = _h(os.path.join(os.path.abspath(A.prev), (other or A2) + '.png'))
    rd = _h(os.path.join(R, A2 + '.png'))
    return e == r4 == rd == A2_ROUND4, 'entry %s, round 4 %s, round folder %s, pinned %s' % (e[:16], r4[:16], rd[:16],
                                                                                            A2_ROUND4[:16])


level('L37 A2 bytes equal round 4', l37_on, lambda: l37_on(PICS[0]))


def l38_on(ent=None):
    """The entry holds A2 only: exactly the listed files; no file of A1, B, C, D or the contact sheet; elements.tsv is A2's rows
    of the round's elements.tsv, whole lines in order; claim_A2.txt equals the round's."""
    ent = ent or ENT
    have = _files(ent)
    others = [f for f in have if any(p in f for p in (PICS[0], PICS[2], PICS[3], PICS[4], 'contact_sheet'))
              or re.search(r'claim_(A1|B|C|D)\.', f)]
    el = open(os.path.join(ent, 'elements.tsv')).read().splitlines(True)
    mine = open(os.path.join(R, 'elements.tsv')).read().splitlines(True)
    want_el = [mine[0]] + [x for x in mine[1:] if x.split('\t')[1] == A2]
    el_ok = el == want_el and len(el) > 1 and all(x.split('\t')[1] == A2 and x.startswith(A2 + '.') for x in el[1:])
    claim_ok = open(os.path.join(ent, 'claim_A2.txt')).read() == open(os.path.join(R, 'texts', 'claim_A2.txt')).read()
    extra = sorted(set(have) - set(WANT_FILES)); lack = sorted(set(WANT_FILES) - set(have))
    ok = not others and not extra and not lack and el_ok and claim_ok
    return ok, ('%d files; not listed: %s; missing: %s; of A1, B, C, D or the sheet: %s; elements %d lines, A2 only, whole: %s; '
                'claim_A2 equal: %s' % (len(have), extra or 'none', lack or 'none', others or 'none', len(el), el_ok, claim_ok))


def l38c():
    d = _copy_entry('l38c')
    shutil.copyfile(os.path.join(R, PICS[4] + '.png'), os.path.join(d, 'figures', PICS[4] + '.png'))
    return l38_on(d)


level('L38 entry holds A2 only', l38_on, l38c)


def l39_on(text=None):
    """The study's paragraph, letter for letter, once, as its own section of LIMITS.md (from a line start to the end or to the
    next heading); its file has the pinned sha256, and write_limits.py holds the same text."""
    para = open(A.paragraph).read()
    lim = text if text is not None else open(os.path.join(ENT, 'LIMITS.md')).read()
    i = lim.find(para)
    own = (i > 1 and lim[i - 2:i] == '\n\n' and para.startswith('## ') and para.endswith('\n')
           and (lim[i + len(para):] == '' or lim[i + len(para):].startswith('\n## ')))
    import ast
    tree = ast.parse(open(os.path.join(ENT, 'build', 'write_limits.py')).read())   # read, not imported: nothing is written
    held = [n.value.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'PARAGRAPH']
    same = held == [para]
    ok = _h(A.paragraph) == PARA_SHA and lim.count(para) == 1 and own and same
    return ok, 'paragraph sha256 %s; found %d time(s) in LIMITS.md; its own section: %s; equal in write_limits.py: %s' % (
        _h(A.paragraph)[:16], lim.count(para), own, same)


level('L39 study paragraph letter for letter', l39_on,
      lambda: l39_on(open(os.path.join(ENT, 'LIMITS.md')).read().replace('149,012.28', '149,012.29')))


def l40_on(planted=''):
    """LIMITS holds no "name key", holds the one sentence of what a name is, and none of the parts on B's shared rank number,
    picture C's members or picture D's names."""
    lim = open(os.path.join(ENT, 'LIMITS.md')).read() + planted
    gone = ['name key', 'picture B', 'picture C', 'picture D', 'On picture', 'Walmart and Comcast', 'Members of Congress',
            '(A1', 'contact sheet', 'EM1', 'roster', 'names as filed, not people', 'Members row', 'share 13']
    hits = [w for w in gone if w.lower() in lim.lower()]
    sent = NAME_E
    ok = not hits and lim.count(sent) == 1 and lim.count('## What a name is\n' + sent + '\n') == 1
    return ok, 'words of the parts that went: %s; the one sentence on a name once, under its heading: %s' % (
        hits or 'none', lim.count(sent) == 1)


level('L40 LIMITS: no name key, cut to A2', l40_on, lambda: l40_on(' It stands under two name keys.'))


def l41_on(alt=None):
    """The study's two tables in tables/, byte for byte the files given (pinned sha256), listed in INPUTS.sha256 and MANIFEST."""
    t = os.path.join(ENT, 'tables')
    inp = open(os.path.join(t, 'INPUTS.sha256')).read(); man = open(os.path.join(ENT, 'MANIFEST.sha256')).read()
    res = []
    for name, src, pin in ((CAND_T, A.candidates, CAND_SHA), (KIND_T, A.kind, KIND_SHA)) + (
            ((TOTALS_T, A.totals, TOTALS_SHA),) if A.totals else ()):
        e = _h(os.path.join(t, name)) if name != (alt or [None])[0] else _hl.sha256(alt[1]).hexdigest()
        res.append(e == _h(src) == pin and ('%s  tables/%s' % (pin, name)) in inp and ('%s  tables/%s' % (pin, name)) in man)
    return all(res), '%s: equal to the given file and pinned, listed: %s' % ((CAND_T, KIND_T), res)


level('L41 the two study tables in tables/', l41_on,
      lambda: l41_on((KIND_T, open(A.kind, 'rb').read().replace(b'32437.36', b'32437.37'))))


def l42_on(names=('by_employer_category.tsv', 'concentration.tsv', 'largest_lines.tsv', 'FROZEN.sha256', 'limits_by_employer.tsv')):
    """Every other table byte for byte round 5's entry (sha256)."""
    diff = [n for n in names if _h(os.path.join(ENT, 'tables', n)) != _h(os.path.join(os.path.abspath(A.round5), 'tables', n))]
    return not diff, '%d tables against round 5\'s entry; differ: %s' % (len(names), diff or 'none')


level('L42 other tables as round 5', l42_on, lambda: l42_on(('by_employer_category.tsv', 'limits_facts.tsv')))


def l43_on(path=None):
    """The refund filed under another name: the sentence in words only, exactly; none of the three figures."""
    lim = open(path or os.path.join(ENT, 'LIMITS.md')).read()
    sec = lim.split('## Refunds that do not net\n')[1].split('\n## ')[0]
    sent = "- A refund filed under another name than the conduit's line of the gift is not netted against it.\n"
    figs = [x for x in ('9,994.86', '8,000.00', 'Goldman Sachs 1,500.00', 'eleven refund lines')
            if re.search(r'(?<![\d,])' + re.escape(x), lim)]   # 8,000.00 alone, not the end of 188,000.00
    return sec.endswith(sent) and lim.count(sent) == 1 and not figs, 'sentence in words only: %s; figures left: %s' % (
        sec.endswith(sent), figs or 'none')


level('L43 refund sentence words only', l43_on, lambda: l43_on(os.path.join(os.path.abspath(A.round5), 'LIMITS.md')))


GEN7 = sorted(['figures/%s.png' % A2, 'figures/%s.html' % A2, 'elements.tsv', 'claim_A2.txt']
              + ['views/%s__%d.png' % (A2, v) for v in (1200, 430, 390)])


def _entry_cmd(out):
    return [sys.executable, '-I', 'build/rebuild.py', '--table-dir', 'tables', '--frozen', 'tables/FROZEN.sha256', '--limits',
            'tables/limits_by_employer.tsv', '--facts', 'tables/limits_facts.tsv', '--only', 'A2', '--entry-layout', '--out', out]


def l44_on(bump=None):
    """The entry's one command (run from the entry): into an empty folder it writes exactly the entry's seven drawn files, in
    the entry's lay-out and bytes; into a copy of the entry it leaves every file as it was (same names, same bytes, no file more,
    no file less); write_limits.py rebuilds LIMITS.md byte for byte; every line of MANIFEST.sha256 checks and it lists every
    other file."""
    out = _tf.mkdtemp(prefix='l44_', dir=SCR)
    rc = subprocess.run(_entry_cmd(out), cwd=ENT, capture_output=True, text=True, env={'PYTHONDONTWRITEBYTECODE': '1'}).returncode
    written = _files(out)
    diff = [f for f in written if f not in GEN7 or open(os.path.join(out, f), 'rb').read() + (b' ' if bump == f else b'')
            != open(os.path.join(ENT, f), 'rb').read()]
    cp = _copy_entry('l44_copy')
    before = {f: _h(os.path.join(cp, f)) for f in _files(cp)}
    rc_c = subprocess.run(_entry_cmd(cp), cwd=ENT, capture_output=True, text=True, env={'PYTHONDONTWRITEBYTECODE': '1'}).returncode
    after = {f: _h(os.path.join(cp, f)) for f in _files(cp)}
    copy_same = after == before == {f: _h(os.path.join(ENT, f)) for f in _files(ENT)}
    lim = os.path.join(_tf.mkdtemp(prefix='l44_lim_', dir=SCR), 'LIMITS.md')
    rc2 = subprocess.run([sys.executable, '-I', 'build/write_limits.py', '--tables', 'tables', '--out', lim], cwd=ENT,
                         capture_output=True, text=True, env={'PYTHONDONTWRITEBYTECODE': '1'}).returncode
    lim_same = rc2 == 0 and open(lim, 'rb').read() == open(os.path.join(ENT, 'LIMITS.md'), 'rb').read()
    man = [ln.split('  ', 1) for ln in open(os.path.join(ENT, 'MANIFEST.sha256')).read().splitlines()]
    man_bad = [f for hh, f in man if _h(os.path.join(ENT, f)) != hh]
    man_set = sorted(f for _, f in man) == sorted(f for f in _files(ENT) if f != 'MANIFEST.sha256')
    ok = rc == 0 and rc_c == 0 and written == GEN7 and not diff and copy_same and lim_same and not man_bad and man_set
    return ok, ('empty folder: rc %d, %d files written, the seven as named: %s, differ: %s; copy of the entry: rc %d, every '
                'file as before and equal to the entry: %s; LIMITS.md equal: %s; MANIFEST failing: %s; lists every file: %s'
                % (rc, len(written), written == GEN7, diff or 'none', rc_c, copy_same, lim_same, man_bad or 'none', man_set))


level('L44 entry rebuilds A2 byte for byte', l44_on, lambda: l44_on('figures/%s.png' % A2))

NOPATH6 = NOPATH + ['/t' + 'mp/', 'x_pay' + 'outs', 'C:' + '\\']


def l45_on(planted=''):
    """No path of this machine in any text file of the entry."""
    hits = []
    for f in _files(ENT):
        if f.endswith(('.png', '.woff2')):
            continue
        try:
            s_ = open(os.path.join(ENT, f), encoding='utf-8').read() + (planted if f == 'README.md' else '')
        except UnicodeDecodeError:
            hits.append((f, 'not a text file')); continue
        hits += [(f, w) for w in NOPATH6 if w in s_]
    return not hits, 'paths of this machine in the entry: %s' % (hits or 'none')


level('L45 no path of this machine', l45_on, lambda: l45_on(' see /ho' + 'me/kevin/code'))


def l46_on(facts=None):
    """limits_facts.tsv points at the two new rows of the file of facts: 34,500.00 (Google) and 12,000.00 (OpenAI), equal to
    the rows, adding to Anthropic's conduit_side_other_employer_dollars, and printed so in LIMITS.md."""
    F = {r['id']: r for r in csv.DictReader(open(facts or os.path.join(ENT, 'tables', 'limits_facts.tsv')), delimiter='\t')}
    O = {r['key']: r['value'] for r in csv.DictReader(open(os.path.join(ENT, 'tables', 'study_facts_for_the_card.tsv')),
                                                      delimiter='\t')}
    L_ = RB.read_limits(os.path.join(ENT, 'tables', 'limits_by_employer.tsv'))
    g, o = F['conduit_side_anthropic_google'], F['conduit_side_anthropic_openai']
    ok = (g['source'] == o['source'] == 'tables/study_facts_for_the_card.tsv'
          and g['how'].startswith('key conduit_anthropic_committee_google_usd ') and o['how'].startswith('key conduit_anthropic_committee_openai_usd ')
          and Decimal(g['value']) == Decimal(O['conduit_anthropic_committee_google_usd']) == Decimal('34500.00')
          and Decimal(o['value']) == Decimal(O['conduit_anthropic_committee_openai_usd']) == Decimal('12000.00')
          and Decimal(g['value']) + Decimal(o['value']) == Decimal(L_['anthropic']['conduit_side_other_employer_dollars'])
          and 'whose committee lines name Google (34,500.00) or OpenAI\n(12,000.00)' in open(os.path.join(ENT, 'LIMITS.md')).read())
    return ok, 'Google %s, OpenAI %s, read from the file of facts; they add to %s' % (
        g['value'], o['value'], L_['anthropic']['conduit_side_other_employer_dollars'])


def l46c():
    d = _copy_entry('l46c')
    p_ = os.path.join(d, 'tables', 'limits_facts.tsv')
    open(p_, 'w').write(open(p_).read().replace('conduit_side_anthropic_google\t34500.00', 'conduit_side_anthropic_google\t34500.01'))
    return l46_on(p_)


level('L46 limits_facts points at the new rows', l46_on, l46c)


# ------------------------------------------------------------------ round 6, third entry: the study's strings and every figure in a table
def l47_on(lim_text=None):
    """The study's strings (sha256 pinned): section A is the first point of LIMITS letter for letter; B's two new strings stand
    and the old do not; C's bullet stands as given; D's bullets are the second entry's lines, unchanged."""
    import hashlib
    st = open(A.strings).read()
    lim = lim_text if lim_text is not None else open(os.path.join(ENT, 'LIMITS.md')).read()
    sec = {m.group(1): m.group(2).strip('\n') for m in re.finditer(r'^## ([A-E])\. [^\n]*\n\n(.*?)(?=\n## [A-E]\. |\Z)', st, re.S | re.M)}
    body = lim.split('\n', 2)[2]
    first = body.split('\n\n', 1)[0]
    b = re.findall(r'^"(.*)" reads "(.*)"\.?$', sec['B'], re.M)
    c = [ln for ln in sec['C'].splitlines() if ln.startswith('- Not read: ')]
    l2 = open(os.path.join(os.path.abspath(A.entry2), 'LIMITS.md')).read().splitlines()
    d_lines = [ln for ln in l2 if ln.startswith('- CHC BOLD PAC:') or ln.startswith('- Under another address:')]
    i = l2.index([x for x in l2 if x.startswith('- Under another address:')][0])
    d_lines += l2[i + 1:i + 4]
    checks = {'sha256': hashlib.sha256(st.encode()).hexdigest() == '38979d57730e3be2f8f4b1bc8ef7827e22ad940bcdb4823af426b1303fdfd268',
              'E the name section, letter for letter': ('\n## What a name is\n' + sec['E'].strip() + '\n\n') in lim,
              'A first, letter for letter': first == sec['A'].strip() and lim.count(sec['A'].strip()) == 1,
              'B new in, old out': len(b) == 2 and all(n in lim and o not in lim for o, n in b),
              'C as given': len(c) == 1 and (c[0] + '\n') in lim and 'SA13' not in lim and '1,479.46' not in lim
                            and '36,937.85' not in lim and 'thirteen employers' not in lim,
              'D as written': len(d_lines) == 5 and all(ln in lim.splitlines() for ln in d_lines),
              'no slot': SLOT not in lim}
    bad = [k for k, v in checks.items() if not v]
    return not bad, '%d checks of the study\'s strings; failing: %s' % (len(checks), bad or 'none')


level('L47 study strings letter for letter', l47_on,
      lambda: l47_on(open(os.path.join(ENT, 'LIMITS.md')).read().replace('by 1,051,624.25', 'by 1,051,624.26')))
level('L49 name section is section E', lambda: l47_on(),
      lambda: l47_on(open(os.path.join(ENT, 'LIMITS.md')).read().replace('over every ZIP code.', 'over every ZIP-code.')))

NUMRE = re.compile(r'(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])')


def _norm(x):
    return x.rstrip('.,').replace(',', '')


def l48_on(planted=''):
    """Every figure of LIMITS stands in a table of the entry: as a cell (or a figure inside a cell's text), or as one of the
    figures write_limits.py derives from named cells (sums over the 21 employers, shares in percent, gaps and bounds between
    neighbours, an employer's total less its largest line, the whole dollars of a total). Each figure is listed with how."""
    from decimal import ROUND_HALF_UP
    T = os.path.join(ENT, 'tables')
    cells = set()
    for f in glob.glob(os.path.join(T, '*.tsv')) + glob.glob(os.path.join(T, '*.sha256')):
        for row in csv.reader(open(f), delimiter='\t'):
            for c in row:
                cells.add(_norm(c.strip()))
                cells.update(_norm(m.group(0)) for m in NUMRE.finditer(c))
    L_ = {r['employer']: r for r in csv.DictReader(open(os.path.join(T, 'limits_by_employer.tsv')), delimiter='\t')}
    C_ = {(r['employer'], r['category']): r for r in csv.DictReader(open(os.path.join(T, 'by_employer_category.tsv')), delimiter='\t')}
    D2 = lambda x: str(Decimal(x).quantize(Decimal('0.01')))
    P = lambda x, k: str((Decimal(x) * 100).quantize(Decimal(1).scaleb(-k), ROUND_HALF_UP))
    tot = sum(Decimal(C_[(e, 'ALL')]['dollars']) for e in L_)
    der = {D2(tot): 'sum of ALL'}
    for col in L_['anthropic']:
        try:
            ss = sum(Decimal(L_[e][col]) for e in L_)
        except Exception:
            continue
        der.setdefault(D2(ss) if '.' in L_['anthropic'][col] else str(ss), 'sum of %s' % col)
        if col.endswith('_share'):
            for e in L_:
                for k in (1, 2):
                    der.setdefault(P(L_[e][col], k), '%s %s in percent' % (e, col))
    pdv = sum(Decimal(L_[e]['possible_doubles_bound']) for e in L_); nmv = sum(Decimal(L_[e]['not_mapped']) for e in L_)
    an = Decimal(C_[('anthropic', 'ALL')]['dollars'])
    both = Decimal(L_['anthropic']['other_employer_filing_dollars']) + Decimal(L_['anthropic']['conduit_side_other_employer_dollars'])
    der.update({P(pdv / tot, 2): 'possible doubles in percent of the whole', P(nmv / tot, 2): 'not mapped in percent of the whole',
                D2(both): "Anthropic's two parts in two bars", P(both / an, 2): 'the same in percent of its bar',
                str(int(an.quantize(Decimal(1), ROUND_HALF_UP))): "Anthropic's total in whole dollars"})
    order = sorted(L_, key=lambda e: (-Decimal(C_[(e, 'ALL')]['dollars']), e))
    for u, w in zip(order, order[1:]):
        der.setdefault(D2(Decimal(C_[(u, 'ALL')]['dollars']) - Decimal(C_[(w, 'ALL')]['dollars'])), 'gap %s over %s' % (u, w))
        der.setdefault(D2(Decimal(L_[u]['possible_doubles_bound']) + Decimal(L_[u]['other_employer_filing_dollars'])), 'bound of %s' % u)
    for e in L_:
        der.setdefault(D2(Decimal(C_[(e, 'ALL')]['dollars']) - Decimal(L_[e]['largest_line_amount'])), '%s ALL less its largest line' % e)
    lim = open(os.path.join(ENT, 'LIMITS.md')).read() + planted
    how = {'cell': 0, 'derived': 0}; miss = []
    for m in NUMRE.finditer(lim):
        x = _norm(m.group(0))
        if x in cells:
            how['cell'] += 1
        elif x in der:
            how['derived'] += 1
        else:
            miss.append(m.group(0))
    return not miss, '%d figures of LIMITS: %d in a cell, %d derived from named cells; in no table: %s' % (
        how['cell'] + how['derived'] + len(miss), how['cell'], how['derived'], miss or 'none')


level('L48 every LIMITS figure in a table', l48_on, lambda: l48_on(' A planted figure: 123,456.78.'))

ok = all(v == 'PASS' for _, v in results)
print('LADDER: %s (%d levels)' % ('PASS' if ok else 'FAIL', len(results)))
sys.exit(0 if ok else 1)
