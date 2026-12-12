"""The entry's tests. Each test returns its faults; with --plant each test is run once more on a copy of its input with one fault put in,
and must refuse it.
  record     record.tsv is what build/make_record.py makes now from record/ (which also counts the nine again).
  strings    every drawn string rests on cells of record.tsv that stand in it, and its typed words stand in it.
  passages   every passage of record/pairs.tsv stands once in its whole text (curly quotation marks written straight, a run of white space
             as one space), has 25 words or fewer, and the whole text's sha256 is its whole_sha256; a passage with one word changed is
             not found. A passage of two parts holds ' ... ' (three full stops, a space on each side) where words of the same sentence
             are left out: each part stands once in the whole text, each after the one before it, and the words between them are the
             row's words_left_out; a part with one word changed is not found, and the parts in the wrong order are not found.
  repo       (with --repo, the repository's root) every whole text of record/pairs.tsv is, byte for byte, the text the repository holds (its
             posts tables, or the entry HK1's record/posts_quoted.tsv or record/outside.tsv); the nine are counted again from the published
             tables by this code and equal record/the_nine.tsv; the 15 of the entry HK2 are counted again and equal record/the_15.tsv.
  inputs     (with --repo) every file of record/input_tables.tsv is, at its path in the repository, of the sha256 and bytes listed
             (the short name figures/HK1-* is the one folder whose name begins so).
  claims     every sentence of claims.tsv holds the value of every cell it rests on.
  acts       no act is drawn inside quotation marks, and every drawn act stands in the member's row of the record it is read from.
  words      no drawn string outside quotation marks holds a word this entry does not draw (WORDS and CARD_ONLY), no sentence of
             LIMITS.md, REPRODUCE.md or CHECKS.md outside quotation marks holds a word of WORDS, and no file of the entry holds a word of
             KEPT_OUT outside the members' own words (the whole texts and passages of record/), nor does a path. KEPT_OUT and CARD_ONLY
             are written here in ROT13 so that this file holds none of their words; they are decoded when the test runs.
  pronouns   no drawn string and no sentence of LIMITS.md, outside quotation marks, holds a personal pronoun, except the phrases of
             THEY_OK, whose pronoun stands for data centers or for two positions, not for a person.
  read_from  every table of record/ has a read_from column (pairs.tsv: two) and no empty cell.
Usage: python3 -I -B build/check.py [--repo <the repository's root>] [--plant]   (reads only; exit 0 when every test passes or every plant
is refused)"""
import argparse
import codecs
import collections
import csv
import hashlib
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FOLDER / 'build'))
import make_record  # noqa: E402

WORDS = ['silent', 'silence', 'most', 'all of them', 'hypocrite', 'hypocrites', 'hypocrisy', 'hypocritical', 'flip', 'flipped', 'flip-flop',
         'lie', 'lied', 'lies', 'gift', 'gifts', 'donation', 'donor', 'contribution', 'sum', 'share', 'rate', 'percent', '%', '$', 'p =', 'p value',
         'every one of them']
KEPT_OUT = [codecs.decode(w, 'rot13') for w in ['unjx', 'unjxf', 'unjxvfu', 'pbagenqvpgvba', 'pbagenqvpgvbaf', 'pbagenqvpgbel', 'vapbafvfgrag', 'vapbafvfgrapl', 'fprcgvp', 'fprcgvpf', 'fxrcgvp', 'fxrcgvpf']]
CARD_ONLY = [codecs.decode(w, 'rot13') for w in ['ntnvafg', 'fprcgvpny', 'fprcgvpnyyl', 'fxrcgvpny', 'fxrcgvpnyyl', 'fxrcgvpvfz', 'fprcgvpvfz', 'pbasyvpg', 'pbasyvpgf', 'pbagenqvpg', 'pbagenqvpgf', 'ulcbpevfl']]
PRON = ['he', 'she', 'his', 'her', 'him', 'hers', 'himself', 'herself', 'they', 'them', 'their', 'theirs', 'themselves']
THEY_OK = ['reining them in', 'that they conflict', 'that they do', 'sceptically of them', 'should pay their own grid costs', '7 of them in posts']
MEMBER_COLS = ('left_text', 'right_text', 'left_whole', 'right_whole', 'words_in_the_source')


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s)


