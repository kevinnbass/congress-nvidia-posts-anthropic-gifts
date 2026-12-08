#!/usr/bin/env python3
"""Tests claims.tsv: every id a sentence cites is a row of record.tsv; every number written in figures in a sentence is the
printed value of a row it cites, or a part of one (the day of a date); every row it cites is drawn on the picture (an element of
elements.tsv names it, or a drawn text holds its printed value). Numbers written in words and the words of a sentence are not
tested. Then it makes each planted fault of its list in memory and counts it as rejected only when the test ran through and
found it.

Usage: python3 -I -B build/check_claims.py --dir DIR      (record.tsv and elements.tsv from DIR, else from this folder)
Prints each problem, then: claims: PASS|FAIL (sentences N; problems N; planted faults rejected N of N)."""
import argparse
import csv
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent


def rd(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def test(claims, R, E):
    probs = []
    drawn = ' | '.join(e['text'] for e in E)
    named = {e['record_id'] for e in E}
    for c in claims:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        for i in ids:
            if i not in R:
                probs.append(f'claim {c["n"]}: {i} is not a row of record.tsv')
            elif i not in named and R[i]['printed'] not in drawn:
                probs.append(f'claim {c["n"]}: {i} ({R[i]["printed"]}) is not drawn')
        parts = set()
        for i in ids:
            if i in R:
                parts |= set(re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', R[i]['printed']))
                parts.add(R[i]['printed'])
        for num in re.findall(r'\$?\d+(?:,\d{3})*(?:\.\d+)?', c['sentence']):
            if num not in parts and num.lstrip('$') not in parts:
                probs.append(f'claim {c["n"]}: {num} is not the printed value of a row it cites')
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    d = Path(a.dir)
    pick = lambda name: d / name if (d / name).is_file() else FOLDER / name
    claims = rd(FOLDER / 'claims.tsv')
    R = {r['id']: r for r in rd(pick('record.tsv'))}
    E = rd(pick('elements.tsv'))
    probs = test(claims, R, E)
    for p in probs:
        print('PROBLEM', p)
    plants = [('a dollar amount in a sentence changed ($7,147,847.98 to $7,147,847.99)', 'sentence', '$7,147,847.98', '$7,147,847.99'),
              ('a count in a sentence changed (62 of 100 to 63 of 100)', 'sentence', '62 of 100', '63 of 100'),
              ('the record\'s value behind a sentence changed (ANY_house printed 151)', 'record', 'ANY_house', '151')]
    caught = 0
    for i, (what, where, old, new) in enumerate(plants, 1):
        try:
            cl = [dict(c) for c in claims]
            RR = {k: dict(v) for k, v in R.items()}
            if where == 'sentence':
                hit = [c for c in cl if old in c['sentence']]
                hit[0]['sentence'] = hit[0]['sentence'].replace(old, new)
            else:
                RR[old]['printed'] = new
            ok = bool(test(cl, RR, E))
        except Exception:
            ok = False
        caught += ok
        print(f'planted {i} ({what}): {"rejected" if ok else "NOT REJECTED"}')
    good = not probs and caught == len(plants)
    print(f'claims: {"PASS" if good else "FAIL"} (sentences {len(claims)}; problems {len(probs)}; planted faults rejected {caught} of {len(plants)})')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
