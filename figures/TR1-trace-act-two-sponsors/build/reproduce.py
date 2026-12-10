"""Makes the card again in a new folder beside this one and compares it with this folder's, byte for byte: figure.html always, and
figure.png when a browser is named with --chrome (build/build.py --render). Usage:
python3 -I -B build/reproduce.py --out <name of a new folder next to this one> [--chrome <path to Google Chrome>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL."""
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
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    shutil.copy(F / 'elements.tsv', N / 'elements.tsv')
    (N / 'record').mkdir()
    shutil.copy(F / 'record' / 'gift_lines.tsv', N / 'record' / 'gift_lines.tsv')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N / 'made')]
    made = ['figure.html']
    if a.chrome:
        cmd += ['--render', '--chrome', a.chrome]
        made.append('figure.png')
    p = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    print(p.stdout.strip() if p.stdout.strip() else p.stderr.strip()[-200:])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    bad = [m for m in made if (N / 'made' / m).read_bytes() != (F / m).read_bytes()]
    print(f'reproduce: {len(made) - len(bad)} of {len(made)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
