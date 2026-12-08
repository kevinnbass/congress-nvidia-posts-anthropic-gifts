#!/usr/bin/env python3
"""Rebuilds this folder's tables, the two HTML pages and (with --render) the two pictures into a new folder from this folder's record/ alone, runs the checks there,
and compares every rebuilt file with the one here, byte for byte.

Usage: python3 -I -B build/reproduce.py --out DIR [--render [--chrome PATH]]      (DIR must not exist; nothing is removed or overwritten)
Prints each step's last line, then one line per compared file ('same' or 'DIFFERS'), then 'REPRODUCED' (with --render) or
'REPRODUCED: the tables and the pages; the pictures were not rendered' (without), exit 0, or 'NOT REPRODUCED' (exit 1). Each step's whole output is kept in DIR/logs/."""
import argparse, hashlib, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / 'build'
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--render', action='store_true', help='also render the two pictures (needs Playwright and a Chromium)')
ap.add_argument('--chrome', default=None, help='the browser program build/build.py --render starts')
a = ap.parse_args()
out = Path(a.out).resolve()
out.mkdir(parents=True)          # refuses a folder that exists
(out / 'logs').mkdir()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def step(name, args):
    r = subprocess.run([sys.executable, '-I', '-B'] + [str(x) for x in args], capture_output=True, text=True)
    with open(out / 'logs' / f'{name}.txt', 'x', encoding='utf-8') as fh:
        fh.write(r.stdout + r.stderr)
    last = (r.stdout.strip().split('\n') or [''])[-1]
    print(f'{name}: exit {r.returncode}: {last}')
    return r.returncode == 0


ok = True
ok &= step('make_record', [B / 'make_record.py', '--out', out / 'record.tsv'])
ok &= step('build', [B / 'build.py', '--record', out / 'record.tsv', '--outdir', out] + (['--render'] if a.render else []) + (['--chrome', a.chrome] if a.render and a.chrome else []))
ok &= step('derive_tables', [B / 'derive_tables.py', '--record', out / 'record.tsv', '--outdir', out])
ok &= step('check', [B / 'check.py', '--dir', out])
ok &= step('check_claims', [B / 'check_claims.py', '--dir', out])
FILES = ['record.tsv', 'elements.tsv', 'elements_amounts.tsv', 'figure.html', 'figure_amounts.html', 'rows.tsv', 'facts.tsv'] + (['figure.png', 'figure_amounts.png'] if a.render else [])
for f in FILES:
    same = (out / f).is_file() and sha(out / f) == sha(ROOT / f)
    print(f'{f}: {"same" if same else "DIFFERS"}')
    ok &= same
if not a.render:
    print('figure.png, figure_amounts.png: not rendered (no --render); the pages they are rendered from are compared above')
print(('REPRODUCED' if a.render else 'REPRODUCED: the tables and the pages; the pictures were not rendered') if ok else 'NOT REPRODUCED')
sys.exit(0 if ok else 1)
