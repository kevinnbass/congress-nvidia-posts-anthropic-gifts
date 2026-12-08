#!/usr/bin/env python3
"""Writes facts.tsv and rows.tsv from record.tsv and the seat table in record/.

rows.tsv: the seat table's rows as the figure draws them (seat, side, title, name as the page prints it, the study's name,
party, state, in the count, bioguide id, gifts from Anthropic's employees, the part dated 2025 or later, with a gift).
facts.tsv: every row of record.tsv (key, the value as printed, how it was made), then 25 rows computed here from the seat
table (keys beginning `F.`): the three largest figures and their sides, the members with $100,000 or more, the members with $0
and each titled seat; claims.tsv cites seven of them.
Writes into the folder given with --out, whose record.tsv it reads; it refuses a file already there. Removes nothing.
Run from the figure's folder: python3 -I -B build/derive_tables.py --out <folder>
"""
import csv, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

FIG = Path(__file__).resolve().parent.parent
if '--out' not in sys.argv:
    sys.exit('give --out <folder>: the folder to write into (it must exist; files already in it are not overwritten)')
OUT = Path(sys.argv[sys.argv.index('--out') + 1])


def tsv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def wtsv(p, head, rows):
    with open(p, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)


def usd0(v):
    return '$' + f"{int(D(str(v)).quantize(D('1'), rounding=ROUND_HALF_UP)):,}"


def given_first(n):
    sur, _, given = n.partition(', ')
    return f'{given} {sur}'.strip()


def main():
    seat_file = sorted((FIG / 'record').glob('S???_senate-*.tsv'))[0]
    seats = tsv(seat_file)
    cols = ['seat_on_the_page', 'side', 'title_as_printed', 'name_as_the_page_prints_it', 'name_in_the_study', 'party', 'state',
            'in_the_count', 'bioguide', 'gifts_from_anthropic_employees_usd', 'of_it_dated_2025_or_later_usd', 'with_a_gift']
    wtsv(OUT / 'rows.tsv', cols, [[r[c] for c in cols] for r in seats])

    facts = []
    for r in tsv(OUT / 'record.tsv'):
        printed = r['printed'] if r['printed'] not in ('', 'template') else r['value']
        facts.append([r['id'], printed, f"{r['what']}; {r['source']}"])
    g = lambda r: D(r['gifts_from_anthropic_employees_usd'])
    cnt = [r for r in seats if r['in_the_count'] == 'yes']
    tot = sum(g(r) for r in cnt)
    big = sorted(cnt, key=g, reverse=True)
    how = f'computed from {seat_file.name}, the seats in the count'
    for k, r in enumerate(big[:3], 1):
        facts.append([f'F.rank{k}.name', given_first(r['name_as_the_page_prints_it']), f"the member with the {('', 'second-', 'third-')[k - 1]}largest figure; {how}"])
        facts.append([f'F.rank{k}.page_name', r['name_as_the_page_prints_it'], f'the same, as the page prints the name; {how}'])
        facts.append([f'F.rank{k}.usd', usd0(g(r)), f'that figure, rounded half-up to the dollar; {how}'])
        facts.append([f'F.rank{k}.side', r['side'], f"that member's side as the page lists it (the seat table's column side); {how}"])
    six = [r for r in cnt if g(r) >= 100000]
    facts.append(['F.n_100k', str(len(six)), f'members with $100,000 or more (six figures); {how}'])
    for side in ('majority', 'minority'):
        facts.append([f'F.n_100k_{side}', str(sum(1 for r in six if r['side'] == side)), f'members with $100,000 or more on the {side} side; {how}'])
    facts.append(['F.names_100k', '; '.join(r['name_as_the_page_prints_it'] for r in six), f'the members with $100,000 or more, their names as the page prints them, in seat order; {how}'])
    s6 = sum(g(r) for r in six)
    facts.append(['F.usd_100k', usd0(s6), f'their figures together; {how}'])
    facts.append(['F.pct_100k', str((s6 * 100 / tot).quantize(D('0.1'), rounding=ROUND_HALF_UP)) + '%', f'their share of the counted members\' dollars ({usd0(tot)}); {how}'])
    facts.append(['F.n_zero', str(sum(1 for r in cnt if g(r) == 0)), f'members in the count with $0; {how}'])
    for r in seats:
        if r['title_as_printed']:
            facts.append([f"F.title.S{int(r['seat_on_the_page']):02d}", f"{r['title_as_printed']}: {r['name_as_the_page_prints_it']}, {usd0(g(r))}",
                          f'a title as the page prints it, with that seat\'s figure; {seat_file.name}'])
    wtsv(OUT / 'facts.tsv', ['key', 'value', 'how'], facts)
    print(f'rows.tsv: {len(seats)} rows; facts.tsv: {len(facts)} rows')
    return 0


if __name__ == '__main__':
    sys.exit(main())
