"""Tests this folder against itself. Reads only; prints a last line PASS or FAIL.
1. Counts the clients of every year again by its own code, letter by letter and without a regular expression, from record/reports.tsv,
   and compares them with bars.tsv, clients.tsv and cells.tsv; tests that no report stands twice.
   One method for all ten years: every row is a latest version of a report in the copy of the register, with the copy's client name.
2. Tests the control of 2019 to 2025 (the two public tables beside the rule), the reports they lack, the letters read as another
   meaning, the rows of 2016 to 2018 with the letters alone, and the first registration and report of a client named Anthropic.
3. Tests that elements.tsv is record/strings.tsv filled from record/cells.tsv, and that every number drawn is a record value or a year.
4. Reads the bars from figure.html: one a year from 2016 to 2025, each as tall as its record value on one scale from 0, the bar of 2025
   red and no other, no bar of 2026; one dashed line, between 2022 and 2023.
5. Finds every number of LIMITS.md and claims.tsv among the values of the record or in the typed list OTHER, each with its reason.
6. Plants faults, each of which must be rejected.
Usage: python3 -I -B build/check.py
"""
import collections
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

DROP = {'INC', 'LLC', 'PBC', 'CORP', 'CORPORATION', 'CO', 'COMPANY', 'THE'}
KEEP = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
OTHER = {'100': 'in every 100', '1': 'a quarter, a day or a count of one', '30': 'the texts read', '0910': 'part of a regulation number', '45': 'part of a regulation number',
         '2': 'two clients, two reports or two names; a form name', '3': 'three years; a point of a list', '10': 'ten years; reports read out', '4': 'a quarter; a point of a list',
         '5': 'a point of a list', '6': 'a point of a list', '7': 'a point of a list', '3000': 'pixels', '12': 'reports whose client name differs between the public tables and the copy (record/control.tsv)',
         '9': 'a day of a date', '13': 'a day of a date', '20': 'a day of a date'}


def own_fold(name):
    out = ''.join(ch if ch in KEEP else ' ' for ch in name.upper())
    return ' '.join(w for w in out.split() if w not in DROP)


def load():
    t = {p.stem: build.tsv(p) for p in (F / 'record').glob('*.tsv')}
    t['elements'], t['claims'] = build.tsv(F / 'elements.tsv'), build.tsv(F / 'claims.tsv')
    t['html'] = (F / 'figure.html').read_text(encoding='utf-8')
    t['limits'] = (F / 'LIMITS.md').read_text(encoding='utf-8')
    return t


def numbers(s):
    return re.findall(r'(?<![A-Za-z0-9.,-])[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?', s)


