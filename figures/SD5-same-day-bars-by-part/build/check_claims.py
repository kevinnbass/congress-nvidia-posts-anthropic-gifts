"""Tests claims.tsv against record.tsv: every id a sentence rests on is a row of record.tsv; every amount, share, count and date the
sentence prints, and every number it writes as a word from two to eleven, is printed (or given as value) by one of the rows it rests
on; every quotation in it stands, word for word, in a quotation row it rests on. Then it tests that the picture (elements.tsv) carries
everything the short text names: the gifts, the count dated the same day as another such giver's gift to the same member, the
shuffles, their highest count and their average; and the red bar's ratio, which the long text's first line gives. Then planted
faults, each of which must be rejected.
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
    rec = {r['id']: r for r in tsv(record)}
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
    rec = {r['id']: r for r in tsv(record)}
    E = {r['element_id']: r['text'] for r in tsv(elements) if r['drawn'] == 'yes'}
    e = []
    rows = tsv(claims)
    ids = {i.strip() for c in rows if c['text'] == 'short' for i in c['rests_on'].split(';') if i.strip()}
    first_long = next((c for c in rows if c['text'] == 'long'), None)
    lids = {i.strip() for i in first_long['rests_on'].split(';') if i.strip()} if first_long else set()
    for rid, el, which in (('lines', 'h1', 'short'), ('observed', 'h1', 'short'), ('runs', 'sub', 'short'), ('shuffle_max', 'sub', 'short'),
                           ('shuffle_mean_whole', 'sub', 'short'), ('observed', 'b.lab_real', 'short'),
                           ('shuffle_mean_whole', 'b.lab_real', 'short'), ('bar.main.ratio', 'b.val_real', 'long')):
        if rid not in (ids if which == 'short' else lids):
            e.append(f'picture: the {which} text' + (' (its first line)' if which == 'long' else '') + f' does not rest on {rid}')
        if not re.search(r'(?<![0-9,])' + re.escape(rec[rid]['printed']) + r'(?!,?[0-9])', E.get(el, '')):
            e.append(f'picture: {el} does not carry {rid} ({rec[rid]["printed"]})')
    return e


FAULTS = [('a count', '454 of them are dated', '455 of them are dated'), ('a count with a comma', 'gave 1,317 gifts', 'gave 1,318 gifts'),
          ('the highest', 'The highest count was 286,', 'The highest count was 287,'), ('a number word', 'two of the six', 'three of the six'),
          ('the red bar\'s ratio', 'same day 1.89 times as often', 'same day 1.98 times as often'),
          ('the average', 'the average 240.', 'the average 241.'), ('the rule\'s place', 'The dashed line at 1 is', 'The dashed line at 2 is'),
          ('a share in words', 'About a third', 'About half'), ('an id', '\tshuffle_max\n', '\tshuffle_maxx\n')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    claims, record, elements = (F / 'claims.tsv').read_text(), (F / 'record.tsv').read_text(), (F / 'elements.tsv').read_text()
    e, n = test(claims, record)
    pe = picture(claims, record, elements)
    print(f'picture: {len(pe)} faults (the gifts, the count, the shuffles, their highest and their average, as the short text names them; the red bar\'s ratio, as the long text\'s first line gives it)')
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
          ('the count changed on the picture', '\tTHE REAL CALENDAR: 454 of the', '\tTHE REAL CALENDAR: 455 of the'),
          ('the ratio changed on the picture', 'b.val_real\tvalue of the red bar\t130\tyes\t1.89\t', 'b.val_real\tvalue of the red bar\t130\tyes\t1.98\t'),
          ('the average changed on the picture', 'the highest count was 286, the average 240', 'the highest count was 286, the average 241')]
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