def unq(s):
    """the text outside quotation marks (straight double marks, paired in order; an odd count is a fault of its own)"""
    parts = s.split('"')
    return ' '.join(parts[0::2]), len(parts) % 2 == 1


ACT = re.compile(r'(Sponsor|Cosponsor), (.+? Act) \(((?:H\.R\.|S\.) \d+)\), (.+)')


def t_record(rec_text=None):
    try:
        now = make_record.text()
    except AssertionError as x:
        return [f'make_record.py refused: {x}']
    cur = (FOLDER / 'record.tsv').read_text(encoding='utf-8') if rec_text is None else rec_text
    return [] if now == cur else ['record.tsv differs from what make_record.py makes']


def t_strings(els=None, rec=None):
    els = els if els is not None else tsv(FOLDER / 'elements.tsv')
    rec = rec if rec is not None else {r['id']: r['value'] for r in tsv(FOLDER / 'record.tsv')}
    bad = []
    for e in els:
        for i in [x.strip() for x in e['rests_on'].split(';') if x.strip() not in ('', '-')]:
            if i not in rec:
                bad.append(f"{e['element_id']}: no cell {i}")
                continue
            v = rec[i]
            m = ACT.fullmatch(v) if i.endswith('_text') else None
            if m:
                if not all(g in e['text'] for g in m.groups()[1:3]):
                    bad.append(f"{e['element_id']}: act cell {i} not in the string")
            elif v not in e['text']:
                bad.append(f"{e['element_id']}: cell {i} ({v[:40]}) not in the string")
        if e['typed_words'] != '-':
            for w in [x.strip() for x in e['typed_words'].split('|') if x.strip()]:
                if w not in e['text']:
                    bad.append(f"{e['element_id']}: typed words not in the string: {w}")
    return bad


ELL = ' ... '   # the elision inside a passage


def words_of(p):
    """the words of a passage, the elision not counted"""
    return len([w for w in p.split() if w != '...'])


def parts_in_order(whole, passage):
    """None when the passage (or any of its parts, in order) does not stand exactly once in the whole; else the words left out between the
    parts (an empty list for a passage of one part)."""
    parts = passage.split(ELL)
    if any(x == '' or x.strip() != x for x in parts) or '...' in ''.join(parts):
        return None
    pos, gaps = [], []
    for x in parts:
        if whole.count(x) != 1:
            return None
        pos.append(whole.index(x))
    for i in range(1, len(parts)):
        end = pos[i - 1] + len(parts[i - 1])
        if pos[i] <= end:
            return None
        gaps.append(whole[end:pos[i]].strip())
    return gaps


def t_passages(pairs=None):
    pairs = pairs if pairs is not None else tsv(FOLDER / 'record' / 'pairs.tsv')
    bad = []
    for r in pairs:
        for side in ('left', 'right'):
            if r[f'{side}_words'] == '-':
                continue
            p, whole = r[f'{side}_text'], norm(r[f'{side}_whole'].replace('\\n', '\n'))
            if hashlib.sha256(r[f'{side}_whole'].replace('\\n', '\n').encode()).hexdigest() != r[f'{side}_whole_sha256']:
                bad.append(f"{r['member']} {side}: the whole text's sha256 is not its whole_sha256")
            gaps = parts_in_order(whole, p)
            if gaps is None:
                bad.append(f"{r['member']} {side}: the passage (or its parts, in order) does not stand once in its whole text")
            elif (' | '.join(gaps) if gaps else '-') != r[f'{side}_words_left_out']:
                bad.append(f"{r['member']} {side}: the words left out are not the row's words_left_out")
            if words_of(p) > 25 or str(words_of(p)) != r[f'{side}_words']:
                bad.append(f"{r['member']} {side}: {words_of(p)} words")
            parts = p.split(ELL)
            for k, x in enumerate(parts):
                w = x.split()
                if whole.count(' '.join(w[:-1] + [w[-1] + 'x'])) != 0:
                    bad.append(f"{r['member']} {side}: the altered-word control of part {k + 1} was found")
            if len(parts) > 1 and parts_in_order(whole, ELL.join(reversed(parts))) is not None:
                bad.append(f"{r['member']} {side}: the parts in the wrong order were found")
    return bad