def test(t):
    bad = []
    C = {r['id']: r['value'] for r in t['cells']}
    names, words, every = (collections.defaultdict(set) for _ in range(3))
    n, nw = collections.Counter(), collections.Counter()
    if len({r['filing_uuid'] for r in t['reports']}) != len(t['reports']):
        bad.append('a report stands twice in reports.tsv')
    for r in t['reports']:
        c, y, k = own_fold(r['client_as_filed']), r['year'], r['the_issue_text_holds']
        if r['in_the_public_tables'] in ('S1', 'S2'):
            every[y].add(own_fold(r['client_in_the_public_table']))
        if (r['counted'] == 'yes') != (k in ('words', 'letters_AI')):
            bad.append(f"{r['filing_uuid']}: counted against the rule")
        if (k in ('letters_other', 'letters_bill_title_alone')) != (r['the_letters_read_as'].startswith(('no:', 'not settled:'))) or (k == 'letters_AI') != (r['the_letters_read_as'] == 'artificial intelligence'):
            bad.append(f"{r['filing_uuid']}: its class and the reading of its letters do not agree")
        if y < '2019' and r['in_the_public_tables'] != 'no: before the public tables' or y >= '2019' and r['in_the_public_tables'] not in ('S1', 'S2', 'no: the public tables lack it'):
            bad.append(f"{r['filing_uuid']}: the column in_the_public_tables")
        if k in ('words', 'letters_AI'):
            names[y].add(c)
            n[y] += 1
        if k == 'words':
            words[y].add(c)
            nw[y] += 1
    if [b['year'] for b in t['bars']] != build.YEARS or set(names) != set(build.YEARS):
        bad.append('bars.tsv does not hold the years 2016 to 2025')
    for b in t['bars']:
        y = b['year']
        if (int(b['clients']), int(b['reports'])) != (len(names[y]), n[y]) or C[f'clients_{y}'] != str(len(names[y])):
            bad.append(f'{y}: counted again {len(names[y])} clients on {n[y]} reports')
        if (int(b['clients_by_the_two_words']), int(b['reports_by_the_two_words'])) != (len(words[y]), nw[y]) or C[f'words_{y}'] != str(len(words[y])):
            bad.append(f'{y}: by the two words, counted again {len(words[y])}')
        if y >= '2019' and int(b['clients_on_any_report_of_the_public_tables']) != len(every[y]):
            bad.append(f'{y}: on any report of the tables, counted again {len(every[y])}')
        if {r['client_folded'] for r in t['clients'] if r['year'] == y} != names[y] or {r['client_folded'] for r in t['clients'] if r['year'] == y and r['holds_the_two_words'] == 'yes'} != words[y]:
            bad.append(f'{y}: clients.tsv')
    for k in t['control']:
        y = k['year']
        tab = [r for r in t['reports'] if r['year'] == y and r['in_the_public_tables'] in ('S1', 'S2')]
        lack = [r for r in t['reports'] if r['year'] == y and r['in_the_public_tables'] == 'no: the public tables lack it']
        cnt = [r for r in tab if r['counted'] == 'yes']
        got = (k['table_reports'], k['table_reports_counted_by_the_rule'], k['table_reports_the_rule_leaves'], k['reports_counted_that_the_tables_lack'],
               k['table_clients_by_the_tables_names'], k['table_reports_whose_name_differs_in_the_copy'])
        want = (len(tab), len(cnt), len(tab) - len(cnt), sum(r['counted'] == 'yes' for r in lack), len(every[y]), sum(r['client_as_filed'] != r['client_in_the_public_table'] for r in tab))
        if got != tuple(map(str, want)) or len(cnt) + want[3] != n[y]:
            bad.append(f'control.tsv {y}')
    if [k['year'] for k in t['control']] != build.YEARS[3:]:
        bad.append('control.tsv does not hold 2019 to 2025')
    letters = collections.Counter((r['year'], r['counted']) for r in t['letters_only_2016_2018'])
    for y in build.YEARS[:3]:
        if letters[y, 'yes'] != n[y] - nw[y]:
            bad.append(f'{y}: letters_only_2016_2018.tsv')
    first = min((r['year'], r['quarter']) for r in t['reports'] if r['counted'] == 'yes' and 'ANTHROPIC' in own_fold(r['client_as_filed']).split())
    fa = t['first_anthropic']
    if first != (C['anthropic_year'], C['anthropic_quarter']) or first != ('2023', '1') or [r['kind'] for r in fa] != ['registration'] * 2 + ['quarterly report'] * 2 \
            or (fa[2]['year'], fa[2]['quarter']) != first or not fa[0]['day_posted'] < fa[2]['day_posted']:
        bad.append(f'the first report of a client named Anthropic: {first}')
    if [r['year'] for r in t['any_version']] != build.YEARS or any(int(r['clients_on_any_version']) - len(names[r['year']]) != (0 if r['clients_only_on_an_earlier_version'] == 'none' else len(r['clients_only_on_an_earlier_version'].split('; '))) for r in t['any_version']):
        bad.append('any_version.tsv')
    for e, s in zip(t['elements'], t['strings']):
        want = s['frame']
        for i, v in C.items():
            want = want.replace('{' + i + '}', v)
        if (e['element_id'], e['text'], e['size_px_on_1500']) != (s['element_id'], want, s['size_px_on_1500']):
            bad.append(f"elements.tsv {e['element_id']}: not its frame filled from the record")
        for x in numbers(e['text']):
            if x not in C.values() and x not in build.YEARS:
                bad.append(f"elements.tsv {e['element_id']}: the number {x} is not in the record")
        if build.nb(e['text']) not in t['html']:
            bad.append(f"{e['element_id']} is not drawn as elements.tsv has it")
    if len(t['elements']) != len(t['strings']) or t['html'].count('data-el=') != len(t['strings']):
        bad.append('the elements drawn are not those of strings.tsv')
    bars = re.findall(r'<rect data-bar="(\d+)" data-value="(\d+)" x="([0-9.]+)" y="([0-9.]+)" width="[0-9.]+" height="([0-9.]+)" fill="(#[0-9a-f]+)"/>', t['html'])
    if [b[0] for b in bars] != build.YEARS or t['html'].count('data-bar=') != len(build.YEARS):
        bad.append('figure.html does not draw one bar a year from 2016 to 2025')
    for y, v, x, top, h, fill in bars:
        if v != str(len(names[y])) or abs(float(h) - len(names[y]) * build.SCALE) > 0.01 or abs(float(top) + float(h) - build.BASE) > 0.01 or (fill == build.RED) != (y == '2025'):
            bad.append(f'the bar {y} is not its value on the scale, or has the wrong colour')
    marks = [float(m) for m in re.findall(r'<line data-mark="2022" x1="([0-9.]+)"', t['html'])]
    at = {b[0]: float(b[2]) for b in bars}
    if len(marks) != 1 or not at.get('2022', 0) + build.BAR_W < marks[0] < at.get('2023', 0):
        bad.append('the dashed line is not once between 2022 and 2023')
    vals = {v for name in ('cells', 'bars', 'folds', 'all_clients', 'control', 'any_version') for r in t[name] for v in r.values()}
    vals |= {f'{int(v):,}' for v in vals if v.isdigit()}
    for where, text in [('LIMITS.md', t['limits'])] + [(f"claims.tsv {c['n']}", c['sentence']) for c in t['claims']]:
        for x in numbers(text):
            if x not in vals and x not in OTHER and x not in build.YEARS:
                bad.append(f'{where}: the number {x} is not in the record')
    for c in t['claims']:
        ids = c['rests_on'].split('; ')
        if any(i not in C for i in ids):
            bad.append(f"claims.tsv {c['n']}: rests on a cell that is not there")
        else:
            for x in numbers(c['sentence']):
                if x not in build.YEARS and x not in [C[i] for i in ids]:
                    bad.append(f"claims.tsv {c['n']}: {x} is not a value of its cells")
    return bad


