"""Tests this folder by its own code, then plants faults, each of which its own test must refuse.
- recount: counts the authors' figures from the two tables build/make_record.py makes (record/house_members_dec7.tsv,
  record/authors_lines_main_count.tsv: the House members of Dec. 7, 2026; those with any gift; each author's amount, place and tie;
  each author's lines by kind of committee; Anthropic's PAC and lobbyists registered for Anthropic; the share of sets of three House
  members of which two or more hold such a gift; Beyer's lines that give Anthropic as occupation; the three authors' lines and their
  first and last dates; Jacobs's gifts from people who list Nvidia as employer) and the two tables carried from
  the entry MB6-committee-concentration (the 290 measures with AI in the title; the 34 bills named by number in lobbying reports
  filed for Anthropic; H.R. 9965 among the first and not among the second; H.R. 9925 among the second, the control) and compares
  each with record.tsv;
- strings: the author tiles and the House line of elements.tsv are made again from record.tsv; LIMITS.md opens with the quotation of
  Sec. 4(b)(5) and the title's six limits, and holds the two authors with a gift's dollars by kind of committee, the sentences on the
  rosters, the 432 seated and what a gift is, the other channels ("The tiles count neither"), the share of sets of three, Beyer's lines
  with Anthropic as occupation, the dates of the 21 lines, Jacobs's Nvidia line, H.R. 9965's sentence and "What this card does not
  say"; the news article's words inside quotation marks in the N1 rows of quotes.tsv are at most 14;
- quotes: every piece of three words or more between quotation marks in a drawn text, in LIMITS.md and in claims.tsv stands in a row
  of quotes.tsv; every row of quotes.tsv names a source of sources.tsv;
- words: the drawn texts, LIMITS.md and claims.tsv say no gift is "from Anthropic" (LIMITS.md's one sentence that the study holds
  nothing for Jacobs from Anthropic is the only use allowed) and hold none of: targeted, chosen, courted,
  rewarded, bought, because, coordinated, concerted, organised, orchestrated, bundled, in lockstep, on cue, her primary, on the ballot;
  the drawn texts name no bill number and no Dario Amodei;
- figure: the texts of figure.html equal the drawn texts of elements.tsv, with no raised or lowered numeral; figure.png is 3000 by
  3000 pixels.
Usage: python3 -I -B build/check.py [--folder <entry folder>]   (reads only; its last line is PASS or FAIL)"""
import argparse
import re
import struct
import sys
from decimal import Decimal
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from count import counts, WORDS  # noqa: E402

ALLOWED_FROM = 'the study holds nothing for her from Anthropic'
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'coordinated', 'concerted', 'organised', 'organized',
           'orchestrated', 'bundled', 'in lockstep', 'on cue', 'her primary', 'on the ballot')


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load(F):
    d = {n: (F / n).read_text(encoding='utf-8') for n in ('elements.tsv', 'record.tsv', 'quotes.tsv', 'sources.tsv', 'LIMITS.md', 'claims.tsv', 'figure.html')}
    for n in ('ai_titled_bills.tsv', 'bills_named.tsv'):
        d['record/' + n] = (F / 'record' / n).read_text(encoding='utf-8')
    d['png'] = (F / 'figure.png').read_bytes()[:24]
    d['F'] = F
    return d


def recount(d, C):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    faults, n = [], 0

    def eq(rid, got):
        nonlocal n
        n += 1
        if str(R.get(rid)) != str(got):
            faults.append(f'{rid}: record.tsv {R.get(rid)}, counted {got}')
    for k in ('H.n', 'H.with'):
        eq(k, C[k])
    for a in ('BEYER', 'MALOY', 'JACOBS'):
        for f in ('all', 'place', 'tied', 'pac', 'lobbyist', 'any_channel', 'lines', 'campaign', 'campaign_n', 'lpac', 'lpac_n', 'jfc', 'jfc_n'):
            eq(f'{a}.{f}', C[f'{a}.{f}'])
        eq(f'{a}.all', C[f'{a}.lines_sum'])
        eq(f'{a}.kinds_other', C[f'{a}.kinds_other'])
    for k in ('H.two_of_three', 'AUTH.lines', 'AUTH.first', 'AUTH.last', 'BEYER.occ_n', 'BEYER.occ', 'BEYER.occ_dates', 'BEYER.occ_employers', 'JACOBS.nvidia'):
        eq(k, C[k])
    ai = tsv(d['record/ai_titled_bills.tsv'])
    named = tsv(d['record/bills_named.tsv'])
    eq('AI.n', sum(1 for r in ai if r['class'] == 'in'))
    eq('HR9965.ai_class', next((r['class'] for r in ai if r['bill_key'] == 'hr9965'), 'absent'))
    eq('NAMED.n', len(named))
    eq('HR9965.named', 'yes' if any(r['bill'].replace(' ', '') == 'H.R.9965' for r in named) else 'no')
    eq('HR9925.named', 'yes' if any(r['bill'].replace(' ', '') == 'H.R.9925' for r in named) else 'no')
    return n, faults


