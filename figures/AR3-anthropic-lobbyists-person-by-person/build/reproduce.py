"""Makes the record and the three cards again in a new folder and compares them with this entry byte for byte: the record (record.tsv,
record/*.tsv made by build/make_record.py, quotes.tsv: ten files), elements.tsv, figure_1.html to figure_3.html and figure_1.png to figure_3.png;
then runs build/check.py and build/verify.py. Usage:
python3 -I -B build/reproduce.py --out <new folder> [--chrome <path>]
Writes only into the new folder; removes nothing. Last lines: "reproduce: N of 17 files made again byte for byte", then PASS or FAIL."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
REC = ['record.tsv', 'record/reports.tsv', 'record/ballard_anthropic.tsv', 'record/positions.tsv', 'record/chip_clients.tsv', 'record/issue_terms.tsv',
       'record/firm_reports.tsv', 'record/firm_side.tsv', 'record/two_lists.tsv', 'quotes.tsv']
CARDS = ['elements.tsv'] + [f'figure_{i}.{x}' for x in ('html', 'png') for i in (1, 2, 3)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit('refused: the folder exists')
    (out / 'record').mkdir(parents=True)
    r1 = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'make_record.py'), '--out', str(out / 'record')], capture_output=True, text=True)
    print(r1.stdout.strip().split('\n')[-1])
    r2 = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build_cards.py'), '--outdir', str(out / 'cards'), '--render', '--chrome', a.chrome],
                        capture_output=True, text=True)
    print(r2.stdout.strip().split('\n')[-1])
    pairs = [(out / 'record' / f, F / f) for f in REC] + [(out / 'cards' / f, F / f) for f in CARDS]
    same = 0
    for new, old in pairs:
        if new.exists() and new.read_bytes() == old.read_bytes():
            same += 1
        else:
            print('  DIFFERS', old.relative_to(F))
    print(f'reproduce: {same} of {len(pairs)} files made again byte for byte')
    c = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'check.py'), '--work', str(out / 'check')], capture_output=True, text=True)
    print(c.stdout.strip().split('\n')[-1])
    v = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'verify.py')], capture_output=True, text=True)
    print(v.stdout.strip().split('\n')[-1])
    good = r1.returncode == 0 and r2.returncode == 0 and same == len(pairs) and c.returncode == 0 and v.returncode == 0
    print('reproduce:', 'PASS' if good else 'FAIL')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
