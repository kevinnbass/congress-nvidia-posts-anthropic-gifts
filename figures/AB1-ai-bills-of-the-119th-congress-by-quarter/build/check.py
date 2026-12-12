"""Tests this folder against itself. Reads only; its last line is PASS or FAIL.
1. Counts every row of record/months.tsv and record/quarters.tsv again by its own code (plain splitting of the lines, the periods walked
   by date limits, not by the text of a date), and the numbers the picture prints in record/cells.tsv; and, from
   record/data_center_bills_beside_this_class.tsv, the data-center bills and those of them in this class, each bill looked up in
   record/ai_bills.tsv.
2. Reads the bars from figure.html's drawing: every part of a bar carries its record value, is as tall as that value on one scale and
   stands on the part below; the lowest stands on the axis; blue is Democratic, red Republican, grey Independent; the pale bar is the last.
3. Tests that elements.tsv is record/strings.tsv filled from record/cells.tsv, that figure.html draws each of those texts and no other,
   and that the count printed above a bar is the sum of its parts.
4. Finds every number written in digits in elements.tsv and LIMITS.md among the values of record/cells.tsv and record/quarters.tsv, or in the list of
   exceptions typed below, each with its reason.
5. Tests every sentence of claims.tsv: each number is a value of the cells it rests on, and each comparison holds by its own rule below.
6. Plants faults, each of which must be rejected.
Usage: python3 -I -B build/check.py
"""
import copy
import datetime
import re
import sys
from decimal import Decimal
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

PARTY = {'democratic': 'D', 'republican': 'R', 'independent': 'I'}
EXCEPT = {'2025': 'a year', '2026': 'a year', '119': 'the number of the Congress', '1': 'a day of a date, or one', '19': 'a day of a date', '4': 'a day of a date', '8': 'a day of a date', '9': 'a day of a date',
          '100': 'of every 100 bills', '5889': 'a bill number', '146': 'a bill number', '1071': 'a bill number', '5511': 'a bill number', '2164': 'a bill number', '4991': 'a bill number', '12': 'the law number 119-12, or the resolutions (record/cells.tsv)',
          '60': 'the law number 119-60',
          '4214': 'a bill number', '4825': 'a bill number', '5493': 'a bill number', '0.05': 'the usual line of the test', '0.34': "Fisher's exact test, two-sided, on the four numbers beside it; computed again by this script",
          '6402': 'a bill number', '3': 'a day of a date', '2': 'titles read of each bill', '1736': 'a bill number', '1770': 'a bill number', '3679': 'a bill number', '5764': 'a bill number', '5784': 'a bill number', '8881': 'a bill number', '9339': 'a bill number'}


def rows(p):
    return build.tsv(p)


def periods(first, last, months):
    """Each period as (name, first day, first day of the next)."""
    out, y, m = [], first.year, 1
    while datetime.date(y, m, 1) <= last:
        n = m + months
        nxt = datetime.date(y + (n > 12), n - 12 if n > 12 else n, 1)
        out.append((f'{y}-{m:02d}' if months == 1 else f'{y}-Q{m // 3 + 1}', datetime.date(y, m, 1), nxt))
        y, m = nxt.year, nxt.month
    return out


def test_periods(ai, every, table, months):
    bad = []
    d = datetime.date.fromisoformat
    A = [(d(r['introduced']), r['party']) for r in ai]
    B = [d(r['introduced']) for r in every]
    P = periods(min(B), max(B), months)
    name = 'month' if months == 1 else 'quarter'
    if [r[name] for r in table] != [p[0] for p in P]:
        bad.append(f'{name}s: the periods are not those of the record')
    for r, (k, a, b) in zip(table, P):
        n = {c: sum(a <= x < b and q == p for x, q in A) for c, p in PARTY.items()}
        t, allb = sum(a <= x < b for x, _ in A), sum(a <= x < b for x in B)
        want = {**{c: str(v) for c, v in n.items()}, 'ai_bills': str(t), 'all_bills_and_joint_resolutions': str(allb), 'division': f'100 x {t} / {allb}', 'whole': 'yes' if max(B) >= b else f'no: to {max(B)}'}
        for c, v in want.items():
            if r[c] != v:
                bad.append(f'{k} {c}: {r[c]}, counted again {v}')
        if abs(float(r['ai_bills_per_100']) - 100 * t / allb) > 0.00501:
            bad.append(f"{k}: {r['ai_bills_per_100']} per 100, counted again {100 * t / allb}")
    return bad


