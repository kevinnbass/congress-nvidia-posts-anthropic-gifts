#!/usr/bin/env python3
"""Rebuilds this figure from the files of this folder alone and compares the result with the files here.
Usage: python3 -I -B build/reproduce.py --out DIR      (DIR must not exist; nothing is removed or overwritten)
Steps: build/make_record.py -> DIR/record.tsv and DIR/counts.tsv; build/build.py -> DIR/figure.png, DIR/elements.tsv,
DIR/render_log.tsv; build/check.py on this folder (its tests and planted faults; the public posts tables and saved pages are not
given here, so it says what it did not test). Then record.tsv, counts.tsv, elements.tsv, render_log.tsv and figure.png must equal
the files here byte for byte. The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1)."""
import hashlib, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / 'build'
SAME = ['record.tsv', 'counts.tsv', 'elements.tsv', 'render_log.tsv', 'figure.png']


def step(args, log):
    r = subprocess.run([sys.executable, '-I', '-B'] + args, capture_output=True, text=True)
    with open(log, 'x', encoding='utf-8') as fh:
        fh.write(r.stdout + r.stderr)
    last = (r.stdout.strip().splitlines() or [''])[-1]
    print(f'  {Path(args[0]).name}: exit {r.returncode}; {last[:170]}')
    return r.returncode


def main():
    a = sys.argv[1:]
    if len(a) != 2 or a[0] != '--out':
        sys.exit('usage: python3 -I -B build/reproduce.py --out DIR')
    out = Path(a[1]).resolve()
    out.mkdir(parents=True)          # refuses an existing folder
    logs = out / 'logs'
    logs.mkdir()
    print('reproduce: the figure of this folder')
    bad = []
    if step([str(B / 'make_record.py'), '--out', str(out / 'record.tsv'), '--counts', str(out / 'counts.tsv')], logs / 'make_record.txt'):
        bad.append('make_record.py')
    if step([str(B / 'build.py'), '--record', str(out / 'record.tsv'), '--outdir', str(out)], logs / 'build.txt'):
        bad.append('build.py')
    if step([str(B / 'check.py')], logs / 'check.txt'):
        bad.append('check.py')
    for t in SAME:
        p = out / t
        same = p.exists() and p.read_bytes() == (ROOT / t).read_bytes()
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else 'missing'
        print(f'  {t}: {"identical" if same else "DIFFERENT"} (sha256 {h})')
        if not same:
            bad.append(t)
    if bad:
        print('NOT REPRODUCED: ' + ', '.join(bad))
        sys.exit(1)
    print('REPRODUCED')


if __name__ == '__main__':
    main()
