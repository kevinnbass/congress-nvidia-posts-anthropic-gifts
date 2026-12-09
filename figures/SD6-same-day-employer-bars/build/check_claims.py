"""Tests claims.tsv against record.tsv: every id a sentence rests on is a row of record.tsv or one of three values this script derives
from it (derived.first_day, the first day counted; derived.red_bars, the bars drawn red; derived.others_of_anthropic, the employers
less one; derived.big_floor, the floor of the cut of $1,000 or more); every number the sentence prints, and every number it writes as a word, is printed by one of the rows it rests on (as
written, with its thousands comma, rounded to one or two places, or for a ratio to the whole number, "about 2", "twice"). Then it tests
that the picture (elements.tsv) carries what the short text says: the head's 19 others between 0.5 and 1.3, the two red ratios, the
first day in words in the sub-head. With --texts <folder of claim.txt and long_post.txt> it also tests that each sentence stands in
its text word for word, and that every sentence of the two texts that prints a number or a number word is a row of claims.tsv.
Then planted faults, each of which must be rejected.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>] [--texts <folder>]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DATEW = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}')
NUM = re.compile(r'\b[0-9]{1,3}(?:,[0-9]{3})+\b|\b[0-9]+\.[0-9]+\b|\b[0-9]+\b')
WORDNUM = re.compile(r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twice|thrice|thousand|half|third|double)\b', re.I)
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
WORDS = {2: ('two', 'twice', 'double'), 1000: ('thousand',)}


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def q(x, pl):
    return str(Decimal(str(x)).quantize(Decimal(pl), rounding=ROUND_HALF_UP))


def forms(rid, v):
    out = {v}
    if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', v):
        y, m, d = v.split('-')
        out |= {y, f'{MONTHS[int(m) - 1]} {int(d)}, {y}'}
    elif re.fullmatch(r'[0-9]+', v):
        out.add(f'{int(v):,}')
        out |= set(WORDS.get(int(v), ()))
    elif re.fullmatch(r'[0-9]+\.[0-9]+', v):
        out |= {q(v, '0.1'), q(v, '0.01')}
        if rid.endswith('.ratio'):
            whole = int(q(v, '1'))
            out.add(str(whole))
            out |= set(WORDS.get(whole, ()))
    return out


def record_of(F):
    rec = {r['id']: r['value'] for r in tsv((F / 'record.tsv').read_text())}
    bars = tsv((F / 'record' / 'bars.tsv').read_text())
    rec['derived.first_day'] = '2025-01-01'
    rec['derived.red_bars'] = str(sum(1 for b in bars if b['red'] == 'yes'))
    rec['derived.others_of_anthropic'] = str(int(rec['n_emp']) - 1)
    rec['derived.big_floor'] = '1000'
    return rec


def test(claims, rec):
    e = []
    rows = tsv(claims)
    for c in rows:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        miss = [i for i in ids if i not in rec]
        if miss:
            e.append(f"claim {c['n']}: rests on {miss}, not in record.tsv")
            continue
        pool = set().union(*(forms(i, rec[i]) for i in ids))
        s = c['sentence']
        for m in DATEW.findall(s):
            if m not in pool:
                e.append(f"claim {c['n']}: the date {m!r} is not printed by a row it rests on")
        bare = DATEW.sub('', s)
        for m in NUM.finditer(bare):
            if m.group(0) not in pool:
                e.append(f"claim {c['n']}: {m.group(0)!r} is not printed by a row it rests on")
        for m in WORDNUM.finditer(bare):
            if m.group(0).lower() not in pool:
                e.append(f"claim {c['n']}: {m.group(0)!r} is not printed by a row it rests on")
    return e, len(rows)


def picture(rec, elements):
    E = {r['element_id']: r['text'] for r in tsv(elements) if r['drawn'] == 'yes'}
    e = []
    head = E.get('h1', '')
    want = f"The other {rec['n_other']} employers stand between {rec['other_lo']} and {rec['other_hi']}."
    if want not in head:
        e.append(f'picture: the head does not say {want!r}')
    for co in ('openai', 'anthropic'):
        if E.get(f'all.{co}.val') != rec[f'all.{co}.ratio']:
            e.append(f'picture: the red ratio of {co} is not {rec[f"all.{co}.ratio"]}')
    if not E.get('sub', '').startswith('Every gift dated Jan. 1, 2025 or later.'):
        e.append('picture: the sub-head does not open with its basis, every gift dated Jan. 1, 2025 or later')
    return e


def texts_test(claims, texts):
    e = []
    rows = tsv(claims)
    for name, kind in (('claim.txt', 'short'), ('long_post.txt', 'long')):
        t = ' '.join(texts[name].split())
        mine = [c['sentence'] for c in rows if c['text'] == kind]
        for s in mine:
            if s not in t:
                e.append(f'{name}: the sentence {s[:40]!r} of claims.tsv is not in the text')
        rest = t
        for s in mine:
            rest = rest.replace(s, ' ')
        for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])', rest):
            if NUM.search(DATEW.sub('', s)) or DATEW.search(s) or WORDNUM.search(s):
                e.append(f'{name}: the sentence {s.strip()[:50]!r} prints a number and is not a row of claims.tsv')
    return e


FAULTS = [('a count of the others', '13 of the other 20', '14 of the other 20'), ('the others\' highest', 'between 0.5 and 1.3.', 'between 0.5 and 1.4.'),
          ('the first day', 'Counting every gift dated Jan. 1, 2025', 'Counting every gift dated Jan. 1, 2024'),
          ('a number word', 'about twice as often', 'about three times as often'), ('the gifts of OpenAI', 'rests on 19 gifts', 'rests on 18 gifts'),
          ('the runs', '1,000 shuffles of the days', '1,001 shuffles of the days'), ('an id', '\tall.openai.same_day\n', '\tall.openai.same_dayy\n')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--texts')
    a = ap.parse_args()
    F = Path(a.folder)
    claims, elements = (F / 'claims.tsv').read_text(), (F / 'elements.tsv').read_text()
    rec = record_of(F)
    e, n = test(claims, rec)
    pe = picture(rec, elements)
    print(f'picture: {len(pe)} faults (the head\'s others and their range, the two red ratios, the sub-head\'s basis)')
    e += pe
    if a.texts:
        texts = {n: (Path(a.texts) / n).read_text() for n in ('claim.txt', 'long_post.txt')}
        te = texts_test(claims, texts)
        print(f'texts: {len(te)} faults (each sentence in its text; every sentence with a number a row of claims.tsv)')
        e += te
    print(f'claims: {n} sentences, {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    caught = 0
    for label, old, new in FAULTS:
        if old not in claims:
            sys.exit(f'planted fault cannot be placed: {label}')
        if test(claims.replace(old, new, 1), rec)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    pf = [('the head\'s highest changed', 'stand between 0.5 and 1.3.', 'stand between 0.5 and 1.2.'),
          ('a red ratio changed', '\t1.97\t', '\t1.96\t'),
          ('the sub-head\'s basis taken off', 'yes\tEvery gift dated Jan. 1, 2025 or later. ', 'yes\t')]
    for label, old, new in pf:
        if old not in elements:
            sys.exit(f'planted fault cannot be placed: {label}')
        if picture(rec, elements.replace(old, new, 1)):
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    nf = len(FAULTS) + len(pf)
    if a.texts:
        planted = dict(texts, **{'long_post.txt': texts['long_post.txt'].replace('Look at the picture.', 'Look at the picture. Three of them sit at 1.2.', 1)})
        nf += 1
        if planted['long_post.txt'] != texts['long_post.txt'] and texts_test(claims, planted):
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT: a sentence with numbers added to the long text')
    print(f'planted faults: {caught} of {nf} rejected')
    ok = not e and caught == nf
    print('check_claims:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