def strings(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    E = {r['element_id']: r['text'] for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes'}
    faults, tests = [], []

    def t(ok, what):
        tests.append(what)
        if not ok:
            faults.append(what)
    whole = lambda k: '$' + f"{int(Decimal(R[k])):,}"  # noqa: E731
    t(E.get('r1.beyer') == f"Don Beyer, D-VA · {whole('BEYER.all')} · {R['BEYER.place']} of the {R['H.n']} House members as listed Dec. 7" and R['BEYER.tied'] == '1',
      'r1.beyer: his amount, his place (alone at it), the House count')
    t(E.get('r1.maloy') == f"Celeste Maloy, R-UT · {whole('MALOY.all')} · {WORDS.get(int(R['MALOY.tied']), '?')} members stand at that figure, from {R['MALOY.place']}",
      'r1.maloy: her amount, the members at that figure, the first place they share')
    t(E.get('r1.jacobs') == f"Sara Jacobs, D-CA · {whole('JACOBS.all')}", 'r1.jacobs: her amount')
    t(E.get('r1.base') == f"{R['H.with']} of the {R['H.n']} House members received any such gift", 'r1.base: the House line')
    t(not re.search(r'\b(Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov)\.? [0-9]{1,2}, 2026\b', ' '.join(v for k, v in E.items() if k.startswith('r1.'))),
      'row 1 carries no date of a gift')
    lim = d['LIMITS.md']
    first = next((ln for ln in lim.split('\n') if re.match(r'[0-9]+\. ', ln)), '')
    t(re.match(r'1\. The title\'s six limits\. Sec\. 4\(b\)\(5\) [^\n]*"The Director may, by rule, modify the frequency of examinations', first) is not None
      and 'Six limits stand in the same draft:' in first and all(f'   {i}. ' in lim.split('\n2. ')[0] for i in (1, 2, 3, 4, 5, 6)),
      'LIMITS.md opens with Sec. 4(b)(5) quoted and the six limits')
    for a, name in (('BEYER', 'Don Beyer'), ('MALOY', 'Celeste Maloy')):
        seg = lim.split(f'{name}: ', 1)[1].split('. ', 1)[0] if f'{name}: ' in lim else ''
        got = {}
        for m in re.finditer(r'(campaign committee|leadership PAC|joint fundraising committee), [^,]+ \(C[0-9]+\), ([0-9]+) lines?, \$([0-9,.]+)', seg):
            got[m.group(1)] = (m.group(2), m.group(3).replace(',', ''))
        want = {}
        for short, kind in (('campaign', 'campaign committee'), ('lpac', 'leadership PAC'), ('jfc', 'joint fundraising committee')):
            if R[f'{a}.{short}_n'] != '0':
                want[kind] = (R[f'{a}.{short}_n'], R[f'{a}.{short}'])
        t(got == want, f'LIMITS.md: {name}\'s dollars by kind of committee equal record.tsv')
    t('The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.' in lim
      and f"The House's line counts the {R['H.n']} House members with a row in the gifts study; {R['H.seated']} were seated that day" in lim
      and 'A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds' in lim,
      'LIMITS.md: the rosters, the House line and the seated, what a gift is')
    t('The tiles count neither.' in lim and ALLOWED_FROM in lim
      and all(R[f'{a}.pac'] == '0.00' and R[f'{a}.lobbyist'] == '0.00' for a in ('BEYER', 'MALOY', 'JACOBS')) and R['JACOBS.any_channel'] == 'no'
      and f"Her row holds ${Decimal(R['JACOBS.nvidia']):,.2f} from people who list Nvidia as employer." in lim,
      'LIMITS.md: the other channels; nothing for Jacobs from Anthropic; her gifts from people who list Nvidia as employer')
    pct = f"{Decimal(R['H.two_of_three']) * 100:.1f}%"
    t(f"With {R['H.with']} of {R['H.n']} holding such a gift, {pct} of all sets of three House members hold two or more." in lim,
      'LIMITS.md: the share of sets of three equals record.tsv')
    occ_days = '; '.join(day(x) for x in R['BEYER.occ_dates'].split('; '))
    t(f"{WORDS.get(int(R['BEYER.occ_n']), '?').capitalize()} of Don Beyer's {R['BEYER.lines']} lines, both of {occ_days}, ${Decimal(R['BEYER.occ']):,.2f} in all, give Anthropic in the filing's occupation field and \"{R['BEYER.occ_employers']}\" as employer" in lim,
      "LIMITS.md: Beyer's lines with Anthropic as occupation equal record.tsv")
    t(f"The three members' {R['AUTH.lines']} gift lines are dated {day(R['AUTH.first'])} to {day(R['AUTH.last'])}," in lim,
      'LIMITS.md: the dates of the three authors\' lines equal record.tsv')
    t(f"It is not among the {R['NAMED.n']} bills that lobbying reports filed for Anthropic name by number (reports on file through 2026 Q3" in lim
      and f"it is one of the {R['AI.n']} measures with AI in the title" in lim and R['HR9965.named'] == 'no' and R['HR9965.ai_class'] == 'in',
      "LIMITS.md: H.R. 9965's sentence")
    t('What this card does not say.' in lim and 'Searched:' in lim, 'LIMITS.md: what this card does not say, and what was searched')
    news = [q for q in tsv(d['quotes.tsv']) if q['source_id'] == 'N1']
    t(sum(len(q['words'].split()) for q in news) <= 14, 'the news article: at most 14 words inside marks in the N1 rows of quotes.tsv')
    return len(tests), faults


MONTHS = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def pieces(text):
    out = []
    for span in re.findall(r'"([^"\n]*)"', text):
        for p in span.split('...'):
            p = p.strip(' ,;')
            if len(p.split()) >= 3:
                out.append(p)
    return out


def quotes(d):
    Q = tsv(d['quotes.tsv'])
    S = {r['source_id'] for r in tsv(d['sources.tsv'])}
    words = [q['words'] for q in Q]
    faults, n = [], 0
    texts = [('elements.tsv', r['text']) for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes']
    texts += [('LIMITS.md', d['LIMITS.md'])] + [('claims.tsv', r['sentence']) for r in tsv(d['claims.tsv'])]
    for where, s in texts:
        for p in pieces(s):
            n += 1
            if not any(p in w for w in words):
                faults.append(f'{where}: not in quotes.tsv: "{p[:70]}"')
    for q in Q:
        n += 1
        if q['source_id'] not in S:
            faults.append(f'quotes.tsv {q["quote_id"]}: source {q["source_id"]} not in sources.tsv')
    return n, faults


def words(d):
    faults = []
    E = [r['text'] for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes']
    scan = [('elements.tsv', ' '.join(E)), ('LIMITS.md', d['LIMITS.md']), ('claims.tsv', d['claims.tsv'])]
    for name, s in scan:
        if re.search(r'\bfrom Anthropic\b', s.replace(ALLOWED_FROM, '') if name == 'LIMITS.md' else s):
            faults.append(f'{name}: "from Anthropic"')
        for w in REFUSED:
            if re.search(r'\b' + re.escape(w) + r'\b', s, re.I):
                faults.append(f'{name}: "{w}"')
    card = ' '.join(E)
    if re.search(r'\b(H\.\s?R\.|S\.)\s?[0-9]', card):
        faults.append('elements.tsv: a bill number')
    if re.search(r'Amodei|\bDario\b', card):
        faults.append('elements.tsv: Amodei')
    return len(scan) + 2, faults


def figure(d):
    E = [r for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes']
    html = d['figure.html']
    drawn = {}
    for m in re.finditer(r'<div class="t [^"]*" data-el="([^"]+)"[^>]*>(.*?)</div>', html, re.S):
        drawn[m.group(1)] = unescape(re.sub(r'<[^>]+>', '', m.group(2)))
    faults = [f'figure.html {r["element_id"]} differs from elements.tsv' for r in E if drawn.get(r['element_id']) != r['text']]
    if len(drawn) != len(E):
        faults.append(f'figure.html has {len(drawn)} texts, elements.tsv {len(E)}')
    if re.search(r'<su[pb]\b', html):
        faults.append('a raised or lowered numeral')
    w, h = struct.unpack('>II', d['png'][16:24])
    if (w, h) != (3000, 3000):
        faults.append(f'figure.png {w} by {h}')
    return len(E) + 2, faults


PLANTS = [
    ('recount', 'record.tsv', 'BEYER.all\t40000.00', 'BEYER.all\t40500.00'),
    ('recount', 'record.tsv', 'H.with\t149', 'H.with\t150'),
    ('recount', 'record.tsv', 'MALOY.tied\t4', 'MALOY.tied\t3'),
    ('recount', 'record.tsv', 'HR9965.named\tno', 'HR9965.named\tyes'),
    ('strings', 'elements.tsv', '30th of the 431', '31st of the 431'),
    ('strings', 'elements.tsv', 'four members stand', 'three members stand'),
    ('strings', 'elements.tsv', '149 of the 431', '150 of the 431'),
    ('strings', 'LIMITS.md', 'BACKPAC (C00566562), 1 line, $5,000.00', 'BACKPAC (C00566562), 1 line, $5,500.00'),
    ('strings', 'LIMITS.md', 'The tiles count neither.', 'The tiles count both.'),
    ('strings', 'LIMITS.md', 'What this card does not say.', 'What else.'),
    ('recount', 'record.tsv', 'H.two_of_three\t0.2754', 'H.two_of_three\t0.2755'),
    ('recount', 'record.tsv', 'JACOBS.nvidia\t950.00', 'JACOBS.nvidia\t905.00'),
    ('strings', 'LIMITS.md', '27.5% of all sets', '28.5% of all sets'),
    ('strings', 'LIMITS.md', '$7,000.00 in all', '$7,500.00 in all'),
    ('strings', 'LIMITS.md', 'dated Dec. 11, 2025 to June 18, 2026,', 'dated Dec. 11, 2025 to June 10, 2026,'),
    ('strings', 'LIMITS.md', 'The title\'s six limits.', 'The title\'s five limits.'),
    ('words', 'LIMITS.md', 'the study holds nothing for her from Anthropic', 'the study holds no gift for her from Anthropic'),
    ('quotes', 'LIMITS.md', 'only as provided in the approved access plan', 'only as provided in the access plan approved'),
    ('quotes', 'elements.tsv', 'on the premises of the covered developer on a continuous basis', 'on the premises of every covered developer on a continuous basis'),
    ('words', 'LIMITS.md', 'not from the company.', 'not from the company, and in lockstep.'),
    ('words', 'claims.tsv', 'Jacobs received no such gift.', 'Jacobs received no such gift from Anthropic.'),
    ('words', 'elements.tsv', '1 THE AUTHORS', '1 THE AUTHORS OF H.R. 1'),
    ('figure', 'figure.html', 'Sara Jacobs, ', 'Sara Jacobz, '),
    ('figure', 'png', None, None),
]
TESTS = {'recount': None, 'strings': strings, 'quotes': quotes, 'words': words, 'figure': figure}


def run_all(d, C):
    out = {'recount': recount(d, C)}
    for k, f in TESTS.items():
        if f:
            out[k] = f(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE.parent))
    a = ap.parse_args()
    F = Path(a.folder)
    d = load(F)
    C = counts(F / 'record')
    res = run_all(d, C)
    bad = 0
    for k, (n, faults) in res.items():
        for f in faults:
            print('FAULT', k, f)
        bad += len(faults)
        print(f'{k}: {n} items, {len(faults)} faults')
    refused = 0
    for test, where, old, new in PLANTS:
        e = dict(d)
        if where == 'png':
            e['png'] = d['png'][:16] + struct.pack('>II', 2999, 3000)
        else:
            if old not in e[where]:
                print(f'PLANT NOT PLACED {test} {where} {old!r}')
                continue
            e[where] = e[where].replace(old, new, 1)
        n, faults = recount(e, C) if test == 'recount' else TESTS[test](e)
        if faults:
            refused += 1
        else:
            print(f'PLANT NOT REFUSED {test} {where} {new!r}')
    print(f'planted faults: {refused} of {len(PLANTS)} refused, each by its own test')
    ok = bad == 0 and refused == len(PLANTS)
    print(f'check: {"PASS" if ok else "FAIL"}')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
