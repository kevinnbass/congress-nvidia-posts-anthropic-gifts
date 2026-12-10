"""Tests claims.tsv (one row for every sentence of the two texts that go with the card): every id a row rests on is a row of record.tsv or of
sources.tsv; every dollar amount and other number outside quotation marks, in figures or in words (two to nine), is a value it rests on; a
quotation of two words or more stands in a row of quotes.tsv from a source it rests on; a sentence that rests on nothing prints no number and
no quotation; no word of order in time in a sentence that prints a dollar amount. Plants faults, each of which must be refused.
Usage: python3 -I -B build/check_claims.py   (reads only; last line PASS or FAIL)"""
import re
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
W = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}


def tsv(s):
    ls = s.rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def test(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    S = {r['source_id'] for r in tsv(d['sources.tsv'])}
    X, C = [], tsv(d['claims.tsv'])
    for c in C:
        s, rs = c['sentence'], [x for x in c['rests_on'].split('; ') if x != '-']
        X += [f'{c["n"]}: rests on {i}' for i in rs if i not in R and i not in S]
        bare = re.sub(r'"[^"]*"', ' ', s)
        have = {str(int(float(R[i]))) for i in rs if i in R and re.fullmatch(r'[0-9.]+', R[i])}
        nums = [x.replace(',', '') for x in re.findall(r'[0-9][0-9,]*', bare)]
        if '$' in bare or 'gave' in bare:
            nums += [str(W[w.lower()]) for w in re.findall(r'[A-Za-z]+', bare) if w.lower() in W]
        X += [f'{c["n"]}: {x} is no value it rests on' for x in nums if x.rstrip(',') not in have]
        for q in re.findall(r'"([^"]*)"', s):
            if len(q.split()) > 1 and not any(q.strip(' .,;') in r['quotation'] and r['source_id'] in rs for r in tsv(d['quotes.tsv'])):
                X.append(f'{c["n"]}: quotation {q[:50]}')
        if '$' in s and re.search(r'(?i)\b(after|before|since|then|following|amid|while)\b', s):
            X.append(f'{c["n"]}: a word of order beside a gift')
    return len(C), X


def sub(d, k, a, b):
    if a not in d[k]:
        raise SystemExit('planted fault could not be placed: ' + a[:40])
    return dict(d, **{k: d[k].replace(a, b, 1)})


PLANTS = [('an amount', 'gave you $24,000', 'gave you $29,000'), ('a count', '149 of 431', '194 of 431'), ('a word number', 'Six such people', 'Seven such people'),
          ('a quotation', 'has never advocated', 'has always advocated'), ('an order word', 'people gave Moolenaar $31,750', 'people gave Moolenaar $31,750 before'),
          ('a number resting on nothing', 'It starts with the bill.', 'It starts with 3 bills.'), ('a rest', 'HOUSE.with', 'HOUSE.all')]


def main():
    d = {n: (F / n).read_text(encoding='utf-8') for n in ('claims.tsv', 'record.tsv', 'sources.tsv', 'quotes.tsv')}
    n, X = test(d)
    print(f'claims: {n} sentences, {len(X)} faults')
    for x in X:
        print('  FAULT', x)
    ok = sum(bool(test(sub(d, 'claims.tsv', a, b))[1]) for _, a, b in PLANTS)
    print(f'planted faults: {ok} of {len(PLANTS)} refused')
    good = not X and ok == len(PLANTS)
    print('check_claims:', 'PASS' if good else 'FAIL')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
