"""Tests claims.tsv against record.tsv (an id written SD1:<id> is a row of figures/SD1-same-day-shuffle/record.tsv beside this
folder): every id a sentence rests on is a row of record.tsv; every amount, share, count and date the
sentence prints, and every number it writes as a word from two to eleven, is printed (or given as value) by one of the rows it rests
on; every quotation in it stands, word for word, in a quotation row it rests on. Then it tests that the picture (elements.tsv) carries
everything the short text names: the gifts, the count that share a member and a date, the shuffles, their highest and their average. Then planted faults, each of which must be rejected.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]+%?|\b[0-9]{1,3}(?:,[0-9]{3})+\b|\b[0-9]+\b')
QUOTE = re.compile(r'"([^"]{12,})"')
WORDNUM = re.compile(r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven|thousand|third|half)\b', re.I)


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def test(claims, record):
    rec = record
    e = []
    rows = tsv(claims)
    for c in rows:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        miss = [i for i in ids if i not in rec]
        if miss:
            e.append(f"claim {c['n']}: rests on {miss}, not in record.tsv")
            continue
        pool = ' | '.join(rec[i]['printed'] + ' | ' + rec[i]['value'] for i in ids)
        s = c['sentence']
        for q in QUOTE.findall(s):
            if not any(q.rstrip('.,') in rec[i]['value'] for i in ids if rec[i]['kind'] == 'quotation'):
                e.append(f"claim {c['n']}: the quotation {q[:30]!r} is not a quotation row it rests on")
        bare = QUOTE.sub('', s)
        for m in NUM.finditer(bare):
            tok = m.group(0)
            if not re.search(r'(?<![0-9,.])' + re.escape(tok) + r'(?!,?[0-9])', pool):
                e.append(f"claim {c['n']}: {tok!r} is not printed by a row it rests on")
        for m in WORDNUM.finditer(bare):
            if not re.search(r'\b' + m.group(0).lower() + r'\b', pool.lower()):
                e.append(f"claim {c['n']}: {m.group(0)!r} is not printed by a row it rests on")
    return e, len(rows)


def picture(claims, record, elements):
    rec = record
    E = {r['element_id']: r['text'] for r in tsv(elements) if r['drawn'] == 'yes'}
    e = []
    ids = {i.strip() for c in tsv(claims) if c['text'] == 'short' for i in c['rests_on'].split(';') if i.strip()}
    for rid, el in (('lines', 'h1'), ('main.count', 'h1'), ('runs', 'sub'), ('main.shuffle_max', 'sub'), ('main.count', 'a.lab_real'),
                    ('main.shuffle_mean_whole', 'a.lab_shuffle')):
        if rid not in ids:
            e.append(f'picture: the short text does not rest on {rid}')
        if not re.search(r'(?<![0-9,])' + re.escape(rec[rid]['printed']) + r'(?!,?[0-9])', E.get(el, '')):
            e.append(f'picture: {el} does not carry {rid} ({rec[rid]["printed"]})')
    return e


FAULTS = [('a count', '454 of them are dated', '455 of them are dated'), ('a count with a comma', 'gave 1,317 gifts', 'gave 1,318 gifts'),
          ('the highest', 'The highest count was 286,', 'The highest count was 287,'), ('a number word', 'two of the six', 'three of the six'),
          ('the red bar', 'calendar as filed: 1.89.', 'calendar as filed: 1.98.'), ('a ratio', 'still 1.99 times', 'still 1.90 times'),
          ('the grey bar', 'The grey bar at 1.0 is', 'The grey bar at 1.5 is'),
          ('a share in words', 'About a third', 'About half'), ('an id', '\tmain.shuffle_max\n', '\tmain.shuffle_maxx\n')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    claims, elements = (F / 'claims.tsv').read_text(), (F / 'elements.tsv').read_text()
    record = {r['id']: r for r in tsv((F / 'record.tsv').read_text())}
    o = F.parent / 'SD1-same-day-shuffle' / 'record.tsv'
    if o.exists():
        record |= {'SD1:' + r['id']: r for r in tsv(o.read_text())}
    e, n = test(claims, record)
    pe = picture(claims, record, elements)
    print(f'picture: {len(pe)} faults (the gifts, the count, the shuffles, their highest and their average, as the short text names them)')
    e += pe
    print(f'claims: {n} sentences, {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    caught = 0
    for label, old, new in FAULTS:
        if old not in claims:
            sys.exit(f'planted fault cannot be placed: {label}')
        if test(claims.replace(old, new, 1), record)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    pf = [('the highest changed on the picture', 'the highest count was 286', 'the highest count was 287'),
          ('the average changed on the picture', '\tthe average shuffle: 240\t', '\tthe average shuffle: 241\t'),
          ('the count changed on the picture', '\tTHE REAL CALENDAR: 454\t', '\tTHE REAL CALENDAR: 455\t')]
    for label, old, new in pf:
        if old not in elements:
            sys.exit(f'planted fault cannot be placed: {label}')
        if picture(claims, record, elements.replace(old, new, 1)):
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    nf = len(FAULTS) + len(pf)
    print(f'planted faults: {caught} of {nf} rejected')
    ok = not e and caught == nf
    print('check_claims:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
