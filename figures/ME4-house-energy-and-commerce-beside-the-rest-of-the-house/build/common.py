"""Shared paths (all inside this folder) and helpers. write_tsv writes the file it is given and refuses one that exists;
nothing else is written and nothing is removed."""
import csv, hashlib
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent   # this folder
OWN = ROOT / 'record'
SEATS = OWN / 'seats.tsv'
MEMBERS = OWN / 'members.tsv'
ALLC = OWN / 'gifts_by_committee.tsv'
CHANGES = OWN / 'chamber_changes.tsv'
GIFTS = OWN / 'frozen_employee_gifts.tsv'
TOTALS = OWN / 'member_totals.tsv'
REFUNDS = OWN / 'take_backs_with_their_filings.tsv'
CODE = 'IF00'


def read_tsv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dollars(v):
    """Half-up to the dollar, the rounding of the input tables."""
    d = Decimal(str(v)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return f'${int(d):,}'


def cents(v):
    d = Decimal(str(v)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return f'${d:,.2f}'


def pct1(num, den):
    return str((Decimal(num) * 100 / Decimal(den)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def pct2(num, den):
    return str((Decimal(num) * 100 / Decimal(den)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def write_tsv(path, header, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(c, '') for c in header] if isinstance(r, dict) else r)


def pct0(num, den):
    return str((Decimal(num) * 100 / Decimal(den)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def usdate(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'