def test_centers(cells, centers, ai):
    ids, mine = [r['bill'] for r in centers], [r['bill'] for r in ai]
    both = [b for b in ids if b in mine]
    bad = [f'{b}: its mark in_this_class is wrong' for b, r in zip(ids, centers) if r['in_this_class'] != ('yes' if b in mine else 'no')]
    want = {'data_center_bills': len(set(ids)), 'data_center_bills_in_this_class': len(both),
            **{f'data_center_bills_{k}': sum(r['names_data_centers'][:n] in w for r in centers) for k, n, w in (('by_title', 15, ('yes: in a title',)), ('by_text', 6, ('yes: i', 'by its')), ('not_named', 2, ('no',)))}}
    want['data_center_bills_by_text'] -= want['data_center_bills_by_title']
    return bad + [f'cells.tsv {k}: {cells[k]}, counted again {v}' for k, v in want.items() if cells[k] != str(v)]


def test_cells(cells, ai, every, left, quarters, months):
    c = {k: v.replace(',', '') for k, v in cells.items()}
    p = [r['party'] for r in ai]
    want = {'ai_bills': len(ai), 'democratic': p.count('D'), 'republican': p.count('R'), 'independent': p.count('I'), 'all_bills': len(every),
            'all_democratic': sum(r['party'] == 'D' for r in every), 'all_republican': sum(r['party'] == 'R' for r in every),
            'read_and_left_out': len(left), 'close_cases': sum(r['ruling'] == 'close case' and '.Res.' not in r['bill'].replace('H.J.Res.', '').replace('S.J.Res.', '') for r in left),
            'beyond_referral': sum('eferred to' not in r['latest_action'] or 'Received in the Senate' in r['latest_action'] for r in ai if 'ntroductory' not in r['latest_action'] and 'tar Print' not in r['latest_action'] and 'tar print' not in r['latest_action']),
            'passed_the_house': sum('Received in the Senate' in r['latest_action'] for r in ai), 'distinct_titles': len({re.sub(r' of 202[56]$', '', r['title']) for r in ai}),
            'in_a_summary': sum(r['summary_names_ai'] == 'yes' and 'resolution' not in r['ruling'] for r in left), 'in_the_summary_only': sum(r['found_by'].startswith('summary') for r in left),
            'close_cases_law': sum(r['ruling'] == 'close case' and 'Law' in r['public_law'] for r in left),
            'all_first_quarter': quarters[0]['all_bills_and_joint_resolutions'], 'all_third_quarter': quarters[6]['all_bills_and_joint_resolutions']}
    want.update({f'{w}_{y}': sum(int(r[w]) for r in quarters if r['quarter'].startswith(y)) for w in ('democratic', 'republican') for y in ('2025', '2026')})
    want.update({'q' + r['quarter'].replace('-Q', 'q'): r['ai_bills'] for r in quarters})
    want.update({'m' + r['month'].replace('-', '_'): r['ai_bills'] for r in months})
    want['in_a_summary_read_by_title'] = want['in_a_summary'] - want['in_the_summary_only']
    bad = [f'cells.tsv {k}: {c[k]}, counted again {v}' for k, v in want.items() if c[k] != str(v)]
    for k, r in (('per_100_first_quarter', quarters[0]), ('per_100_third_quarter', quarters[6])):
        if abs(float(c[k]) - 100 * int(r['ai_bills']) / int(r['all_bills_and_joint_resolutions'])) > 0.0501:
            bad.append(f'cells.tsv {k}')
    if sum(int(r['ai_bills']) for r in quarters) != len(ai) or sum(int(r['ai_bills']) for r in months) != len(ai):
        bad.append('the bars do not add up to the count')
    return bad


