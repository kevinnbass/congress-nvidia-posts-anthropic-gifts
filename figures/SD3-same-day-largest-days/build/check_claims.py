"""Tests claims.tsv against record.tsv: every id a sentence rests on is a row of record.tsv; every amount, share, count and date the
sentence prints, and every number it writes as a word from two to eleven, is printed (or given as value) by one of the rows it rests
on; every quotation in it stands, word for word, in a quotation row it rests on. Then it tests that every sentence stands, word for word,
in a drawn text of elements.tsv (the rows of kind picture; the rows of kind short and long are the claim and the long text). Then planted faults, each of which must be rejected.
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
    E = [r['text'] for r in tsv(elements) if r['drawn'] == 'yes']
    return [f"picture: claim {c['n']} is not drawn word for word" for c in tsv(claims) if c['text'] == 'picture' and not any(c['sentence'] in t for t in E)]


FAULTS = [('a count', 'gift, 149 have', 'gift, 148 have'), ('a count with a comma', '866 member-days', '867 member-days'), ('an amount', 'each gave $3,500', 'each gave $3,600'),
          ('a number word', 'Seven people', 'Six people'), ('an id', 'member_days_all', 'member_days_al')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    claims, record, elements = (F / 'claims.tsv').read_text(), (F / 'record.tsv').read_text(), (F / 'elements.tsv').read_text()
    e, n = test(claims, record)
    pe = picture(claims, record, elements)
    print(f'picture: {len(pe)} faults (every sentence drawn word for word)')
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
    pf = [('the sub-line changed on the picture', 'Of the 866 member-days', 'Of the 867 member-days'),
          ('the real count changed on the picture', 'The real count: 454.', 'The real count: 455.')]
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
