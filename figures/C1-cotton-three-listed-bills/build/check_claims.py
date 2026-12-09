"""Tests claims.tsv (one row for every sentence of the two texts that go with the card) against record.tsv, sources.tsv, quotes.tsv and
record/s1705_client_names.tsv, and plants faults, each of which must be refused:
- every id a row rests on is a row of record.tsv or of sources.tsv;
- every date a sentence prints is the day of a record row it rests on; every bill number is the bill of a row it rests on; every dollar
  amount is the value of a row it rests on, in whole dollars; every other number outside quotation marks (an ordinal such as 11th
  included) is the value of a row it rests on, or stands as a number in such a value;
- every quotation piece of three words or more stands in a row of quotes.tsv whose source the sentence rests on;
- a sentence that rests on a post names the post's address and its first words;
- every number written as a word (two to ninety-nine, a hundred; the ordinals tenth, eleventh and twelfth) is held to the same rule as
  a number in figures; "one" is left out (it is also a pronoun) and so are "first", "second" and "third" (quarters and order of
  telling); the value is still what the sentence rests on;
- a sentence that rests on nothing ("-") prints no number in figures or words, no date, no bill number, no quotation and no name of
  a client;
- a client other than Anthropic (the subject of every text) named in a sentence that rests on S1705.client_names is listed in its rests ("names as filed: A | B"), each such name is a
  name as filed in record/s1705_client_names.tsv, and the sentence prints it (capitals folded);
- no gift is said to be "from Anthropic" or given by Anthropic, and none of: targeted, chosen, courted, rewarded, bought, because, the
  answer, gatekeeps, coordinated; no word of order in time (after, before, since, then, following, amid); this word scan runs on every
  sentence, those that rest on nothing included.
Usage: python3 -I -B build/check_claims.py   (reads only; prints a last line PASS or FAIL)"""
import re
import sys
from decimal import Decimal
from pathlib import Path

F = Path(__file__).resolve().parent.parent
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'the answer', 'gatekeeps', 'coordinated',
           'after', 'before', 'since', 'then', 'following', 'amid')
MON = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}
UNITS = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12,
         'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
ORD = {'tenth': 10, 'eleventh': 11, 'twelfth': 12}
ONES = dict(UNITS, one=1)
WORD = (r'\b(?:(' + '|'.join(TENS) + r')(?:-(' + '|'.join(k for k in ONES if ONES[k] < 10) + r'))?|(a hundred|one hundred)|('
        + '|'.join(UNITS) + r')|(' + '|'.join(ORD) + r'))\b')
DATE = r'(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) ([0-9]{1,2}), ([0-9]{4})'


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load():
    return {n: (F / n).read_text() for n in ('claims.tsv', 'record.tsv', 'sources.tsv', 'quotes.tsv', 'record/s1705_client_names.tsv')}


def word_numbers(s):
    out = []
    for m in re.finditer(WORD, s, re.I):
        tens, unit, hund, u, o = (g.lower() if g else g for g in m.groups())
        if tens:
            out.append((m.group(0), TENS[tens] + (ONES[unit] if unit else 0)))
        elif hund:
            out.append((m.group(0), 100))
        elif u:
            out.append((m.group(0), UNITS[u]))
        else:
            out.append((m.group(0), ORD[o]))
    return out


def ids(rests):
    return [x.split(' (')[0].strip() for x in rests.split('; ') if x.strip()]


