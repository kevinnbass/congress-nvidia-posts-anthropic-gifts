"""Tests claims.tsv against record.tsv: every id a sentence rests on is a row of record.tsv; every amount, share and count the sentence
prints, every number it writes as a word from two to eleven, and every place it writes as a word from first to tenth, is printed (or
given as value) by one of the rows it rests on. Then it tests that each number of a sentence of the picture appears in some string of
elements.tsv, and that each sentence of LIMITS.md stands there word for word. A count said of "other clients" may not rest only on a count of clients in all, nor a count "in all" only on a count of
other clients. Then planted faults, each of which must be refused.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]%|\b[0-9]+\b')
WORDNUM = re.compile(r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven)\b', re.I)
ORD = dict(first=1, second=2, third=3, fourth=4, fifth=5, sixth=6, seventh=7, eighth=8, ninth=9, tenth=10)
ORDRE = re.compile(r'\b(' + '|'.join(ORD) + r')\b', re.I)
FREE = {'119'}


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def test(claims, record, elements, limits):
    rec = {r['id']: r for r in tsv(record)}
    drawn = ' | '.join(r['text'] for r in tsv(elements) if r['drawn'] == 'yes')
    e = []
    rows = tsv(claims)
    for c in rows:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        miss = [i for i in ids if i not in rec]
        if miss:
            e.append(f"claim {c['n']}: rests on {miss}, not in record.tsv")
            continue
        pool = ' | '.join(rec[i]['printed'] + ' | ' + rec[i]['value'] for i in ids)
        if c['text'] == 'LIMITS.md' and c['sentence'] not in limits:
            e.append(f"claim {c['n']}: not word for word in LIMITS.md")
        low = c['sentence'].lower()
        for m in NUM.finditer(c['sentence']):
            tok = m.group(0)
            if tok in FREE:
                continue
            pat = r'(?<![0-9.,$])' + re.escape(tok) + r'(?![0-9,])'
            if not re.search(pat, pool):
                e.append(f"claim {c['n']}: {tok!r} is not printed by a row it rests on")
            if c['text'] == 'picture' and not re.search(pat, drawn):
                e.append(f"claim {c['n']}: {tok!r} is not drawn on the picture")
            by = [i for i in ids if re.search(pat, rec[i]['printed'] + ' | ' + rec[i]['value'])]
            if by and 'other clients' in low and all(' in all ' in ' ' + rec[i]['what'] + ' ' for i in by):
                e.append(f"claim {c['n']}: {tok!r} other clients rests only on a count of clients in all")
            if by and ' in all' in low and all(rec[i]['what'].startswith('other clients') for i in by):
                e.append(f"claim {c['n']}: {tok!r} in all rests only on a count of other clients")
        for m in ORDRE.finditer(c['sentence']):
            if 'quarter' in c['sentence'][m.end():m.end() + 9]:
                continue  # "first quarter of 2025" names a quarter, not a place
            n = str(ORD[m.group(0).lower()])
            if not any(rec[i]['what'].startswith('place') and rec[i]['value'] == n for i in ids):
                e.append(f"claim {c['n']}: {m.group(0)!r} rests on no place row with the value {n}")
        for m in WORDNUM.finditer(c['sentence']):
            if not re.search(r'\b' + m.group(0).lower() + r'\b', pool.lower()):
                e.append(f"claim {c['n']}: {m.group(0)!r} is not printed by a row it rests on")
    return e, len(rows)


FAULTS = [('a count', '3 in the House', '2 in the House', False), ('a share', '(34.6%)', '(35.6%)', False), ('a number word', 'ten members', 'nine members', False),
          ('an id', 'D1.House.sponsor', 'D1.House.sponsr', False), ('an amount', '$147,413', '$147,414', False),
          ('a place', 'first among House members', 'third among House members', False),
          ('the class of AI-titled bills', 'the 290 bills', 'the 292 bills', False),
          ('"26 other clients" on the picture', '25 name the FRONTIER Act', '26 other clients name the FRONTIER Act', False),
          ('"26 other clients" in LIMITS.md, resting on the count of all', "26 clients in all, Anthropic's among them", "26 other clients, Anthropic's among them", True)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    f = Path(ap.parse_args().folder)
    cl, rc, el, li = (f / 'claims.tsv').read_text(), (f / 'record.tsv').read_text(), (f / 'elements.tsv').read_text(), (f / 'LIMITS.md').read_text()
    e, n = test(cl, rc, el, li)
    print(f'claims: {n} sentences tested against record.tsv and elements.tsv; {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    caught = 0
    for name, old, new, also_limits in FAULTS:
        if old not in cl:
            print(f'  plant {name}: the words to change are not in claims.tsv')
            continue
        pe, _ = test(cl.replace(old, new, 1), rc, el, li.replace(old, new, 1) if also_limits else li)
        ok = len(pe) > len(e)
        caught += ok
        print(f"  planted fault, {name}: {'refused' if ok else 'NOT REFUSED'}")
    good = not e and caught == len(FAULTS)
    print('PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
