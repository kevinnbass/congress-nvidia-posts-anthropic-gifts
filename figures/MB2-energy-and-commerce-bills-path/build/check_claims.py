"""Tests claims.tsv against record.tsv and elements.tsv.
For every sentence: every id it rests on is a row of record.tsv; every amount, share, count and date it prints, and every number it
writes as a word (none, two to ten), is printed or given as value by one of the rows it rests on; every quotation in it stands, word
for word, in a quotation row it rests on (a quotation cut with " ... " is tested part by part). For every sentence of the picture:
its text is the string elements.tsv gives that element, word for word. For every sentence: a sponsor's surname it prints is a sponsor
row (B....sponsor) it rests on. For every sentence of the texts (short text, long text, long text, cut): none of the words in REFUSED; "from
Anthropic" only as "from Anthropic's employees"; no "received nothing" and no "$0" but in "no such gift ($0)"; none of the words of
order in ORDER (the phrase "list Anthropic as their employer"
set aside); and a text that gives a sponsor's place as "first" or "second" also has a sentence resting on TOP.phrase ("of the ten
largest House figures, 2 sponsor one of the four"). It reads claims.tsv only: a sentence of a text that claims.tsv does not hold is
read by no test. A date printed without its year ("June 29") is tested by its day number only. Then planted faults, each of which must
be rejected.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]+%?|\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}|\b[0-9]+%?')
QUOTE = re.compile(r'"([^"]{12,})"')
WORDS = {'none': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'}
REFUSED = re.compile(r'\b(?:targeted|targets?|chosen|chose|courted|rewarded|bought|paid|because|the answer|gatekeep\w*|uniquely|gameplan|game plan|'
                     r'no wonder|in return|lobbied for|lobbied against|Anthropic gave|Anthropic\'s money|controls?)\b', re.I)
ORDER = re.compile(r'\b(?:after|following|then|before|since|when|as|amid)\b', re.I)
FROM_A = re.compile(r"from Anthropic(?!'s employees)")
ZERO = re.compile(r"received nothing|(?<!no such gift \()\$0(?![0-9]|[.,][0-9])")  # a sponsor with no gift: "received no such gift", never "$0" alone
WORDNUM = re.compile(r'\b(' + '|'.join(WORDS) + r')\b', re.I)


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def test(claims, record, elements):
    rec = {r['id']: r for r in tsv(record)}
    els = {r['element_id']: r['text'] for r in tsv(elements)}
    e = []
    rows = tsv(claims)
    surname = {rec[i]['printed'].split()[-1]: i for i in rec if i.startswith('B') and i.endswith('.sponsor')}
    for kind in ('short text', 'long text', 'long text, cut'):
        tr = [c for c in rows if c['text'] == kind]
        if any(re.search(r'\b(?:first|second) in the House\b|\bis (?:first|second)\b', c['sentence']) for c in tr) and \
                not any('TOP.phrase' in c['rests_on'] for c in tr):
            e.append(f'{kind}: a sponsor is first or second, and no sentence carries "of the ten largest House figures, 2 sponsor one of the four"')
    for c in rows:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        miss = [i for i in ids if i not in rec]
        if miss:
            e.append(f"claim {c['n']}: rests on {miss}, not in record.tsv")
            continue
        pool = ' | '.join(rec[i]['printed'] + ' | ' + rec[i]['value'] for i in ids)
        s = c['sentence']
        for q in QUOTE.findall(s):
            for part in [p.strip(' .,') for p in q.split('...') if p.strip(' .,')]:
                if not any(part in rec[i]['value'] for i in ids if rec[i]['kind'] == 'quotation'):
                    e.append(f"claim {c['n']}: the quotation part {part[:30]!r} is not in a quotation row it rests on")
        bare = QUOTE.sub('', s)
        for m in NUM.finditer(bare):
            tok = m.group(0)
            if not re.search(r'(?<![0-9.,$])' + re.escape(tok) + r'(?![0-9])', pool):
                e.append(f"claim {c['n']}: {tok!r} is not printed by a row it rests on")
        for m in WORDNUM.finditer(bare):
            w = m.group(0)
            if not (re.search(r'\b' + w + r'\b', pool, re.I) or any(re.fullmatch(r'[0-9]+(\.[0-9]+)?', rec[i]['value']) and float(rec[i]['value']) == float(WORDS[w.lower()]) for i in ids)):
                e.append(f"claim {c['n']}: {w!r} is not printed or given by a row it rests on")
        for nm, i in surname.items():
            if re.search(r'\b' + nm + r'\b', s) and i not in ids:
                e.append(f"claim {c['n']}: names {nm} and does not rest on {i}")
        if c['text'] in ('short text', 'long text', 'long text, cut'):
            plain = s.replace('list Anthropic as their employer', '')
            for rx, what in ((REFUSED, 'a refused word'), (FROM_A, '"from Anthropic"'), (ORDER, 'a word of order'),
                             (ZERO, '"received nothing" or "$0" alone')):
                m = rx.search(plain)
                if m:
                    e.append(f"claim {c['n']}: {what}: {m.group(0)!r}")
        if c['text'] == 'picture':
            eid = c['where'].split(' ')[-1]
            if els.get(eid) != s:
                e.append(f"claim {c['n']}: the picture's string {eid} is not this sentence word for word")
    return e, len(rows)


FAULTS = [('an amount', '$18,400.', '$18,401.'), ('a count', '30 of its 54', '31 of its 54'), ('a multiple', '2.24 times', '2.42 times'),
          ('a multiple without the three largest', '1.63 without', '1.36 without'), ('a number word', 'name four bills', 'name five bills'),
          ('a vote', '417 - 3', '417 - 8'),
          ('a date', 'Dec. 4, 2026', 'Dec. 5, 2026'), ('an id', 'BR.aiec', 'BR.aiex'), ('a floor', 'more than 80', 'more than 90'),
          ('a number moved in the long text', 'passed the House 267 - 117 on June 29', 'passed the House 276 - 117 on June 29'),
          ('a refused word in the long text', 'Evans received no such gift.', 'Evans was never courted.'),
          ('"received nothing" in the long text', 'Evans received no such gift.', 'Evans received nothing at all.'),
          ('"$0" alone in the short text', '$147,413, no such gift, $102,257.', '$147,413, $0, $102,257.'),
          ('"from Anthropic" in the long text', "a member from Anthropic's employees.", 'a member from Anthropic.'),
          ('a word of order in the long text', 'Guthrie is first in the House.', 'Guthrie is first in the House, after the vote.'),
          ('a surname without its sponsor row', 'Obernolte is second.\tB9925.sponsor; S9925.place', 'Obernolte is second.\tS9925.place'),
          ('the sentence of the ten largest taken out', 'TOP.phrase; TOP.k', 'TOP.k'),
          ('a count moved in the long text', 'them received any such gift; in the House, 149 of 431.', 'them received any such gift; in the House, 194 of 431.'),
          ('a number word moved in the long text', 'Foreign Affairs was referred four', 'Foreign Affairs was referred five'),
          ('a word of order in the cut text', 'long text, cut\tIt passed the House.', 'long text, cut\tIt passed the House, after the vote.')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    a = ap.parse_args()
    f = Path(a.folder)
    claims, record, elements = (f / 'claims.tsv').read_text(), (f / 'record.tsv').read_text(), (f / 'elements.tsv').read_text()
    e, n = test(claims, record, elements)
    for x in e:
        print('FAULT', x)
    print(f'claims tested: {n}; faults: {len(e)}')
    caught = 0
    for name, old, new in FAULTS:
        if old not in claims:
            print(f'planted fault {name}: its text is not in claims.tsv (the plant cannot be made)')
            continue
        pe, _ = test(claims.replace(old, new, 1), record, elements)
        ok = len(pe) > 0
        caught += ok
        print(f'planted fault {name}: {"rejected" if ok else "NOT REJECTED"}')
    ok = not e and caught == len(FAULTS)
    print(f'planted faults rejected: {caught} of {len(FAULTS)}')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
