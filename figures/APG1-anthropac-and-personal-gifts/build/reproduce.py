"""Makes the tables, the texts of the card and the picture again in a new folder, from the repository's input tables and this folder's own
input tables, and compares the files with this folder's, byte for byte (record/, record.tsv, elements.tsv, the seven figure_<n>.html; the seven
figure_<n>.png also, which need the same browser build). Usage: python3 -I -B build/reproduce.py --out <new folder> [--repo <root; default ../..>] [--chrome <path>]
Removes nothing. Exit 0 when every file is equal."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
OWN = ['record/pac_report_2055736_lines.tsv', 'record/refunds_in_the_denominator.tsv', 'record/blind_count_lines.tsv', 'record/blind_count_employers_1000.tsv', 'record/blind_count_givers.tsv',
       'record/name_spellings_joined.tsv', 'record/cosponsors_of_the_named_bills.tsv']
MADE = ['record/members.tsv', 'record/pac_lines.tsv', 'record/strata.tsv', 'record/who_gave_first.tsv', 'record/dollars_in_the_table.tsv', 'record/employers.tsv', 'record/markers.tsv',
        'record/givers.tsv', 'record.tsv', 'elements.tsv']
CARDS = range(1, 8)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--repo', default=str(E.parent.parent))
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'reproduce: {out} exists')
    (out / 'record').mkdir(parents=True)
    shutil.copytree(E / 'build', out / 'build')
    for n in OWN:
        shutil.copy(E / n, out / n)
    r = subprocess.run([sys.executable, '-I', '-B', str(out / 'build' / 'make_record.py'), '--out', str(out / 'made'), '--repo', str(Path(a.repo).resolve())], capture_output=True, text=True)
    if r.returncode:
        print(r.stdout + r.stderr)
        return 1
    for n in MADE:
        (out / n).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(out / 'made' / n, out / n)
    bad, drawn, why = [n for n in MADE if sha(out / n) != sha(E / n)], True, ''
    for c in CARDS:
        r = subprocess.run([sys.executable, '-I', '-B', str(out / 'build' / 'build.py'), '--card', str(c), '--outdir', str(out / 'drawn'), '--render', '--chrome', a.chrome], capture_output=True, text=True)
        if r.returncode:
            drawn, why = False, why + f' card {c}: ' + r.stdout.strip().split(chr(10))[-1]
            continue
        bad += [n for n in (f'figure_{c}.html', f'figure_{c}.png') if sha(out / 'drawn' / n) != sha(E / n)]
    n = len(MADE) + 2 * len(CARDS)
    print(f'reproduce: {n - len(bad) if drawn else len(MADE) - len(bad)} of {n} files equal byte for byte' + ('' if drawn else ' (not drawn:' + why + ')')
          + (f'; differing {bad}' if bad else ''))
    return 0 if not bad and drawn else 1


if __name__ == '__main__':
    sys.exit(main())
