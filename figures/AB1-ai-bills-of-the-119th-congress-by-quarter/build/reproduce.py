"""Makes the counted tables and the page again in a new folder and compares them with this folder's, byte for byte: record/months.tsv,
record/quarters.tsv, record/cells.tsv (build/count.py), figure.html and elements.tsv (build/build.py); with --chrome, figure.png too.
Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path to the browser>]
Writes only into the new folder (it refuses one that exists) and removes nothing; its last line is PASS or FAIL.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = Path(a.out).resolve()
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    (N / 'record').mkdir(parents=True)
    for n in ('ai_bills.tsv', 'all_bills.tsv', 'read_and_left_out.tsv', 'data_center_bills_beside_this_class.tsv', 'strings.tsv'):
        shutil.copyfile(F / 'record' / n, N / 'record' / n)
    (N / 'build' / 'fonts').mkdir(parents=True)
    for p in (F / 'build').rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            shutil.copyfile(p, N / p.relative_to(F))
    py = [sys.executable, '-I', '-B']
    cmd = py + ['build/build.py', '--outdir', str(N / 'page')] + (['--render', '--chrome', a.chrome] if a.chrome else [])
    for c in (py + ['build/count.py'], cmd):
        p = subprocess.run(c, cwd=N, capture_output=True, text=True)
        if p.returncode:
            print(p.stdout + p.stderr + 'reproduce: FAIL')
            sys.exit(1)
    pairs = [(N / 'record' / n, F / 'record' / n) for n in ('months.tsv', 'quarters.tsv', 'cells.tsv')] + [(N / 'page' / n, F / n) for n in ['figure.html', 'elements.tsv'] + (['figure.png'] if a.chrome else [])]
    bad = [y.name for x, y in pairs if x.read_bytes() != y.read_bytes()]
    print(f'reproduce: {len(pairs) - len(bad)} of {len(pairs)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'FAIL' if bad else 'PASS')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
