"""Runs build/build.py into a new folder and compares what it makes with this folder's files byte for byte: figure.html,
elements.tsv and, when settings.tsv sets row4_place to apart, figure_b.html and elements_b.tsv; with --chrome it renders and compares
figure.png (and figure_b.png) too.
Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path to the browser>]
The new folder must not exist. Writes only there; removes nothing. Its last line is PASS or FAIL."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'refused: {out} exists')
    cmd = [sys.executable, '-I', '-B', str(HERE / 'build.py'), '--outdir', str(out)] + (['--render', '--chrome', a.chrome] if a.chrome else [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    print((p.stdout + p.stderr).strip())
    if p.returncode:
        print('FAIL')
        sys.exit(1)
    names = ['figure.html', 'elements.tsv']
    if (out / 'figure_b.html').exists():
        names += ['figure_b.html', 'elements_b.tsv']
    if a.chrome:
        names += [n for n in ('figure.png', 'figure_b.png') if (out / n).exists()]
    bad = [n for n in names if (out / n).read_bytes() != (FOLDER / n).read_bytes()]
    print('reproduce: ' + ', '.join(f'{n} {"differs" if n in bad else "the same"}' for n in names))
    print('PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
