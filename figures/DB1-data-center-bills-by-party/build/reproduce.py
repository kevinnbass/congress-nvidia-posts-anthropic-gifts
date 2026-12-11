"""Makes the record and the card again in a new folder and compares them with this folder's, byte for byte: record.tsv,
record/counted_rows.tsv, record/post_not_counted.tsv, record/bill_by_release.tsv, record/input_tables.tsv and elements.tsv
(build/make_record.py, from the input tables held in record/ and listed in record/input_tables.tsv), then figure.html, and figure.png
when a browser is named with --chrome (build/build.py --render). It reads nothing from the network. Usage:
python3 -I -B build/reproduce.py --out <a new folder: a full path, or a name for a folder next to this one> [--chrome <path to Google Chrome>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
MADE = ['record.tsv', 'record/counted_rows.tsv', 'record/post_not_counted.tsv', 'record/bill_by_release.tsv', 'record/input_tables.tsv',
        'elements.tsv']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = Path(a.out) if Path(a.out).is_absolute() else F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir(parents=True)
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    inputs = [ln.split('\t')[0] for ln in (F / 'record/input_tables.tsv').read_text(encoding='utf-8').split('\n')[1:] if ln]
    for r in inputs:
        (N / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(F / r, N / r)
    cmd = [sys.executable, '-I', '-B', 'build/make_record.py', '--record-dir', 'record', '--out', '.']
    p = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    print((p.stdout + p.stderr).strip().split('\n')[-1][:160])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    bad = [m for m in MADE if (N / m).read_bytes() != (F / m).read_bytes()]
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N / 'made'), '--elements', str(N / 'elements.tsv'),
           '--record', str(N / 'record.tsv')]
    pics = ['figure.html']
    if a.chrome:
        cmd += ['--render', '--chrome', a.chrome]
        pics.append('figure.png')
    else:
        cmd += ['--html-only']
    p = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    print(p.stdout.strip().split('\n')[-1] if p.stdout.strip() else p.stderr.strip()[-200:])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    bad += [m for m in pics if (N / 'made' / m).read_bytes() != (F / m).read_bytes()]
    n = len(MADE) + len(pics)
    print(f'reproduce: {n - len(bad)} of {n} files made again byte for byte ({", ".join(MADE + pics)})' + (f'; differ: {bad}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
