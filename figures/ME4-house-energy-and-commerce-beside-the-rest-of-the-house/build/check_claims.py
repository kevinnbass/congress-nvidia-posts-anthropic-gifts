#!/usr/bin/env python3
"""The claims against the record. For every sentence of claims.tsv (in this folder): (a) every id in rests_on is a row of
record.tsv (column id) or of elements.tsv (column element_id); (b) every number in the sentence (amounts, counts, shares, years,
p values) is a number of record.tsv (value or printed) or of a drawn string in elements.tsv; (c) every name in the names column
stands in the sentence and is drawn on the figure. Then one planted fault: the first number of the first sentence changed to
999,999 in memory must be rejected (a run that stops with an error is not counted). Reads only; writes nothing.
Usage: python3 -I -B build/check_claims.py [--dir DIR]   (DIR holds record.tsv and elements.tsv; default: this folder).
Last line PASS or FAIL; exit 0 only on PASS."""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_A = sys.argv[1:]
if len(_A) % 2 or any(a != '--dir' for a in _A[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --dir DIR)')
E = Path(_A[_A.index('--dir') + 1]) if '--dir' in _A else ROOT
NUM = re.compile(r'(?<![\w.$])\$?\d[\d,]*(?:\.\d+)?%?')


def tsv(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def norm(tok):
    t = tok.replace('$', '').replace(',', '').rstrip('%')
    return t.rstrip('.') if t.endswith('.') else t


rec = tsv(E / 'record.tsv'); el = tsv(E / 'elements.tsv'); CL = tsv(ROOT / 'claims.tsv')
ids = {r['id'] for r in rec} | {r['element_id'] for r in el}
corpus = [r['value'] for r in rec] + [r['printed'] for r in rec] + [r['what'] for r in rec] + [r['text'] for r in el]
nums = {norm(t) for s in corpus for t in NUM.findall(s or '')}
drawn = '\n'.join(r['text'] for r in el)


def run(cl):
    bad = []; nn = ni = nm = 0
    for c in cl:
        for i in filter(None, c['rests_on'].split(';')):
            ni += 1
            if i not in ids:
                bad.append(f"claim {c['n']}: id {i} is in neither record.tsv nor elements.tsv")
        for t in NUM.findall(c['sentence']):
            nn += 1
            if norm(t) not in nums:
                bad.append(f"claim {c['n']}: number {t} is in neither record.tsv nor elements.tsv")
        for name in filter(None, c['names'].split(';')):
            nm += 1
            if name not in c['sentence'] or name not in drawn:
                bad.append(f"claim {c['n']}: name {name!r} not in the sentence or not drawn")
    return bad, nn, ni, nm


bad, nn, ni, nm = run(CL)
for b in bad:
    print(b)
pl = [dict(c) for c in CL]
first = NUM.search(pl[0]['sentence'])
pl[0]['sentence'] = pl[0]['sentence'][:first.start()] + '999,999' + pl[0]['sentence'][first.end():]
try:
    caught = any(b.startswith(f"claim {pl[0]['n']}: number 999,999") for b in run(pl)[0])
    print(f"plant: claim {pl[0]['n']}'s first number {first.group(0)} -> 999,999: {'rejected' if caught else 'NOT REJECTED'}")
except Exception as ex:
    caught = False
    print(f'plant: stopped with an error ({type(ex).__name__}), not counted as rejected')
ok = not bad and caught
print(f"claims: {len(CL)} sentences; {nn} numbers, {ni} ids, {nm} names; failures {len(bad)}; planted fault {'rejected' if caught else 'NOT rejected'}: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