def test_bars(html, quarters):
    bad, drawn = [], {}
    V = build.VIEW['quarter']
    for k, p, v, y, h, colour, pale in re.findall(r'<rect data-bar="([^"]+)" data-part="([^"]+)" data-value="(\d+)" x="[0-9.]+" y="([0-9.]+)" width="[0-9.]+" height="([0-9.]+)" fill="([^"]+)" opacity="([^"]+)"/>', html):
        drawn.setdefault(k, []).append((p, int(v), float(y), float(h), colour, pale))
    if html.count('<rect') != sum(map(len, drawn.values())) or list(drawn) != [r['quarter'] for r in quarters]:
        bad.append('the bars drawn are not the quarters of the record')
        return bad
    colours = dict(build.PARTS)
    for r in quarters:
        foot = V['base']
        have = drawn[r['quarter']]
        if [(p, v) for p, v, *_ in have] != [(p, int(r[p])) for p in PARTY if int(r[p])]:
            bad.append(f"{r['quarter']}: the parts drawn are not the record's")
        for p, v, y, h, colour, pale in have:
            if abs(y + h - foot) > 0.02 or abs(h - v * V['scale']) > 0.02 or colour != colours[p] or (pale != '1') != (r['whole'] != 'yes'):
                bad.append(f"{r['quarter']} {p}: wrong foot, height, colour or paleness")
            foot = y
    return bad


def test_elements(elements, strings, cells, html, quarters):
    bad = []
    S = [s for s in strings if s['view'] in ('both', 'quarter')]
    if [s['element_id'] for s in S] != [e['element_id'] for e in elements]:
        return ['elements.tsv does not list the texts of strings.tsv']
    for s, e in zip(S, elements):
        if e['text'] != re.sub(r'\{([a-z0-9_]+)\}', lambda m: cells[m.group(1)], s['frame']) or e['size_px_on_1500'] != s['size_px_on_1500']:
            bad.append(f"{e['element_id']}: not its frame filled from the record")
    drawn = dict(re.findall(r'data-el="([^"]+)"><span class="t">(.*?)</span></div>', html))
    if {k: unescape(v.replace('<br>', ' ')) for k, v in drawn.items()} != {e['element_id']: e['text'] for e in elements}:
        bad.append('figure.html does not draw the texts of elements.tsv')
    T = {e['element_id']: e['text'] for e in elements}
    for r in quarters:
        if T[f"val.{r['quarter']}"] != str(sum(int(r[p]) for p in PARTY)):
            bad.append(f"{r['quarter']}: the count printed is not the sum of the parts")
    return bad


def numbers(text):
    return [m.group(0).rstrip('.,') for m in re.finditer(r'(?<![A-Za-z0-9])[0-9][0-9,]*(?:\.[0-9]+)?', text)]


def test_numbers(texts, cells, quarters):
    ok = {v.replace(',', '') for v in cells.values()} | {v for r in quarters for v in r.values()}
    return [f'{n}: {x} is neither a value of the record nor a listed exception' for n, t in texts.items() for x in numbers(t) if x.replace(',', '') not in ok and x.replace(',', '') not in EXCEPT]


def fisher(a, n1, c, n2):
    """Two-sided, the four-cell table a of n1 and c of n2, by exact whole-number arithmetic."""
    from math import comb
    k, whole = a + c, 0
    terms = [comb(n1, x) * comb(n2, k - x) for x in range(max(0, k - n2), min(k, n1) + 1)]
    whole = sum(terms)
    at = comb(n1, a) * comb(n2, k - a)
    return float(Decimal(sum(t for t in terms if t <= at)) / Decimal(whole))


