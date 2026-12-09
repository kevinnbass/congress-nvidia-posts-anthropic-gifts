"""Counts and tests of this folder, and planted faults, each of which its own test must refuse.
- recount: every counted row of record.tsv from the tables of record/ (the senators of Dec. 7, 2026, those with any gift, his amount and
  place and the figures 10th and 12th; the 34 bills and his three; the 10 largest and how many of them sponsor a bill of the 34; the
  sponsors of Senate bills of the 34 and of Senate bills with AI in the title, with and without a gift, the Senate measures of that
  class by kind and the sponsors by bills alone; the clients whose reports name S. 1705: the client rule applied again to every name as
  filed (step 1, the fold), a name that says it is another organisation joined (step 2, by reading), the clients by the two steps,
  by client id and by name as filed, the near pairs and their reports; who names each of his bills, in
  which quarter; the steps' days). The table of Senate sponsors is an input: no script here applies the title rule to the bill record;
- strings: the numbers and words of the drawn texts of elements.tsv against record.tsv (the headline, the sub-head, each row's number,
  title, steps and namings, the line under the rows, the tile);
- quotes: every quotation piece of three words or more in LIMITS.md, claims.tsv and sources.tsv stands in a row of quotes.tsv;
- sources: every source of sources.tsv is cited, and every source cited is a row;
- words: no gift said to be "from Anthropic" and none of: targeted, chosen, courted, rewarded, bought, because, the answer, gatekeeps,
  coordinated, in elements.tsv, LIMITS.md and claims.tsv;
- figure: the texts of figure.html equal the drawn texts of elements.tsv; figure.png is 3000 by 3000 pixels.
Usage: python3 -I -B build/check.py   (reads only; prints a last line PASS or FAIL)"""
import re
import struct
import sys
from decimal import Decimal
from pathlib import Path

F = Path(__file__).resolve().parent.parent
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'the answer', 'gatekeeps', 'coordinated')
MON = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}
FILES = ('elements.tsv', 'record.tsv', 'sources.tsv', 'quotes.tsv', 'claims.tsv', 'LIMITS.md', 'figure.html', 'record/senators_dec7.tsv',
         'record/bills_named_34.tsv', 'record/namings_by_number.tsv', 'record/bill_actions.tsv', 'record/s1705_clients.tsv',
         'record/s1705_client_names.tsv', 'record/ai_titled_senate_sponsors.tsv', 'record/s1705_client_name_pairs.tsv', 'record/s1705_names_counted_as.tsv')
SAYS_ANOTHER = re.compile(r'\b(A/?K/?A|F/?K/?A|FORMERLY|O/?B/?O|ON BEHALF OF|AND ITS SUBSIDIARIES|AND VARIOUS SUBSIDIARIES)\b')
ENDINGS = ('INC', 'LLC', 'CORP', 'CORPORATION', 'CO', 'COMPANY', 'LTD', 'PBC', 'LP', 'LLP')


def fold(name):
    """the client rule (LIMITS.md point 3): letter case, punctuation, any part in brackets and a company ending at the end set aside"""
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', name.upper())
    s = re.sub(r'[^A-Z0-9]+', ' ', s).split()
    if s and s[-1] in ENDINGS:
        s = s[:-1]
    return ' '.join(s)


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load():
    d = {n: (F / n).read_text() for n in FILES}
    d['figure.png'] = (F / 'figure.png').read_bytes()[:32]
    return d


def printed_date(iso):
    y, m, dd = iso.split('-')
    name = [k for k, v in MON.items() if v == int(m)][0]
    return f'{name} {int(dd)}, {y}'


