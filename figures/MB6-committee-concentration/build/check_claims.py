"""Tests claims.tsv against record.tsv and elements.tsv. A row of the picture (element: an id of elements.tsv) is the drawn string of
that element, word for word; a row of the two texts that go with the picture (element: "short text" or "long text": a sentence of the
short text or the long text, as the text prints it) carries none of the words REFUSED below. Every id a row rests on is a row of
record.tsv; every amount, share, multiple and count a row prints is printed (or given as value) by one of the rows it rests on. Then
planted faults, each of which must be rejected.
Usage: python3 -I -B build/check_claims.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only."""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]+%?|\b[0-9]+%?')
FIXED = {'1.0'}   # the chamber's own line, drawn at 1.0 by definition


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


TEXTS = ('short text', 'long text')
# words the texts never use: of motive or order between a gift and a bill; a gift said to come from the company itself
REFUSED = re.compile(r"\b(targeted|chosen|courted|rewarded|bought|because|the answer|gatekeep\w*|uniquely|game ?plan|in return|no wonder"
                     r"|after|following|amid)\b|(gifts?|money|dollars) from Anthropic(?!'s)\b|\bAnthropic gave\b", re.I)


def test(claims, record, elements):
    rec = {r['id']: r for r in tsv(record)}
    els = {r['element_id']: r for r in tsv(elements)}
    e = []
    rows = tsv(claims)
    for c in rows:
        if c['element'] in TEXTS:
            w = REFUSED.search(c['sentence'])
            if w:
                e.append(f"claim {c['n']}: refused word {w.group(0)!r}")
        else:
            el = els.get(c['element'])
            if el is None or el['text'] != c['sentence']:
                e.append(f"claim {c['n']}: not the string of element {c['element']}")
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        miss = [i for i in ids if i not in rec]
        if miss:
            e.append(f"claim {c['n']}: rests on {miss}, not in record.tsv")
            continue
        pool = {rec[i]['printed'] for i in ids} | {rec[i]['value'] for i in ids}
        for m in NUM.finditer(c['sentence']):
            tok = m.group(0)
            if tok in FIXED or tok in pool or tok.rstrip('%') in pool:
                continue
            # a number standing whole inside a printed cell (a year inside a quarter's name)
            if re.search(r'(?<![0-9.,$])' + re.escape(tok) + r'(?![0-9]|[.,][0-9])', ' | '.join(pool)):
                continue
            e.append(f"claim {c['n']}: {tok!r} is not printed by a row it rests on")
    return e, len(rows)


FAULTS = [('a multiple', '2.24 times the House average', '2.25 times the House average'),
          ('a count of bills', '4 of the 12 House bills', '4 of the 13 House bills'),
          ('a count of AI-titled bills', 'and 56 of the 175', 'and 57 of the 175'),
          ('a median', 'median 0.99 against 1.00', 'median 0.98 against 1.00'),
          ('an amount', '$8,392 a member', '$8,393 a member'),
          ('an id', '\tIF00.mult;', '\tIF00.mul;'),
          ('a number moved in the long text', 'It still stands at 1.63.', 'It still stands at 1.68.'),
          ('a refused word in the long text', 'No other House committee stays above the line that way.', 'No other House committee was targeted that way.'),
          ('"from Anthropic" in the short text', "short text\ttext\tHouse Energy and Commerce's members received 2.24 times the House average from Anthropic's employees.",
           "short text\ttext\tHouse Energy and Commerce's members received 2.24 times the House average in gifts from Anthropic.")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    claims, record, elements = (F / 'claims.tsv').read_text(), (F / 'record.tsv').read_text(), (F / 'elements.tsv').read_text()
    e, n = test(claims, record, elements)
    print(f'claims: {n} sentences, {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    caught = 0
    for label, old, new in FAULTS:
        if old not in claims:
            sys.exit(f'planted fault cannot be placed: {label}')
        bad = claims.replace(old, new, 1)
        # a changed sentence must fail both as a claim and against the drawn string
        if test(bad, record, elements)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    print(f'planted faults: {caught} of {len(FAULTS)} rejected')
    ok = not e and caught == len(FAULTS)
    print('check_claims:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
