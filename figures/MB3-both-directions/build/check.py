"""Compares every name, party letter, state and amount the picture would draw (elements.tsv) with the tables they come from: the
study's data/members/members.tsv and data/money/member_totals.tsv (column anthropic_employee_all). Tests that every dollar amount drawn is
one member's own figure in whole dollars, or $0: no amount is a sum of several members' figures. Then plants faults, each of which must
be refused: a name, a party letter, an amount, and a sum of two members' figures.
Usage: python3 -I -B build/check.py [--repo <the repository's root>]   Reads only. Prints a last line PASS or FAIL.
"""
import argparse
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def whole(v):
    return '$' + f"{int(Decimal(v).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"


def faults(elements, members, totals):
    mem = {r['bioguide']: r for r in tsv(members)}
    fig = {r['bioguide']: r['anthropic_employee_all'] for r in tsv(totals)}
    allowed = {whole(v) for v in fig.values()} | {'$0'}
    bad, n = [], 0
    for e in tsv(elements):
        ids = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        for m in re.finditer(r'\$[0-9][0-9,]*', e['text']):
            if m.group(0) not in allowed:
                bad.append(f"{e['element_id']}: {m.group(0)} is no one member's figure (a sum, or a wrong amount)")
        for i in ids:
            mm = re.fullmatch(r'M\.([A-Z][0-9]{6})\.(name|party|state|fig)', i)
            if not mm:
                continue
            b, what = mm.groups()
            n += 1
            if b not in mem:
                bad.append(f"{e['element_id']}: {b} is not in members.tsv")
                continue
            if what == 'name' and e['text'] != mem[b]['name']:
                bad.append(f"{e['element_id']}: name {e['text']!r} is not {mem[b]['name']!r}")
            if what == 'party' and not e['text'].startswith(mem[b]['party'] + '-'):
                bad.append(f"{e['element_id']}: party letter in {e['text']!r} is not {mem[b]['party']!r}")
            if what == 'state' and not e['text'].endswith('-' + mem[b]['state']):
                bad.append(f"{e['element_id']}: state in {e['text']!r} is not {mem[b]['state']!r}")
            if what == 'fig' and e['text'] != whole(fig.get(b, '0')):
                bad.append(f"{e['element_id']}: amount {e['text']!r} is not {whole(fig.get(b, '0'))}")
    return bad, n


PLANTS = [('a name', '\tBrett Guthrie\t', '\tBrett Guthre\t'), ('a party letter', '\tR-KY\t', '\tD-KY\t'),
          ('an amount', '\t$147,413\t', '\t$147,414\t'), ('a sum of two figures', '\t$102,257\t', '\t$249,670\t')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=str(HERE.parent.parent))
    a = ap.parse_args()
    repo = Path(a.repo)
    el = (HERE / 'elements.tsv').read_text()
    mem = (repo / 'data' / 'members' / 'members.tsv').read_text()
    tot = (repo / 'data' / 'money' / 'member_totals.tsv').read_text()
    bad, n = faults(el, mem, tot)
    print(f'check: {n} names, party letters, states and amounts compared with the tables; {len(bad)} faults')
    for b in bad:
        print('  FAULT', b)
    caught = 0
    for name, old, new in PLANTS:
        if old not in el:
            print(f'  plant {name}: the string to change is not there')
            continue
        pb, _ = faults(el.replace(old, new, 1), mem, tot)
        ok = len(pb) > len(bad)
        caught += ok
        print(f"  planted fault, {name}: {'refused' if ok else 'NOT REFUSED'}")
    good = not bad and caught == len(PLANTS)
    print('PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
