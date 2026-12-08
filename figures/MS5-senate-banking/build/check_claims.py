#!/usr/bin/env python3
"""Checks claims.tsv against the record: every id a sentence cites is a row of record.tsv or of elements.tsv; every number
written in figures in a sentence is a number of a row it cites; every member's surname in a sentence is in a row it cites.
Numbers written in words are not tested. Then planted faults, each of which changes a number, must be rejected; a crash is
not counted as a fault caught.

Usage: python3 -I -B build/check_claims.py [--dir DIR]      (DIR holds record.tsv and elements.tsv; default this folder)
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
    cells = {r['id']: r['value'] for r in rec}
    cells.update({r['element_id']: r['text'] for r in rows(d / 'elements.tsv')})
    surnames = sorted({r['value'].split()[-1] for r in rec if r['id'].endswith('.name') or r['id'].endswith('.senator')})
    claims = rows(ROOT / 'claims.tsv')
    real = check(claims, cells, surnames)
    for code, msg in real:
        print(f'  problem: {code}: {msg}')
    PLANTS = [('a dollar amount in a sentence changed ($861,208 to $861,209)', 'NUMBER', lambda C, K: [c.update(sentence=c['sentence'].replace('$861,208', '$861,209')) for c in C]),
              ('a count in a sentence changed (21 of the 24 to 22 of the 24)', 'NUMBER', lambda C, K: [c.update(sentence=c['sentence'].replace('21 of the 24', '22 of the 24')) for c in C]),
              ("the record's value behind a sentence changed (the owners' total to $3,501,841.12)", 'NUMBER', lambda C, K: K.update({'T.owners_label': '$3,501,841.12', 'T.owners_usd': '3501841.12'}))]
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
