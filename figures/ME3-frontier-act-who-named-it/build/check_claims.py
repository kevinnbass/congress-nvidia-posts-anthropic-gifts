"""Tests claims.tsv: every sentence the card would print, and every sentence of the two texts that go with it (rows "short text" and
"long text"), that carries a number, a name or a quotation, each tied to rows of record.tsv. A sentence of the card must equal the
text the card draws (elements.tsv) or, for a company's row, the row's texts joined; every number in a sentence must be the printed
value of a record row it rests on (or a bill number or a year), and a number written as a word from two to eleven too; every
quotation must stand whole in a record value (for the texts: in a quotation row the sentence rests on); no sentence may say or imply
that a company did not lobby on the bill or on its subject, or that one company alone lobbied on it; and the picture must carry every
quotation and number of the short text. For the two texts, also: no sentence may say or presuppose that no rule asks a report
for bill numbers, or that the other companies lobbied on this bill and left its number off; a company with more than one outside firm
is never given "its" outside firm; Meta's firm's words are never quoted without "No specific legislation"; the 26 stands once in the
long text, in the card's words; the summing line says "Of the six"; the like name is followed by the sentence that the report does not
say which bill it means; the sentence that the filings do not say whether the words mean this bill stands before the closing
paragraph; the law's words are quoted from the statute's row; and every quotation before "Every one of those words is on the card" is
a drawn string. Each quotation of the two texts is printed with where it stands: a drawn string (its element) or the record only (its
row). Then plants faults, each of which must be refused; a plant that cannot be placed, or an exception, fails the run.

Usage: python3 -I -B build/check_claims.py     Prints its lines and PASS or FAIL last; exit 0 only on PASS. Writes nothing.
"""
import copy
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


REFUSED = re.compile(r"\b(did not|didn't|do not|don't|never|does not|doesn't)\s+(lobby|lobbied)\b|\b(stayed|stay|kept|keep)\s+out\b|"
                     r"\b(alone|only one|the only (one|company))\b[^.]*\blobb(y|ied|ying)\b|\bonly \w+(?:'s)? lobbied\b|\bno other\b[^.]*\blobb", re.I)


# the texts: refused forms (each with a planted fault below)
NO_RULE = re.compile(r"\b(no|not any|nothing)\b[^.?!]*\b(rule|law|requirement|requires?|required)\b[^.?!]*\bnumbers?\b|"
                     r"\b(should|ought to|must)\b[^.?!]*\b(have to|be required to|required to|be made to)\b[^.?!]*\bnumbers?\b|"
                     r"\b(not|never|isn't|aren't)\s+(required|asked|obliged)\b[^.?!]*\bnumbers?\b|\bnumbers?\b[^.?!]*\b(is|are)\s+(not|never)\s+(required|asked for)\b", re.I)
THIS_BILL = re.compile(r"\blobb(y|ies|ied|ying)\b[^.?!]*\b(on|for|about)\s+(this bill|the bill|that bill|it|the FRONTIER Act|H\.R\.\s?9925)\b|"
                       r"\b(left|leave|leaves|leaving|kept|keep)\b[^.?!]*\bnumbers?\b[^.?!]*\b(off|out)\b|\b(left|leave|leaves|leaving)\s+(off|out)\b[^.?!]*\bnumbers?\b|"
                       r"\bwithout\s+(printing|naming|giving|listing)?\s*(the|its|a)\s+(bill's\s+)?number\b", re.I)
ONE_FIRM = re.compile(r"\b(Anthropic|OpenAI|Google|Microsoft|Meta|Amazon)'s\s+(?:own\s+)?(?:outside\s+firm\b(?!s)|prints\b)")
KEY = {'Anthropic': 'ant', 'OpenAI': 'oai', 'Google': 'goo', 'Microsoft': 'msf', 'Meta': 'met', 'Amazon': 'amz'}
MUST_KEEP = {'met.ai_passage': 'No specific legislation'}   # the words the meaning of Meta's firm's passage rests on
EVERY = 'Every one of those words is on the card'


def bare_of(s):
    return re.sub(r'"[^"]*"', ' ', s)


