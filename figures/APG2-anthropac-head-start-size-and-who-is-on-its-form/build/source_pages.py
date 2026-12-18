"""Read the two government filing pages from their original lines in pages.tsv."""
import hashlib
from pathlib import Path


def read_pages():
    folder = Path(__file__).resolve().parents[1] / 'record/originals'
    wanted = {}
    for line in (folder / 'originals.tsv').read_text(encoding='utf-8').splitlines()[1:]:
        name, url, day, digest, what = line.split('\t')
        if name.endswith('.html'):
            wanted[name] = digest
    parts = {name: [] for name in wanted}
    table = (folder / 'pages.tsv').read_bytes()
    for entry in table.split(b'\n')[1:-1]:
        filename, row, col, markup = entry.split(b'\t')
        lines = parts[filename.decode('ascii')]
        if int(col) == 1:
            lines.append([])
        if int(row) != len(lines) or int(col) != len(lines[-1]) + 1:
            raise ValueError('missing or misplaced filing line')
        lines[-1].append(markup)
    pages = {}
    for name, lines in parts.items():
        data = b''.join(b'\t'.join(line) + b'\n' for line in lines)
        if hashlib.sha256(data).hexdigest() != wanted[name]:
            raise ValueError('filing page differs from the saved copy: ' + name)
        pages[name] = data
    return pages
