"""Makes the files of this folder that a script makes, again, into a new folder, and compares them byte for byte: record.tsv and
elements.tsv (build/make_record.py), and figure.html (build/build.py without a browser, which writes the page only).

Usage: python3 -I -B build/reproduce.py --out <name>   (a new folder beside this one; refused if it exists). Removes nothing.
"""
import subprocess
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
MADE = ['record.tsv', 'elements.tsv', 'figure.html']


def main():
    out = FOLDER.parent / sys.argv[sys.argv.index('--out') + 1]
    out.mkdir()
    r = subprocess.run([sys.executable, '-I', '-B', str(FOLDER / 'build' / 'make_record.py'), '--out', str(out)], capture_output=True, text=True)
    print(r.stdout.strip())
    bld = subprocess.run([sys.executable, '-I', '-B', str(FOLDER / 'build' / 'build.py'), '--outdir', str(out)], capture_output=True, text=True)
    print(bld.stdout.strip())
    same = 0
    for m in MADE:
        a, b = (FOLDER / m).read_bytes(), (out / m).read_bytes() if (out / m).exists() else b''
        same += a == b
        if a != b:
            print(f'reproduce: {m} differs')
    print(f'reproduce: {same} of {len(MADE)} files made again byte for byte')
    print('reproduce: ' + ('PASS' if same == len(MADE) and r.returncode == 0 and bld.returncode == 0 else 'FAIL'))
    sys.exit(0 if same == len(MADE) and r.returncode == 0 and bld.returncode == 0 else 1)


if __name__ == '__main__':
    main()