def text_forms(claims, record):
    """the refused forms of the two texts"""
    R = {r['id']: r for r in record}
    bad = []
    for c in claims:
        if c['element'] not in ('short text', 'long text'):
            continue
        s, b = c['sentence'], bare_of(c['sentence'])
        if NO_RULE.search(b):
            bad.append(f'claim {c["n"]}: says or presupposes that no rule asks a report for bill numbers')
        if THIS_BILL.search(b):
            bad.append(f'claim {c["n"]}: says that a company lobbied on this bill and left its number off')
        for m in ONE_FIRM.finditer(b):
            k = KEY[m.group(1)]
            if int(R[k + '.outside']['printed']) > 1:
                bad.append(f'claim {c["n"]}: "{m.group(0)}" reads as the one outside firm of a company with {R[k + ".outside"]["printed"]}')
        for q in re.findall(r'"([^"]+)"', s):
            core = q.replace('...', '').strip()
            for rid, keep in MUST_KEEP.items():
                if rid in R and core in R[rid]['value'] and keep not in core:
                    bad.append(f'claim {c["n"]}: quotes {rid} without "{keep}", words its meaning rests on')
    return bad


def text_points(claims, record, elements):
    """the order and the fixed sentences of the long text, as they stand in its rows"""
    R = {r['id']: r for r in record}
    E = {e['element_id']: e['text'] for e in elements}
    drawn = [e for e in elements if e['drawn'] == 'yes']
    lt = [c for c in claims if c['element'] == 'long text']
    ss = [c['sentence'] for c in lt]
    bad = []
    if not lt:
        return ['no row of the long text']
    n26 = [s for s in ss if re.search(r'(?<![\w.])26(?!\w|\.\d)', bare_of(s))]
    if len(n26) != 1:
        bad.append(f'the 26: it stands {len(n26)} times in the long text, not once')
    elif not E['u.all'].startswith(n26[0].rstrip('.')):
        bad.append("the 26: it is not in the card's words")
    for s in ss:
        if re.search(r'\bone company\b', s, re.I) and not s.startswith('Of the six, '):
            bad.append('the summing line: it does not say "Of the six"')
    i = next((k for k, s in enumerate(ss) if s.startswith('Close to the FRONTIER Act')), None)
    if i is None or i + 1 >= len(ss) or ss[i + 1] != 'Which bill it means, the report does not say.':
        bad.append('the like name: it is not followed by "Which bill it means, the report does not say."')
    law = [k for k, c in enumerate(lt) if 'LAW.words' in c['rests_on']]
    w = [k for k, s in enumerate(ss) if s == 'Whether any of those words means this bill, the filings do not say.']
    o = [k for k, s in enumerate(ss) if s.startswith("The others' filings print words")]
    if any(s.startswith('The others print words') for s in ss):
        bad.append("the others' words: \"The others print words\" gives the outside firms' words to the companies; the sentence is \"The others' filings print words\"")
    if not w or not law or not o or not (o[0] < w[0] < law[0]):
        bad.append("whether the words mean this bill: \"Whether any of those words means this bill, the filings do not say.\" does not stand after the others' words and before the closing paragraph")
    if not law or 'LAW.words' not in R or ('"' + R['LAW.words']['value'] + '"') not in ss[law[0]]:
        bad.append("the law's words: the closing paragraph does not carry the statute's words from the law's row")
    ev = [k for k, s in enumerate(ss) if s.startswith(EVERY)]
    if len(ev) != 1:
        bad.append(f'"{EVERY}": {len(ev)} rows')
    else:
        alltext = ' || '.join(e['text'] for e in drawn)
        for s in ss[:ev[0]]:
            for q in re.findall(r'"([^"]+)"', s):
                if q.replace('...', '').strip() not in alltext:
                    bad.append(f'"{EVERY}": "{q[:40]}" is not a drawn string')
    return bad


def provenance(claims, record, elements):
    """each quotation of the two texts: a drawn string (its elements) or in the record only (its rows)"""
    out = []
    for c in claims:
        if c['element'] not in ('short text', 'long text'):
            continue
        for q in re.findall(r'"([^"]+)"', c['sentence']):
            core = q.replace('...', '').strip()
            el = [e['element_id'] for e in elements if e['drawn'] == 'yes' and core in e['text']]
            rows = [r['id'] for r in record if r['kind'] == 'quotation' and core in r['value']]
            out.append((c['element'], c['n'], q, 'drawn string: ' + ', '.join(el) if el else ('record only: ' + ', '.join(rows) if rows else 'NOWHERE')))
    return out