def test(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    S = {r['source_id']: r for r in tsv(d['sources.tsv'])}
    Q = tsv(d['quotes.tsv'])
    FILED = {x.strip().upper() for r in tsv(d['record/s1705_client_names.tsv']) for x in r['names_as_filed'].split(' | ')}
    faults, n = [], 0
    for c in tsv(d['claims.tsv']):
        n += 1
        s = c['sentence']
        tag = f"claim {c['n']}"
        named = re.search(r'names as filed: (.*?)\)(?:;|$)', c['rests_on'])
        names = [x.strip() for x in named.group(1).split(' | ')] if named else []
        for nm in names:
            if nm.upper() not in FILED:
                faults.append(f'{tag}: {nm} is no client name as filed')
            if nm.upper() not in s.upper():
                faults.append(f'{tag}: the sentence does not print {nm}')
            if 'S1705.client_names' not in c['rests_on']:
                faults.append(f'{tag}: names a client without resting on S1705.client_names')
        bare = re.sub(r'"[^"]*"', ' ', s).upper()
        for nm in FILED:
            if nm != 'ANTHROPIC' and len(nm) > 6 and nm in bare and nm not in [x.upper() for x in names]:
                faults.append(f'{tag}: prints the client {nm} without listing it in its rests')
        if re.search(r"(?i)(?:\b(?:gifts?|dollars)\b|\$[0-9][0-9,]*)[^.\n]{0,60}?\bfrom Anthropic\b(?!'s)", s) or re.search(r'(?i)\bAnthropic gave\b', s):
            faults.append(f'{tag}: a gift said to come from Anthropic')
        for w in REFUSED:
            if re.search(r'(?i)\b' + w + r'\b', re.sub(r'"[^"]*"', ' ', s)):
                faults.append(f'{tag}: refused word {w}')
        if c['rests_on'].strip() == '-':
            if re.search(r'[0-9]|"', s) or word_numbers(s) or re.search(DATE, s) or re.search(r'\bS\. [0-9]', s):
                faults.append(f'{tag}: rests on nothing but prints a number, date, bill or quotation')
            continue
        rs = ids(c['rests_on'])
        for i in rs:
            if i not in R and i not in S:
                faults.append(f'{tag}: rests on {i}, which is no row of record.tsv or sources.tsv')
        vals = [R[i] for i in rs if i in R]
        rest = re.sub(r'"[^"]*"', ' ', s)
        rest = re.sub(r'github\.com/\S+', ' ', rest)
        for m in re.finditer(DATE, rest):
            iso = f'{m.group(3)}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}'
            if iso not in vals:
                faults.append(f'{tag}: {m.group(0)} is no day it rests on')
        rest = re.sub(DATE, ' ', rest)
        for m in re.finditer(r'\bS\. [0-9]+', rest):
            if m.group(0) not in vals:
                faults.append(f'{tag}: {m.group(0)} is no bill it rests on')
        rest = re.sub(r'\bS\. [0-9]+', ' ', rest)
        for m in re.finditer(r'\$([0-9][0-9,]*)', rest):
            if not any(re.fullmatch(r'[0-9.]+', v) and int(Decimal(v)) == int(m.group(1).replace(',', '')) for v in vals):
                faults.append(f'{tag}: {m.group(0)} is no amount it rests on')
        rest = re.sub(r'\$[0-9][0-9,]*', ' ', rest)
        for m in re.finditer(r'\b([0-9]+)(?:st|nd|rd|th)?\b', rest):
            tok = m.group(1)
            if not any(v == tok or tok in re.findall(r'[0-9]+', v) for v in vals):
                faults.append(f'{tag}: {m.group(0)} is no value it rests on')
        for w, v in word_numbers(re.sub(r'"[^"]*"', ' ', s)):
            if not any(x == str(v) or str(v) in re.findall(r'[0-9]+', x) for x in vals):
                faults.append(f'{tag}: {w} is no value it rests on')
        for span in re.findall(r'"([^"]*)"', s):
            for p in span.split('...'):
                p = p.strip(' ;,')
                if len(p.split()) < 3:
                    continue
                if not any(p in q['quotation'] and q['source_id'] in rs for q in Q):
                    faults.append(f'{tag}: quotation in no row of quotes.tsv from a source it rests on: {p[:50]}')
        for i in rs:
            if i.startswith('X') and i in S:
                first = re.search(r'first words: "([^"]+)"', S[i]['what'])
                if S[i]['public_address'] not in c['rests_on'] or not first or first.group(1) not in c['rests_on']:
                    faults.append(f'{tag}: rests on a post without its address and first words')
    return n, faults


def sub(d, key, a, b):
    if a not in d[key]:
        raise SystemExit(f'planted fault could not be placed: {a[:40]}')
    return dict(d, **{key: d[key].replace(a, b, 1)})


PLANTS = [
    ('a number moved', lambda d: sub(d, 'claims.tsv', 'gave him $106,000', 'gave him $160,000')),
    ('a count moved', lambda d: sub(d, 'claims.tsv', 'So did 63 of 100 senators.', 'So did 68 of 100 senators.')),
    ('a day planted', lambda d: sub(d, 'claims.tsv', 'The bill record shows no later step.\t', 'The bill record shows no step later than May 9, 2025.\t')),
    ('a gift said to be from the company', lambda d: sub(d, 'claims.tsv', 'People who list Anthropic as their employer gave him', 'Anthropic gave him')),
    ('a refused word', lambda d: sub(d, 'claims.tsv', 'The money reaches most of the Senate.', 'The money reaches most of the Senate because of it.')),
    ('a word of order', lambda d: sub(d, 'claims.tsv', 'it went to Senate Banking the same day.', 'it went to Senate Banking after the gifts.')),
    ('a quotation changed', lambda d: sub(d, 'claims.tsv', '"use our best technology to get ahead"', '"use our best chips to get ahead"')),
    ('a post without its first words', lambda d: sub(d, 'claims.tsv', 'first words "Getting China hooked on our chips"', 'first words')),
    ('a number word moved', lambda d: sub(d, 'claims.tsv', 'Of the thirteen senators who sponsor one, twelve', 'Of the thirteen senators who sponsor one, eleven')),
    ('a compound number word moved', lambda d: sub(d, 'claims.tsv', 'Thirty-five lobbying clients', 'Thirty-seven lobbying clients')),
    ('a refused word in a sentence that rests on nothing', lambda d: sub(d, 'claims.tsv', 'So count it both ways.\t-', 'So count it both ways, because.\t-')),
    ('a number in a sentence that rests on nothing', lambda d: sub(d, 'claims.tsv', 'So count it both ways.\t-', 'So count it 2 ways.\t-')),
    ('a number word in a sentence that rests on nothing', lambda d: sub(d, 'claims.tsv', 'But that isn\'t all.\t-', 'But that isn\'t all four.\t-')),
    ('a client that is not in the record', lambda d: sub(d, 'claims.tsv', 'INTEL CORPORATION |', 'QUALCOMM INCORPORATED |')),
    ('a client printed but not in the rests', lambda d: sub(d, 'claims.tsv', 'Among them: Intel Corporation and', 'Among them: Intel Corporation, Broadcom Inc and')),
    ('a rest that is no row', lambda d: sub(d, 'claims.tsv', '\tSEN.with; SEN.n\n', '\tSEN.everyone; SEN.n\n')),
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
