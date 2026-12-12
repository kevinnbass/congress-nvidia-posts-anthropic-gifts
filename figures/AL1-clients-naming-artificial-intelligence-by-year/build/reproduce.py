"""Makes the counts, the page and (with --chrome) the picture again in a new folder, from record/reports.tsv and the other collected
tables, and compares them with this folder's files byte for byte.
Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path to the browser>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
COLLECTED = ('reports.tsv', 'all_clients.tsv', 'first_anthropic.tsv', 'strings.tsv', 'copy.tsv', 'any_version.tsv')
MADE = ('bars.tsv', 'clients.tsv', 'folds.tsv', 'cells.tsv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = Path(a.out).resolve()
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    (N / 'record').mkdir(parents=True)
    for n in COLLECTED:
        shutil.copyfile(F / 'record' / n, N / 'record' / n)
    (N / 'build' / 'fonts').mkdir(parents=True)
    for p in [*(F / 'build').glob('*.py'), *(F / 'build' / 'fonts').iterdir()]:
        shutil.copyfile(p, N / p.relative_to(F))
    subprocess.run([sys.executable, '-I', '-B', 'build/count.py'], check=True, cwd=N, capture_output=True)
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N / 'page')] + (['--render', '--chrome', a.chrome] if a.chrome else [])
    subprocess.run(cmd, check=True, cwd=N, capture_output=True)
    pairs = [(N / 'record' / n, F / 'record' / n) for n in MADE] + [(N / 'page' / n, F / n) for n in ('figure.html', 'elements.tsv') + (('figure.png',) if a.chrome else ())]
    bad = [str(q.relative_to(F)) for p, q in pairs if p.read_bytes() != q.read_bytes()]
    print(f'reproduce: {len(pairs) - len(bad)} of {len(pairs)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