def recount(repo):
    """The nine, counted from the published tables by this code: the left side (a chip-export bill family, or HK1's roster FOR) and any of
    the four kinds of the right side. Returns (nine names, the 15 names)."""
    csv.field_size_limit(10**9)

    def rd(rel):
        with open(repo / rel, newline='', encoding='utf-8') as f:
            return list(csv.DictReader(f, delimiter='\t'))
    hk1 = next(p for p in (repo / 'figures').glob('HK1-*') if p.is_dir()).relative_to(repo)
    hk2 = next(p for p in (repo / 'figures').glob('HK2-*') if p.is_dir()).relative_to(repo)
    db1 = next(p for p in (repo / 'figures').glob('DB1-*') if p.is_dir()).relative_to(repo)
    byname = {m['name']: m['bioguide'] for m in rd('data/members/members.tsv')}
    name = {v: k for k, v in byname.items()}
    r59 = {byname[r['member']] for r in rd(f'{hk1}/record/by_member.tsv') if r['chips_class'].startswith('FOR')}
    left = {r['bioguide'] for r in rd(f'{hk1}/record/chip_bills_by_member.tsv')} | r59
    right = {r['member_id'] for r in rd(f'{db1}/record/counted_rows.tsv') if r['class'] == 'pause'}
    pc = rd(f'{hk2}/record/posts_classed.tsv')
    right |= {p['bioguide'] for p in pc if p['class_counted'] == 'P'}
    right |= {p['bioguide'] for p in pc if p['class_counted'] == 'L' and re.search(r'\brein(ing)? in\b', p['deciding_words'], re.I)}
    right |= {byname[o['member']] for o in rd(f'{hk1}/record/outside.tsv') if o['outside_class'].startswith(('FOR A PAUSE', 'FOR PAUSES'))}
    nine = {name[b] for b in left & right}
    fifteen = {name[p['bioguide']] for p in pc if p['bioguide'] in r59 and p['class_counted'] in ('P', 'L', 'S')}
    return nine, fifteen, (hk1, rd)


def t_repo(repo, pairs=None, nine_rows=None):
    if repo is None:
        return None
    repo = Path(repo)
    pairs = pairs if pairs is not None else tsv(FOLDER / 'record' / 'pairs.tsv')
    nine, fifteen, (hk1, rd) = recount(repo)
    posts = {}
    for rel in ('data/posts/posts_all.tsv', 'data/posts/window2/posts_all.tsv'):
        for r in rd(rel):
            if r['is_repost'] == 'no':
                posts[r['status_id']] = r['text']
    quoted = {q['post_id']: q['text_newlines_as_backslash_n'].replace('\\n', '\n') for q in rd(f'{hk1}/record/posts_quoted.tsv')}
    outside = collections.defaultdict(list)
    for o in rd(f'{hk1}/record/outside.tsv'):
        outside[o['member']].append(o['words_in_the_source'])
    bad = []
    for r in pairs:
        for side in ('left', 'right'):
            k, whole = r[f'{side}_kind'], r[f'{side}_whole'].replace('\\n', '\n')
            if k == 'own post on X':
                ok = posts.get(r[f'{side}_status_id']) == whole
            elif k.startswith('own post on X, its text held'):
                ok = quoted.get(r[f'{side}_status_id']) == whole
            elif k.startswith('statement outside'):
                ok = whole in outside.get(r['member'], [])
            else:
                continue
            if not ok:
                bad.append(f"{r['member']} {side}: the whole text is not the repository's")
    mine = {r['member'] for r in (nine_rows if nine_rows is not None else tsv(FOLDER / 'record' / 'the_nine.tsv'))}
    if mine != nine:
        bad.append(f'the nine from the repository differ from record/the_nine.tsv: {sorted(mine ^ nine)}')
    if {r['member'] for r in pairs} != nine:
        bad.append('the rows of the card are not the nine')
    if {r['member'] for r in tsv(FOLDER / 'record' / 'the_15.tsv')} != fifteen:
        bad.append('the 15 from the repository differ from record/the_15.tsv')
    return bad


