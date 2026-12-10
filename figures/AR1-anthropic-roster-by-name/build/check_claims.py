"""Tests every sentence of claims.tsv: each quotation (between straight double quotation marks) stands inside a quotation of quotes.tsv;
each date written as "Mon. D, YYYY" is a posted day of a filing in record/rows.tsv or the release's day; every other number is a value
of record.tsv or a number its column "what" prints. Then plants faults, each of which must be refused.
Usage: python3 -I -B build/check_claims.py      Reads only; last line PASS or FAIL."""
import re
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
MON = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}
DATE = re.compile(r'(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) ([0-9]{1,2}), ([0-9]{4})')
RELEASE_DAY = '2025-08-27'


def rows(p):
    ls = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def faults(C):
    Q = [q['quotation'] for q in rows(F / 'quotes.tsv')]
    R = rows(F / 'record.tsv')
    nums = {r['value'] for r in R} | {n for r in R for n in re.findall(r'[0-9]+', r['what'])}
    days = {r['newest_posted_day'] for r in rows(F / 'record' / 'rows.tsv') if r['newest_posted_day']} | {RELEASE_DAY}
    X = []
    for c in C:
        s = re.sub(r'https?://\S+', '', c['sentence'])
        qs = re.findall(r'"([^"]+)"', s)
        if s.count('"') % 2:
            X.append(f'{c["n"]}: odd number of quotation marks')
        for q in qs:
            if not any(q in w for w in Q):
                X.append(f'{c["n"]}: quotation not in quotes.tsv: {q[:60]!r}')
        rest = re.sub(r'"[^"]+"', '', s)
        for m in DATE.finditer(rest):
            d = f'{m.group(3)}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}'
            if d not in days:
                X.append(f'{c["n"]}: date {m.group(0)} is no posted day and not the release day')
        rest = DATE.sub('', rest)
        for n in re.findall(r'[0-9]+', rest):
            if n not in nums:
                X.append(f'{c["n"]}: number {n} is not in record.tsv')
    return X


def main():
    C = rows(F / 'claims.tsv')
    X = faults(C)
    for x in X:
        print('  FAULT', x)
    print(f'claims: {len(C)} sentences, {len(X)} faults')

    def plant(name, old, new):
        P = [dict(c) for c in C]
        hit = False
        for c in P:
            if old in c['sentence'] and not hit:
                c['sentence'] = c['sentence'].replace(old, new, 1)
                hit = True
        return name, hit and bool(faults(P))
    T = [plant('a count changed (49 to 48)', 'name 49 lobbyists', 'name 48 lobbyists'),
         plant('a quotation changed by one word', 'Clandestine Service Officer', 'Clandestine Field Officer'),
         plant('a date changed (Dec. 1 to Dec. 2)', 'Dec. 1, 2025', 'Dec. 2, 2025'),
         plant('a number added', 'Two records.', 'Two records, 17 years.')]
    for n, ok in T:
        print(('  refused: ' if ok else '  NOT REFUSED: ') + n)
    k = sum(1 for _, ok in T if ok)
    print(f'planted faults: {k} of {len(T)} refused')
    ok = not X and k == len(T)
    print('check_claims:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
