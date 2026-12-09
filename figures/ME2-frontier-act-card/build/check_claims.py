"""Tests claims.tsv against record.tsv: every id a sentence rests on is a row of record.tsv; every amount, share, count and date the
sentence prints, and every number it writes as a word from two to eleven, is printed (or given as value) by one of the rows it rests
on; every quotation in it stands, word for word, in a quotation row it rests on. Then it tests that the picture (elements.tsv) carries
everything the short text names: the bar on the States (Sec. 9(b) whole) with its three areas, the lobbying report's words naming the
bill, the sponsor's place and amount. Then planted faults, each of which must be rejected.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]%|\b(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? [0-9]{1,2}, 20[0-9]{2}|\b[0-9]+\b')
QUOTE = re.compile(r'"([^"]{12,})"')
WORDNUM = re.compile(r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven)\b', re.I)


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def picture(claims, record, elements):
    rec = {r['id']: r for r in tsv(record)}
    E = {r['element_id']: r['text'] for r in tsv(elements) if r['drawn'] == 'yes'}
    e = []
    short = [c for c in tsv(claims) if c['text'] == 'short']
    ids = {i.strip() for c in short for i in c['rests_on'].split(';') if i.strip()}
    need = {'S9.b': ('r1.quote', '"{}"'), 'S9.a1': ('r1.a1', '(1) "{}"'), 'S9.a2': ('r1.a2', '(2) "{}"'), 'S9.a3': ('r1.a3', '(3) "{}"'),
            'L.words': ('r2.quote', '"{}"'), 'OB.all': ('r3.num', '{}'), 'OB.rank_words': ('r3.rank', '{} among House members')}
    for rid, (el, form) in need.items():
        if rid not in ids:
            e.append(f'picture: the short text does not rest on {rid}')
        v = rec[rid]['printed'] if rid in ('OB.all', 'OB.rank_words') else rec[rid]['value']
        if E.get(el) != form.format(v):
            e.append(f'picture: {el} does not carry {rid} as the short text names it')
    return e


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
        pool += ' | ' + ' | '.join(f"${float(rec[i]['value']):,.2f}" for i in ids if re.fullmatch(r'[0-9]+\.[0-9]{2}', rec[i]['value']))
        s = c['sentence']
        for q in QUOTE.findall(s):
            q = q.rstrip('.,')
            if not any(q in rec[i]['value'] for i in ids if rec[i]['kind'] == 'quotation'):
                e.append(f"claim {c['n']}: the quotation {q[:30]!r} is not a quotation row it rests on")
        bare = QUOTE.sub('', s)
        for m in NUM.finditer(bare):
            tok = m.group(0)
            if tok in ('9925', '9', '2025', '2026') or re.fullmatch(r'[0-9]+', tok) and re.search(r'\b' + tok + r'\b', pool):
                continue
            if tok not in pool:
                e.append(f"claim {c['n']}: {tok!r} is not printed by a row it rests on")
        for m in WORDNUM.finditer(bare):
            if not re.search(r'\b' + m.group(0).lower() + r'\b', pool.lower()):
                e.append(f"claim {c['n']}: {m.group(0)!r} is not printed by a row it rests on")
    return e, len(rows)


FAULTS = [('an amount', '$102,257.', '$102,258.'), ('a count', '26-21', '26-22'),
          ('a quotation', 'provisions related to Artificial Intelligence', 'provisions related to AI'), ('a quoted word', 'I am opposed to that bill', 'I am opposed to this bill'),
          ('a number word', 'in three areas', 'in four areas'), ('an id', 'OB.all', 'OB.al')]
PICTURE_FAULTS = [('an area left off the picture', '\t(3) "Frontier ai incident reporting"\t', '\t(3) "Frontier ai incident"\t'),
                  ('the place changed on the picture', '\tsecond among House members\t', '\tthird among House members\t')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    claims, record, elements = (F / 'claims.tsv').read_text(), (F / 'record.tsv').read_text(), (F / 'elements.tsv').read_text()
    e, n = test(claims, record)
    pe = picture(claims, record, elements)
    print(f'picture: {len(pe)} faults (the short text\'s bar on the States, its three areas, the report\'s words, the place and the amount)')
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
    for label, old, new in PICTURE_FAULTS:
        if old not in elements:
            sys.exit(f'planted fault cannot be placed: {label}')
        if picture(claims, record, elements.replace(old, new, 1)):
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    nf = len(FAULTS) + len(PICTURE_FAULTS)
    print(f'planted faults: {caught} of {nf} rejected')
    ok = not e and caught == nf
    print('check_claims:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
