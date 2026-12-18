"""Tests of the card, reading only this entry's folder (and the texts folder given with --texts). Each test runs on the real files,
then on a planted fault that it must refuse.
  recount   record/categories.tsv against record/wide_final.tsv, record/wide_final.out and a recount of the lines in record/ (build/recount.py)
  top5      the five largest lines of the super PAC row recomputed from the line tables in record/
  elements  elements.tsv equal to the texts composed afresh from record/ by build/build.py
  drawn     every text drawn (layout.tsv) equal to its element, on the element's picture; every element of kind text with a picture drawn,
            and the one without (t5.head, whose words are card 2's headline) drawn nowhere
  bars      every bar's length in proportion to its dollars on one scale per picture (to 1 px): card 1 to the largest row, card 2 to the largest gift
  slots     every bar in its row's own slot, the height of every other bar (no tick under a label)
  nobar     the thin row is drawn without a bar (its dollars and share carry its size); every other row has its bar
  pairs     LIMITS.md item 2 states the names as filed, the number of pairs of names that may be one person (build/recount.py name_pairs) and each row in which a pair stands twice
  accent    the accent bar beside each big number reaches from the top of its texts to their foot (nothing stands past it)
  dated     the date line and what is not in the count not smaller than the posted TL1 card's foot type (64 px at 3000 wide)
  sum       the dollars drawn in the rows add up to the big number, to the cent; card 2's big number is the dollars of the super PAC row
  small     smallest text at least 9 px when the picture is shown 390 px wide
  layout    no text past the margins; no two texts of one picture overlapping; no text over a bar of its picture
  words     banned words absent from elements, figure.html and the texts
  claim     every run of digits in claim.txt found in the card element claim_numbers.tsv names
  walkthrough  every run of digits in walkthrough.txt found in the card element walkthrough_numbers.tsv names; its form
  manifest  MANIFEST.tsv verifies (when present)
Two pictures: figure.png (card 1) and figure_2.png (card 2); layout.tsv gives the picture of every mark.
Usage: python3 -I -B build/check.py [--texts D]. Exit 0 when every test passes and every planted fault is refused."""
import csv, hashlib, importlib.util, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
spec = importlib.util.spec_from_file_location('card_build', HERE / 'build.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
spec = importlib.util.spec_from_file_location('recount', HERE / 'recount.py'); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
STRICT = re.compile(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC)', re.I)
BANNED = [r"\bAnthropic gave\b", r"\bAnthropic's money\b", r'\bon its behalf\b', r'\bto buy\b', r'\bto influence\b', r'\bfunnel', r'\brouted\b',
          r'\bcoordinat', r'\bsteer', r'\barrang', r'\bdecided\b', r'\bthe most\b', r'\bhe\b', r'\bshe\b', r'\bhis\b', r'\bher\b', r'\bhim\b',
          r'\bthey\b', r'\btheir\b', r'\bthem\b', r'\bKevin\b', '[\u2018\u2019\u201c\u201d]', r'\bdonated\b']
ON, REFUND = 'names Anthropic on the line', 'refunded money the tables still held, taken out'
SHARE = "a campaign's share of a gift to its joint committee, held on a second line, taken out"
CENTS = 'cents of the filed amount, where the tables held whole dollars'


def t_recount(cat, wide, out, T):
    """categories.tsv against the owner's table (dollars), its printed totals (lines, people, dollars) and the recount of the lines."""
    f = []
    w = [r for r in wide if r['period'] == '2025 on' and r['basis'] in (ON, REFUND, SHARE, CENTS)]
    C = {r['owner_category']: r for r in cat if r['key'] not in ('total', 'conduit')}
    s = D(0)
    for k, r in C.items():
        u = sum((D(x['usd']) for x in w if x['category'] == k), D(0)); nl = sum(int(x['lines']) for x in w if x['category'] == k and x['basis'] == ON)
        s += u
        if D(r['usd']) != u or int(r['lines']) != nl: f.append(f'{k}: {r["usd"]}/{r["lines"]} against the table {u}/{nl}')
        m = re.search(rf'^{k} \| .* \| (\d+) (\d+) (-?[\d.]+)$', out, re.M)
        if not m or (int(m.group(1)), int(m.group(2)), D(m.group(3))) != (int(r['lines']), int(r['givers']), D(r['usd'])): f.append(f'{k}: not equal to wide_final.out')
        if T.get(k) != (int(r['lines']), int(r['givers']), D(r['usd'])): f.append(f'{k}: not equal to the recount of the lines {T.get(k)}')
    cd = [r for r in cat if r['key'] == 'conduit'][0]
    if T['conduit'] != (int(cd['lines']), int(cd['givers']), D(cd['usd'])): f.append('conduit: not equal to the recount of the lines')
    tot = [r for r in cat if r['key'] == 'total'][0]
    m = re.search(r'^ALL FEDERAL on the line \| .* \| (\d+) (\d+) (-?[\d.]+)$', out, re.M)
    if D(tot['usd']) != s or D(m.group(3)) != s or int(m.group(2)) != int(tot['givers']) or T['total'] != (int(tot['lines']), int(tot['givers']), s): f.append(f'total {tot["usd"]} rows {s}')
    return len(C) + 2, f


def t_top5(top, SL, cat):
    f = []
    row = [r for r in cat if r['key'] == 'super_hybrid'][0]
    if sum(l[3] for l in SL) != D(row['usd']) or len(SL) != int(row['lines']): f.append('the row lines do not add to the row')
    for i, (l, t) in enumerate(zip(SL[:5], top)):
        if (l[3], l[5][0], l[5][1], l[5][2]) != (D(t['usd']), t['name_as_filed'], t['date'], t['committee_id']): f.append(f'rank {i + 1}: {t["name_as_filed"]}')
    if len(SL) > 5 and SL[4][3] == SL[5][3]: f.append('a tie at the fifth line')
    have = {(t['name_as_filed'], t['date'], D(t['usd']), t['committee_id']) for t in top}
    for need in (('AMODEI, DARIO', '2026-05-04', D('1000000'), 'C00930503'), ('KRAVEC, SHAUNA', '2026-06-11', D('500000'), 'C00930503')):
        if need not in have: f.append(f'the line read by the owner is missing: {need[0]}')
    return 5, f


def t_elements(el):
    want = B.compose(); f = []
    got = [(r['element_id'], r['kind'], r['text'], r['rests_on'], r['picture'], r['round8']) for r in el]
    if len(got) != len(want): f.append(f'{len(got)} elements, composed {len(want)}')
    for a, b in zip(got, want):
        if a != b: f.append(f'{a[0]}: {a[2][:40]!r} against {b[2][:40]!r}')
    return len(want), f


def t_drawn(el, lay):
    f = []; drawn = {}; pics = {}
    for r in lay:
        if r['kind'] == 'text': drawn.setdefault(r['element_id'], []).append(r['text']); pics.setdefault(r['element_id'], set()).add(r['picture'])
    T = {r['element_id']: r['text'] for r in el if r['kind'] == 'text'}; P = {r['element_id']: r['picture'] for r in el}
    for k, v in drawn.items():
        if k not in T or ' '.join(v) != T[k]: f.append(f'{k}: drawn {" ".join(v)[:50]!r}')
        elif pics[k] != {P[k]}: f.append(f'{k}: drawn on picture {sorted(pics[k])}, its element is on {P[k]!r}')
    for k in T:
        if P[k] and k not in drawn: f.append(f'{k}: not drawn')
    if sorted(k for k in T if not P[k]) != ['t5.head']: f.append('the elements without a picture are not exactly t5.head')
    return len(T), f


def t_bars(el, lay):
    Bv = {r['element_id']: D(r['text']) for r in el if r['kind'] == 'bar'}; P = {r['element_id']: r['picture'] for r in el}
    top = {p: max(v for k, v in Bv.items() if P[k] == p) for p in set(P[k] for k in Bv)}; f = []
    for r in lay:
        if r['kind'] == 'bar':
            want = float(Bv[r['element_id']] / top[r['picture']]) * (B.LMAX if r['picture'] == '1' else B.LMAX2)
            if abs(int(r['w']) - want) > 1.01: f.append(f'{r["element_id"]}: {r["w"]} px, want {want:.1f}')
    return len(Bv), f


def t_slots(lay):
    """Every bar in its row's own slot: the same height as every other bar, below the whole of its row's name (no tick under a label)."""
    f = []; bars = [r for r in lay if r['kind'] == 'bar']
    for r in bars:
        if int(r['h']) != B.BARH: f.append(f'{r["element_id"]}: {r["h"]} px high, the bars are {B.BARH}')
        row = r['element_id'].rsplit('.', 1)[0]
        names = [x for x in lay if x['kind'] == 'text' and x['element_id'] == row + '.name']
        if not names or int(r['y']) < max(int(x['y']) + int(x['h']) for x in names): f.append(f'{r["element_id"]}: not below its row name')
    return len(bars), f


def t_nobar(el, lay):
    """The thin row has no bar, in elements.tsv, layout.tsv or figure.html's boxes; every other row has one."""
    f = []
    bars = {r['element_id'] for r in lay if r['kind'] == 'bar'} | {r['element_id'] for r in el if r['kind'] == 'bar'}
    if 'r.conduit.bar' in bars: f.append('the thin row has a bar')
    rows = {r['element_id'].rsplit('.', 1)[0] for r in el if re.fullmatch(r'r\.\w+\.usd', r['element_id'])} - {'r.conduit'}
    for k in sorted(rows):
        if k + '.bar' not in bars: f.append(f'{k}: no bar')
    return len(rows) + 1, f


def t_pairs(L, cat):
    """LIMITS.md item 2 against build/recount.py: the names as filed, the number of pairs, and every row in which both names of a pair stand."""
    P = RC.name_pairs(L); m = re.search(r'^2\. .*$', (E / 'LIMITS.md').read_text(encoding='utf-8'), re.M); two = m.group(0) if m else ''; f = []
    W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen']
    tot = next(r for r in cat if r['key'] == 'total'); lab = {r['owner_category']: r['label'] for r in cat}; both = [(ps, b) for ps, b in P if b]
    if f"The filings give {tot['givers']} names as filed" not in two: f.append('item 2 does not state the names as filed')
    if f'{W[len(P)]} pairs of names may be one person each' not in two: f.append(f'item 2 does not state {len(P)} pairs')
    if both:
        if f"{W[len(both)]} of them stand" not in two or 'no pair stands twice in one row' in two: f.append(f'item 2 does not say that {len(both)} stand twice in one row')
        for ps, b in both:
            for k in b:
                if f'{lab[k]} (' not in two or any((g[1] if isinstance(g, tuple) else g) not in two for g, _ in ps): f.append(f'item 2 does not name the row {lab[k]} and its names')
    elif 'no pair stands twice in one row' not in two: f.append('item 2 does not say that no pair stands twice in one row')
    return len(P), f


def t_boxes(lay):
    """The accent bar beside each big number reaches from the top of the number's block to its foot: every text of the block
    (big.num, big.label, big.sub; on card 2 c2.big.num, c2.big.label) stands within the bar's height (glyph box, 12 percent of the type
    size of leading allowed at each end)."""
    f = []; acc = [r for r in lay if r['kind'] == 'accent']
    if sorted(r['picture'] for r in acc) != ['1', '2']: f.append('not one accent bar on each card')
    for b in acc:
        pre = '' if b['picture'] == '1' else 'c2.'; by, bh = int(b['y']), int(b['h'])
        for t in (r for r in lay if r['kind'] == 'text' and r['picture'] == b['picture'] and r['element_id'] in (pre + 'big.num', pre + 'big.label', pre + 'big.sub')):
            y, h, s_ = int(t['y']), int(t['h']), int(t['size'])
            if y + int(s_ * 0.12) < by or y + h - int(s_ * 0.12) > by + bh: f.append(f'{t["element_id"]} stands past {b["element_id"]}')
    return len(acc), f


def t_dated(lay):
    """The date line and what is not in the count: not smaller than the posted TL1 card's foot type."""
    ids = ('foot.1', 'foot.3', 'c2.foot.1', 'c2.foot.3')
    f = [f'{r["element_id"]}: {r["size"]} px, TL1 foot {B.TL1_FOOT} px' for r in lay if r['kind'] == 'text' and r['element_id'] in ids and int(r['size']) < B.TL1_FOOT]
    f += [f'{i} not drawn' for i in ids if not any(r['element_id'] == i for r in lay)]
    return len(ids), f


def money(s): return D(s.replace('$', '').replace(',', ''))


def t_sum(lay):
    T = {}
    for r in lay:
        if r['kind'] == 'text': T.setdefault(r['element_id'], []).append(r['text'])
    rows = [k for k in T if re.fullmatch(r'r\.\w+\.usd', k)]
    s = sum((money(' '.join(T[k])) for k in rows), D(0)); big = money(' '.join(T['big.num']))
    f = [] if s == big else [f'rows {s} against the big number {big}']
    if money(' '.join(T['c2.big.num'])) != money(' '.join(T['r.super_hybrid.usd'])): f.append("card 2's big number is not the super PAC row")
    return len(rows), f


def t_small(lay):
    lo = 9 * B.W / 390
    f = [f'{r["element_id"]}: {r["size"]} px' for r in lay if r['kind'] == 'text' and float(r['size']) < lo]
    return len(lay), f


def t_layout(lay):
    f = []; T = [r for r in lay if r['kind'] == 'text']; bars = [r for r in lay if r['kind'] == 'bar']
    box = lambda r: (int(r['x']), int(r['y']) + int(int(r['size']) * 0.15), int(r['x']) + int(r['w']), int(r['y']) + int(r['h']) - int(int(r['size']) * 0.12))  # noqa: E731
    for r in T:
        x0, y0, x1, y1 = box(r)
        if x0 < B.M - 1 or x1 > B.W - B.M + 1 or y0 < 0: f.append(f'{r["element_id"]}: past the margin')
    for i, a in enumerate(T):
        A = box(a)
        for b in [x for x in T[i + 1:] + bars if x['picture'] == a['picture']]:
            Bx = box(b) if b['kind'] == 'text' else (int(b['x']), int(b['y']), int(b['x']) + int(b['w']), int(b['y']) + int(b['h']))
            if A[0] < Bx[2] and Bx[0] < A[2] and A[1] < Bx[3] and Bx[1] < A[3]: f.append(f'{a["element_id"]} over {b["element_id"]}')
    return len(T), f


def t_words(texts):
    f = []
    for name, t in texts.items():
        for b in BANNED:
            if re.search(b, t, re.I if b[2:4] not in ('he', 'sh', 'hi', 'th') else 0): f.append(f'{name}: {b}')
    return len(texts), f


def t_claim(claim, cn, S):
    f = []; runs = re.findall(r'\$?[0-9][0-9,.]*[0-9]%?', claim)
    if len(runs) != len(cn): f.append(f'{len(runs)} runs of digits, {len(cn)} rows')
    for r in cn:
        if r['digits'] not in claim or r['digits'] not in S.get(r['card_element'], ''): f.append(f'{r["digits"]} not in {r["card_element"]}')
    if len(claim) > 280: f.append('over 280 characters')
    if not claim.startswith(B.first_sentence(S['title'])): f.append('first sentence is not the title')
    return len(runs), f


DIG = re.compile(r'\$?\d[\d,.]*\d%?|\$?\d%?')


def t_walk(walk, wn, S):
    """Every run of digits in walkthrough.txt, in order, is a row of walkthrough_numbers.tsv and stands in the card element it names;
    500 to 800 characters; one or two sentences a paragraph; no "own"; no instruction to the reader; first and last paragraph state the finding."""
    f = []
    runs = DIG.findall(walk)
    cov = []
    for r in wn: cov += DIG.findall(r['digits'])
    if runs != cov: f.append(f'runs of digits {runs} against the rows {cov}')
    for r in wn:
        if r['digits'] not in walk or r['digits'] not in S.get(r['card_element'], ''): f.append(f'{r["digits"]} not in {r["card_element"]}')
    if not 500 <= len(walk) <= 800: f.append(f'{len(walk)} characters')
    for para in walk.split('\n\n'):
        k = len(re.findall(r'[.!?](?=\s|$)', re.sub(r'\b(?:Jan|Feb|Aug|Sept|Oct|Nov|Dec)\.', 'M', para)))
        if not 1 <= k <= 2: f.append(f'{k} sentences: {para[:40]!r}')
    if re.search(r'\bown\b', walk, re.I): f.append('"own" in the walkthrough')
    if re.search(r'\bread that again\b|\blook at\b|\bnotice\b', walk, re.I): f.append('an instruction to the reader')
    ps = walk.split('\n\n')
    if 'less than half' not in ps[0].lower() or 'less than half' not in ps[-1].lower(): f.append('the finding is not first and last')
    return len(runs), f


def t_manifest(root):
    p = root / 'MANIFEST.tsv'
    if not p.exists(): return 0, []
    f = []; rows = tsv(p)
    for r in rows:
        q = root / r['path']
        if not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest() != r['sha256']: f.append(f'{r["path"]} differs')
    return len(rows), f


def main():
    td = Path(sys.argv[sys.argv.index('--texts') + 1]) if '--texts' in sys.argv else None
    cat, wide, out = tsv(E / 'record/categories.tsv'), tsv(E / 'record/wide_final.tsv'), (E / 'record/wide_final.out').read_text(encoding='utf-8')
    top = tsv(E / 'record/super_pac_top5.tsv')
    RT, RL = RC.table(); SL = RC.super_lines(RL)
    el, lay = tsv(E / 'elements.tsv'), tsv(E / 'layout.tsv')
    S = {r['element_id']: r['text'] for r in el}
    texts = {'elements': '\n'.join(r['text'] for r in el), **{n: re.sub(r'<style>.*?</style>', '', (E / n).read_text(encoding='utf-8'), flags=re.S) for n in ('figure.html', 'figure_2.html')}}
    claim, cn = '', []
    if td:
        for n in ('claim.txt', 'NOTES_DRAFT.txt', 'walkthrough.txt'): texts[n] = (td / n).read_text(encoding='utf-8')
        claim = (td / 'claim.txt').read_text(encoding='utf-8').strip(); cn = tsv(td / 'claim_numbers.tsv')
        walk = (td / 'walkthrough.txt').read_text(encoding='utf-8').strip(); wn = tsv(td / 'walkthrough_numbers.tsv')
    # planted copies
    def bump(rows, key, col, by):
        rr = [dict(r) for r in rows]; x = next(r for r in rr if r.get('key', r.get('category')) == key); x[col] = f'{D(x[col]) + by:.2f}'; return rr
    def drawn(p):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build.py'), '--draw', '--outdir', d, '--plant', p], check=True, capture_output=True)
            return tsv(Path(d) / 'layout.tsv')
    with ThreadPoolExecutor(3) as ex: PL = dict(zip(['bar', 'bar2', 'footsmall', 'margin', 'overlap', 'small', 'spill', 'text', 'thinbar', 'tick'], ex.map(drawn, ['bar', 'bar2', 'footsmall', 'margin', 'overlap', 'small', 'spill', 'text', 'thinbar', 'tick'])))   # the planted cards, drawn side by side
    def drawplant(p): return PL[p]
    plus1 = B.usd(B.B_plus(S['r.party.usd']))
    lay_sum = [dict(r) for r in lay]; x = next(r for r in lay_sum if r['element_id'] == 'r.party.usd'); x['text'] = plus1
    el_txt = [dict(r) for r in el]; next(r for r in el_txt if r['element_id'] == 'r.party.usd')['text'] = plus1
    top_bad = [dict(r) for r in top]; top_bad[4]['usd'] = f"{D(top_bad[4]['usd']) - 1:.2f}"
    T = [
        ('recount', lambda: t_recount(cat, wide, out, RT), lambda: t_recount(bump(cat, 'party', 'usd', 1), wide, out, RT), 'one dollar added to the party row'),
        ('top5', lambda: t_top5(top, SL, cat), lambda: t_top5(top_bad, SL, cat), 'the fifth line one dollar short'),
        ('elements', lambda: t_elements(el), lambda: t_elements(el_txt), 'one dollar figure changed in elements.tsv'),
        ('drawn', lambda: t_drawn(el, lay), lambda: t_drawn(el, drawplant('text')), 'one drawn dollar figure changed'),
        ('bars', lambda: t_bars(el, lay), lambda: t_bars(el, drawplant('bar')), 'one bar of card 1 drawn 5% long'),
        ('bars2', lambda: t_bars(el, lay), lambda: t_bars(el, drawplant('bar2')), 'one bar of card 2 drawn 5% long'),
        ('slots', lambda: t_slots(lay), lambda: t_slots(drawplant('tick')), "the thin row's bar drawn as a tick under its label"),
        ('nobar', lambda: t_nobar(el, lay), lambda: t_nobar(el, drawplant('thinbar')), "the thin row drawn with a bar, as round 3 drew it"),
        ('pairs', lambda: t_pairs(RL, cat), lambda: t_pairs(RL + [('late', RC.name_pairs(RL)[0][0][0][1][0], RC.name_pairs(RL)[0][0][1][0], D('100'), False, ('', '', '', '', '', '', '', 'planted'))], cat),
         'one line of a pair given to the other name of the pair, in that name\'s row'),
        ('accent', lambda: t_boxes(lay), lambda: t_boxes(drawplant('spill')), "the accent bar beside the big number too short for its texts"),
        ('dated', lambda: t_dated(lay), lambda: t_dated(drawplant('footsmall')), "the date line drawn smaller than TL1's foot"),
        ('sum', lambda: t_sum(lay), lambda: t_sum(lay_sum), 'one row one dollar more'),
        ('small', lambda: t_small(lay), lambda: t_small(drawplant('small')), 'one text at 60 px'),
        ('layout', lambda: t_layout(lay), lambda: t_layout(drawplant('overlap')) if True else None, 'a text drawn over another'),
        ('margin', lambda: t_layout(lay), lambda: t_layout(drawplant('margin')), 'a text past the right edge'),
        ('words', lambda: t_words(texts), lambda: t_words({**texts, 'planted': 'In 2026 Anthropic gave money.'}), 'a banned phrase planted'),
    ]
    if td:
        ms = next(r for r in cat if r['key'] == 'members')['share_pct'] + '%'; bad = f"{D(ms[:-1]) + 1}%"
        T.append(('claim', lambda: t_claim(claim, cn, S), lambda: t_claim(claim.replace(ms, bad), cn, S), 'one share changed in claim.txt'))
        T.append(('walkthrough', lambda: t_walk(walk, wn, S), lambda: t_walk(walk.replace(ms, bad), wn, S), 'one share changed in walkthrough.txt'))
    T.append(('manifest', lambda: t_manifest(E), None, ''))
    ok = True; refused = 0; planted = 0
    for name, real, plant, what in T:
        n, f = real()
        print(f'{name}: {n} items, {len(f)} faults' + ('' if not f else ' -> ' + '; '.join(f[:5])))
        ok &= not f
        if plant:
            planted += 1; n2, f2 = plant()
            print(f'   planted ({what}): ' + ('refused' if f2 else 'NOT REFUSED'))
            refused += bool(f2); ok &= bool(f2)
    print(f'planted faults: {refused} of {planted} refused')
    print('check:', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
