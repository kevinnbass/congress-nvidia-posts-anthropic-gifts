#!/usr/bin/env python3
"""Writes rows.tsv (the 54 seats the figure draws: name, side, party, state, the figure as published, the refund taken off,
the figure drawn, the PAC's and the lobbyists' columns, which are not drawn) and facts.tsv (every number and name of
record.tsv that is not a drawn text, with how it was counted), from a record.tsv alone.
Usage: python3 -I -B build/derive_tables.py [--record FILE] [--outdir DIR]   (defaults: out/record.tsv and out/ in this folder)
Refuses existing output files; removes nothing."""
import csv, sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # this folder
_A = sys.argv[1:]
if len(_A) % 2 or any(a not in ('--record', '--outdir') for a in _A[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --record FILE and --outdir DIR)')
REC = Path(_A[_A.index('--record') + 1]) if '--record' in _A else ROOT / 'out' / 'record.tsv'
OUT = Path(_A[_A.index('--outdir') + 1]) if '--outdir' in _A else ROOT / 'out'
COLS = ['seat_on_the_page', 'side', 'title_as_printed', 'name_as_the_page_prints_it', 'party_state', 'figure_as_published_usd',
        'refund_taken_off_usd', 'figure_drawn_usd', 'published_figure_by_kind_of_committee', 'with_a_gift', 'place_in_the_house', 'anthropic_pac_usd', 'anthropic_lobbyists_usd',
        'read_from_sha256']


def write(name, hdr, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, 'x', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(hdr)
        w.writerows(rows)


def main():
    with open(REC, newline='', encoding='utf-8') as fh:
        R = list(csv.DictReader(fh, delimiter='\t'))
    V = {r['id']: r for r in R}
    out = []
    n = 0
    while f'M{n + 1:02d}.name' in V:
        n += 1
        m = f'M{n:02d}'
        pub, drawn = Decimal(V[f'{m}.usd_published']['value']), Decimal(V[f'{m}.usd']['value'])
        shas = sorted({x for k in ('.name', '.usd', '.by_kind', '.pac', '.lobbyists') for x in V[m + k]['read_from_sha256'].split(';')})
        out.append([n, V[f'{m}.side']['value'], V[f'{m}.title']['value'], V[f'{m}.name']['value'], V[f'{m}.ps']['value'],
                    f'{pub:.2f}', f'{pub - drawn:.2f}', f'{drawn:.2f}', V[f'{m}.by_kind']['value'], V[f'{m}.gift']['value'],
                    V[f'{m}.place']['value'] if f'{m}.place' in V else '', V[f'{m}.pac']['value'], V[f'{m}.lobbyists']['value'], ';'.join(shas)])
    write('rows.tsv', COLS, out)
    facts = [[r['id'], r['value'], '; '.join(x for x in (r['what'], r['source'], r['source_words']) if x), r['read_from_sha256']]
             for r in R if r['kind'] != 'drawn text']
    write('facts.tsv', ['key', 'value', 'how', 'read_from_sha256'], facts)
    print(f'rows.tsv: {len(out)} seat rows; facts.tsv: {len(facts)} facts from {REC.name}')


if __name__ == '__main__':
    main()
