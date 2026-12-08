#!/usr/bin/env python3
"""Writes differences_from_the_all_committees_entry.tsv: each of the figure's seven lines beside the line of the all-committees
entry of this repository that stands for it (data/committees/MA1-all-committees/chambers.tsv for the two chambers, its rows read
2026-12-08 (UTC); data/committees/MA1-all-committees/gifts_by_committee.tsv for the four committees, by committee code). The
figure's own values are read from a record.tsv made by build/make_record.py. A cause is given only as the column note of the row
there gives it, word for word. The table is plain tab-separated text, no cell quoted. Neither table has a line for all of Congress; that line says so and adds nothing up.

Usage: python3 -I -B build/differences.py --record FILE --out FILE [--root DIR]      (refuses an --out that exists)
Prints one line: the lines written, how many differ, how many are equal and how many have no line there."""
import argparse
import csv
import sys
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
P_CHAMBERS = 'data/committees/MA1-all-committees/chambers.tsv'
P_COMMITTEES = 'data/committees/MA1-all-committees/gifts_by_committee.tsv'
# the figure's lines in drawn order: key, the name drawn, the table there, and the chamber (a chamber's row) or the code (a committee's)
LINES = [('all', 'All 533 members of Congress', None, None),
         ('senate', 'All senators', 'chamber', 'Senate'),
         ('banking', 'Senate Banking', 'committee', 'SSBK'),
         ('house', 'All House members', 'chamber', 'House'),
         ('intel', 'House Intelligence', 'committee', 'IG00'),
         ('hfa', 'House Foreign Affairs', 'committee', 'FA00'),
         ('ccp', 'House Select Committee on the CCP', 'committee', 'ZS00')]
# the chambers' rows there that count the chambers as their own pages listed them (column basis)
PAGE_BASIS = {'Senate': 'as listed on senate.gov, read 2026-12-08 (UTC)', 'House': 'as the Clerk lists them, read 2026-12-08 (UTC)'}
COHORT_BASIS = "the study's members of Nov. 26, 2026"
HEADER = ['line', 'here_members', 'here_with_any_gift', 'here_with_10000_plus', 'here_dollars',
          'there_file', 'there_row', 'there_members', 'there_with_any_gift', 'there_with_10000_plus', 'there_dollars',
          'status', 'differs_in', 'cause_as_the_note_column_gives_it', 'same_table_row_for_the_members_of_nov_26']


def read(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--record', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--root', default=str(FOLDER.parent.parent))
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'{out} exists; give a new file')
    root = Path(a.root).resolve()
    rec = {r['id']: r['value'] for r in read(a.record)}
    chambers = read(root / P_CHAMBERS)
    committees = {r['code']: r for r in read(root / P_COMMITTEES)}
    rows, count = [], {'differs': 0, 'equal': 0, 'no line there': 0}
    for key, drawn, kind, ref in LINES:
        here = [rec[f'N_{key}'], rec[f'ANY_{key}'], rec[f'K10_{key}'], f'{Decimal(rec[f"USD_{key}"]):.2f}']
        cohort = ''
        if kind is None:
            status, there, where, row, note = 'no line there', ['', '', '', ''], f'{P_CHAMBERS}; {P_COMMITTEES}', 'none: neither table has a line for all of Congress', ''
        else:
            if kind == 'chamber':
                hit = [r for r in chambers if r['chamber'] == ref and r['basis'] == PAGE_BASIS[ref]]
                coh = [r for r in chambers if r['chamber'] == ref and r['basis'] == COHORT_BASIS]
                if len(hit) != 1 or len(coh) != 1:
                    sys.exit(f'{P_CHAMBERS}: not one row of {ref} for each basis')
                r = hit[0]
                there, where, row = [r['members'], r['with_any_gift'], r['with_10000_plus'], r['dollars']], P_CHAMBERS, f'chamber {ref}, basis: {r["basis"]}'
                c = coh[0]
                cohort = 'equal' if [c['members'], c['with_any_gift'], c['with_10000_plus'], c['dollars']] == here else 'differs'
                cohort = f'chamber {ref}, basis: {COHORT_BASIS}: {cohort}'
            else:
                if ref not in committees or committees[ref]['chamber'] != ('Senate' if key == 'banking' else 'House'):
                    sys.exit(f'{P_COMMITTEES}: no row {ref} of its chamber')
                r = committees[ref]
                there, where = [r['members_counted'], r['with_any_gift'], r['with_10000_plus'], r['dollars']], P_COMMITTEES
                row = f'code {ref}, {r["chamber"]}, {r["committee_as_printed"]}'
            names = ['members', 'with_any_gift', 'with_10000_plus', 'dollars']
            diff = [n for n, h, t in zip(names, here, there) if (Decimal(h) != Decimal(t))]
            status = 'differs' if diff else 'equal'
            note = r['note'] if diff else ''
        count[status] += 1
        rows.append([drawn] + here + [where, row] + there +
                    [status, ', '.join(diff) if kind and diff else '', note, cohort])
    with open(out, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE)
        w.writerow(HEADER)
        w.writerows(rows)
    print(f'differences: lines {len(rows)}; differ {count["differs"]}; equal {count["equal"]}; no line there {count["no line there"]}')


if __name__ == '__main__':
    main()
