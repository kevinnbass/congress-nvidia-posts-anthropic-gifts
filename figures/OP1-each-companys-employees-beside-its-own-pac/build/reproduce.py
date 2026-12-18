"""Makes the tables, the texts and marks of the card and the picture again in a new folder, from the repository's tables and this folder's own
input tables, and compares the files with this folder's, byte for byte: record/per_company.tsv and record/per_company_corrected.tsv (build/own_pac.py), record/card_rows.tsv and
elements.tsv (build/make_record.py), figure.html and figure.png (build/build.py; the picture needs the same browser build).
Usage (from this folder): python3 -I -B build/reproduce.py --out <new folder> [--repo <root; default ../..>] [--chrome <path>]
Removes nothing. Exit 0 when every file is equal."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
OWN = ['record/pacs.tsv', 'record/pac_lines.tsv', 'record/pac_reports.tsv', 'record/unbound.tsv', 'record/blind_recount.tsv', 'record/blind_recount_note.md', 'record/four_committee_comparisons.tsv', 'record/rules.md']
MADE = ['record/per_company.tsv', 'record/per_company_corrected.tsv', 'record/card_rows.tsv', 'elements.tsv', 'figure.html', 'figure.png']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(args):
    r = subprocess.run([sys.executable, '-I', '-B'] + [str(x) for x in args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--repo', default=str(E.parent.parent))
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        sys.exit(f'reproduce: {out} exists')
    (out / 'record').mkdir(parents=True)
    shutil.copytree(E / 'build', out / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    for n in OWN:
        shutil.copy(E / n, out / n)
    steps = [(['build/own_pac.py', '--out', out / 'made1', '--repo', Path(a.repo).resolve()], [('made1/per_company.tsv', 'record/per_company.tsv'), ('made1/per_company_corrected.tsv', 'record/per_company_corrected.tsv')]),
             (['build/make_record.py', '--out', out / 'made2'], [('made2/record/card_rows.tsv', 'record/card_rows.tsv'), ('made2/elements.tsv', 'elements.tsv')]),
             (['build/build.py', '--outdir', out / 'drawn', '--render', '--chrome', a.chrome], [('drawn/figure.html', 'figure.html'), ('drawn/figure.png', 'figure.png')])]
    for args, files in steps:
        rc, txt = run([out / args[0]] + args[1:])
        if rc:
            print(txt)
            print(f'reproduce: {args[0]} failed (exit {rc})')
            return 1
        for src, dst in files:
            shutil.copy(out / src, out / dst)
    bad = [n for n in MADE if sha(out / n) != sha(E / n)]
    print(f'reproduce: {len(MADE) - len(bad)} of {len(MADE)} files equal byte for byte' + (f'; differing {bad}' if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