def t_inputs(repo, rows=None):
    if repo is None:
        return None
    repo = Path(repo)
    rows = rows if rows is not None else tsv(FOLDER / 'record' / 'input_tables.tsv')
    bad = []
    for r in rows:
        hits_ = sorted(repo.glob(r['path']))
        if len(hits_) != 1:
            bad.append(f"{r['path']}: {len(hits_)} files at that path")
            continue
        b = hits_[0].read_bytes()
        if hashlib.sha256(b).hexdigest() != r['sha256'] or str(len(b)) != r['bytes']:
            bad.append(f"{r['path']}: not the sha256 or bytes listed")
    if not rows:
        bad.append('no input table rows')
    return bad


NUMWORD = {'1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten'}


def t_claims(claims=None, rec=None):
    claims = claims if claims is not None else tsv(FOLDER / 'claims.tsv')
    rec = rec if rec is not None else {r['id']: r['value'] for r in tsv(FOLDER / 'record.tsv')}
    bad = []
    for c in claims:
        for i in [x.strip() for x in c['rests_on'].split(';') if x.strip() not in ('', '-')]:
            if i not in rec:
                bad.append(f"claim {c['n']}: no cell {i}")
                continue
            v = rec[i]
            pats = [re.escape(v)] + ([r'\b' + NUMWORD[v] + r'\b'] if v in NUMWORD else [])
            if not any(re.search(r'(?<![\d])' + p + r'(?![\d])', c['sentence'], re.I) for p in pats):
                bad.append(f"claim {c['n']}: the value of {i} ({v}) does not stand in the sentence")
    return bad


def t_acts(els=None, pairs=None):
    els = els if els is not None else tsv(FOLDER / 'elements.tsv')
    pairs = pairs if pairs is not None else tsv(FOLDER / 'record' / 'pairs.tsv')
    bad = []
    by = {r['card_order']: r for r in pairs}
    for e in els:
        m = re.fullmatch(r'r(\d+)\.(left|right)', e['element_id'])
        if not m:
            continue
        r, side = by[m.group(1)], m.group(2)
        if not r[f'{side}_kind'].startswith('act'):
            continue
        if any(q in e['text'] for q in '"“”'):
            bad.append(f"{e['element_id']}: an act inside quotation marks")
        g = ACT.fullmatch(r[f'{side}_text'])
        whole = r[f'{side}_whole']
        if not g:
            bad.append(f"{e['element_id']}: the act is not in the record's form")
        elif side == 'left' and f'{g.group(2)} ({g.group(3)}, {g.group(1).lower()}, ' not in whole:
            bad.append(f"{e['element_id']}: the act does not stand in the member's row of chip-export acts")
        elif side == 'right' and not (whole.startswith(f'{g.group(3)}, {g.group(2)},') and 'IMPOSES A PAUSE' in whole):
            bad.append(f"{e['element_id']}: the pause bill does not stand in the member's row")
    return bad


def hits(text, words):
    out = []
    for w in words:
        pat = re.escape(w) if not w[0].isalpha() else r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])'
        if re.search(pat, text, re.I):
            out.append(w)
    return out


def entry_texts():
    """Every text file of the entry but this script (which holds the lists), the members' own words of the record's tables blanked."""
    out = {}
    for p in sorted(FOLDER.rglob('*')):
        if not p.is_file() or p.suffix in ('.png', '.otf') or p.name == 'figure.html' or p == Path(__file__).resolve():
            continue
        t = p.read_text(encoding='utf-8')
        if p.suffix == '.tsv' and p.parent.name == 'record':
            rows = t.rstrip('\n').split('\n')
            h = rows[0].split('\t')
            keep = [i for i, c in enumerate(h) if c not in MEMBER_COLS]
            t = '\n'.join('\t'.join(ln.split('\t')[i] for i in keep) for ln in rows)
        out[str(p.relative_to(FOLDER))] = t
    return out


