"""Runs the steps of REPRODUCE.md into a new folder beside this one (in the same figures/ folder, so that the study's table is read from
the same repository) and compares what they make with this folder's, byte for byte: record/bars.tsv and record/cells.tsv
(build/bars.py), record.tsv (build/make_record.py, from them and the same-day figure's record beside this folder), and figure.html and elements.tsv
(build/build.py without a browser). Usage: python3 -I -B build/reproduce.py --out <name of a new folder next to this one>
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    N = F.parent / ap.parse_args().out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    (N / 'record').mkdir()
    shutil.copy2(F / 'record' / 'strings.tsv', N / 'record' / 'strings.tsv')
    shutil.copy2(F / 'sources.tsv', N / 'sources.tsv')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    for step in (['build/bars.py', '--folder', str(N)], ['build/make_record.py', '--folder', str(N)], ['build/build.py', '--outdir', str(N)]):
        subprocess.run([sys.executable, '-I', '-B'] + step, check=True, cwd=N, capture_output=True)
    names = ('record/bars.tsv', 'record/cells.tsv', 'record.tsv', 'figure.html', 'elements.tsv')
    bad = [n for n in names if (N / n).read_bytes() != (F / n).read_bytes()]
    print(f'reproduce: {len(names) - len(bad)} of {len(names)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
