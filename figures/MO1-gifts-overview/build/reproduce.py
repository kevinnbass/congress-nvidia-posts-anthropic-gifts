#!/usr/bin/env python3
"""Rebuilds record.tsv, elements.tsv, figure.html, differences_from_the_all_committees_entry.tsv and (with --render) figure.png into a new folder from the repository's tables
and this folder's record/ and build/, runs the two checks there, and compares every rebuilt file with the one here, byte for byte.
With --self-test it then plants one fault in a copy of the study's money table, rebuilds from the copy, and counts the fault as
caught only when every step ran and a value the figure prints changed.

Usage: python3 -I -B build/reproduce.py --out DIR [--self-test] [--render [--chrome PATH]] [--root DIR]
DIR must not exist (the script makes it; nothing is removed or overwritten; the checks write their planted copies under it and alter
only those).
Prints each step's last line, one line per compared file (same or DIFFERS), then REPRODUCED (with --render) or
'REPRODUCED: the tables and the page; the picture was not rendered' (without), exit 0, or NOT REPRODUCED, exit 1.
Each step's whole output is kept in DIR/logs/."""
import argparse
import csv
import hashlib
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
B = FOLDER / 'build'
INPUTS = ['data/members/members.tsv', 'data/members/committee_rosters.tsv', 'data/money/member_totals.tsv', 'METHODS.md',
          'data/committees/MA1-all-committees/chamber_changes.tsv', 'data/committees/MA1-all-committees/chambers.tsv',
          'data/committees/MA1-all-committees/gifts_by_committee.tsv']
SELF_TESTS = ['one dollar added to the gifts of the first senator with a gift, in a copy of data/money/member_totals.tsv']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    ap.add_argument('--root', default=str(FOLDER.parent.parent))
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        print(f'{out} exists; give a new folder')
        sys.exit(1)
    out.mkdir(parents=True)
    (out / 'logs').mkdir()
    root = Path(a.root).resolve()
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    ok = True

    def step(name, args, log_dir):
        r = subprocess.run([sys.executable, '-I', '-B'] + [str(x) for x in args], capture_output=True, text=True)
        with open(log_dir / f'{name}.txt', 'x', encoding='utf-8') as fh:
            fh.write(r.stdout + r.stderr)
        last = (r.stdout.strip().split('\n') or [''])[-1]
        return r.returncode == 0, last

    render = (['--render'] + (['--chrome', a.chrome] if a.chrome else [])) if a.render else []
    for name, args in (('make_record', [B / 'make_record.py', '--out', out / 'record.tsv', '--root', root]),
                       ('build', [B / 'build.py', '--record', out / 'record.tsv', '--outdir', out] + render),
                       ('differences', [B / 'differences.py', '--record', out / 'record.tsv', '--out',
                                        out / 'differences_from_the_all_committees_entry.tsv', '--root', root]),
                       ('check', [B / 'check.py', '--dir', out, '--root', root]),
                       ('check_claims', [B / 'check_claims.py', '--dir', out])):
        good, last = step(name, args, out / 'logs')
        print(f'{name}: exit {0 if good else 1}: {last}')
        ok &= good
    for f in ['record.tsv', 'elements.tsv', 'figure.html', 'differences_from_the_all_committees_entry.tsv'] + (['figure.png'] if a.render else []):
        same = (out / f).is_file() and sha(out / f) == sha(FOLDER / f)
        print(f'{f}: {"same" if same else "DIFFERS"}')
        ok &= same
    if not a.render:
        print('figure.png: not rendered (no --render); the page it is rendered from is compared above')

    if a.self_test:
        held = {r['id']: r['printed'] for r in csv.DictReader(open(FOLDER / 'record.tsv', encoding='utf-8', newline=''), delimiter='\t')}
        for i, what in enumerate(SELF_TESTS, 1):
            base = out / 'self_test' / str(i)
            croot = base / 'root'
            for p in INPUTS:
                (croot / p).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / p, croot / p)
            mem = {r['bioguide']: r for r in csv.DictReader(open(croot / INPUTS[0], encoding='utf-8', newline=''), delimiter='\t')}
            path = croot / 'data/money/member_totals.tsv'
            lines = path.read_text(encoding='utf-8').split('\n')
            head = lines[0].split('\t')
            ci = head.index('anthropic_employee_all')
            for j, line in enumerate(lines[1:], 1):
                cells = line.split('\t')
                if len(cells) > ci and mem.get(cells[0], {}).get('chamber') == 'Senate' and Decimal(cells[ci]) > 0:
                    cells[ci] = f'{Decimal(cells[ci]) + 1:.2f}'
                    lines[j] = '\t'.join(cells)
                    break
            path.write_text('\n'.join(lines), encoding='utf-8')
            (base / 'logs').mkdir()
            ran = True
            for name, args in (('make_record', [B / 'make_record.py', '--out', base / 'record.tsv', '--root', croot]),
                               ('build', [B / 'build.py', '--record', base / 'record.tsv', '--outdir', base])):
                good, _ = step(name, args, base / 'logs')
                ran &= good
            differ = 0
            if ran:
                rows = {r['id']: r['printed'] for r in csv.DictReader(open(base / 'record.tsv', encoding='utf-8', newline=''), delimiter='\t')}
                drawn = {r['record_id'] for r in csv.DictReader(open(base / 'elements.tsv', encoding='utf-8', newline=''), delimiter='\t')}
                differ = sum(1 for k in drawn if rows.get(k) != held.get(k))
            caught = ran and differ > 0
            print(f'{"PASS" if caught else "FAIL"} | self-test {i} ({what}): '
                  + (f'every step ran; {differ} values the figure prints differ' if ran else 'a step failed, so the fault is not counted as caught'))
            ok &= caught
    if ok:
        print('REPRODUCED' if a.render else 'REPRODUCED: the tables and the page; the picture was not rendered')
    else:
        print('NOT REPRODUCED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
