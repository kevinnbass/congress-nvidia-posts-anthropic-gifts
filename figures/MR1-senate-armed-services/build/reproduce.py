#!/usr/bin/env python3
"""Rebuilds the figure from the files of this folder into a NEW folder and compares the results with the copies here, byte for byte.

Runs, in order, with the same interpreter: build/make_record.py (record.tsv from the tables in record/), build/build.py
(figure.png, elements.tsv, render_log.tsv from record.tsv, with the fonts in build/fonts), build/derive_tables.py (facts.tsv,
rows.tsv). Then prints, for each of those six files, its sha256 as rebuilt and whether it equals the copy in this folder.
The last line is `REPRODUCED` when all six are equal, else `DIFFERS: <files>`; exit 0 only on REPRODUCED.
The folder given with --out must not exist yet; nothing is removed or overwritten.
Run from the figure's folder: python3 -I -B build/reproduce.py --out <new folder>
"""
import hashlib, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIG = HERE.parent


def main():
    out = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
    out.mkdir(parents=True, exist_ok=False)
    for script in ('make_record.py', 'build.py', 'derive_tables.py'):
        r = subprocess.run([sys.executable, '-I', '-B', str(HERE / script), '--out', str(out)], cwd=FIG, capture_output=True, text=True)
        print(f'{script}: exit {r.returncode}; ' + r.stdout.strip().split('\n')[-1])
        if r.returncode != 0:
            print(r.stderr[-2000:])
            print('DIFFERS: the build stopped')
            return 1
    bad = []
    for f in ('record.tsv', 'figure.png', 'elements.tsv', 'render_log.tsv', 'facts.tsv', 'rows.tsv'):
        a, b = (FIG / f).read_bytes(), (out / f).read_bytes()
        same = a == b
        bad += [] if same else [f]
        print(f"{'same' if same else 'DIFFERENT'} {f}: rebuilt {hashlib.sha256(b).hexdigest()} ({len(b)} bytes)")
    print('REPRODUCED' if not bad else 'DIFFERS: ' + ', '.join(bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
