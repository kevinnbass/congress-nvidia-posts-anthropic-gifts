"""Makes the crops, the tables, the texts of the cards and the pictures again in a new folder, from this folder's source tables and saved originals,
and compares the files with this folder's, byte for byte (record/crops/, the made tables, record.tsv, elements.tsv, the four figure_<n>.html and
figure_<n>.png; the pictures and crops need the same browser build). Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path>]
Removes nothing. Exit 0 when every file is equal."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
OWN = ['record/timing_73.tsv', 'record/member_check.tsv', 'record/allocations_added.tsv', 'record/comparison_135.tsv', 'record/apg1_members.tsv', 'record/four_committee_comparisons.tsv', 'record/originals']
CROPS = ['record/crops/crops.tsv', 'record/crops/form1_officers.png', 'record/crops/lda_registrant.png', 'record/crops/lda_period.png', 'record/crops/lda_lobbyists.png']
MADE = ['record/head_start.tsv', 'record/size.tsv', 'record/gifts_of_3500.tsv', 'record/lobbyist_gifts.tsv', 'record.tsv', 'elements.tsv']
CARDS = range(1, 5)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(cmd):
    r = subprocess.run([sys.executable, '-I', '-B'] + [str(c) for c in cmd], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'reproduce: {out} exists')
    (out / 'record').mkdir(parents=True)
    shutil.copytree(E / 'build', out / 'build')
    for n in OWN:
        (shutil.copytree if (E / n).is_dir() else shutil.copy)(E / n, out / n)
    bad, why = [], ''
    rc, o = run([out / 'build' / 'crops.py', '--out', out / 'cropped', '--chrome', a.chrome])
    if rc:
        print(o)
        return 1
    shutil.copytree(out / 'cropped' / 'crops', out / 'record' / 'crops')
    rc, o = run([out / 'build' / 'make_record.py', '--out', out / 'made'])
    if rc:
        print(o)
        return 1
    for n in MADE:
        shutil.copy(out / 'made' / n, out / n)
    bad += [n for n in CROPS + MADE if sha(out / n) != sha(E / n)]
    for c in CARDS:
        rc, o = run([out / 'build' / 'build.py', '--card', c, '--outdir', out / 'drawn', '--render', '--chrome', a.chrome])
        if rc:
            why += f' card {c}: ' + o.split('\n')[-1]
            bad.append(f'figure_{c}')
            continue
        bad += [n for n in (f'figure_{c}.html', f'figure_{c}.png') if sha(out / 'drawn' / n) != sha(E / n)]
    n = len(CROPS) + len(MADE) + 2 * len(CARDS)
    print(f'reproduce: {n - len(bad)} of {n} files equal byte for byte' + (f'; differing {bad}{why}' if bad else ''))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
