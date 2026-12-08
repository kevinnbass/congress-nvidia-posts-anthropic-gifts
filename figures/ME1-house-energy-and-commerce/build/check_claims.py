#!/usr/bin/env python3
"""The claims against the record. For every sentence of claims.tsv: (a) every id in rests_on is a row of record.tsv (column id)
or of elements.tsv (column element_id), or a table of record/ (record/FILE) or a row of one (record/FILE#CODE: a row whose
column code is CODE); (b) every number in the sentence (amounts, counts, shares, years) is a number of record.tsv (value or
printed), of a drawn string in elements.tsv, or of a cell of a table in record/; (c) every name in the names column stands in
the sentence and is drawn on the figure. Then one planted fault: the first number of the first sentence changed to 999,999 in
memory must be rejected (a run that stops with an error is not counted). Reads only; writes nothing.
Usage: python3 -I -B build/check_claims.py [--dir DIR]   (DIR holds record.tsv, elements.tsv, claims.tsv and record/; default:
this folder). Last line PASS or FAIL; exit 0 only on PASS."""
import csv, re, sys
from pathlib import Path

_ARGS = sys.argv[1:]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--dir',) for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --dir DIR)')
E = Path(_ARGS[_ARGS.index('--dir') + 1]) if '--dir' in _ARGS else Path(__file__).resolve().parent.parent
NUM = re.compile(r'(?<![\w.$])\$?\d[\d,]*(?:\.\d+)?%?')


def tsv(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def norm(tok):
    return tok.replace('$', '').replace(',', '').rstrip('%')


rec = tsv(E / 'record.tsv'); el = tsv(E / 'elements.tsv'); CL = tsv(E / 'claims.tsv')
ids = {r['id'] for r in rec} | {r['element_id'] for r in el}
tabs = {f'record/{p.name}': tsv(p) for p in sorted((E / 'record').glob('*.tsv'))}
corpus = [r['value'] for r in rec] + [r.get('printed', '') for r in rec] + [r['text'] for r in el]
corpus += [v for rows in tabs.values() for r in rows for v in r.values() if v]
nums = {norm(t) for s in corpus for t in NUM.findall(s or '')}
drawn = '\n'.join(r['text'] for r in el)


def run(cl):
    bad = []; nn = ni = nm = 0
    for c in cl:
        for i in filter(None, c['rests_on'].split(';')):
            ni += 1
            f, _, code = i.partition('#')
            if f in tabs:
                if code and not any(r.get('code') == code for r in tabs[f]):
                    bad.append(f"claim {c['n']}: no row with code {code} in {f}")
            elif i not in ids:
                bad.append(f"claim {c['n']}: id {i} is in neither record.tsv nor elements.tsv")
        for t in NUM.findall(c['sentence']):
            nn += 1
            if norm(t) not in nums:
                bad.append(f"claim {c['n']}: number {t} is in neither record.tsv nor elements.tsv nor record/")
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
    pbad = run(pl)[0]
    caught = any(b.startswith(f"claim {pl[0]['n']}: number 999,999") for b in pbad)
    print(f"plant: claim {pl[0]['n']}'s first number {first.group(0)} -> 999,999: {'rejected' if caught else 'NOT REJECTED'}")
except Exception as ex:
    caught = False
    print(f'plant: CRASHED ({type(ex).__name__}), not counted as rejected')
ok = not bad and caught
print(f"claims: {len(CL)} sentences; {nn} numbers, {ni} ids, {nm} names; failures {len(bad)}; planted fault {'rejected' if caught else 'NOT rejected'}: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
