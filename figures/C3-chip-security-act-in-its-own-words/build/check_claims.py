"""Tests claims.tsv: one row for every sentence of the texts that go with the card (the claim, the long post closing on a question to the
senator, the long post closing on a question to readers), each with what it rests on ("-" where it carries no number, date, bill or
quotation).
- every id it rests on is a row of record.tsv or of sources.tsv;
- every number outside quotation marks, in figures or in words (a bill's number, a count, a vote, and a date: a month with its day, its
  year or both, the month as its number), is a number of a value it rests on (record.tsv values; for a source, the quotations quotes.tsv
  gives to it); the words one, first, second and third are not tested, nor a month that stands with neither a day nor a year;
- a sentence that rests on nothing prints no number, date, bill or quotation;
- every quotation piece of two words or more stands in a row of quotes.tsv from a source it rests on (a piece of the bill: source T1);
- the word scan: the refused words of build/check.py, a gift "from Anthropic", "Anthropic's lobbying list", and a word of order in time
  in a sentence that holds both a naming in a lobbying report and a step of a bill;
- planted faults, each of which the test it names must refuse (a plant counts as refused only when that test itself finds a fault).
Usage: python3 -I -B build/check_claims.py [--plant <name of a plant>]   (reads only; prints a last line PASS or FAIL; with --plant,
runs that plant and says whether the test it names refused it)"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
from check import WORDS, tsv  # noqa: E402

MONTHS = {'Jan': 1, 'Feb': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug': 8, 'Sept': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
_U = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen',
      'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen']
_T = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
NUMWORDS = {w: i for i, w in enumerate(_U) if w not in ('one',)}
NUMWORDS.update({_T[t] + ('-' + _U[u] if u else ''): t * 10 + u for t in range(2, 10) for u in range(10)})
NUMWORDS['nothing'] = 0
ORDER = re.compile(r'\b(after|before|following|then|since|amid|ahead of|soon|weeks? later|days? later)\b', re.I)
NAMING = re.compile(r'\b(nam(e|es|ed|ing)|lobbying report|reports? filed)\b', re.I)
STEP = re.compile(r'\b(introduc\w*|referred|reported|ordered|vote\w*|passed)\b', re.I)


def numbers(s):
    """The numbers a sentence prints outside quotation marks: a day gives its year, month and day; a month and year gives both."""
    s = re.sub(r'"[^"]*"', ' ', s)
    out = []
    mon = '|'.join(MONTHS)
    for m in re.finditer(r'\b(' + mon + r')\.? (\d{1,2}), (\d{4})', s):
        out += [MONTHS[m.group(1)], int(m.group(2)), int(m.group(3))]
    s = re.sub(r'\b(' + mon + r')\.? (\d{1,2}), (\d{4})', ' ', s)
    for m in re.finditer(r'\b(' + mon + r')\.? (\d{4})', s):
        out += [MONTHS[m.group(1)], int(m.group(2))]
    s = re.sub(r'\b(' + mon + r')\.? (\d{4})', ' ', s)
    # a month with its day and no year ("On Dec. 2,"): the month and the day
    for m in re.finditer(r'\b(' + mon + r')\.? (\d{1,2})\b', s):
        out += [MONTHS[m.group(1)], int(m.group(2))]
    s = re.sub(r'\b(' + mon + r')\.? (\d{1,2})\b', ' ', s)
    s = re.sub(r'github\.com/\S+', ' ', s)
    out += [int(x) for x in re.findall(r'(?<![\w.])\d+(?:,\d{3})*', s.replace(',', '')) if x]
    for w, v in sorted(NUMWORDS.items(), key=lambda x: -len(x[0])):
        if w == 'nothing':
            if re.search(r'\bto nothing\b', s, re.I):
                out.append(0)
            continue
        if re.search(r'(?<![\w-])' + w + r'(?![\w-])', s, re.I):
            out.append(v)
    return out


def pieces(s):
    return [p.strip() for q in re.findall(r'"([^"]+)"', s) for p in re.split(r'\s*\.\.\.\s*', q) if p.strip()]


def run(claims, R, S, Q):
    bad = []
    for c in claims:
        rests = [x.strip() for x in c['rests_on'].split(';') if x.strip() and x.strip() != '-']
        where = f"row {c['n']} ({c['text']})"
        for r in rests:
            if r not in R and r not in S:
                bad.append(('rests', f'{where}: rests on {r!r}, not a row of record.tsv or sources.tsv'))
        vals = set()
        for r in rests:
            v = R[r]['value'] if r in R else ' '.join(q['quotation'] for q in Q if q['source_id'] == r)
            vals |= {int(x) for x in re.findall(r'\d+', v)}
        nums = numbers(c['sentence'])
        if not rests and (nums or pieces(c['sentence']) or re.search(r'\b(S\.|H\.R\.) ?\d', c['sentence'])):
            bad.append(('nothing', f'{where}: rests on nothing but prints a number, bill or quotation'))
        for x in nums:
            if x not in vals:
                bad.append(('numbers', f'{where}: the number {x} is not a number of what it rests on'))
        for p in pieces(c['sentence']):
            if len(p.split()) < 2:
                continue
            if not any(p in q['quotation'] and q['source_id'] in rests for q in Q):
                bad.append(('quotes', f'{where}: quotation {p[:50]!r} not in quotes.tsv from a source it rests on'))
        bare = re.sub(r'"[^"]*"', ' ', c['sentence'])
        for w in WORDS:
            if re.search(r'\b' + re.escape(w) + r'\b', bare, re.I):
                bad.append(('words', f'{where}: the word {w!r}'))
        if re.search(r"\bfrom Anthropic\b(?!'s)", bare) or re.search(r"Anthropic's (lobbying )?list", bare):
            bad.append(('phrases', f'{where}: a refused phrase'))
        if NAMING.search(bare) and STEP.search(bare) and ORDER.search(bare):
            bad.append(('order', f'{where}: a word of order between a naming and a step of the bill'))
    return bad


def main():
    plant_only = sys.argv[sys.argv.index('--plant') + 1] if '--plant' in sys.argv else None
    claims = tsv(F / 'claims.tsv')
    R = {r['id']: r for r in tsv(F / 'record.tsv')}
    S = {r['source_id']: r for r in tsv(F / 'sources.tsv')}
    Q = tsv(F / 'quotes.tsv')
    bad = run(claims, R, S, Q)
    if plant_only is None:
        print(f'claims: {len(claims)} sentences, {len(bad)} faults')
        for t, b in bad:
            print('  FAULT', t, b)
    c0 = [c for c in claims if c['rests_on'] != '-'][0]
    # each plant: its name, the test that must refuse it, the row
    pl = [
        ('a count changed to 36', 'numbers', dict(c0, sentence='Reports for 36 lobbying clients name it.', rests_on='CL.read')),
        ('a day changed', 'numbers', dict(c0, sentence='It went to Senate Banking May 9, 2025.', rests_on='S1705.intro')),
        ('a month without a year changed', 'numbers', dict(c0, sentence='On Nov. 2, Tom Cotton wrote that Congress must act.', rests_on='X1; X1.day')),
        ('a number in words changed', 'numbers', dict(c0, sentence='Forty-one to nothing in a House committee.', rests_on='HR3447.vote')),
        ('a quotation the bill does not hold', 'quotes', dict(c0, sentence='The Secretary "shall publish a map of each chip".', rests_on='T1')),
        ('a sentence with a number resting on nothing', 'nothing', dict(c0, sentence='It has 35 readers.', rests_on='-')),
        ('a rest that is no row', 'rests', dict(c0, sentence='It is a bill.', rests_on='NO.SUCH')),
        ('because', 'words', dict(c0, sentence='He filed it because of them.', rests_on='-')),
        ('a gift from Anthropic', 'phrases', dict(c0, sentence='He got gifts from Anthropic.', rests_on='-')),
        ('order between a naming and a step', 'order', dict(c0, sentence='Anthropic named it in a report after it was referred.', rests_on='-')),
        ('his quotation given to the bill', 'quotes', dict(c0, sentence='He wrote "pass export control and enforcement laws".', rests_on='T1')),
    ]
    if plant_only is not None:
        hit = [x for x in pl if x[0] == plant_only]
        for name, test, row in hit:
            got = run([row], R, S, Q)
            own = [b for t, b in got if t == test]
            print(f'plant {name!r} ({test}): refused by its own test: {"yes" if own else "no"}; also seen by: {", ".join(sorted({t for t, _ in got if t != test})) or "none"}')
        return 0 if hit and all(any(t == x[1] for t, _ in run([x[2]], R, S, Q)) for x in hit) else 1
    refused = 0
    for name, test, row in pl:
        if any(t == test for t, _ in run([row], R, S, Q)):
            refused += 1
        else:
            print(f'  NOT REFUSED ({test}): {name}')
    print(f'planted faults: {refused} of {len(pl)} refused, each by its own test alone')
    ok = not bad and refused == len(pl)
    print('check_claims:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
