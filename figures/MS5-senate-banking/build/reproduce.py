#!/usr/bin/env python3
"""Rebuilds this folder's tables and its picture into a new folder from this folder's record/ alone, runs the checks there,
and compares every rebuilt file with the one here, byte for byte. Where the folder stands in the repository tree it also
writes differences_from_the_study.tsv again (build/differences.py reads the study's tables two folders up) and compares it.

Usage: python3 -I -B build/reproduce.py --out DIR      (DIR must not exist; nothing is removed or overwritten)
Prints each step's last line, then one line per compared file ('same' or 'DIFFERS'), then 'REPRODUCED' (exit 0) or
'NOT REPRODUCED' (exit 1). Each step's whole output is kept in DIR/logs/."""
import argparse, hashlib, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / 'build'
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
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
ok &= step('build', [B / 'build.py', '--record', out / 'record.tsv', '--outdir', out])
ok &= step('derive_tables', [B / 'derive_tables.py', '--record', out / 'record.tsv', '--outdir', out])
ok &= step('check', [B / 'check.py', '--dir', out])
ok &= step('check_claims', [B / 'check_claims.py', '--dir', out])
FILES = ['record.tsv', 'elements.tsv', 'render_log.tsv', 'rows.tsv', 'facts.tsv', 'figure.png']
if (ROOT.parent.parent / 'data' / 'money' / 'member_totals.tsv').is_file():
    ok &= step('differences', [B / 'differences.py', '--out', out / 'differences_from_the_study.tsv'])
    FILES.append('differences_from_the_study.tsv')
else:
    print("differences: not run (the study's tables are not two folders up)")
for f in FILES:
    same = (out / f).is_file() and sha(out / f) == sha(ROOT / f)
    print(f'{f}: {"same" if same else "DIFFERS"}')
    ok &= same
print('REPRODUCED' if ok else 'NOT REPRODUCED')
sys.exit(0 if ok else 1)
