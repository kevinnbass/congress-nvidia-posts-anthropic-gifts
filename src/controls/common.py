"""Read and write portable control tables."""
import csv
from pathlib import Path

csv.field_size_limit(64 << 20)


def tsv(path):
    with Path(path).open(encoding='utf-8', newline='') as stream:
        yield from csv.DictReader(stream, delimiter='\t')


def write(path, rows, fields=None):
    rows = list(rows)
    path = Path(path)
    tmp = path.with_name(path.name + '.pending')
    with tmp.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fields or list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)
