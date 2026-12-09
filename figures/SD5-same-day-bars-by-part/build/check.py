"""A second route for the bars of this folder, and tests of its record and texts.
1. Each bar of record/bars.tsv (build/bars.py) against the same count in the same-day figure's published record
   (figures/SD1-same-day-shuffle/record.tsv beside this folder, made there by its own build/count.py run, by kind and without some
   lines): lines, count, the shuffles' average and highest, ratio.
2. record.tsv: its rows from the same-day figure carry, line for line, that record's cells and their printing; its bar and cell rows
   equal record/bars.tsv and record/cells.tsv; that record has the sha256 sources.tsv gives it (row D1).
3. Every number and date in LIMITS.md and elements.tsv is printed by a row of record.tsv, or is one of the few named in ALLOWED with
   its reason.
4. Planted faults, each of which must be rejected.
Usage: python3 -I -B build/check.py [--folder <this folder>]   Reads only; prints a last line PASS or FAIL.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?%?')
ALLOWED = {  # numbers LIMITS.md and elements.tsv print that are not counts, each with its reason (every other number is a row of record.tsv)
    '2025': 'a calendar year', '2026': 'a calendar year', '48': 'the name of a 48-hour notice',
    'Nov. 26, 2026': 'the study\'s members (METHODS.md)', '30': 'Sept. 30, the last day of the third calendar quarter', '256': 'in the name sha256',
}
ISO = re.compile(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}')
DATE = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}')
SAME = {'main': '', 'campaign': 'kind.campaign_committee.', 'joint': 'kind.joint_fundraising_committee.', 'leadership': 'kind.leadership_PAC.',
        'no_shares': 'without_shares_conduits_notices.', 'no_big6': 'without_days_of_5plus.', 'large': 'large.'}
COLS = {'lines': 'lines', 'count': 'observed', 'shuffle_mean': 'shuffle_mean', 'shuffle_max': 'shuffle_max', 'ratio': 'ratio'}


def tsv_text(t):
    lines = t.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def bar_faults(bars_text, sd1_text):
    S = {r['id']: r['value'] for r in tsv_text(sd1_text)}
    e, n = [], 0
    for r in tsv_text(bars_text):
        for col, sid in COLS.items():
            key = SAME[r['bar']] + sid
            if key not in S:
                continue      # the same-day figure keeps no highest or ratio for the lines of $1,000 or more
            n += 1
            if S[key] != r[col]:
                e.append(f'bar {r["bar"]} {col}: {r[col]} here, {S[key]} in the same-day figure\'s record')
    return e, n


def record_faults(F, rec_text, sd1_text):
    rows = tsv_text(rec_text)
    rec = {r['id']: r for r in rows}
    e = []
    for n, r in enumerate(tsv_text(sd1_text), 2):
        m = [x for x in rows if x['source'] == f'figures/SD1-same-day-shuffle/record.tsv, its line {n}']
        if len(m) != 1 or m[0]['value'] != r['value'] or m[0]['printed'] != r['printed'] or m[0]['kind'] != r['kind']:
            e.append(f'record.tsv: the row of the same-day figure\'s line {n} ({r["id"]}) differs from it')
    for r in tsv_text((F / 'record' / 'bars.tsv').read_text()):
        for col in ('lines', 'givers', 'count', 'shuffle_mean', 'shuffle_mean_whole', 'shuffle_max', 'runs_at_or_above', 'ratio', 'seed'):
            if rec.get(f'bar.{r["bar"]}.{col}', {}).get('value') != r[col]:
                e.append(f'record.tsv: bar.{r["bar"]}.{col} differs from record/bars.tsv')
    for r in tsv_text((F / 'record' / 'cells.tsv').read_text()):
        if rec.get(f'cell.{r["id"]}', {}).get('value') != r['value']:
            e.append(f'record.tsv: cell.{r["id"]} differs from record/cells.tsv')
    d1 = [r for r in tsv_text((F / 'sources.tsv').read_text()) if r['source_id'] == 'D1']
    if not d1 or hashlib.sha256(sd1_text.encode()).hexdigest() != d1[0]['sha256']:
        e.append('the same-day figure\'s record does not have the sha256 sources.tsv gives it')
    return e


def number_faults(text, printed, where):
    e = []
    t = DATE.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' BADDATE[{m.group(0)}] ', text)
    e += [f'{where}: the date {m} is not a row of record.tsv' for m in re.findall(r'BADDATE\[([^]]+)\]', t)]
    t = re.sub(r'BADDATE\[[^]]+\]', '', t)
    t = ISO.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' {m.group(0)} ', t)
    e += [f'{where}: the date {m} is not a row of record.tsv' for m in ISO.findall(t)]
    t = ISO.sub('', t)
    for m in NUM.finditer(t):
        tok = m.group(0).rstrip('.,')
        if tok in printed or tok.rstrip('%') in printed or tok in ALLOWED:
            continue
        e.append(f'{where}: {tok!r} is not printed by a row of record.tsv')
    return e


def text_faults(rec_text, limits_text, elements_text):
    printed = set()
    for r in tsv_text(rec_text):
        printed |= {r['printed'], r['value']}
    drawn = '\n'.join(r['text'] for r in tsv_text(elements_text))
    return number_faults(limits_text, printed, 'LIMITS.md') + number_faults(drawn, printed, 'elements.tsv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE))
    F = Path(ap.parse_args().folder)
    bars, sd1, rec = (F / 'record' / 'bars.tsv').read_text(), (F.parent / 'SD1-same-day-shuffle' / 'record.tsv').read_text(), (F / 'record.tsv').read_text()
    lim, els = (F / 'LIMITS.md').read_text(), (F / 'elements.tsv').read_text()
    e1, n = bar_faults(bars, sd1)
    e2 = record_faults(F, rec, sd1)
    e3 = text_faults(rec, lim, els)
    e = e1 + e2 + e3
    print(f'check: {n} cells of the bars against the same-day figure\'s record, the rows of record.tsv, the numbers of LIMITS.md and '
          f'elements.tsv: {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    plants = [
        ('a bar\'s ratio changed', lambda: bar_faults(bars.replace('\t2.55\t', '\t2.56\t', 1), sd1)[0]),
        ('a cell of the same-day figure\'s record changed', lambda: record_faults(F, rec, sd1.replace('\t1.89\t1.89\t', '\t1.90\t1.90\t', 1))),
        ('a number of LIMITS.md changed', lambda: text_faults(rec, lim.replace('255 of 790 lines (92 givers) against an average of 140.5 in 1,000 shuffles (seed 120806; highest 181; 0 of the 1,000 at or above the count): 1.81 times', '255 of 790 lines (92 givers) against an average of 140.5 in 1,000 shuffles (seed 120806; highest 181; 0 of the 1,000 at or above the count): 1.82 times', 1), els)),
        ('a drawn number changed', lambda: text_faults(rec, lim, els.replace('118 of 327', '118 of 328', 1))),
    ]
    caught = 0
    for label, f in plants:
        if f():
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    ok = not e and caught == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