def rules(cells, quarters, ai):
    c = {k: float(v.replace(',', '')) for k, v in cells.items() if re.fullmatch(r'[0-9,.]+', v)}
    B = {r['bill']: r for r in ai}
    q3 = lambda b, t: B[b]['title'] == t and '2026-07-01' <= B[b]['introduced'] <= '2026-09-30'
    whole = [int(r['ai_bills']) for r in quarters if r['whole'] == 'yes']
    return {'none': True,
            'shares_are_the_divisions': all(f"{100 * c[a] / c[b]:.1f}" == cells[s] for a, b, s in (('q2025q1', 'all_first_quarter', 'per_100_first_quarter'), ('q2026q3', 'all_third_quarter', 'per_100_third_quarter'))),
            'near_even': abs(c['democratic'] - c['republican']) / c['ai_bills'] < 0.05,
            'half_of_all_bills': 0.45 <= c['all_third_quarter'] / c['all_first_quarter'] < 0.5,
            'nearly_four_times': 3.75 <= c['q2026q3'] / c['q2025q1'] < 4,
            'down_and_up': c['all_third_quarter'] < c['all_first_quarter'] and c['q2026q3'] > c['q2025q1'],
            'lowest_and_highest_whole_quarter': whole[0] == min(whole) and whole[-1] == max(whole),
            'first_day_medicare': B['H.R. 193']['introduced'] == min(r['introduced'] for r in ai) == '2025-01-03' and 'payment under the Medicare program' in B['H.R. 193']['official_title'],
            'titles_of_the_third_quarter': q3('H.R. 9917', 'AI Kill Switch Act') and q3('S. 5417', 'AI Emergency Button Act') and q3('S. 5493', 'Ban Artificial Superintelligence Act of 2026') and q3('H.R. 10044', 'AI Tax and Work Protection Act'),
            'under_two_years': max(r['introduced'] for r in ai) < '2027-01-03',
            'by_chance': abs(fisher(int(c['democratic']), int(c['all_democratic']), int(c['republican']), int(c['all_republican'])) - 0.34) < 0.005}


def test_claims(claims, cells, R):
    bad = []
    for c in claims:
        ids = [] if c['rests_on'] == 'record/ai_bills.tsv' else c['rests_on'].split('; ')
        miss = [i for i in ids if i not in cells]
        ok = {cells[i].replace(',', '') for i in ids if i in cells} | {'2025', '2026', '100', '4'}
        if miss or any(x.replace(',', '') not in ok for x in numbers(c['sentence'])) or not R.get(c['test']):
            bad.append(f"claims.tsv {c['n']}: a number that is not in the cells it rests on, or a comparison that does not hold")
    return bad


