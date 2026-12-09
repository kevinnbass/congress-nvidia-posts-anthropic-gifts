"""Checks claims.tsv (the sentences of this folder and of the short and long texts that go with the picture, each with the record cells it
rests on): every cell a sentence names is a cell of record.tsv; every number in the sentence, in digits or as a word from two to ten, and
every ordinal from first to tenth, is a number of those cells (as printed or as valued); "a third", "a half" or "a quarter" is within
0.04 of the ratio of two numbers of those cells; every month named (or its short form) is in a date of those cells; a
quotation in the sentence stands whole in one of its cells. Then the words: no sentence says "from Anthropic" but in "from Anthropic's
employees"; none carries a refused word (targeted, chosen, courted, rewarded, bought, because, "the answer", gatekeep, uniquely, gameplan,
"in return", "no wonder"); a sentence that names a gift carries no word of order (after, following, then, before, since, when, amid).
Usage: python3 -I -B build/check_claims.py [--plant]   --plant makes three faults in memory, one at a time (a number of sentence 1 moved; a
refused word added to sentence 2; "from Anthropic" put into sentence 5): each must be refused.
Exit 0 only on PASS (with --plant: only when every planted fault is refused). Reads only this folder; writes and removes nothing."""
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
NUM = re.compile(r'\d(?:[\d,]*\d)?(?:\.\d+)?')
WORDS = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
FRACTIONS = {'a third': 1 / 3, 'a half': 1 / 2, 'a quarter': 1 / 4}
SHORT_MONTH = {'January': 'Jan.', 'February': 'Feb.', 'August': 'Aug.', 'September': 'Sept.', 'October': 'Oct.', 'November': 'Nov.', 'December': 'Dec.'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
REFUSED = re.compile(r'\b(targeted|targeting|chosen|courted|rewarded|bought|because|the answer|gatekeep\w*|uniquely|gameplan|game plan|in return|no wonder)\b', re.I)
FROM_A = re.compile(r"\bfrom Anthropic\b(?!'s employees)")
ORDER = re.compile(r'\b(after|following|then|before|since|when|amid)\b', re.I)
GIFT = re.compile(r'\bgifts?\b|\$\d', re.I)


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def faults(claims, cells):
    bad = []
    for c in claims:
        s, ids = c['sentence'], [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        ok, text = set(), ''
        for i in ids:
            if i not in cells:
                bad.append(f'claim {c["n"]}: {i} is not a cell of record.tsv')
                continue
            ok |= set(NUM.findall(cells[i]['printed'])) | set(NUM.findall(cells[i]['value']))
            text += ' ' + cells[i]['printed'] + ' ' + cells[i]['value']
        num_ok = {n.replace(',', '') for n in ok} | ok
        for n in NUM.findall(s):
            if n not in ok and n.replace(',', '') not in num_ok:
                bad.append(f'claim {c["n"]}: the number {n} is in none of its cells')
        for fw, fv in FRACTIONS.items():
            if re.search(rf'\b{fw}\b', s):
                vals = [float(x) for x in num_ok if re.fullmatch(r'\d+(\.\d+)?', x)]
                if not any(b and abs(a / b - fv) <= 0.04 for a in vals for b in vals):
                    bad.append(f'claim {c["n"]}: "{fw}" is no ratio of two numbers of its cells')
        for w, v in list(WORDS.items()) + list(ORD.items()):
            if re.search(rf'\b(?<!a ){w}\b', s, re.I) and str(v) not in num_ok:
                bad.append(f'claim {c["n"]}: "{w}" ({v}) is in none of its cells')
        for m in MONTHS:
            if re.search(rf'\b{m}\b', s) and m not in text and SHORT_MONTH.get(m, m) not in text:
                bad.append(f'claim {c["n"]}: the month {m} is in none of its cells')
        for q in re.findall(r'"([^"]+)"', s):
            if not any(q in cells[i]['value'] for i in ids if i in cells):
                bad.append(f'claim {c["n"]}: the quotation "{q}" is in none of its cells')
        if REFUSED.search(s):
            bad.append(f'claim {c["n"]}: a refused word: {REFUSED.search(s).group(0)}')
        if FROM_A.search(s):
            bad.append(f'claim {c["n"]}: "from Anthropic" of a gift')
        if GIFT.search(s) and ORDER.search(s):
            bad.append(f'claim {c["n"]}: a word of order beside a gift: {ORDER.search(s).group(0)}')
    return bad


def main():
    claims = tsv(FOLDER / 'claims.tsv')
    cells = {r['id']: r for r in tsv(FOLDER / 'record.tsv')}
    if '--plant' in sys.argv:
        plants = [('a number of sentence 1 moved', 0, lambda s: s.replace(' 23 ', ' 32 ', 1)),
                  ('a refused word added to sentence 2', 1, lambda s: s + ' They were targeted.'),
                  ('"from Anthropic" put into sentence 5', 4, lambda s: s.replace("from people who list Anthropic as their employer", 'from Anthropic', 1))]
        refused = 0
        for name, i, f in plants:
            c = [dict(x) for x in claims]
            new = f(c[i]['sentence'])
            if new == c[i]['sentence']:
                print(f'check_claims --plant: {name}: the plant did not change the sentence')
                continue
            c[i]['sentence'] = new
            hit = [b for b in faults(c, cells) if b.startswith(f'claim {c[i]["n"]}:')]
            refused += bool(hit)
            print(f'check_claims --plant: {name}: {"refused" if hit else "NOT REFUSED"}')
        print(f'check_claims --plant: {refused} of {len(plants)} planted faults refused')
        sys.exit(0 if refused == len(plants) else 1)
    bad = faults(claims, cells)
    for b in bad:
        print(' ', b)
    print(f'check_claims: {"PASS" if not bad else "FAIL"} ({len(claims)} sentences, {len(bad)} faults)')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