def picture(claims, record, elements):
    """The picture carries every quotation and every number of the short text."""
    drawn = ' || '.join(e['text'] for e in elements if e['drawn'] == 'yes')
    bad = []
    for c in claims:
        if c['element'] != 'short text':
            continue
        for q in re.findall(r'"([^"]+)"', c['sentence']):
            if q.replace('...', '').strip() not in drawn:
                bad.append(f'claim {c["n"]}: the short text quotes words the picture does not draw')
        bare = re.sub(r'"[^"]*"', ' ', c['sentence'])
        for num in re.findall(r'(?<![\w.])\d+(?![\w.])', bare):
            if not re.search(r'(?<![\w.])' + num + r'(?![\w.])', drawn):
                bad.append(f'claim {c["n"]}: the short text prints {num}, which the picture does not draw')
    return bad


def test(claims, record, elements):
    R = {r['id']: r for r in record}
    E = {e['element_id']: e['text'] for e in elements}
    bad = []
    for c in claims:
        s, ids = c['sentence'], [i.strip() for i in c['rests_on'].split(';') if i.strip()]
        if c['element'].endswith('.row'):
            k = c['element'][:-4]
            want = f"{R[k + '.short']['printed']}: {E[k + '.bill'].rstrip('.')}; filings read: {E[k + '.read']}."
        elif c['element'].endswith('.near'):
            k = c['element'][:-5]
            want = f"{R[k + '.short']['printed']}: {E[k + '.ai']}"
        elif c['element'].endswith('.near2'):
            k = c['element'][:-6]
            want = f"{R[k + '.short']['printed']}: {E[k + '.ai2']}"
        elif c['element'] in ('short text', 'long text'):
            want = s
        else:
            want = E.get(c['element'])
        if s != want:
            bad.append(f'claim {c["n"]}: not the text the card draws')
        if REFUSED.search(s):
            bad.append(f'claim {c["n"]}: says or implies that a company did not lobby on the bill or its subject, or that one alone did')
        for i in ids:
            if i not in R:
                bad.append(f'claim {c["n"]}: rests on {i}, not in the record')
        printed = ' '.join(R[i]['printed'] for i in ids if i in R)
        bare = re.sub(r'"[^"]*"|H\.R\.\s?\d+|\b20\d\d\b|\b(Jan|Feb|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}\b', ' ', s)
        for num in re.findall(r'(?<![\w.])\d+(?![\w.])', bare):
            if not re.search(r'(?<![\w.])' + num + r'(?![\w.])', printed):
                bad.append(f'claim {c["n"]}: the number {num} is not printed by a row it rests on')
        vals = ' || '.join(r['value'] + ' || ' + r['printed'] for r in record)
        if c['element'] in ('short text', 'long text'):
            vals = ' || '.join(R[i]['value'] for i in ids if i in R and R[i]['kind'] == 'quotation')
            for m in re.finditer(r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven)\b', re.sub(r'"[^"]*"', ' ', s), re.I):
                if not re.search(r'\b' + m.group(0).lower() + r'\b', printed.lower()):
                    bad.append(f'claim {c["n"]}: the number word {m.group(0)!r} is not printed by a row it rests on')
        for q in re.findall(r'"([^"]+)"', s):
            core = q.replace('...', '').strip()
            if core not in vals:
                bad.append(f'claim {c["n"]}: the quotation is in no record value' + (' it rests on' if c['element'].endswith(' text') else ''))
    return bad


