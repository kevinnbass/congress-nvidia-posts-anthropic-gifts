"""Runs the steps of REPRODUCE.md into a new folder beside this one (in the same figures/ folder, so that the study's tables are read
from the same repository) and compares what they make with this folder's: the tables of record/ that build/count.py writes, and
figure.html and elements.tsv (build/build.py without --render needs no browser). With --chrome it also renders the picture again there
(build/build.py --render) and compares it with figure.png.
Usage: python3 -I -B build/reproduce.py --out <name of a new folder next to this one> [--repo <repository>] [--chrome <path to the browser>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
GIVEN = ('strings.tsv',)
MADE = ('lines_recipe.tsv', 'open_row.tsv', 'left_out.tsv', 'months.tsv', 'totals.tsv', 'every_line_count.tsv', 'employers_on_the_rule.tsv', 'cells.tsv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--repo')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    (N / 'record').mkdir()
    for n in GIVEN:
        shutil.copy2(F / 'record' / n, N / 'record' / n)
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    repo = ['--repo', str(Path(a.repo).resolve())] if a.repo else []
    subprocess.run([sys.executable, '-I', '-B', 'build/count.py'] + repo, check=True, cwd=N, capture_output=True)
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N / 'page')]
    if a.chrome:
        cmd += ['--render', '--chrome', a.chrome]
    subprocess.run(cmd, check=True, cwd=N, capture_output=True)
    pairs = [(N / 'record' / n, F / 'record' / n) for n in MADE] + [(N / 'page' / n, F / n) for n in ('figure.html', 'elements.tsv')]
    if a.chrome:
        pairs.append((N / 'page' / 'figure.png', F / 'figure.png'))
    bad = [str(b.relative_to(F)) for a_, b in pairs if a_.read_bytes() != b.read_bytes()]
    print(f'reproduce: {len(pairs) - len(bad)} of {len(pairs)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
