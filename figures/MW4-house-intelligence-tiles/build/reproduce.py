#!/usr/bin/env python3
"""Rebuilds the two pages, their elements tables and (with --render) the two pictures and their measured layouts into a new
folder from this folder's record/ and record.tsv alone, runs build/check.py there, and compares every rebuilt file with
the one here, byte for byte.

Usage: python3 -I -B build/reproduce.py --out DIR [--render [--chrome PATH]]      (DIR must not exist; nothing is removed or overwritten)
Prints each step's last line, then one line per compared file ('same' or 'DIFFERS'), then 'REPRODUCED' (with --render) or
'REPRODUCED: the pages and tables; the pictures were not rendered' (without), exit 0, or 'NOT REPRODUCED' (exit 1).
Each step's whole output is kept in DIR/logs/."""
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
ok &= step('build', [B / 'build.py', '--outdir', out] + (['--render'] if a.render else []) + (['--chrome', a.chrome] if a.render and a.chrome else []))
ok &= step('check', [B / 'check.py', '--dir', out])
FILES = ['figure.html', 'figure_dark.html', 'elements.tsv', 'elements_dark.tsv'] + (['layout.tsv', 'layout_dark.tsv', 'figure.png', 'figure_dark.png'] if a.render else [])
for f in FILES:
    same = (out / f).is_file() and sha(out / f) == sha(ROOT / f)
    print(f'{f}: {"same" if same else "DIFFERS"}')
    ok &= same
if not a.render:
    print('figure.png, figure_dark.png: not rendered (no --render); the pages they are rendered from are compared above')
print(('REPRODUCED' if a.render else 'REPRODUCED: the pages and tables; the pictures were not rendered') if ok else 'NOT REPRODUCED')
sys.exit(0 if ok else 1)
