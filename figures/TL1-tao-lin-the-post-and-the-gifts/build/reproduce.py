"""Makes the tables and the card again in a new folder and compares each with this folder's, byte for byte: record.tsv,
record/recipients.tsv, record/by_kind.tsv and figure.html always, figure.png when a browser is named with --chrome.
Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path to Google Chrome>]
Writes only into that new folder (it refuses one that exists) and removes nothing; its last line is PASS or FAIL."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = Path(a.out).resolve()
    if N.exists():
        sys.exit(f'reproduce: {N.name} exists')
    N.mkdir(parents=True)
    C = N / 'entry'
    (C / 'record').mkdir(parents=True)
    for p in sorted((E / 'record').glob('*.tsv')):
        if p.name not in ('recipients.tsv', 'by_kind.tsv'):
            shutil.copy(p, C / 'record' / p.name)
    for f in ('elements.tsv', 'post_crop.png'):
        shutil.copy(E / f, C / f)
    shutil.copytree(E / 'build', C / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    py = [sys.executable, '-I', '-B']
    steps = [py + ['build/make_record.py', '--out', str(N / 'tables')]]
    draw = py + ['build/build.py', '--outdir', str(N / 'made')] + (['--render', '--chrome', a.chrome] if a.chrome else ['--html-only'])
    made = [('tables/record.tsv', 'record.tsv'), ('tables/record/recipients.tsv', 'record/recipients.tsv'), ('tables/record/by_kind.tsv', 'record/by_kind.tsv'),
            ('made/figure.html', 'figure.html')] + ([('made/figure.png', 'figure.png')] if a.chrome else [])
    for i, cmd in enumerate(steps + [draw]):
        if i == 1:   # the card is drawn from the tables just made
            shutil.copy(N / 'tables' / 'record.tsv', C / 'record.tsv')
            for f in ('recipients.tsv', 'by_kind.tsv'):
                shutil.copy(N / 'tables' / 'record' / f, C / 'record' / f)
        p = subprocess.run(cmd, cwd=C, capture_output=True, text=True)
        if p.returncode:
            print((p.stdout + p.stderr).strip()[-600:])
            print('reproduce: FAIL')
            return 1
        if i == 1:
            print(p.stdout.strip().split('\n')[-1])
    bad = [w for m, w in made if (N / m).read_bytes() != (E / w).read_bytes()]
    print(f'reproduce: {len(made) - len(bad)} of {len(made)} files made again byte for byte' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