def main():
    rec = F / 'record'
    ai, every, left = rows(rec / 'ai_bills.tsv'), rows(rec / 'all_bills.tsv'), rows(rec / 'read_and_left_out.tsv')
    centers = rows(rec / 'data_center_bills_beside_this_class.tsv')
    months, quarters, strings = rows(rec / 'months.tsv'), rows(rec / 'quarters.tsv'), rows(rec / 'strings.tsv')
    cells = {r['id']: r['value'] for r in rows(rec / 'cells.tsv')}
    elements, claims = rows(F / 'elements.tsv'), rows(F / 'claims.tsv')
    html, limits = (F / 'figure.html').read_text(encoding='utf-8'), (F / 'LIMITS.md').read_text(encoding='utf-8')
    R = rules(cells, quarters, ai)
    texts = {'elements.tsv': '\n'.join(e['text'] for e in elements), 'LIMITS.md': limits}
    bad = (test_periods(ai, every, months, 1) + test_periods(ai, every, quarters, 3) + test_cells(cells, ai, every, left, quarters, months) + test_centers(cells, centers, ai) + test_bars(html, quarters)
           + test_elements(elements, strings, cells, html, quarters) + test_numbers(texts, cells, quarters) + test_claims(claims, cells, R) + [f'the rule {k} does not hold' for k, v in R.items() if not v])
    for b in bad:
        print('  FAULT', b)
    print(f'check: {len(ai)} AI bills, {len(months)} months and {len(quarters)} quarters counted again; {len(centers)} data-center bills, {cells["data_center_bills_in_this_class"]} in this class; {html.count("<rect")} parts of bars and {len(elements)} texts against the record; '
          f'the numbers of elements.tsv and LIMITS.md; {len(claims)} sentences of claims.tsv: {len(bad)} faults')

    def changed(table, i, col, value):
        t = copy.deepcopy(table)
        t[i][col] = value
        return t
    at = {e['element_id']: i for i, e in enumerate(elements)}
    plants = {
        'a month raised by one': lambda: test_periods(ai, every, changed(months, 17, 'ai_bills', '37'), 1),
        'a quarter with a bill moved from one party to the other': lambda: test_periods(ai, every, changed(changed(quarters, 6, 'democratic', '37'), 6, 'republican', '28'), 3),
        'the share of a quarter changed in its last digit': lambda: test_periods(ai, every, changed(quarters, 6, 'ai_bills_per_100', '3.59'), 3),
        'the last quarter called whole': lambda: test_periods(ai, every, changed(quarters, 7, 'whole', 'yes'), 3),
        'one AI bill left out': lambda: test_periods(ai[1:], every, quarters, 3),
        'the large number raised by one': lambda: test_cells(dict(cells, ai_bills='289'), ai, every, left, quarters, months),
        'a data-center bill marked the wrong way': lambda: test_centers(cells, changed(centers, 0, 'in_this_class', 'no' if centers[0]['in_this_class'] == 'yes' else 'yes'), ai),
        'a data-center bill left out': lambda: test_centers(cells, centers[1:], ai),
        'the 56 lowered by one': lambda: test_cells(dict(cells, in_a_summary='55'), ai, every, left, quarters, months),
        'no close case became law': lambda: test_cells(dict(cells, close_cases_law='0'), ai, every, left, quarters, months),
        'the 11 raised by one': lambda: test_centers(dict(cells, data_center_bills_in_this_class='12'), centers, ai),
        'a bar drawn taller than its value': lambda: test_bars(re.sub(r'(data-bar="2026-Q3" data-part="republican".*?height=")[0-9.]+', r'\g<1>295.40', html, count=1), quarters),
        'two colours changed round': lambda: test_bars(html.replace(build.RED + '" opacity', 'X" opacity').replace(build.BLUE + '" opacity', build.RED + '" opacity').replace('X" opacity', build.BLUE + '" opacity'), quarters),
        'the last bar drawn as a whole quarter': lambda: test_bars(html.replace(f'opacity="{build.PALE}"', 'opacity="1"'), quarters),
        'a limit with a number the record lacks': lambda: test_numbers({'LIMITS.md': limits + ' 291 bills.'}, cells, quarters),
        'a sentence with a wrong number': lambda: test_claims(changed(claims, 0, 'sentence', claims[0]['sentence'] + ' 67.'), cells, R),
        'a comparison with no rule': lambda: test_claims(changed(claims, 0, 'test', 'no such rule'), cells, R)}
    for e in elements:   # every drawn text, one character changed in elements.tsv
        t = e['text']
        wrong = (re.sub(r'\d', lambda m: str((int(m.group(0)) + 1) % 10), t, count=1) if re.search(r'\d', t) else t[:-1])
        plants[f"the text {e['element_id']} changed"] = lambda i=at[e['element_id']], w=wrong: test_elements(changed(elements, i, 'text', w), strings, cells, html, quarters)
        plants[f"the text {e['element_id']} changed on the page"] = lambda k=e['element_id'], w=wrong: test_elements(elements, strings, cells, re.sub(r'(data-el="%s"><span class="t">).*?(</span></div>)' % re.escape(k), lambda m: m.group(1) + w + m.group(2), html), quarters)
    missed = [k for k, f in plants.items() if not f()]
    for m in missed:
        print('  PLANT NOT REJECTED', m)
    print(f'planted faults: {len(plants) - len(missed)} of {len(plants)} rejected')
    good = not bad and not missed
    print('check:', 'PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
