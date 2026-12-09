"""Tests claims.tsv: every sentence of the three texts that go with the card (CLAIM, the short post; LONG_TO_HIM, the long post that ends
on a question to the senator; LONG_TO_READERS, the long post that ends on a question to his readers). For each row: every id it rests on is a row of record.tsv or sources.tsv or a table of record/; every number outside quotation marks is a
value of a record.tsv row it rests on; every quoted piece of three words or more stands in a row of quotes.tsv; no refused word; no giver
is named (the givers' names are read from the lines as printed in record/). Then planted faults, each refused.
Usage: python3 -I -B build/check_claims.py      (reads this folder; writes nothing; last line PASS or FAIL)"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as C  # noqa: E402

E = C.E


def givers(T):
    out = set()
    for r in T['lines_first_filed_and_amended.tsv']:
        f = r['first_filed_line_as_printed_fields_split_by_bar'].split('|')
        out |= {x.strip().lower() for x in (f[7], f[8]) if len(x.strip()) > 2}
    return out


def test(CL, R, SRC, Qs, G):
    F = []
    for c in CL:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        have = set()
        for i in ids:
            if i in R:
                have |= C.tokens(R[i])
            elif i not in SRC and not (i.startswith('record/') and (E / i).exists()):
                F.append(f'claim {c["n"]}: rests on {i}, in neither record.tsv nor sources.tsv')
        bare = re.sub(r'"[^"]*"', '', c['sentence'])
        for t in C.tokens(bare):
            if t not in have:
                F.append(f'claim {c["n"]}: number {t} is no value it rests on')
        for q in C.quoted(c['sentence']):
            if len(q.split()) >= 3 and not any(q in x for x in Qs):
                F.append(f'claim {c["n"]}: quotation not in quotes.tsv')
        low = c['sentence'].lower()
        for w in C.REFUSED:
            if re.search(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', low):
                F.append(f'claim {c["n"]}: refused word "{w}"')
        for g in G:
            if re.search(r'(?<![a-z])' + re.escape(g) + r'(?![a-z])', low):
                F.append(f'claim {c["n"]}: names a giver')
    return F


def main():
    R = {r['id']: r['value'] for r in C.tsv(E / 'record.tsv')}
    SRC = {r['source_id'] for r in C.tsv(E / 'sources.tsv')}
    Qs = [q['quotation'] for q in C.tsv(E / 'quotes.tsv')]
    CL = C.tsv(E / 'claims.tsv')
    T = {p.name: C.tsv(p) for p in sorted((E / 'record').glob('*.tsv'))}
    G = givers(T)
    F = test(CL, R, SRC, Qs, G)
    for f in F:
        print('FAULT', f)
    print(f'claims: {len(CL)} sentences, {len(F)} faults (givers looked for: {len(G)} names)')
    import copy
    some_giver = sorted(G)[0]
    plants = []
    names = []
    for name, fn, mark in (('an id it rests on that is no row', lambda c: c.update(rests_on=c['rests_on'] + '; ZZ.none'), 'in neither'),
                           ('a number that is no value', lambda c: c.update(sentence=c['sentence'] + ' 9,999 more.'), 'is no value'),
                           ('a quotation not in quotes.tsv', lambda c: c.update(sentence=c['sentence'] + ' "the committee amended every line".'), 'quotation not'),
                           ('a refused word', lambda c: c.update(sentence=c['sentence'] + ' It was bought.'), 'refused word'),
                           ("a giver's name", lambda c: c.update(sentence=c['sentence'] + ' ' + some_giver.title() + ' gave.'), 'names a giver')):
        CL2 = copy.deepcopy(CL)
        fn(CL2[0])
        got = test(CL2, R, SRC, Qs, G)
        plants.append(any(mark in f for f in got))
        if plants[-1]:
            names.append(name)
    print(f'planted faults: {sum(plants)} of {len(plants)} refused, each by its own test ({"; ".join(names)})')
    ok = not F and all(plants)
    print('check_claims:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
