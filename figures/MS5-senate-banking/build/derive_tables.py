#!/usr/bin/env python3
"""Writes rows.tsv (the 24 rows of the members' table the figure draws, with the table's cells it draws from) and facts.tsv (every amount, count, total,
label and name of record.tsv, with where it was taken from) from record.tsv and the members' table in record/.

Usage: python3 -I -B build/derive_tables.py --record FILE --outdir DIR      (refuses existing output files)
Prints one line: the rows of each table written."""
import argparse, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument('--record', required=True)
ap.add_argument('--outdir', required=True)
a = ap.parse_args()
out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
lines = (ROOT / 'record' / 'fig_24_senators_anthropic_beside_owners.tsv').read_text(encoding='utf-8').split('\n')
head = lines[0].split('\t')
seats = [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]
with open(a.record, encoding='utf-8', newline='') as fh:
    rec = list(csv.DictReader(fh, delimiter='\t'))
RCOLS = ['row', 'senator', 'party', 'banking_role', 'filings_through', 'anthropic_usd', 'owners_usd']
with open(out / 'rows.tsv', 'x', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(RCOLS)
    for n, r in enumerate(seats, 1):
        w.writerow([f'S{n:02d}'] + [r[c] for c in RCOLS[1:]])
# facts: every row that is not one of the figure's fixed words (its frame wording and the fixed words copied from the notes)
facts = [r for r in rec if 'wording' not in r['kind'] and not r['kind'].startswith('fixed words')]
with open(out / 'facts.tsv', 'x', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['id', 'value', 'kind', 'source_file', 'source_row', 'source_column'])
    for r in facts:
        w.writerow([r['id'], r['value'], r['kind'], r['source_file'], r['source_row'], r['source_column']])
print(f'rows.tsv {len(seats)} rows; facts.tsv {len(facts)} rows')