def t_words(els=None, docs=None, files=None):
    els = els if els is not None else tsv(FOLDER / 'elements.tsv')
    bad = []
    for e in els:
        if e['drawn'] == 'no':
            continue
        outside, ok = unq(e['text'])
        if not ok:
            bad.append(f"{e['element_id']}: an odd count of quotation marks")
        for w in hits(outside, WORDS + CARD_ONLY + KEPT_OUT):
            bad.append(f"{e['element_id']}: the word {w!r}")
    docs = docs if docs is not None else {n: (FOLDER / n).read_text(encoding='utf-8') for n in ('LIMITS.md', 'REPRODUCE.md', 'CHECKS.md') if (FOLDER / n).exists()}
    for n, t in docs.items():
        for k, line in enumerate(t.split('\n'), 1):
            line = re.sub(r'`[^`]*`', ' ', line)
            for w in hits(unq(line)[0], WORDS):
                if n == 'REPRODUCE.md' and w == '$':
                    continue
                bad.append(f'{n} line {k}: the word {w!r}')
    files = files if files is not None else entry_texts()
    for n, t in files.items():
        for w in hits(t, KEPT_OUT):
            bad.append(f'{n}: a word of KEPT_OUT (item {KEPT_OUT.index(w) + 1})')
    for p in [FOLDER] + list(FOLDER.rglob('*')):
        for w in hits(p.name.replace('-', ' ').replace('_', ' '), KEPT_OUT + ['against']):
            bad.append(f'path {p.name}: the word {w!r}')
    return bad


def pron_hits(text):
    for ok in THEY_OK:
        text = text.replace(ok, ' ')
    return [p for p in PRON if re.search(r'(?<![A-Za-z])' + p + r'(?![A-Za-z])', text, re.I)]


def t_pronouns(els=None, limits=None):
    els = els if els is not None else tsv(FOLDER / 'elements.tsv')
    bad = []
    for e in els:
        for p in pron_hits(unq(e['text'])[0]):
            bad.append(f"{e['element_id']}: the pronoun {p!r}")
    limits = limits if limits is not None else (FOLDER / 'LIMITS.md').read_text(encoding='utf-8')
    for k, line in enumerate(limits.split('\n'), 1):
        for p in pron_hits(unq(re.sub(r'`[^`]*`', ' ', line))[0]):
            bad.append(f'LIMITS.md line {k}: the pronoun {p!r}')
    return bad


