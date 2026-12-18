"""Rebuilds the entry from its saved originals into a new folder and compares: the tables of record/ and elements.tsv byte for byte (these must be
equal), then the four crops and the card (drawn and tested again; the bytes are compared and reported, since another browser version may render
other bytes). Usage: python3 -I -B build/reproduce.py --out <new folder> [--chrome <path>]. Refuses a folder that exists; removes nothing.
Exit codes: 0 the tables equal and the card passes its tests; 1 otherwise."""
import argparse
import filecmp
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
TABLES = ['record/reports.tsv', 'record/lobbyists.tsv', 'record/ld203.tsv', 'record/events.tsv', 'record/form1.tsv', 'elements.tsv']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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
    shutil.copytree(E / 'record' / 'originals', out / 'record' / 'originals')
    py = sys.executable
    if subprocess.run([py, '-I', '-B', str(out / 'build' / 'make_record.py'), '--out', str(out / 'made')]).returncode:
        return 1
    for t in TABLES:
        (out / t).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out / 'made' / t, out / t)
    bad = [t for t in TABLES if not filecmp.cmp(out / t, E / t, shallow=False)]
    if subprocess.run([py, '-I', '-B', str(out / 'build' / 'crops.py'), '--out', str(out / 'cr'), '--chrome', a.chrome]).returncode:
        return 1
    shutil.copytree(out / 'cr' / 'crops', out / 'record' / 'crops')
    same_crops = [p.name for p in sorted((E / 'record' / 'crops').glob('*.png')) if sha(p) == sha(out / 'record' / 'crops' / p.name)]
    r = subprocess.run([py, '-I', '-B', str(out / 'build' / 'build.py'), '--outdir', str(out / 'drawn'), '--render', '--chrome', a.chrome])
    same_fig = (out / 'drawn' / 'figure.png').exists() and sha(out / 'drawn' / 'figure.png') == sha(E / 'figure.png')
    for t in bad:
        print(f'reproduce: {t} differs from the entry')
    print(f'reproduce: tables {len(TABLES) - len(bad)} of {len(TABLES)} equal; crops {len(same_crops)} of 4 byte-equal; card tests {"PASS" if r.returncode == 0 else "FAIL"}; '
          f'figure.png {"byte-equal" if same_fig else "not byte-equal (see the drawn folder)"}')
    return 0 if not bad and r.returncode == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
