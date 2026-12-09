"""Runs the steps of REPRODUCE.md into a new folder and compares what they make with this folder's: build/make_record.py (its last
line must be PASS), then build/build.py with --render, whose figure.html and figure.png must equal this folder's byte for byte. Without
a browser it compares figure.html only and says so.
Usage: python3 -I -B build/reproduce.py --out <a new folder> [--repo <the repository's root>] [--chrome <path to Google Chrome>]
A relative --out is taken beside this folder (in the same figures/ folder). Writes only into that new folder (it refuses one that
exists) and removes nothing; prints a last line PASS or FAIL.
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
    ap.add_argument('--repo', default=str(F.parent.parent))
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N} exists')
    N.mkdir(parents=True)
    shutil.copytree(F / 'record', N / 'record')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copyfile(F / 'elements.tsv', N / 'elements.tsv')
    m = subprocess.run([sys.executable, '-I', '-B', 'build/make_record.py', '--repo', a.repo], cwd=N, capture_output=True, text=True)
    rec_ok = m.returncode == 0 and m.stdout.strip().endswith('PASS')
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N), '--render'] + (['--chrome', a.chrome] if a.chrome else [])
    b = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    made = ['figure.html'] + (['figure.png'] if b.returncode == 0 else [])
    if b.returncode not in (0, 3):
        print('reproduce: build/build.py failed:', b.stdout.strip()[-200:])
    bad = [f for f in made if (N / f).read_bytes() != (F / f).read_bytes()]
    print(f"reproduce: make_record {'PASS' if rec_ok else 'FAIL'}; {len(made) - len(bad)} of {len(made)} files made again byte for byte"
          + (f'; differ: {bad}' if bad else '') + ('' if b.returncode == 0 else '; no browser: figure.png not made'))
    good = rec_ok and not bad and b.returncode in (0, 3)
    print('reproduce:', 'PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
