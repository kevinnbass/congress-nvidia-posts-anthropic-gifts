#!/usr/bin/env python3
"""Checks claims.tsv against the record: every id a sentence cites is a row of record.tsv, of elements.tsv (cited as figure:<id>) or of elements_amounts.tsv (figure_amounts:<id>); every number
written in figures in a sentence is a number of a row it cites; every member's surname drawn on the grid that a sentence names is in a row it cites.
Numbers written in words are not tested. Then planted faults, each of which changes a number, must be rejected; a crash is
not counted as a fault caught.

Usage: python3 -I -B build/check_claims.py [--dir DIR]      (DIR holds record.tsv, elements.tsv and elements_amounts.tsv; default this folder)
Last line: 'claims: PASS (sentences N; problems 0; planted faults rejected N of N)' (exit 0) or 'claims: FAIL ...' (exit 1)."""
import argparse, copy, csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def rows(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def nums(s):
    return {m.group(0).replace(',', '').rstrip('.') for m in NUM.finditer(s)}


def check(claims, cells, surnames):
    probs = []
    for c in claims:
        ids = [i.strip() for i in c['rests_on'].split(';') if i.strip()]
        missing = [i for i in ids if i not in cells]
        if missing:
            probs.append(('ID', f"claim {c['n']}: no such row {missing}"))
        text = ' '.join(cells.get(i, '') for i in ids)
        have = nums(text)
        for n in sorted(nums(c['sentence'])):
            if n not in have:
                probs.append(('NUMBER', f"claim {c['n']}: {n} is in no row it cites"))
        for s in surnames:
            if re.search(r'\b' + re.escape(s) + r'\b', c['sentence']) and not re.search(r'\b' + re.escape(s) + r'\b', text):
                probs.append(('NAME', f"claim {c['n']}: {s} is in no row it cites"))
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=str(ROOT))
    d = Path(ap.parse_args().dir)
    rec = rows(d / 'record.tsv')
    cells = {r['id']: r['value'] + ' ' + r['printed'] for r in rec}      # a record row's value and the form it is printed in
    for pic, f in (('figure', 'elements.tsv'), ('figure_amounts', 'elements_amounts.tsv')):
        cells.update({f"{pic}:{r['element_id']}": r['text'] for r in rows(d / f)})
    surnames = sorted({r['text'] for r in rows(d / 'elements.tsv') if r['kind'] == 'name' and r['element_id'].endswith('.nm')})
    claims = rows(ROOT / 'claims.tsv')
    real = check(claims, cells, surnames)
    for code, msg in real:
        print(f'  problem: {code}: {msg}')
    PLANTS = [('a dollar amount in a sentence changed ($45,500 to $45,600)', 'NUMBER', lambda C, K: [c.update(sentence=c['sentence'].replace('$45,500', '$45,600')) for c in C]),
              ('a count in a sentence changed (14 of the 25 to 15 of the 25)', 'NUMBER', lambda C, K: [c.update(sentence=c['sentence'].replace('14 of the 25', '15 of the 25')) for c in C]),
              ("the record's value behind a sentence changed (the employees' total to $261,892.15)", 'NUMBER', lambda C, K: K.update({'E_SUM': '261892.15', 'figure:tri.E.v': '$261,892.15'}))]
    caught = 0
    for what, want, f in PLANTS:
        C, K = copy.deepcopy(claims), dict(cells)
        try:
            f(C, K)
            codes = sorted({c for c, _m in check(C, K, surnames)})
            ok = want in codes
            print(f'  planted fault: {what}: {"rejected" if ok else "NOT REJECTED"} (wanted {want}; codes seen {codes})')
        except Exception as ex:
            ok = False
            print(f'  planted fault: {what}: CRASHED, not counted ({type(ex).__name__}: {ex})')
        caught += ok
    good = not real and caught == len(PLANTS)
    print(f'claims: {"PASS" if good else "FAIL"} (sentences {len(claims)}; problems {len(real)}; planted faults rejected {caught} of {len(PLANTS)})')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
