"""Makes this card again from this folder's own files and the repository's tables, and compares every output with the file held here,
byte for byte. Steps: build/make_record.py (the two tables of record/ it makes, from the repository's data/ folder), build/build.py
(figure.html and layout.tsv; with --render also figure.png), build/check.py and build/check_claims.py on this folder.
Usage (from this folder): python3 -I -B build/reproduce.py --out <a new folder outside this one> [--render] [--chrome <path>] [--repo <root>]
Without --render the picture is not drawn and only figure.html, layout.tsv and the two tables are compared. Writes only inside --out;
removes nothing. Last line: 'reproduce: PASS (...)' or 'reproduce: FAIL (...)'."""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--repo', default=str(ROOT.parent.parent))
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out == ROOT or ROOT in out.parents:
        sys.exit('reproduce.py: --out must be outside this folder')
    if out.exists() and any(out.iterdir()):
        sys.exit('reproduce.py: --out must be new or empty')
    py = [sys.executable, '-I', '-B']
    steps = [['make_record.py', '--repo', a.repo, '--out', str(out / 'record'), '--compare', str(ROOT / 'record')],
             ['build.py', '--elements', str(ROOT / 'elements.tsv'), '--outdir', str(out / 'figure'), '--chrome', a.chrome] + (['--render'] if a.render else ['--measure']),
             ['check.py', '--folder', str(ROOT)],
             ['check_claims.py', '--folder', str(ROOT)]]
    for st in steps:
        r = subprocess.run(py + [str(HERE / st[0])] + st[1:], capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [''])[-1]
        print(f'{st[0]}: exit {r.returncode}; {last[:200]}')
        if r.returncode != 0:
            print(r.stdout[-1500:], r.stderr[-1500:])
            print(f'reproduce: FAIL ({st[0]} exited {r.returncode})')
            sys.exit(1)
    held = {'record/house_members_dec7.tsv': out / 'record' / 'house_members_dec7.tsv',
            'record/authors_lines_main_count.tsv': out / 'record' / 'authors_lines_main_count.tsv',
            'figure.html': out / 'figure' / 'figure.html', 'layout.tsv': out / 'figure' / 'layout.tsv'}
    if a.render:
        held['figure.png'] = out / 'figure' / 'figure.png'
    diff = [n for n, p in held.items() if sha(ROOT / n) != sha(p)]
    for n, p in held.items():
        print(f'{n}: {"same bytes" if n not in diff else "DIFFERENT"} ({sha(p)[:16]})')
    if diff:
        print(f'reproduce: FAIL ({len(diff)} of {len(held)} files differ: {", ".join(diff)})')
        sys.exit(1)
    print(f'reproduce: PASS ({len(held)} of {len(held)} files made again byte for byte)')


if __name__ == '__main__':
    main()
