"""Runs the steps of REPRODUCE.md into a new folder beside this one (in the same figures/ folder, so that the study's tables are read
from the same repository) and compares every file they make with this folder's: the six tables count.py writes (record/count.tsv,
record/shuffled_runs.tsv with the 1,000 shuffled calendars, record/other_seeds.tsv, record/by_kind.tsv, record/largest_days.tsv,
record/limits.tsv), record.tsv, elements.tsv and figure.html (build/build.py without --render needs no browser). The picture itself is
rendered by step 5 of REPRODUCE.md.
Usage: python3 -I -B build/reproduce.py --out <name of a new folder next to this one>
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
MADE = ('record/count.tsv', 'record/shuffled_runs.tsv', 'record/other_seeds.tsv', 'record/by_kind.tsv', 'record/largest_days.tsv',
        'record/limits.tsv', 'record.tsv', 'elements.tsv', 'figure.html')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    N = F.parent / ap.parse_args().out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    (N / 'record').mkdir()
    shutil.copy2(F / 'record' / 'strings.tsv', N / 'record' / 'strings.tsv')
    for n in ('fixed_rows.tsv', 'members_six.tsv', 'fec_utah_primary_2026.tsv', 'fec_own_state_rows_2026.tsv'):
        shutil.copy2(F / 'record' / n, N / 'record' / n)
    shutil.copytree(F / 'record' / 'fec_page', N / 'record' / 'fec_page')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    for step in (['build/count.py'], ['build/make_record.py']):
        subprocess.run([sys.executable, '-I', '-B'] + step + ['--folder', str(N)], check=True, cwd=N)
    subprocess.run([sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N)], check=True, cwd=N, capture_output=True)
    bad = [m for m in MADE if (N / m).read_bytes() != (F / m).read_bytes()]
    print(f'reproduce: {len(MADE) - len(bad)} of {len(MADE)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
