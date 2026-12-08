#!/usr/bin/env python3
"""Writes rows.tsv (the seat rows the figure counts, the columns it draws or sums) and facts.tsv (every number and name of
record.tsv that is not a drawn text, with how it was counted) from the seat table in record/ and a record.tsv.
Usage: python3 -I -B build/derive_tables.py [--record FILE] [--outdir DIR]
(defaults: out/record.tsv and out/ in this folder). Refuses existing output files; removes nothing."""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # this folder
_ARGS = [a for a in sys.argv[1:] if a not in ()]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--record', '--outdir') for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --record FILE and --outdir DIR)')
_a = sys.argv[1:]
REC = Path(_a[_a.index('--record') + 1]) if '--record' in _a else ROOT / 'out' / 'record.tsv'
OUT = Path(_a[_a.index('--outdir') + 1]) if '--outdir' in _a else ROOT / 'out'
COLS = ['seat_on_the_page', 'side', 'title_as_printed', 'name_as_the_page_prints_it', 'name_in_the_study', 'party', 'state',
        'bioguide', 'gifts_from_anthropic_employees_usd', 'of_it_dated_2025_or_later_usd', 'with_a_gift']


def read(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def write(name, hdr, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, 'x', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(hdr)
        w.writerows(rows)


def main():
    seats = [p for p in sorted((ROOT / 'record').glob('*.tsv')) if re.match(r'[A-Z]{2}\d\d_', p.name)]
    assert len(seats) == 1, seats
    T = read(seats[0])
    counted = [[r[c] for c in COLS] for r in T if r['in_the_count'] == 'yes']
    write('rows.tsv', COLS, counted)
    R = read(REC)
    facts = []
    for r in R:
        if r['kind'] == 'drawn text':
            continue
        how = '; '.join(x for x in (r['what'], r['source'], r['source_words']) if x)
        facts.append([r['id'], r['value'], how])
    write('facts.tsv', ['key', 'value', 'how'], facts)
    print(f'rows.tsv: {len(counted)} seat rows from {seats[0].name}; facts.tsv: {len(facts)} facts from {REC.name}')


if __name__ == '__main__':
    main()