def main():
    t = load()
    bad = test(t)
    for b in bad:
        print('  FAULT', b)
    print(f"check: {len(t['reports'])} reports, all ten years counted again from their rows: " + ', '.join(f"{b['year']} {b['clients']}" for b in t['bars']) + f"; {len(t['clients'])} client rows, {len(t['elements'])} drawn texts, 10 bars, {len(t['claims'])} claims: {len(bad)} faults")

    def row(name, i, **kw):
        return dict(t, **{name: [dict(r, **kw) if j == i else r for j, r in enumerate(t[name])]})
    el = {r['element_id']: i for i, r in enumerate(t['elements'])}
    ci = {r['id']: i for i, r in enumerate(t['cells'])}
    i25 = next(i for i, r in enumerate(t['reports']) if 'ANTHROPIC' in r['client_as_filed'] and r['year'] == '2023')
    plants = {
        'a digit of a drawn number changed': row('elements', el['val.2023'], text='565'),
        'a digit of the large number changed': row('elements', el['big'], text='995 clients'),
        'a cell and its drawn number changed together': dict(row('cells', ci['clients_2019'], value='127'), elements=[dict(r, text=r['text'].replace('126', '127')) for r in t['elements']]),
        'a client moved to another year': row('reports', i25, year='2022'),
        'a report put in twice': dict(t, reports=t['reports'] + t['reports'][:1]),
        'a client left out of clients.tsv': dict(t, clients=t['clients'][1:]),
        'a bar drawn taller': dict(t, html=re.sub(r'(data-bar="2021".*? height=")([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) + 20:.2f}', t['html'], count=1)),
        'a grey bar drawn red': dict(t, html=re.sub(r'(data-bar="2024"[^>]*fill=")#[0-9a-f]+', r'\g<1>' + build.RED, t['html'], count=1)),
        'a bar of 2026 added': dict(t, html=t['html'].replace('</svg>', '<rect data-bar="2026" data-value="900" x="1.00" y="1.00" width="1.00" height="1.00" fill="#a9aca5"/></svg>')),
        'the dashed line moved a year': dict(t, html=re.sub(r'(data-mark="2022" x1=")[0-9.]+', r'\g<1>832.80', t['html'])),
        'the rule taken off the picture': dict(t, html=t['html'].replace('Counted: ', '')),
        'the control of 2019 one report apart': row('control', 0, table_reports_counted_by_the_rule='445'),
        'a report the public tables lack marked as theirs': row('reports', next(i for i, r in enumerate(t['reports']) if r['in_the_public_tables'] == 'no: the public tables lack it'), in_the_public_tables='S1'),
        'a report the public tables lack dropped': dict(t, reports=[r for r in t['reports'] if r['filing_uuid'] != next(q['filing_uuid'] for q in t['reports'] if q['in_the_public_tables'] == 'no: the public tables lack it' and q['counted'] == 'yes')]),
        'letters read as another meaning but counted': row('reports', next(i for i, r in enumerate(t['reports']) if r['the_issue_text_holds'] == 'letters_other'), the_issue_text_holds='letters_AI', counted='yes'),
        'a year of the copy left out': dict(t, reports=[r for r in t['reports'] if r['year'] != '2017']),
        'a report of another class counted': row('reports', next(i for i, r in enumerate(t['reports']) if r['counted'] == 'no'), counted='yes'),
        'a number in LIMITS.md that the record lacks': dict(t, limits=t['limits'] + '\nPlanted: 4,321 clients.'),
        'a number of a claim changed': row('claims', 0, sentence=t['claims'][0]['sentence'].replace('994', '949')),
    }
    caught = 0
    for name, p in plants.items():
        if test(p):
            caught += 1
        else:
            print('  PLANT NOT CAUGHT', name)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    ok = not bad and caught == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
