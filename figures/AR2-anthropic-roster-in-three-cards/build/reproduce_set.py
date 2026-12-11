"""Makes the three cards again in a new folder and compares them with this entry byte for byte: elements.tsv, figure_1.html to
figure_3.html and figure_1.png to figure_3.png; then runs build/check_set.py. Usage:
python3 -I -B build/reproduce_set.py --out <new folder> [--chrome <path>]
Writes only into the new folder; removes nothing. Last lines: "reproduce_set: N of 7 files made again byte for byte", then PASS or FAIL."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
FILES = ['elements.tsv'] + [f'figure_{i}.{x}' for x in ('html', 'png') for i in (1, 2, 3)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit('refused: the folder exists')
    r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build_set.py'), '--outdir', str(out), '--render', '--chrome', a.chrome],
                       capture_output=True, text=True)
    print(r.stdout.strip().split('\n')[-1])
    same = [f for f in FILES if (out / f).exists() and (out / f).read_bytes() == (F / f).read_bytes()]
    for f in FILES:
        if f not in same:
            print('  DIFFERS', f)
    print(f'reproduce_set: {len(same)} of {len(FILES)} files made again byte for byte')
    c = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'check_set.py'), '--chrome', a.chrome], capture_output=True, text=True)
    print(c.stdout.strip().split('\n')[-1])
    good = r.returncode == 0 and len(same) == len(FILES) and c.returncode == 0
    print('reproduce_set:', 'PASS' if good else 'FAIL')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
