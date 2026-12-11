"""Makes everything again in a new folder beside this one and compares it with this folder, byte for byte: rows.tsv, record.tsv,
quotes.tsv and elements.tsv (build/make_record.py from record/ and sources.tsv), card_1.html and card_2.html always (build/build.py), and card_1.png and
card_2.png when a browser is named with --chrome (build/build.py --render). Usage:
python3 -I -B build/reproduce.py --out <name of a new folder next to this one> [--chrome <path to Google Chrome>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
MADE = ['rows.tsv', 'record.tsv', 'quotes.tsv', 'elements.tsv']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    shutil.copytree(F / 'record', N / 'record')
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy2(F / 'sources.tsv', N / 'sources.tsv')  # an input: the saved copy of each new page is found by its row
    p = subprocess.run([sys.executable, '-I', '-B', 'build/make_record.py', '--outdir', str(N)], cwd=N, capture_output=True, text=True)
    print(p.stdout.strip() or p.stderr.strip()[-200:])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    pairs = [(N / m, F / m) for m in MADE]
    for card in ('1', '2'):
        cmd = [sys.executable, '-I', '-B', 'build/build.py', '--card', card, '--outdir', str(N / 'made')]
        pics = [f'card_{card}.html']
        if a.chrome:
            cmd += ['--render', '--chrome', a.chrome]
            pics.append(f'card_{card}.png')
        p = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
        print(p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[-200:])
        if p.returncode:
            print('reproduce: FAIL')
            return 1
        pairs += [(N / 'made' / m, F / m) for m in pics]
    bad = [str(b.relative_to(F)) for a_, b in pairs if a_.read_bytes() != b.read_bytes()]
    print(f'reproduce: {len(pairs) - len(bad)} of {len(pairs)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
