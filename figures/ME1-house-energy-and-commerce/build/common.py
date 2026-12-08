"""Shared paths (all inside this folder) and helpers, read by build/make_record.py. write_tsv writes the file it is given and refuses one
that exists; nothing else is written and nothing is removed."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent   # this folder
OWN = ROOT / 'record'
TABLE = OWN / 'IF00_house-energy-and-commerce.tsv'
SUMMARY = OWN / 'summary.tsv'
LARGEST = OWN / 'largest_figures.tsv'
ALLC = OWN / 'gifts_by_committee.tsv'
CHAMBERS = OWN / 'chambers.tsv'
CODE = 'IF00'


def read_tsv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def dollars(v):
    """Half-up to the dollar, the rounding of the input tables."""
    d = Decimal(str(v)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return f'${int(d):,}'


def pct1(num, den):
    return str((Decimal(num) * 100 / Decimal(den)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def write_tsv(path, header, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(c, '') for c in header] if isinstance(r, dict) else r)
