"""Makes the tables, the texts and marks of both cards and both pictures again in a new folder, from the two tables copied from the OP1 entry,
and compares the files with this folder's, byte for byte: record/middle_company.tsv, record/pooled_other_15.tsv and elements.tsv
(build/make_record.py), figure_a.html, figure_a.png, figure_b.html and figure_b.png (build/build.py; the pictures need the same browser build).
Usage (from the repository root or this folder): python3 -I -B <this folder>/build/reproduce.py --out <new folder> [--chrome <path>]
Removes nothing. Exit 0 when every file is equal."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
OWN = ['record/per_company_corrected.tsv', 'record/card_rows.tsv', 'record/copied_from_OP1.tsv']
MADE = ['record/middle_company.tsv', 'record/pooled_other_15.tsv', 'elements.tsv', 'figure_a.html', 'figure_a.png', 'figure_b.html', 'figure_b.png']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(args):
    r = subprocess.run([sys.executable, '-I', '-B'] + [str(x) for x in args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        sys.exit(f'reproduce: {out} exists')
    (out / 'record').mkdir(parents=True)
    shutil.copytree(E / 'build', out / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    for n in OWN:
        shutil.copy(E / n, out / n)
    rc, txt = run([out / 'build/make_record.py', '--out', out / 'made1'])
    if rc:
        print(txt)
        print(f'reproduce: make_record.py failed (exit {rc})')
        return 1
    for n in ('record/middle_company.tsv', 'record/pooled_other_15.tsv', 'elements.tsv'):
        shutil.copy(out / 'made1' / n, out / n)
    rc, txt = run([out / 'build/build.py', '--outdir', out / 'drawn', '--render', '--chrome', a.chrome])
    if rc:
        print(txt)
        print(f'reproduce: build.py failed (exit {rc})')
        return 1
    for n in ('figure_a.html', 'figure_a.png', 'figure_b.html', 'figure_b.png'):
        shutil.copy(out / 'drawn' / n, out / n)
    bad = [n for n in MADE if sha(out / n) != sha(E / n)]
    print(f'reproduce: {len(MADE) - len(bad)} of {len(MADE)} files equal byte for byte' + (f'; differing {bad}' if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
