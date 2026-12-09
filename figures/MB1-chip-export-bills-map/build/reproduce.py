"""Renders the picture again into a new folder and compares it with this folder's: figure.html and figure.png byte for byte, and record.tsv
with the table build/make_record.py prints now. --plant changes one byte of the new picture in memory before the comparison, which must
then fail.
Usage: python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <path to Chrome> [--plant]
Writes only in --outdir (through build/build.py, which refuses a file that exists) and removes nothing. Exit 0 when all three are the same."""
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
    out = Path(a.outdir)
    p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build.py'), '--outdir', str(out), '--render', '--chrome', a.chrome],
                       cwd=FOLDER, capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stdout + p.stderr)
        print('reproduce: FAIL (the build did not finish)')
        sys.exit(1)
    q = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'make_record.py'), '--print'], cwd=FOLDER, capture_output=True, text=True)
    png = (out / 'figure.png').read_bytes()
    if a.plant:
        png = png[:-20] + bytes([png[-20] ^ 1]) + png[-19:]
    same = {'figure.html': (out / 'figure.html').read_bytes() == (FOLDER / 'figure.html').read_bytes(),
            'figure.png': png == (FOLDER / 'figure.png').read_bytes(),
            'record.tsv': q.returncode == 0 and q.stdout == (FOLDER / 'record.tsv').read_text()}
    print('reproduce: ' + '; '.join(f'{k} the same: {v}' for k, v in same.items()))
    print('reproduce:', 'PASS' if all(same.values()) else 'FAIL')
    sys.exit(0 if all(same.values()) else 1)


if __name__ == '__main__':
    main()