def main():
    claims, record, elements = tsv(FOLDER / 'claims.tsv'), tsv(FOLDER / 'record.tsv'), tsv(FOLDER / 'elements.tsv')
    try:
        bad = test(claims, record, elements)
        pb = picture(claims, record, elements)
        tf, tp = text_forms(claims, record), text_points(claims, record, elements)
        pv = provenance(claims, record, elements)
    except Exception as x:  # a broken table fails the run
        print(f'the run stopped on an exception: {type(x).__name__}: {x}')
        print('check_claims: FAIL')
        sys.exit(1)
    print(f'picture: {len(pb)} faults (every quotation and number of the short text is drawn)')
    bad += pb
    print(f"texts: {len(tf)} refused forms; the long text's order and fixed sentences: {len(tp)} faults")
    bad += tf + tp
    for el, n, q, where in pv:
        print(f'  quotation, {el} (claim {n}): "{q}": {where}')
    print(f'quotations of the two texts: {len(pv)}; drawn strings {sum(1 for x in pv if x[3].startswith("drawn"))}; record only {sum(1 for x in pv if x[3].startswith("record"))}; nowhere {sum(1 for x in pv if x[3] == "NOWHERE")}')
    bad += [f'claim {n}: the quotation "{q[:40]}" stands nowhere' for _, n, q, w in pv if w == 'NOWHERE']
    nt = sum(1 for c in claims if c['element'].endswith(' text'))
    print(f'claims: {len(claims)} sentences ({len(claims) - nt} of the card, {nt} of the two texts), {len(bad)} faults')
    for b in bad:
        print('  FAULT', b)
    plants = []

    def p(label, fn):
        """A plant that cannot be placed (its row is gone) or makes a test raise is not refused: the run fails, it does not crash."""
        C, R, E = copy.deepcopy(claims), copy.deepcopy(record), copy.deepcopy(elements)
        try:
            fn(C, R, E)
        except (StopIteration, ValueError, IndexError, KeyError) as x:
            plants.append((label, None, f'the plant could not be placed: {type(x).__name__} {x}'))
            return
        try:
            plants.append((label, test(C, R, E) + picture(C, R, E) + text_forms(C, R) + text_points(C, R, E), ''))
        except Exception as x:
            plants.append((label, None, f'an exception, not a refusal: {type(x).__name__}: {x}'))
    p('a count in a sentence changed', lambda C, R, E: C[[c['element'] for c in C].index('u.all')].update(sentence=C[[c['element'] for c in C].index('u.all')]['sentence'].replace('26', '25')))
    p('a record row a sentence rests on dropped', lambda C, R, E: R.remove(next(r for r in R if r['id'] == 'N.assoc')))
    p('a quotation changed by one letter', lambda C, R, E: [c.update(sentence=c['sentence'].replace('FRONTIER Act"', 'FRONTIER Akt"')) for c in C])
    p('a company row says yes', lambda C, R, E: next(c for c in C if c['element'] == 'met.row').update(sentence='Meta: Yes; filings read: 1 in-house · 22 outside firms.'))
    p('a nearest-words cell changed', lambda C, R, E: next(c for c in C if c['element'] == 'amz.near').update(sentence=next(c for c in C if c['element'] == 'amz.near')['sentence'].replace('safety', 'security')))
    p("Microsoft's firms changed", lambda C, R, E: next(c for c in C if c['element'] == 'msf.row').update(sentence=next(c for c in C if c['element'] == 'msf.row')['sentence'].replace('(19 firms)', '(18 firms)')))
    p('a record count changed under a sentence', lambda C, R, E: next(r for r in R if r['id'] == 'R.A_n').update(printed='7'))
    p('a number of the long text moved (18 bills to 19)', lambda C, R, E: next(c for c in C if c['element'] == 'long text' and '18 bills' in c['sentence']).update(sentence=next(c for c in C if c['element'] == 'long text' and '18 bills' in c['sentence'])['sentence'].replace('18 bills', '19 bills')))
    p('a quotation of the short text changed by one letter', lambda C, R, E: next(c for c in C if c['element'] == 'short text' and 'Advocate' in c['sentence']).update(sentence=next(c for c in C if c['element'] == 'short text' and 'Advocate' in c['sentence'])['sentence'].replace('preemption', 'preemptoin')))
    p('the refused sentence planted: "The others did not lobby on it."', lambda C, R, E: C.append({'n': str(len(C) + 1), 'element': 'long text', 'sentence': 'The others did not lobby on it.', 'rests_on': 'R.A_naming'}))
    p('the refused form planted: "Anthropic alone lobbied on the bill."', lambda C, R, E: C.append({'n': str(len(C) + 1), 'element': 'long text', 'sentence': 'Anthropic alone lobbied on the bill.', 'rests_on': 'ant.short'}))
    p('a number word of the long text moved (six to seven)', lambda C, R, E: next(c for c in C if c['element'] == 'long text' and 'all six' in c['sentence']).update(sentence='So I read every third-quarter filing of all seven.'))
    p('a quotation of a text resting on no quotation row', lambda C, R, E: next(c for c in C if c['element'] == 'long text' and 'Secure Frontier' in c['sentence']).update(rests_on='oai.short'))
    p("the picture without the short text's Google words (its outside firm's passage not drawn)", lambda C, R, E: next(e for e in E if e['element_id'] == 'goo.ai2').update(drawn='no'))

    def add(C, sentence, rests, before=None):
        row = {'n': str(len(C) + 1), 'element': 'long text', 'sentence': sentence, 'rests_on': rests}
        if before is None:
            C.append(row)
        else:
            C.insert([c['sentence'] for c in C].index(before), row)

    def swap(C, start, new):
        next(c for c in C if c['element'].endswith(' text') and c['sentence'].startswith(start)).update(sentence=new)
    LAST = 'The lobbying law asks reports for bill numbers "to the maximum extent practicable".'
    MSENT = lambda C: next(c for c in C if c['sentence'].startswith('An outside firm filing for Meta'))['sentence']
    # the refused forms of the texts and their five changes, each planted
    p("an earlier closing question planted: it presupposes no rule asks for the number", lambda C, R, E: add(C, "When a company lobbies Congress on AI, should its report have to print the bill's number?", 'B.num'))
    p("planted: \"No rule asks a lobbying report to print a bill's number.\"", lambda C, R, E: add(C, "No rule asks a lobbying report to print a bill's number.", 'B.num'))
    p('planted: "The others lobbied on this bill and left the number off."', lambda C, R, E: add(C, 'The others lobbied on this bill and left the number off.', 'R.A_naming'))
    p('planted: "Five of them lobbied on the FRONTIER Act without printing its number."', lambda C, R, E: add(C, 'Five of them lobbied on the FRONTIER Act without printing its number.', 'R.A_naming'))
    p('planted: Meta\'s clause cut, "No specific legislation" dropped', lambda C, R, E: swap(C, 'An outside firm filing for Meta', 'An outside firm filing for Meta, McGinley LLC, wrote: "state AI law preemption issues".'))
    p('planted: an earlier short sentence on Meta, "state AI law preemption issues"', lambda C, R, E: C.insert(2, {'n': '0', 'element': 'short text', 'sentence': 'Meta\'s prints "state AI law preemption issues".', 'rests_on': 'met.short; met.ai_passage; met.ai_whose'}))
    p("planted: an earlier \"Google's outside firm prints ...\"", lambda C, R, E: swap(C, 'An outside firm filing for Google prints', 'Google\'s outside firm prints "Advocate for Artificial Intelligence preemption".'))
    p("planted: \"Meta's outside firm, McGinley LLC, wrote: ...\"", lambda C, R, E: swap(C, 'An outside firm filing for Meta', MSENT(C).replace('An outside firm filing for Meta,', "Meta's outside firm,")))
    p('planted: the 26 a second time', lambda C, R, E: add(C, 'Anthropic is one of 26.', 'N.clients; ant.short', LAST))
    p('planted: the 26 taken out', lambda C, R, E: C.remove(next(c for c in C if c['element'] == 'long text' and c['sentence'].startswith('26 clients'))))
    p("planted: the 26 not in the card's words", lambda C, R, E: swap(C, '26 clients', '26 clients named the bill in a third-quarter report.'))
    p("planted: an earlier summing line \"One company prints this bill's number.\"", lambda C, R, E: swap(C, 'Of the six, one company', "One company prints this bill's number."))
    p('planted: "Which bill it means, the report does not say." taken out', lambda C, R, E: C.remove(next(c for c in C if c['sentence'].startswith('Which bill it means'))))
    p('planted: "Whether any of those words means this bill, ..." taken out', lambda C, R, E: C.remove(next(c for c in C if c['sentence'].startswith('Whether any of those words'))))
    p('planted: that sentence moved after the closing paragraph', lambda C, R, E: C.append(C.pop([c['sentence'] for c in C].index('Whether any of those words means this bill, the filings do not say.'))))
    p("planted: the statute's words changed by a letter", lambda C, R, E: swap(C, 'The lobbying law asks', LAST.replace('practicable', 'practicible')))
    p("the others' words, planted: the earlier \"The others print words ...\"", lambda C, R, E: swap(C, "The others' filings print words", next(c for c in C if c['sentence'].startswith("The others' filings print words"))['sentence'].replace("The others' filings print words", 'The others print words')))
    p("planted: the statute's row dropped from the record", lambda C, R, E: [R.remove(r) for r in [r for r in R if r['id'] == 'LAW.words']])
    p('"Every one of those words is on the card", planted: a quotation before it that the card does not draw', lambda C, R, E: next(c for c in C if c['sentence'].startswith('Its own report lists a "Secure')).update(sentence='Its own report lists "Secure A.I. Development Act of 2026".', rests_on='LNB.title'))
    p('a sentence resting on an unknown row', lambda C, R, E: C[0].update(rests_on=C[0]['rests_on'] + '; X.none'))
    caught = sum(1 for _, b, _ in plants if b)
    for label, b, why in plants:
        print(f'  planted: {label}: ' + (f'refused: {b[0][:100]}' if b else 'NOT REFUSED' + (f' ({why})' if why else '')))
    print(f'planted faults: {caught} of {len(plants)} refused')
    ok = not bad and caught == len(plants)
    print('check_claims: ' + ('PASS' if ok else 'FAIL'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
