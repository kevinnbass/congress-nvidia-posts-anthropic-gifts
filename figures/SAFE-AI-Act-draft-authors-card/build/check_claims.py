"""Tests claims.tsv: the sentences of the two texts that go with the card (LONG, the long post, and CLAIM, the short one; the texts
themselves are not in this folder) that carry a number, a name or a quotation, each with the ids it rests on.
For each row: every id it rests on is a row of record.tsv, sources.tsv or quotes.tsv; every number outside its quotation marks is a
number of a record.tsv row it rests on ("$100 million" is 100,000,000; "Four" is 4); every quotation piece of two words or more stands
in a row of quotes.tsv from a source it rests on; a row that names a gift says "people who list Anthropic as their employer" or "such
gift" or rests on that row; the same word scan as build/check.py. Then planted faults, each of which must be refused.
Usage: python3 -I -B build/check_claims.py [--folder <entry folder>]   (reads only; last line PASS or FAIL)"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'coordinated', 'concerted', 'organised', 'organized',
           'orchestrated', 'bundled', 'in lockstep', 'on cue', 'her primary', 'on the ballot')
SPELLED = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def numbers_of(value):
    out = set()
    for tok in re.findall(r'[0-9][0-9,]*(?:\.[0-9]+)?', value):
        out.add(int(float(tok.replace(',', ''))))
    return out


def test(rows, R, S, Q):
    faults = []
    for r in rows:
        ids = [x.strip() for x in r['rests_on'].split(';') if x.strip()]
        for i in ids:
            if i not in R and i not in S and i not in Q:
                faults.append(f'{r["claim_id"]}: rests on {i}, which no table holds')
        s = r['sentence']
        outside = re.sub(r'"[^"]*"', ' ', s)
        allowed = set()
        for i in ids:
            if i in R:
                allowed |= numbers_of(R[i]['value'])
        for m in re.finditer(r'\$?([0-9][0-9,]*)(?:st|nd|rd|th)?( million)?', outside):
            n = int(m.group(1).replace(',', '')) * (1000000 if m.group(2) else 1)
            if n not in allowed:
                faults.append(f'{r["claim_id"]}: {m.group(0)} is no value it rests on')
        for w, n in SPELLED.items():
            if re.search(r'\b' + w + r'\b', outside, re.I) and n not in allowed:
                faults.append(f'{r["claim_id"]}: "{w}" is no value it rests on')
        srcs = {Q[i]['source_id'] for i in ids if i in Q} | {i for i in ids if i in S}
        for span in re.findall(r'"([^"]*)"', s):
            for p in span.split('...'):
                p = p.strip(' ,;')
                if len(p.split()) >= 2 and not any(p.rstrip('.') in q['words'] and q['source_id'] in srcs for q in Q.values()):
                    faults.append(f'{r["claim_id"]}: quotation not in quotes.tsv from a source it rests on: "{p[:60]}"')
        if re.search(r'\bgifts?\b', outside) and not ('people who list Anthropic as their employer' in s or 'such gift' in s or 'G.count' in ids):
            faults.append(f'{r["claim_id"]}: a gift without its kind')
        if re.search(r'\bfrom Anthropic\b', s):
            faults.append(f'{r["claim_id"]}: "from Anthropic"')
        for w in REFUSED:
            if re.search(r'\b' + re.escape(w) + r'\b', s, re.I):
                faults.append(f'{r["claim_id"]}: "{w}"')
    return faults


PLANTS = [
    ("Beyer's committees received $40,000", "Beyer's committees received $45,000"),
    ('30th of the 431', '29th of the 431'),
    ('Four members stand at that figure.', 'Five members stand at that figure.'),
    ('"the applicable notice period is 30 days."', '"the notice period is 30 days."'),
    ('Jacobs received no such gift.', 'Jacobs received no such gift because she did not ask.'),
    ("Maloy's campaign committee received $35,000 from the same kind of givers.", "Maloy's campaign committee received $35,000 in gifts."),
    ('149 of the 431', '149 of the 433'),
    ('Jacobs received no such gift.', 'Jacobs received no such gift from Anthropic.'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE.parent))
    a = ap.parse_args()
    F = Path(a.folder)
    R = {r['id']: r for r in tsv((F / 'record.tsv').read_text(encoding='utf-8'))}
    S = {r['source_id']: r for r in tsv((F / 'sources.tsv').read_text(encoding='utf-8'))}
    Q = {r['quote_id']: r for r in tsv((F / 'quotes.tsv').read_text(encoding='utf-8'))}
    rows = tsv((F / 'claims.tsv').read_text(encoding='utf-8'))
    faults = test(rows, R, S, Q)
    for f in faults:
        print('FAULT', f)
    print(f'claims: {len(rows)} sentences, {len(faults)} faults')
    refused = 0
    for old, new in PLANTS:
        hit = [i for i, r in enumerate(rows) if old in r['sentence']]
        if not hit:
            print(f'PLANT NOT PLACED {old!r}')
            continue
        e = [dict(r) for r in rows]
        e[hit[0]]['sentence'] = e[hit[0]]['sentence'].replace(old, new, 1)
        if test(e, R, S, Q):
            refused += 1
        else:
            print(f'PLANT NOT REFUSED {new!r}')
    print(f'planted faults: {refused} of {len(PLANTS)} refused')
    ok = not faults and refused == len(PLANTS)
    print(f'check_claims: {"PASS" if ok else "FAIL"}')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
