"""Writes record.tsv: every cell the picture, LIMITS.md and the two texts print, one row each (id, kind, value, printed, what, source).
Its rows are (1) the rows of the same-day figure's record (figures/SD1-same-day-shuffle/record.tsv, read beside this folder; its sha256
must be the one sources.tsv gives it, row D1), each with its line there named, and with the word "expected" of that record's ids and
descriptions written as "even_spread" and "spread evenly" (the cells and their printing unchanged); (2) one row a cell of record/bars.tsv (bar.<bar>.<column>) and of record/cells.tsv (cell.<id>), made by
build/bars.py; (3) a few cells made here from those: the rule's place on the axis, the lowest and highest single shuffle of every line
as times their average, and the sum of the three kinds' lines.
Usage: python3 -I -B build/make_record.py [--folder <this folder>]   Refuses a record.tsv that exists and a record of the same-day figure
with another sha256; removes nothing.
"""
import argparse
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def even(s):
    return s.replace('the expected count of', 'the count, spread evenly, of').replace('expected from', 'spread evenly over').replace('expected', 'even_spread')


def printed(col, v):
    if col != 'seed' and v.isdigit():
        return f'{int(v):,}'
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE.parent))
    F = Path(ap.parse_args().folder)
    out = F / 'record.tsv'
    if out.exists():
        sys.exit(f'refused: {out} exists')
    rows = []
    SD1 = F.parent / 'SD1-same-day-shuffle' / 'record.tsv'
    d1 = [r for r in tsv(F / 'sources.tsv') if r['source_id'] == 'D1'][0]
    if hashlib.sha256(SD1.read_bytes()).hexdigest() != d1['sha256']:
        sys.exit(f'refused: {SD1} does not have the sha256 sources.tsv gives it (row D1)')
    for n, r in enumerate(tsv(SD1), 2):
        rows.append((even(r['id']), r['kind'], r['value'], r['printed'], even(r['what']), f'figures/SD1-same-day-shuffle/record.tsv, its line {n}'))
    B = {r['bar']: r for r in tsv(F / 'record' / 'bars.tsv')}
    for b, r in B.items():
        for col in ('lines', 'givers', 'count', 'shuffle_mean', 'shuffle_mean_whole', 'shuffle_max', 'runs_at_or_above', 'ratio', 'seed'):
            rows.append((f'bar.{b}.{col}', 'seed' if col == 'seed' else ('ratio' if col == 'ratio' else 'count'), r[col], printed(col, r[col]),
                         f'{col} of the bar: {r["what"]}', 'record/bars.tsv (build/bars.py, from the study\'s table)'))
    for r in tsv(F / 'record' / 'cells.tsv'):
        rows.append((f'cell.{r["id"]}', 'count', r['value'], printed(r['id'], r['value']), r['what'], 'record/cells.tsv (build/bars.py)'))
    S = {r['id']: r['value'] for r in tsv(SD1)}
    mean = float(B['main']['shuffle_mean'])
    lo, hi = int(S['shuffle_min']), int(B['main']['shuffle_max'])
    kinds = sum(int(B[k]['lines']) for k in ('campaign', 'joint', 'leadership'))
    rows += [
        ('rule.at', 'ratio', '1.0', '1', 'the place of the dashed rule on the axis: each bar\'s own shuffles\' average over itself', 'build/build.py'),
        ('bar.main.min_ratio', 'ratio', f'{lo / mean:.2f}', f'{lo / mean:.2f}', 'the lowest single shuffle of every line over their average',
         'shuffle_min (the same-day figure\'s record) over bar.main.shuffle_mean'),
        ('bar.main.max_ratio', 'ratio', f'{hi / mean:.2f}', f'{hi / mean:.2f}', 'the highest single shuffle of every line over their average',
         'bar.main.shuffle_max over bar.main.shuffle_mean'),
        ('bar.kinds.lines_sum', 'count', str(kinds), f'{kinds:,}', 'the lines of the three kinds of committee, added',
         'bar.campaign.lines + bar.joint.lines + bar.leadership.lines'),
    ]
    with open(out, 'x') as f:
        f.write('id\tkind\tvalue\tprinted\twhat\tsource\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print(f'make_record: {len(rows)} record rows')


if __name__ == '__main__':
    main()