def recount(d, R, out):
    sen = tsv(d['record/senators_dec7.tsv'])
    fig = {r['bioguide']: Decimal(r['anthropic_employee_all']) for r in sen}
    cot = [r for r in sen if r['name'] == 'Tom Cotton'][0]['bioguide']
    order = sorted(sen, key=lambda r: -fig[r['bioguide']])
    place = 1 + sum(1 for v in fig.values() if v > fig[cot])
    bills = tsv(d['record/bills_named_34.tsv'])
    spon = {}
    for b in bills:
        spon.setdefault(b['sponsor_bioguide'], []).append(b['bill'])
    ten = order[:10]
    ssp = [k for k, v in spon.items() if any(x.startswith('S.') for x in v)]
    ai = tsv(d['record/ai_titled_senate_sponsors.tsv'])
    ains = [r for r in ai if r['in_the_study'] == 'yes']
    cl = tsv(d['record/s1705_clients.tsv'])
    names = tsv(d['record/s1705_client_names.tsv'])
    got = {'SEN.n': len(sen), 'SEN.with': sum(1 for v in fig.values() if v > 0), 'COT.fig': f'{fig[cot]:.2f}', 'COT.place': place,
           'SEN.above': f"{fig[order[place - 2]['bioguide']]:.2f}", 'SEN.below': f"{fig[order[place]['bioguide']]:.2f}",
           'LIST.n': len(bills), 'COT.bills': len(spon.get(cot, [])), 'D1.n': len(ten), 'D1.S.sponsor': sum(1 for r in ten if r['bioguide'] in spon),
           'D1.S.not': sum(1 for r in ten if r['bioguide'] not in spon), 'D2.S.n': len(ssp), 'D2.S.with': sum(1 for k in ssp if fig.get(k, 0) > 0),
           'D2.S.none': sum(1 for k in ssp if fig.get(k, 0) == 0), 'C.ai.S.sponsors': len(ains),
           'C.ai.S.with': sum(1 for r in ains if Decimal(r['anthropic_employee_all'] or '0') > 0),
           'S1705.client_names': len(names), 'S1705.clients': len({r['client_id'] for r in cl}), 'S1705.reports': sum(int(r['reports']) for r in cl),
           'S1705.names_filed': len({r['client'] for r in cl}), 'S1705.by_rule': len({fold(r['client']) for r in cl})}
    if {r['name_folded'] for r in cl} != {r['name_folded'] for r in names}:
        out.append('recount: the folded names of the client ids are not the rows of s1705_client_names.tsv')
    for r in cl:
        if fold(r['client']) != r['name_folded']:
            out.append(f"recount: client id {r['client_id']}: the rule gives {fold(r['client'])}, the table prints {r['name_folded']}")
    ca = tsv(d['record/s1705_names_counted_as.tsv'])
    if sorted(r['name_as_filed'] for r in ca) != sorted({r['client'] for r in cl}):
        out.append('recount: record/s1705_names_counted_as.tsv does not list every name as filed once')
    for r in ca:   # step 2, by reading: a name that says it is another organisation (AKA, FKA, formerly, OBO, on behalf of, subsidiaries)
        said = SAYS_ANOTHER.search(re.sub(r'[()\[\]]', ' ', r['name_as_filed'].upper()))
        if said and 'step 2, by reading: joined' not in r['why']:
            out.append(f"recount: {r['name_as_filed']} says {said.group(1)} but is not joined by step 2")
        if not said and r['counted_as'] != fold(r['name_as_filed']):
            out.append(f"recount: {r['name_as_filed']} is counted as {r['counted_as']}, not as the fold gives it")
    got['S1705.by_two_steps'] = len({r['counted_as'] for r in ca})
    pairs = tsv(d['record/s1705_client_name_pairs.tsv'])
    apart = [p for p in pairs if p['joined_by_the_rule'] != 'yes']
    for p in pairs:
        if (fold(p['name_as_filed_1'].split(' | ')[0]) == fold(p['name_as_filed_2'].split(' | ')[0])) != (p['joined_by_the_rule'] == 'yes'):
            out.append(f"recount: the pair {p['name_as_filed_1']} / {p['name_as_filed_2']} is not as the rule gives it")
    got['S1705.near_pairs'] = len(apart)
    got['S1705.if_one'] = len(names) - len(apart)
    sm = [b for r in ai for b in r['bills'].split(', ')]
    got['C.ai.S.n'] = len(sm)
    got['C.ai.S.bills'] = sum(1 for b in sm if re.fullmatch(r'S\. [0-9]+', b))
    got['C.ai.S.res'] = len(sm) - got['C.ai.S.bills']
    ronly = [r for r in ains if not any(re.fullmatch(r'S\. [0-9]+', b) for b in r['bills'].split(', '))]
    got['C.ai.S.res_only'] = len(ronly)
    got['C.ai.S.bills.sponsors'] = len(ains) - len(ronly)
    got['C.ai.S.bills.with'] = sum(1 for r in ains if r not in ronly and Decimal(r['anthropic_employee_all'] or '0') > 0)
    got['LIST.S'] = sum(1 for b in bills if b['bill'].startswith('S.'))
    got['LIST.H'] = sum(1 for b in bills if b['bill'].startswith('H.R.'))
    got['SEN.with_none_listed'] = sum(1 for r in sen if fig[r['bioguide']] > 0 and r['bioguide'] not in spon)
    if order[9]['bioguide'] != order[10]['bioguide'] and fig[order[9]['bioguide']] == fig[order[10]['bioguide']]:
        out.append('recount: a tie at the tenth place')
    nm = tsv(d['record/namings_by_number.tsv'])
    lid = {'812e5787-90df-48ef-a801-500468d63047': 'L1', 'd0b9f104-2212-4fcc-8304-5c978c366768': 'L2', '7c921e66-2c9a-4838-afc6-82fc4633c673': 'L3',
           '9389667a-a5ea-4572-bf77-a71207627990': 'L4', '2cc797fa-e091-4272-96a3-bc0f11dc1c3e': 'L5'}
    for b in ('S. 1705', 'S. 3741', 'S. 4615'):
        rows = [r for r in nm if r['bill'] == b]
        by = {}
        for r in rows:
            who = 'in-house' if r['in_house_or_outside'] == 'in-house' else r['filer']
            by.setdefault(who, set()).add(f"{r['quarter']} ({lid.get(r['filing_uuid'], '?')})")
        s = '; '.join(f"{w} {', '.join(sorted(q))}" for w, q in sorted(by.items(), key=lambda x: (x[0] != 'in-house', x[0])))
        got['N.s' + b[3:]] = s
    acts = tsv(d['record/bill_actions.tsv'])
    words = {'r1.st0.date': ('S. 1705', 'Introduced in Senate'), 'r1.st1.date': ('S. 1705', 'referred to the Committee on Banking'),
             'r2.st0.date': ('S. 3741', 'Introduced in Senate'), 'r2.st1.date': ('S. 3741', 'referred to the Committee on Commerce'),
             'r2.st2.date': ('S. 3741', 'Reported by Senator Cruz'), 'r3.st0.date': ('S. 4615', 'Original measure reported to Senate by Senator Cotton'),
             'r3.st1.date': ('S. 4615', 'filed written report')}
    for k, (b, w) in words.items():
        got[k] = ','.join(sorted({a['action_date'] for a in acts if a['bill'] == b and w in a['action_text']}))
    for k, v in got.items():
        if str(v) != R.get(k):
            out.append(f'recount: {k} counts {v}, record.tsv prints {R.get(k)}')
    return len(got)


