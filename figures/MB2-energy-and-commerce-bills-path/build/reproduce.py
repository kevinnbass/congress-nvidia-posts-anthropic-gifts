"""Renders the picture again into a new folder with build/build.py and compares figure.html and figure.png with this folder's, byte for
byte. --plant changes one byte of the new picture in memory before the comparison, which must then fail.
Usage: python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <path to Chrome> [--plant]
Writes in --outdir (it refuses a folder that exists) and in a browser folder beside it (the same name with _browser_home added), and
removes nothing. Prints a last line PASS or FAIL; exit 0 only when both are the same."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--chrome', required=True)
    ap.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    out = Path(a.outdir).resolve()  # a relative folder is taken from where the command runs, not from this folder
    if out.exists():
        print(f'reproduce: FAIL (refused: {out.name} exists)')
        sys.exit(1)
    p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build.py'), '--outdir', str(out), '--render', '--chrome', a.chrome],
                       cwd=FOLDER, capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stdout + p.stderr)
        print('reproduce: FAIL (the build did not finish)')
        sys.exit(1)
    png = (out / 'figure.png').read_bytes()
    if a.plant:
        png = png[:-20] + bytes([png[-20] ^ 1]) + png[-19:]
    same = {'figure.html': (out / 'figure.html').read_bytes() == (FOLDER / 'figure.html').read_bytes(),
            'figure.png': png == (FOLDER / 'figure.png').read_bytes()}
    print('reproduce: ' + '; '.join(f'{k} the same: {v}' for k, v in same.items()))
    print('reproduce:', 'PASS' if all(same.values()) else 'FAIL')
    sys.exit(0 if all(same.values()) else 1)


if __name__ == '__main__':
    main()
