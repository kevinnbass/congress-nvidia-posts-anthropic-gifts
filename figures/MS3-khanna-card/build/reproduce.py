"""Runs every step of this folder into a new folder and compares each rebuilt file with the one here.

Steps, in order: build/make_record.py --out <dir>/record.tsv; build/build.py --record <dir>/record.tsv --outdir <dir> (with
--render and --chrome when given); build/check.py --dir <dir>; build/check_claims.py --dir <dir>; where this folder stands
in the repository tree, build/differences.py --out <dir>/differences_from_the_study.tsv. It prints each step's last line,
then "same" or "DIFFERS" for each rebuilt file, and last REPRODUCED or NOT REPRODUCED. Each step's whole output is kept in
<dir>/logs/.

Usage: python3 -I -B build/reproduce.py --out <dir> [--render [--chrome <path to the browser>]]
It makes <dir> (it refuses one that exists); nothing is removed or overwritten.
"""
import argparse
import subprocess
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
B = FOLDER / 'build'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.mkdir()
    (out / 'logs').mkdir()
    py = [sys.executable, '-I', '-B']
    build = py + [str(B / 'build.py'), '--record', str(out / 'record.tsv'), '--outdir', str(out)]
    if a.render:
        build.append('--render')
        if a.chrome:
            build += ['--chrome', a.chrome]
    steps = [('make_record', py + [str(B / 'make_record.py'), '--out', str(out / 'record.tsv')]),
             ('build', build),
             ('check', py + [str(B / 'check.py'), '--dir', str(out)]),
             ('check_claims', py + [str(B / 'check_claims.py'), '--dir', str(out)])]
    in_tree = (FOLDER.parent.parent / 'data' / 'money' / 'member_totals.tsv').exists()
    if in_tree:
        steps.append(('differences', py + [str(B / 'differences.py'), '--out', str(out / 'differences_from_the_study.tsv')]))
    failed = []
    for name, cmd in steps:
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=FOLDER)
        (out / 'logs' / f'{name}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
        lines = (r.stdout + r.stderr).strip().splitlines()
        print(f'{name}: exit {r.returncode}: {lines[-1] if lines else ""}')
        if r.returncode != 0:
            failed.append(name)
    files = ['record.tsv', 'elements.tsv', 'figure.html']
    if a.render:
        files.append('figure.png')
    if in_tree:
        files.append('differences_from_the_study.tsv')
    differs = []
    for f in files:
        mine, new = FOLDER / f, out / f
        same = new.exists() and mine.read_bytes() == new.read_bytes()
        print(f'{f}: {"same" if same else "DIFFERS"}')
        if not same:
            differs.append(f)
    if not a.render:
        print('figure.png: not rendered (no --render); the page it is rendered from is compared above')
    if not in_tree:
        print('differences_from_the_study.tsv: not rebuilt (the folder is not in the repository tree)')
    if failed or differs:
        print('NOT REPRODUCED: ' + ', '.join([f'step {s} failed' for s in failed] + differs))
        raise SystemExit(1)
    print('REPRODUCED' if a.render else 'REPRODUCED: the tables and the page; the picture was not rendered')


if __name__ == '__main__':
    main()
