#!/usr/bin/env python3
"""Writes rows.tsv (the 25 Representatives the figure counts, with the columns it draws) and facts.tsv (every count, sum,
name and date of record.tsv, with how it was counted) from record.tsv and the seat table in record/.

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
lines = (ROOT / 'record' / 'hpsci_panel_dec10.tsv').read_text(encoding='utf-8').split('\n')
head = lines[0].split('\t')
seats = [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]
with open(a.record, encoding='utf-8', newline='') as fh:
    rec = list(csv.DictReader(fh, delimiter='\t'))
RCOLS = ['side', 'seat_on_clerk_page', 'member', 'party', 'state', 'title', 'E_employees_usd', 'P_anthropac_usd', 'L_lobbyists_usd', 'bioguide']
counted = [r for r in seats if r['in_study'] == 'yes']
with open(out / 'rows.tsv', 'x', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(RCOLS)
    for r in counted:
        w.writerow([r[c] for c in RCOLS])
facts = [r for r in rec if r['kind'] in ('number', 'name', 'names', 'text', 'date')]
with open(out / 'facts.tsv', 'x', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['id', 'kind', 'value', 'printed', 'what', 'how_counted_or_where_found'])
    for r in facts:
        w.writerow([r['id'], r['kind'], r['value'], r['printed'], r['what'], r['source_words']])
print(f'rows.tsv {len(counted)} rows; facts.tsv {len(facts)} rows')
