"""Runs the steps of REPRODUCE.md into a new folder and compares what they make with this folder's files, byte for byte: record.tsv,
elements.tsv and figure.html (build/build.py --html-only needs no browser); with --render also figure.png (build/build.py renders it in
Chrome). Usage: python3 -I -B build/reproduce.py --out <new folder> [--render] [--no-sandbox]
A relative --out is taken beside this folder. Writes only into that new folder (it refuses one that exists) and removes nothing; prints a
last line PASS or FAIL."""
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
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--no-sandbox', action='store_true')
    a = ap.parse_args()
    N = Path(a.out) if Path(a.out).is_absolute() else F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir(parents=True)
    shutil.copytree(F / 'record', N / 'record')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    py = [sys.executable, '-I', '-B']
    for step in ('make_record.py', 'make_elements.py'):
        r = subprocess.run(py + [f'build/{step}'], cwd=N, capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode:
            sys.exit(f'{step} failed')
    made = ['record.tsv', 'elements.tsv', 'figure.html']
    cmd = py + ['build/build.py', '--outdir', str(N)] + ([] if a.render else ['--html-only']) + (['--no-sandbox'] if a.no_sandbox else [])
    r = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    print(r.stdout.strip().split('\n')[-1])
    if r.returncode:
        sys.exit('build.py failed')
    if a.render:
        made.append('figure.png')
    bad = [m for m in made if (N / m).read_bytes() != (F / m).read_bytes()]
    print(f'reproduce: {len(made) - len(bad)} of {len(made)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