def t_read_from(tables=None):
    tables = tables if tables is not None else {p.name: tsv(p) for p in sorted((FOLDER / 'record').glob('*.tsv'))}
    bad = []
    for n, rows in tables.items():
        cols = rows[0].keys() if rows else []
        if not any(c.endswith('read_from') for c in cols):
            bad.append(f'{n}: no read_from column')
        for i, r in enumerate(rows, 2):
            for c, v in r.items():
                if v is None or v.strip() == '':
                    bad.append(f'{n} line {i}: empty cell {c}')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo')
    ap.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    if not a.plant:
        tests = [('record', t_record()), ('strings', t_strings()), ('passages', t_passages()), ('repo', t_repo(a.repo)), ('inputs', t_inputs(a.repo)), ('claims', t_claims()),
                 ('acts', t_acts()), ('words', t_words()), ('pronouns', t_pronouns()), ('read_from', t_read_from())]
        nf = 0
        for name, bad in tests:
            if bad is None:
                print(f'check {name}: not tested (no --repo given)')
                continue
            print(f'check {name}: ' + ('PASS' if not bad else 'FAIL'))
            for b in bad:
                print('  ', b)
            nf += len(bad)
        ran = sum(b is not None for _, b in tests)
        print(f'check: {"PASS" if nf == 0 else "FAIL"} ({ran} tests, {nf} faults)')
        sys.exit(0 if nf == 0 else 1)
    els = tsv(FOLDER / 'elements.tsv')
    pairs = tsv(FOLDER / 'record' / 'pairs.tsv')
    rec = {r['id']: r['value'] for r in tsv(FOLDER / 'record.tsv')}
    res = []
    res.append(('record', t_record((FOLDER / 'record.tsv').read_text(encoding='utf-8').replace('\t124\t', '\t125\t', 1))))
    r2 = dict(rec)
    k = next(i for i in r2 if i.endswith('.right_text'))
    r2[k] = r2[k] + ' planted'
    res.append(('strings', t_strings(els, r2)))
    p2 = [dict(r) for r in pairs]
    p2[0]['right_text'] = p2[0]['right_text'].replace(p2[0]['right_text'].split()[1], 'plantedword', 1)
    res.append(('passages', t_passages(p2)))
    for r0 in [r for r in pairs if ELL in r['left_text'] or ELL in r['right_text']]:
        for side in ('left', 'right'):
            parts = r0[f'{side}_text'].split(ELL)
            if len(parts) < 2:
                continue
            for k in range(len(parts)):
                w = parts[k].split()
                q = list(parts)
                q[k] = ' '.join(w[:-1] + [w[-1] + 'x'])
                p5 = [dict(r) for r in pairs]
                next(r for r in p5 if r['member'] == r0['member'])[f'{side}_text'] = ELL.join(q)
                res.append((f'passages ({r0["member"]} {side}, part {k + 1} with one word altered)', t_passages(p5)))
            p5 = [dict(r) for r in pairs]
            next(r for r in p5 if r['member'] == r0['member'])[f'{side}_text'] = ELL.join(reversed(parts))
            res.append((f'passages ({r0["member"]} {side}, the parts in the wrong order)', t_passages(p5)))
            p5 = [dict(r) for r in pairs]
            next(r for r in p5 if r['member'] == r0['member'])[f'{side}_words_left_out'] = 'planted words'
            res.append((f'passages ({r0["member"]} {side}, the words left out not as recorded)', t_passages(p5)))
    if a.repo:
        p3 = [dict(r) for r in pairs]
        p3[0]['right_whole'] = p3[0]['right_whole'] + ' '
        res.append(('repo (a whole text)', t_repo(a.repo, p3)))
        n3 = tsv(FOLDER / 'record' / 'the_nine.tsv')[1:]
        res.append(('repo (the count of nine)', t_repo(a.repo, None, n3)))
        i3 = tsv(FOLDER / 'record' / 'input_tables.tsv')
        i3[0]['sha256'] = i3[0]['sha256'][::-1]
        res.append(('inputs (a sha256 changed)', t_inputs(a.repo, i3)))
    c2 = tsv(FOLDER / 'claims.tsv')
    k2 = next(c for c in c2 if c['where'].startswith('LIMITS') and re.search(r'\d', c['sentence']))
    k2['sentence'] = re.sub(r'\d+', lambda m: str(int(m.group(0)) + 1000), k2['sentence'])
    k2['sentence'] = re.sub(r'\b(one|two|three|four|five|seven|eight|nine|ten)\b', 'eleven', k2['sentence'], flags=re.I)
    res.append(('claims', t_claims(c2, rec)))
    for side in ('left', 'right'):
        e2 = [dict(e) for e in els]
        for e in e2:
            if re.fullmatch(rf'r\d+\.{side}', e['element_id']) and not e['text'].startswith('"'):
                e['text'] = '"' + e['text'] + '"'
                break
        res.append((f'acts ({side}, quoted)', t_acts(e2, pairs)))
    p4 = [dict(r) for r in pairs]
    r4 = next(r for r in p4 if r['left_kind'].startswith('act'))
    r4['left_text'] = r4['left_text'].replace('Act (', 'Act of 1999 (')
    res.append(('acts (an act not in the row)', t_acts(els, p4)))
    for ln, lst in (('WORDS', WORDS), ('CARD_ONLY', CARD_ONLY), ('KEPT_OUT', KEPT_OUT)):
        for i, w in enumerate(lst, 1):
            e3 = [dict(e) for e in els]
            e3[0]['text'] = e3[0]['text'] + f' {w} x'
            res.append((f'a word on the card ({ln} item {i})', t_words(e3, {}, {})))
    for i, w in enumerate(KEPT_OUT, 1):
        res.append((f'a word in a file of the entry (KEPT_OUT item {i})', t_words(els, {}, {'record/x.tsv': f'a {w} b'})))
    res.append(('a word of WORDS in LIMITS.md', t_words(els, {'LIMITS.md': 'the most members'}, {})))
    e4 = [dict(e) for e in els]
    e4[0]['text'] = e4[0]['text'] + ' her'
    res.append(('pronouns (her)', t_pronouns(e4, '')))
    res.append(('pronouns (their, in LIMITS)', t_pronouns(els, 'members and their pages')))
    t5 = {p.name: tsv(p) for p in sorted((FOLDER / 'record').glob('*.tsv'))}
    first = next(iter(t5))
    t5[first][0][next(iter(t5[first][0]))] = ''
    res.append(('read_from', t_read_from(t5)))
    n = 0
    for name, bad in res:
        print(f'check --plant: {name}: ' + ('refused' if bad else 'NOT REFUSED'))
        n += bool(bad)
    print(f'check --plant: {n} of {len(res)} planted faults refused')
    sys.exit(0 if n == len(res) else 1)


if __name__ == '__main__':
    main()
