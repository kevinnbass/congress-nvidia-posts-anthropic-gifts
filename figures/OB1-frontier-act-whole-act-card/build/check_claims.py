"""Tests claims.tsv (the sentences of the two texts that go with the card that carry a number, a name or a quotation) against
record.tsv, sources.tsv and quotes.tsv, then plants faults, each of which must be refused:
- every id a row rests on is a row of record.tsv or of sources.tsv;
- every number a sentence prints outside its quotation marks (a dollar amount, a power of ten, a count, a number of years) is the
  value of a record row it rests on; "second" is a place of 2, "a third" a share between 0.30 and 0.37, "a tenth" a power of ten one
  lower than the one it is set against;
- every quotation piece of three words or more stands in a row of quotes.tsv whose source the sentence rests on;
- a sentence that rests on a post names the post's address and its first words;
- a sentence that says Anthropic drafted or wrote the bill Sacks writes of rests on a post of Sacks's and on Dario Amodei's own post
  (X4), or says "Sacks says";
- no gift is said to be "from Anthropic", and none of: targeted, chosen, courted, rewarded, bought, because.
Usage: python3 -I -B build/check_claims.py   (reads only; prints a last line PASS or FAIL)"""
import re
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because')


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load():
    return {n: (F / n).read_text() for n in ('claims.tsv', 'record.tsv', 'sources.tsv', 'quotes.tsv')}


def ids(rests):
    return [x.split(' (')[0].strip() for x in rests.split('; ') if x.strip()]


def test(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    S = {r['source_id']: r for r in tsv(d['sources.tsv'])}
    Q = tsv(d['quotes.tsv'])
    faults, n = [], 0
    for c in tsv(d['claims.tsv']):
        n += 1
        s, rs = c['sentence'], ids(c['rests_on'])
        tag = f"claim {c['n']}"
        for i in rs:
            if i not in R and i not in S:
                faults.append(f'{tag}: rests on {i}, which is no row of record.tsv or sources.tsv')
        vals = [R[i] for i in rs if i in R]
        outside = re.sub(r'"[^"]*"', ' ', s)
        for m in re.finditer(r'\$[0-9][0-9,]*|10\^[0-9]+|\b[0-9][0-9,]*\b(?! years)|\b[0-9]+(?= years)', outside):
            tok = m.group(0)
            if re.fullmatch(r'30', tok) and 'Nov. 30' in outside:
                continue
            num = tok.replace('$', '').replace(',', '')
            if not any(num == v or (re.fullmatch(r'[0-9.]+', v) and '.' in v and num == str(int(float(v)))) for v in vals):
                faults.append(f'{tag}: {tok} is no value it rests on')
        if re.search(r'(?i)\bsecond\b', outside) and R.get('OB.rank') != '2':
            faults.append(f'{tag}: second, but the place is {R.get("OB.rank")}')
        if re.search(r'(?i)\ba third\b', outside):
            sh = int(R['H.with']) / int(R['H.n'])
            if not 0.30 <= sh <= 0.37:
                faults.append(f'{tag}: a third, but the share is {sh:.3f}')
        if re.search(r'(?i)\ba tenth\b', outside):
            a, b = R.get('B.fm', ''), R.get('X.sacks_frontier', '')
            if not (a.startswith('10^') and b.startswith('10^') and int(b[3:]) - int(a[3:]) == 1):
                faults.append(f'{tag}: a tenth, but {a} against {b}')
        for span in re.findall(r'"([^"]*)"', s):
            for p in span.split('...'):
                p = p.strip(' ;,')
                if len(p.split()) < 3:
                    continue
                if not any(p in q['quotation'] and (q['source_id'] in rs or (q['source_id'] in ('B1', 'B3') and 'B1' in rs)) for q in Q):
                    faults.append(f'{tag}: quotation in no row of quotes.tsv from a source it rests on: {p[:50]}')
        for i in rs:
            if i in ('X1', 'X2', 'X3', 'X4'):
                addr = S[i]['public_address']
                first = re.search(r'first words: "([^"]+)"', S[i]['what'])
                if addr not in c['rests_on'] or not first or first.group(1) not in c['rests_on']:
                    faults.append(f'{tag}: rests on a post without its address and first words')
        if re.search(r"Anthropic drafted|Anthropic wrote|Anthropic's 10\^25", s) and 'Sacks says' not in s and not (
                'X4' in rs and ('X1' in rs or 'X2' in rs)):
            faults.append(f'{tag}: says Anthropic wrote the bill without both posts it rests on')
        if re.search(r"(?i)\b(?:gifts?|dollars|\$[0-9][0-9,]*)\b[^.]{0,60}?\bfrom Anthropic\b(?!'s)", s):
            faults.append(f'{tag}: a gift said to be from Anthropic')
        for w in REFUSED:
            if re.search(r'(?i)\b' + w + r'\b', s):
                faults.append(f'{tag}: refused word {w}')
    return n, faults


def sub(d, key, a, b):
    if a not in d[key]:
        raise SystemExit(f'planted fault could not be placed: {a[:40]}')
    return dict(d, **{key: d[key].replace(a, b, 1)})


PLANTS = [
    ('a number moved', lambda d: sub(d, 'claims.tsv', '$102,257 in gifts', '$120,257 in gifts')),
    ('a gift said to be from Anthropic', lambda d: sub(d, 'claims.tsv', "from Anthropic's employees", "from Anthropic")),
    ('Anthropic said to have drafted the bill on one post only', lambda d: sub(d, 'claims.tsv', '; X4 (post of Dec. 6, 2026', '; (post of Dec. 6, 2026')),
    ('a refused word', lambda d: sub(d, 'claims.tsv', 'Second in the entire House.', 'Second in the entire House, because of it.')),
    ('a quotation changed', lambda d: sub(d, 'claims.tsv', '"imprisoned not more than 10 years"', '"imprisoned not more than 20 years"')),
    ('a post without its first words', lambda d: sub(d, 'claims.tsv', 'first words "In his latest essay, Dario claims"', 'first words')),
    ('a place moved', lambda d: sub(d, 'record.tsv', 'OB.rank\t2', 'OB.rank\t3')),
    ('a rest that is no row', lambda d: sub(d, 'claims.tsv', '\tOB.all\n', '\tOB.everything\n')),
]


def main():
    d = load()
    n, faults = test(d)
    print(f'claims: {n} sentences, {len(faults)} faults')
    for x in faults:
        print('  FAULT', x)
    refused = 0
    for what, plant in PLANTS:
        if test(plant(d))[1]:
            refused += 1
        else:
            print('  PLANTED FAULT NOT REFUSED:', what)
    print(f'planted faults: {refused} of {len(PLANTS)} refused')
    ok = not faults and refused == len(PLANTS)
    print('check_claims:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