def strings(d, R, out):
    E = {r['element_id']: r['text'] for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes'}
    money = lambda v: '${:,}'.format(int(Decimal(v)))
    want = {
        'h1': [f"sponsors {R['COT.bills']} of the {R['LIST.n']} bills", R['COT.name']],
        'sub': [f"{R['D1.n']} largest figures, {R['D1.S.sponsor']} sponsor", f"his is {R['COT.place']}th", f"Of the {R['D2.S.n']} senators",
                f"{R['D2.S.with']} received a gift from people who list Anthropic as their employer and {R['D2.S.none']} none",
                f"Of the {R['C.ai.S.sponsors']} sponsors", f"{R['C.ai.S.with']} received such a gift.", f"So did {R['SEN.with']} of {R['SEN.n']} senators."],
        'side.fig': [money(R['COT.fig'])], 'side.place': [f"{R['COT.place']}th of {R['SEN.n']} senators"],
        'clients': [f"{R['S1705.client_names']} lobbying clients' reports name {R['r1.bill']} by number, Anthropic among them",
                    'clients were not counted for the other two bills'],
        'F.roster': [f"{R['SEN.with']} of {R['SEN.n']} with a gift", printed_date(R['ROSTER.day'])],
        'F.sources': [printed_date(R['B.read_to'])],
    }
    for i in (1, 2, 3):
        want[f'r{i}.num'] = [R[f'r{i}.bill']]
        want[f'r{i}.title'] = [R[f'r{i}.title']]
        for k in [k for k in E if k.startswith(f'r{i}.st') and k.endswith('.d')]:
            want[k] = [printed_date(R[f"r{i}.{k.split('.')[1]}.date"])]
        n = R['N.s' + R[f'r{i}.bill'][3:]]
        qs = sorted(set(re.findall(r'20[0-9]{2} Q[1-4]', n.split(';')[0])))
        own = "Anthropic's own report" + ('s' if len(qs) > 1 else '') + ', ' + ' and '.join([qs[0]] + [q[5:] for q in qs[1:]])
        want[f'r{i}.named'] = ['Named by number: ' + own]
        for firm, label in (('AQUIA GROUP INC.', 'Aquia Group'), ('FIERCE GOVERNMENT RELATIONS', 'Fierce Government Relations')):
            if firm in n:
                q = ', '.join(sorted(set(re.findall(r'Q[1-4]', n.split(firm)[1].split(';')[0]))))
                want[f'r{i}.named'].append(f'{label} ({q})')
            elif label in E[f'r{i}.named']:
                out.append(f'strings: r{i}.named names {label}, which the record does not')
    n = 0
    for k, ws in want.items():
        for w in ws:
            n += 1
            if w not in E.get(k, ''):
                out.append(f'strings: {k} lacks "{w}"')
    return n


def quotes(d, out):
    Q = [q['quotation'] for q in tsv(d['quotes.tsv'])]
    n = 0
    for name in ('LIMITS.md', 'claims.tsv', 'sources.tsv'):
        for span in re.findall(r'"([^"\n\t]*)"', d[name]):
            for p in span.split('...'):
                p = p.strip(' ;,')
                if len(p.split()) < 3:
                    continue
                n += 1
                if not any(p in q for q in Q):
                    out.append(f'quotes: {name}: in no row of quotes.tsv: {p[:60]}')
    return n


def sources(d, out):
    S = [r['source_id'] for r in tsv(d['sources.tsv'])]
    cited = set()
    for name in ('record.tsv', 'elements.tsv', 'claims.tsv', 'quotes.tsv'):
        cited |= set(re.findall(r'\b([BLCGX][0-9])\b', d[name]))
    for s in S:
        if s not in cited:
            out.append(f'sources: {s} is cited nowhere')
    for c in cited:
        if c not in S:
            out.append(f'sources: {c} is cited but no row')
    return len(S)


def words(d, out):
    n = 0
    for name in ('elements.tsv', 'LIMITS.md', 'claims.tsv'):
        n += 1
        t = d[name]
        if re.search(r"(?i)(?:\b(?:gifts?|dollars)\b|\$[0-9][0-9,]*)[^.\n]{0,60}?\bfrom Anthropic\b(?!'s)", t) or re.search(r'(?i)\bAnthropic gave\b', t):
            out.append(f'words: {name}: a gift said to come from Anthropic')
        for w in REFUSED:
            if re.search(r'(?i)\b' + w + r'\b', t):
                out.append(f'words: {name}: refused word {w}')
    return n


def figure(d, out):
    E = [r for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes']
    import html
    texts = {m.group(1): html.unescape(re.sub(r'<[^>]+>', '', m.group(2))) for m in re.finditer(r'data-el="([^"]+)">(.*?)</div>', d['figure.html'])}
    for r in E:
        if texts.get(r['element_id']) != r['text']:
            out.append(f"figure: figure.html's {r['element_id']} differs from elements.tsv")
    for k in texts:
        if k not in {r['element_id'] for r in E}:
            out.append(f'figure: figure.html draws {k}, which elements.tsv does not')
    png = d['figure.png']
    if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (3000, 3000):
        out.append('figure: figure.png is not 3000 by 3000 pixels')
    return len(E) + 1


def test(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    res = {}
    for name, fn in (('recount', lambda o: recount(d, R, o)), ('strings', lambda o: strings(d, R, o)), ('quotes', lambda o: quotes(d, o)),
                     ('sources', lambda o: sources(d, o)), ('words', lambda o: words(d, o)), ('figure', lambda o: figure(d, o))):
        o = []
        n = fn(o)
        res[name] = (n, o)
    return res


def sub(d, key, a, b):
    if a not in d[key]:
        raise SystemExit(f'planted fault could not be placed: {a[:40]}')
    return dict(d, **{key: d[key].replace(a, b, 1)})


PLANTS = [
    ('recount', 'a senator more on the list', lambda d: sub(d, 'record.tsv', 'SEN.n\t100\t', 'SEN.n\t101\t')),
    ('recount', 'his place moved', lambda d: sub(d, 'record.tsv', 'COT.place\t11\t', 'COT.place\t10\t')),
    ('recount', 'a client name folded against the rule', lambda d: sub(d, 'record/s1705_clients.tsv', '\tTEXAS INSTRUMENTS INCORPORATED\tTEXAS INSTRUMENTS INCORPORATED\t', '\tTEXAS INSTRUMENTS INCORPORATED\tTEXAS INSTRUMENTS\t')),
    ('recount', 'a name that says AKA counted apart', lambda d: sub(d, 'record/s1705_names_counted_as.tsv', 'SEMI\t143059\tSEMI\t', 'SEMI AKA SEMICONDUCTOR EQUIPMENT AND MATERIALS INTERNATIONAL\t143059\tSEMI\t')),
    ('recount', 'a near pair dropped', lambda d: sub(d, 'record/s1705_client_name_pairs.tsv', '\tno: another word\n', '\tyes\n')),
    ('recount', 'a Senate resolution counted as a bill', lambda d: sub(d, 'record/ai_titled_senate_sponsors.tsv', 'S.Res. 918', 'S. 918')),
    ('recount', 'a client name dropped', lambda d: dict(d, **{'record/s1705_client_names.tsv': re.sub(r'\nSEMI\t[^\n]*', '', d['record/s1705_client_names.tsv'], count=1)})),
    ('recount', 'a step moved a day', lambda d: sub(d, 'record.tsv', 'r2.st2.date\t2026-11-20', 'r2.st2.date\t2026-11-21')),
    ('recount', 'a naming quarter moved', lambda d: sub(d, 'record.tsv', 'N.s3741\tin-house 2026 Q3 (L2)', 'N.s3741\tin-house 2026 Q2 (L2)')),
    ('strings', 'the figure moved', lambda d: sub(d, 'elements.tsv', '\t$106,000\t', '\t$160,000\t')),
    ('strings', 'the clients line back to 36', lambda d: sub(d, 'elements.tsv', "\t35 lobbying clients'", "\t36 lobbying clients'")),
    ('strings', 'the share of the Senate moved', lambda d: sub(d, 'elements.tsv', 'So did 63 of 100 senators.', 'So did 64 of 100 senators.')),
    ('strings', 'a sub-head count moved', lambda d: sub(d, 'elements.tsv', '33 received such a gift.', '35 received such a gift.')),
    ('strings', 'a firm named that the record lacks', lambda d: sub(d, 'elements.tsv', "Named by number: Anthropic's own report, 2026 Q3", "Named by number: Anthropic's own report, 2026 Q3; Aquia Group (Q3)")),
    ('quotes', 'a quotation not held', lambda d: sub(d, 'LIMITS.md', '"S.1705/H.R.3447 - Chip Security Act"', '"S.1705 - the Chip Security Act of 2025"')),
    ('sources', 'a source cited nowhere', lambda d: sub(d, 'sources.tsv', '\nG4\t', '\nG9\t')),
    ('words', 'a gift said to be from the company', lambda d: sub(d, 'LIMITS.md', 'not from the company', 'not from the company. He received $106,000 from Anthropic')),
    ('words', 'a refused word', lambda d: sub(d, 'LIMITS.md', 'not why.', 'not why, because.')),
    ('figure', 'a drawn text changed in the page', lambda d: sub(d, 'figure.html', '>11th of 100<', '>12th of 100<')),
]


def main():
    d = load()
    res = test(d)
    ok = True
    for name, (n, o) in res.items():
        print(f'{name}: {n} items, {len(o)} faults')
        for x in o:
            print('  FAULT', x)
        ok = ok and not o
    refused = 0
    for name, what, plant in PLANTS:
        try:
            got = test(plant(d))[name][1]
        except Exception as e:  # an exception is a failure of the plant, not a refusal
            got = []
            print(f'  PLANTED FAULT RAISED {type(e).__name__}: {what}')
        if got:
            refused += 1
        else:
            print('  PLANTED FAULT NOT REFUSED BY ITS OWN TEST:', what)
    print(f'planted faults: {refused} of {len(PLANTS)} refused, each by its own test')
    ok = ok and refused == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
