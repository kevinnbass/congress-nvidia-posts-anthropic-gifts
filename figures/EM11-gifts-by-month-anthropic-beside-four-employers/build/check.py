"""Tests this folder against the study's tables and against itself. Reads only; prints a last line PASS or FAIL.
1. Counts every row of record/months.tsv, record/totals.tsv, record/every_line_count.tsv and record/employers_on_the_rule.tsv,
   and the recipient committees of each month, again by its own code: it reads the line files with Python's csv module,
   takes the rows of lines_went.tsv out and puts those of lines_came.tsv in, sums each member's lines with Python's Decimal, leaves out
   a member whose net from an employer is at or below zero, and only then sums the members (by month and in total).
2. Tests record/open_row.tsv: the one line taken out is among the lines once, and the published entry BR1 holds its receipt line and
   its refund line of the same day and amount.
3. Reads the bars from figure.html's drawing: each bar's value is its month's value in record/months.tsv, each bar starts on the axis at
   0 and is as tall as its value on the axis's scale; the red bars are Anthropic's and no other; one bracket is drawn, under the
   October and November 2026 bars and no other, and its note mark.octnov is drawn.
   Tests the margin of Amazon above JPMorgan Chase in record/cells.tsv against the recount of every employer, and the givers of the
   four together in record/cells.tsv (a giver: a name, column giver_id, under one employer, on gift lines) against the recount.
4. Tests that elements.tsv is record/strings.tsv filled from record/cells.tsv, and that a value is printed above every Anthropic bar of
   more than $500,000 and above September 2026, and above no other.
5. Finds every number written in digits in elements.tsv and LIMITS.md among the values of the record, or in the list of exceptions
   typed below, each with its reason.
6. Tests every sentence of claims.tsv: each number written in digits is a value of the cells it rests on, and each sentence whose
   words carry a comparison or a share is tested against the record by its own rule (CLAIM_TESTS below).
7. Plants faults, each of which must be rejected.
Usage: python3 -I -B build/check.py [--repo <the repository>]
"""
import argparse
import collections
import copy
import csv
import os
import re
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

csv.field_size_limit(10 ** 9)
FIVE = ['anthropic', 'google', 'microsoft', 'goldman_sachs', 'amazon']
FOUR = FIVE[1:]
OPEN = {'company': 'anthropic', 'member_key': 'bluntrochester', 'date': '2026-09-20', 'dollars': '7000.00', 'giver': 'MARKOV, TODOR'}
EXCEPT = {  # numbers typed in LIMITS.md or on the picture that are not values of the record, each with its reason
    '2025': 'a year', '2026': 'a year', '533': 'the members serving on Nov. 26, 2026 (the study\'s roster; data/members/members.tsv)',
    '26': 'a day of a date', '3': 'a day of a date', '1': 'a day of a date', '20': 'a day of a date', '22': 'a day of a date',
    '23': 'months from January 2025 to November 2026; a day of a date', '0': 'the axis at $0', '0.5': 'an axis value ($0.5M)', '1.5': 'an axis value ($1.5M)',
    '2': 'an axis value ($2M)', '500,000': 'the line above which a bar\'s value is printed', '2,332,610': 'the largest Anthropic month of the picture EM5 of the entry EM1 (its elements.tsv, row peak.label)',
    '14': 'the words of the column names',
    '-63,500.00': 'the main count\'s known open rows: made before this folder was written, by a script that is not in it', '7,084,347.98': 'the same',
    '7,000.00': 'the open row (record/open_row.tsv)', '12': 'months in a year', '11': 'months of 2026 drawn', '2022': 'a year', '5': 'the five employers',
    '4': 'the four employers', '120,275': 'record/cells.tsv corrected_rows', '120,600': 'record/cells.tsv published_rows', '333': 'record/cells.tsv went_rows', '8': 'record/cells.tsv came_rows',
    '60': 'the share of the page the chart takes at least, per cent', '3000': 'the picture\'s size in pixels', '1500': 'the page\'s size in pixels', '8.5': 'the smallest text in pixels at 560 pixels wide',
    '560': 'a width in pixels', '2.0': 'a version', '1.1': 'a version', '-7,000.00': 'the open row\'s refund line (record/open_row.tsv)', '2,309,610': 'September 2026 on the rule, every line of Anthropic kept (record/months.tsv, basis rule, 2309610.43, to the dollar)',
}


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def raw_rows(p):
    with open(p, encoding='utf-8', newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        h = next(r)
        return h, [tuple(x) for x in r]


def lines(repo):
    h = None
    pub = collections.Counter()
    for i in range(1, 5):
        hh, rows = raw_rows(repo / 'data' / 'controls' / 'employee_lines' / f'part-0{i}.tsv')
        h = h or hh
        pub.update(rows)
    rec = repo / 'figures' / 'SD6-same-day-employer-bars' / 'record'
    _, went = raw_rows(rec / 'lines_went.tsv')
    _, came = raw_rows(rec / 'lines_came.tsv')
    w = collections.Counter(went)
    if any(pub[k] != 1 for k in w) or any(v != 1 for v in w.values()):
        raise SystemExit('a row of lines_went.tsv is not found exactly once')
    if any(pub[k] for k in came):
        raise SystemExit('a row of lines_came.tsv is already among the lines')
    out = (pub - w) + collections.Counter(came)
    return h, out


def recount(h, C):
    ix = {n: i for i, n in enumerate(h)}
    per = {}   # basis -> employer -> member -> month -> Decimal
    meta = {}
    com = collections.defaultdict(set)   # (basis, employer, month) -> committees of the kept lines
    open_hits = [k for k in C if all(k[ix[a]] == b for a, b in OPEN.items())]
    if len(open_hits) != 1 or C[open_hits[0]] != 1:
        raise SystemExit('the open row is not found exactly once')
    for basis in ('every_line', 'rule', 'drawn'):
        per[basis] = {}
        for e in FIVE:
            mm = collections.defaultdict(lambda: collections.defaultdict(Decimal))
            for k, n in C.items():
                if k[ix['company']] != e or k[ix['date']] < '2025-01-01':
                    continue
                if basis == 'drawn' and k == open_hits[0]:
                    continue
                mm[k[ix['member_key']]][k[ix['date']][:7]] += Decimal(k[ix['dollars']]) * n
            if basis != 'every_line':
                mm = {m: v for m, v in mm.items() if sum(v.values()) > 0}
            per[basis][e] = mm
            for k in C:
                if k[ix['company']] == e and k[ix['date']] >= '2025-01-01' and k[ix['member_key']] in mm and not (basis == 'drawn' and k == open_hits[0]):
                    com[(basis, e, k[ix['date']][:7])].add(k[ix['committee_id']])
    for basis in per:
        for e in FIVE:
            kept = set(per[basis][e])
            gifts = [Decimal(k[ix['dollars']]) for k, n in C.items() for _ in range(n)
                     if k[ix['company']] == e and k[ix['date']] >= '2025-01-01' and k[ix['member_key']] in kept and k[ix['gift']] == '1'
                     and not (basis == 'drawn' and k == open_hits[0])]
            givers = {k[ix['giver_id']] for k in C if k[ix['company']] == e and k[ix['date']] >= '2025-01-01' and k[ix['member_key']] in kept
                      and k[ix['gift']] == '1' and not (basis == 'drawn' and k == open_hits[0])}
            nlines = sum(n for k, n in C.items() if k[ix['company']] == e and k[ix['date']] >= '2025-01-01' and k[ix['member_key']] in kept
                         and not (basis == 'drawn' and k == open_hits[0]))
            meta[(basis, e)] = (sorted(gifts), givers, nlines)
    allnet = collections.defaultdict(lambda: collections.defaultdict(Decimal))
    for k, n in C.items():
        if k[ix['date']] >= '2025-01-01':
            allnet[k[ix['company']]][k[ix['member_key']]] += Decimal(k[ix['dollars']]) * n
    emp = {e: sum((v for v in mm.values() if v > 0), Decimal(0)) for e, mm in allnet.items()}
    return per, meta, open_hits[0], ix, com, emp


def months_and_totals(per, meta):
    M, T = {}, {}
    for basis, emps in per.items():
        for key, members in [(e, [e]) for e in FIVE] + [('the_four_together', FOUR)]:
            for mo in build.MONTHS:
                M[(basis, key, mo)] = sum((sum(per[basis][e][m].get(mo, Decimal(0)) for m in per[basis][e]) for e in members), Decimal(0))
            # the total: each member's own sum first, then the members summed
            tot = sum((sum(v.values()) for e in members for v in per[basis][e].values()), Decimal(0))
            y26 = sum((x for e in members for v in per[basis][e].values() for mo, x in v.items() if mo >= '2026-01'), Decimal(0))
            gifts = sorted(g for e in members for g in meta[(basis, e)][0])
            n = len(gifts)
            med = gifts[n // 2] if n % 2 else (gifts[n // 2 - 1] + gifts[n // 2]) / 2
            T[(basis, key)] = {'net_dollars': tot, 'dated_2025': tot - y26, 'dated_2026': y26,
                               'share_dated_2026_pct': (Decimal(100) * y26 / tot).quantize(Decimal('0.1')),
                               'lines': sum(meta[(basis, e)][2] for e in members), 'givers': sum(len(meta[(basis, e)][1]) for e in members),
                               'median_gift': int(med * 100) / Decimal(100), 'members': sum(len(per[basis][e]) for e in members)}
    return M, T


def test_record(M, T, months, totals, every=None, com=None, emp=None, employers=None, cells=None, meta=None):
    bad = []
    for r in months:
        v = M[(r['basis'], r['employer'], r['month'])]
        if Decimal(r['net_dollars']) != v:
            bad.append(f"months.tsv {r['basis']} {r['employer']} {r['month']}: {r['net_dollars']}, counted again {v}")
        if com is not None:
            members = FOUR if r['employer'] == 'the_four_together' else [r['employer']]
            n = sum(len(com[(r['basis'], e, r['month'])]) for e in members)
            if int(r['recipient_committees']) != n:
                bad.append(f"months.tsv {r['basis']} {r['employer']} {r['month']}: {r['recipient_committees']} committees, counted again {n}")
    if {r['basis'] for r in months} != {'drawn', 'rule'} or {r['basis'] for r in totals} != {'drawn', 'rule'}:
        bad.append('months.tsv or totals.tsv holds a basis other than drawn and rule')
    if every is not None:
        if len(every) != 6 * len(build.MONTHS) + 6:
            bad.append(f'every_line_count.tsv has {len(every)} rows')
        for r in every:
            v = M[('every_line', r['employer'], r['month'])] if r['kind'] == 'month' else T[('every_line', r['employer'])]['net_dollars']
            if Decimal(r['net_dollars_every_line_no_member_left_out']) != v:
                bad.append(f"every_line_count.tsv {r['kind']} {r['employer']} {r['month']}: counted again {v}")
    if emp is not None:
        if {r['employer'] for r in employers} != set(emp) or len(employers) != len(emp):
            bad.append('employers_on_the_rule.tsv does not list the employers of the lines')
        for r in employers:
            if Decimal(r['net_dollars']) != emp.get(r['employer']):
                bad.append(f"employers_on_the_rule.tsv {r['employer']}: {r['net_dollars']}, counted again {emp.get(r['employer'])}")
        gap = emp['amazon'] - emp['jpmorgan_chase']
        if Decimal(cells['amazon_above_jpmorgan_chase'].replace(',', '')) != gap or Decimal(cells['jpmorgan_chase_rule_total'].replace(',', '')) != emp['jpmorgan_chase'] \
                or Decimal(cells['amazon_rule_total'].replace(',', '')) != emp['amazon']:
            bad.append(f"cells.tsv: the margin of Amazon above JPMorgan Chase, counted again {gap}")
        if int(cells['employers_in_the_table']) != len(emp):
            bad.append('cells.tsv: the employers of the table, counted again')
    if cells is not None and meta is not None:
        names = collections.Counter(g for e in FOUR for g in meta[('rule', e)][1])
        again = {'givers_four_together': sum(len(meta[('rule', e)][1]) for e in FOUR), 'givers_four_names_in_all': len(names),
                 'givers_four_names_under_two': sum(1 for v in names.values() if v == 2), 'givers_four_names_under_three_or_more': sum(1 for v in names.values() if v >= 3)}
        for k, v in again.items():
            if int(cells[k].replace(',', '')) != v:
                bad.append(f'cells.tsv {k}: {cells[k]}, counted again {v}')
        if again['givers_four_together'] != T[('rule', 'the_four_together')]['givers']:
            bad.append('cells.tsv givers_four_together is not the givers of the four together in totals.tsv')
    if len(months) != 2 * 6 * len(build.MONTHS):
        bad.append(f'months.tsv has {len(months)} rows')
    for r in totals:
        t = T[(r['basis'], r['employer'])]
        for c in ('net_dollars', 'dated_2025', 'dated_2026'):
            if Decimal(r[c]) != t[c]:
                bad.append(f"totals.tsv {r['basis']} {r['employer']} {c}: {r[c]}, counted again {t[c]}")
        if Decimal(r['share_dated_2026_pct']) != t['share_dated_2026_pct']:
            bad.append(f"totals.tsv {r['basis']} {r['employer']} share")
        for c in ('lines', 'givers', 'members'):
            if int(r[c]) != t[c]:
                bad.append(f"totals.tsv {r['basis']} {r['employer']} {c}: {r[c]}, counted again {t[c]}")
        if Decimal(r['median_gift']) != t['median_gift']:
            bad.append(f"totals.tsv {r['basis']} {r['employer']} median: {r['median_gift']}, counted again {t['median_gift']}")
    return bad


def test_open_row(repo, open_rows):
    bad = []
    ours = [r for r in open_rows if r['where'] == 'the corrected lines']
    br1 = [r for r in open_rows if r['where'].startswith('the entry BR1')]
    if len(ours) != 1 or ours[0]['dollars'] != '7000.00' or ours[0]['date'] != '2026-09-20':
        bad.append('open_row.tsv: the line of the corrected lines')
    rows = tsv(repo / 'figures' / 'BR1-blunt-rochester-campaign-refunds' / 'record' / 'conduit_lines.tsv')
    hits = [r for r in rows if r['last_name_as_filed'] == 'MARKOV' and r['date'] == '2026-09-20' and r['amount'] == '7000.00']
    kinds = sorted(r['memo_or_purpose'].split(' ')[0] for r in hits)
    if kinds != ['Contribution', 'Earmarked'] or len(br1) != 2:
        bad.append(f'BR1 holds {len(hits)} lines of the open row ({kinds})')
    return bad


def drawn_bars(html):
    return [(m.group(1), m.group(2), float(m.group(3)), float(m.group(4)), m.group(5))
            for m in re.finditer(r'<rect data-bar="([a-z_]+\.[0-9-]+)" data-value="([0-9.-]+)" x="[0-9.]+" y="([0-9.]+)" width="[0-9.]+" height="([0-9.]+)" fill="(#[0-9a-f]+)"/>', html)]


def test_bars(html, months):
    bad = []
    want = {(r['employer'], r['month']): r['net_dollars'] for r in months if r['basis'] == 'drawn' and r['employer'] in ('anthropic', 'the_four_together')}
    bars = drawn_bars(html)
    if len(bars) != len(want):
        bad.append(f'{len(bars)} bars drawn, {len(want)} in the record')
    for bid, value, top, h, fill in bars:
        e, mo = bid.split('.')
        if want.get((e, mo)) != value:
            bad.append(f'the bar {bid} carries {value}, the record {want.get((e, mo))}')
        if abs(top + h - build.BASE) > 0.01:
            bad.append(f'the bar {bid} does not start on the axis at 0')
        if abs(h - max(float(want.get((e, mo), 'nan')), 0) * build.SCALE / 1e6) > 0.01:
            bad.append(f'the bar {bid} is {h} high, not its value on the scale')
        if (fill == build.RED) != (e == 'anthropic'):
            bad.append(f'the bar {bid} has the wrong colour')
    return bad


def test_bracket(html, elements):
    bad = []
    marks = re.findall(r'<path data-mark="([0-9 -]+)" d="M([0-9.]+) [0-9.]+ V[0-9.]+ H([0-9.]+) V[0-9.]+"', html)
    if len(marks) != 1 or len(re.findall('data-mark=', html)) != 1:
        return [f'{len(marks)} brackets drawn, not one']
    months, a, b = marks[0][0].split(), float(marks[0][1]), float(marks[0][2])
    if months != ['2026-10', '2026-11']:
        bad.append(f'the bracket marks {months}')
    for m in re.finditer(r'<rect data-bar="([a-z_]+)\.([0-9-]+)" data-value="[0-9.-]+" x="([0-9.]+)" y="[0-9.]+" width="([0-9.]+)"', html):
        lo, hi = float(m.group(3)), float(m.group(3)) + float(m.group(4))
        inside = a <= lo and hi <= b
        touches = lo < b and a < hi
        if m.group(2) in ('2026-10', '2026-11') and not inside:
            bad.append(f'the bracket does not span the bar {m.group(1)}.{m.group(2)}')
        if m.group(2) not in ('2026-10', '2026-11') and touches:
            bad.append(f'the bracket reaches the bar {m.group(1)}.{m.group(2)}')
    if not any(e['element_id'] == 'mark.octnov' for e in elements) or 'data-el="mark.octnov"' not in html:
        bad.append('the note of the bracket is not drawn')
    return bad


def test_elements(elements, strings, cells):
    bad = []
    if [e['element_id'] for e in elements] != [s['element_id'] for s in strings]:
        bad.append('elements.tsv and record/strings.tsv list different elements')
    for e, s in zip(elements, strings):
        text = re.sub(r'\{([a-z0-9_.]+)\}', lambda m: cells[m.group(1)], s['frame'])
        if e['text'] != text or e['kind'] != s['kind'] or e['size_px_on_1500'] != s['size_px_on_1500']:
            bad.append(f"elements.tsv {e['element_id']}: not its frame filled from the record")
    return bad


def test_values(elements, months):
    want = {f"val.{r['month']}" for r in months if r['basis'] == 'drawn' and r['employer'] == 'anthropic'
            and (Decimal(r['net_dollars']) > 500000 or r['month'] == '2026-09')}
    have = {e['element_id'] for e in elements if e['element_id'].startswith('val.')}
    return [] if want == have else [f'values printed above {sorted(have)}, not above {sorted(want)}']


def numbers(text):
    return [m.group(0).rstrip('.,').replace('$', '') for m in re.finditer(r'(?<![A-Za-z0-9])-?\$?[0-9][0-9,]*(?:\.[0-9]+)?', text)]


def record_values(folder):
    vals = set()
    for p in sorted((folder / 'record').glob('*.tsv')):
        if p.name == 'strings.tsv':
            continue
        for r in tsv(p):
            for v in r.values():
                for x in numbers(v or ''):
                    vals.add(x.replace(',', ''))
                try:
                    d = Decimal(v)
                    vals.add(f'{d:,.2f}'.replace(',', ''))
                    vals.add(str(int((d + Decimal('0.5')) // 1)))
                    vals.add(str(int(d)))
                except Exception:
                    pass
    return vals


def test_numbers(texts, vals):
    bad = []
    for name, text in texts.items():
        for x in numbers(text):
            k = x.replace(',', '')
            if k in vals or x in EXCEPT or k in EXCEPT:
                continue
            bad.append(f'{name}: the number {x} is neither a value of the record nor a listed exception')
    return bad


def claim_tests(T, M, C):
    a = T[('drawn', 'anthropic')]
    four = T[('drawn', 'the_four_together')]
    sep = M[('drawn', 'anthropic', '2026-09')]
    return {
        'more_than_the_four': a['net_dollars'] > four['net_dollars'],
        'under_half_a_million_2025': Decimal(450000) <= a['dated_2025'] < Decimal(500000),
        'may_to_october_over_half_a_million': all(M[('drawn', 'anthropic', f'2026-{m:02d}')] > 500000 for m in range(5, 11)),
        'september_over_google_all': sep > T[('rule', 'google')]['net_dollars'] and sep > T[('every_line', 'google')]['net_dollars'],
        'four_about_half_2026': Decimal(45) <= four['share_dated_2026_pct'] <= Decimal(55),
        'almost_all_in_one_year': a['share_dated_2026_pct'] >= Decimal(90),
        'four_level_across_years': abs(four['dated_2025'] / 12 - four['dated_2026'] / 11) < Decimal('0.25') * (four['dated_2025'] / 12),
        'red_near_floor_then_up': all(M[('drawn', 'anthropic', mo)] < 250000 for mo in build.MONTHS if mo < '2026-05') and sep > 2000000,
        'none': True,
    }


def test_claims(claims, cells, tests):
    bad = []
    for c in claims:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        vals = set()
        for i in ids:
            if i not in cells:
                bad.append(f"claims.tsv {c['n']}: {i} is not a cell of record/cells.tsv")
                continue
            vals.add(cells[i].replace(',', ''))
        for x in numbers(c['sentence']):
            k = x.replace(',', '')
            if k in ('2025', '2026'):
                continue
            if k not in vals:
                bad.append(f"claims.tsv {c['n']}: {x} is not a value of the cells it rests on")
        if c['test'] not in tests or not tests[c['test']]:
            bad.append(f"claims.tsv {c['n']}: its test {c['test']} does not hold")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=str(F.parent.parent))
    a = ap.parse_args()
    repo = Path(a.repo)
    months, totals = tsv(F / 'record' / 'months.tsv'), tsv(F / 'record' / 'totals.tsv')
    cells = {r['id']: r['value'] for r in tsv(F / 'record' / 'cells.tsv')}
    strings, elements = tsv(F / 'record' / 'strings.tsv'), tsv(F / 'elements.tsv')
    claims = tsv(F / 'claims.tsv')
    html = (F / 'figure.html').read_text()
    limits = (F / 'LIMITS.md').read_text()
    h, C = lines(repo)
    if sum(C.values()) != int(cells['corrected_rows']):
        raise SystemExit('the corrected lines are not as many as record/cells.tsv says')
    per, meta, _, _, com, emp = recount(h, C)
    every, employers = tsv(F / 'record' / 'every_line_count.tsv'), tsv(F / 'record' / 'employers_on_the_rule.tsv')
    M, T = months_and_totals(per, meta)
    vals = record_values(F)
    tests = claim_tests(T, M, cells)
    open_rows = tsv(F / 'record' / 'open_row.tsv')
    texts = {'elements.tsv': '\n'.join(e['text'] for e in elements), 'LIMITS.md': limits}
    bad = (test_record(M, T, months, totals, every, com, emp, employers, cells, meta) + test_open_row(repo, open_rows) + test_bars(html, months) + test_bracket(html, elements)
           + test_elements(elements, strings, cells) + test_values(elements, months) + test_numbers(texts, vals) + test_claims(claims, cells, tests))
    for b in bad:
        print('  FAULT', b)
    print(f'check: {len(months)} month rows (net dollars and recipient committees), {len(totals)} total rows, {len(every)} rows of the every-line count '
          f'and {len(employers)} employers counted again member by member, the margin of Amazon above JPMorgan Chase, the givers of the four together, the open row, the bracket, {len(drawn_bars(html))} bars against the record, '
          f'{len(elements)} elements against the strings, the numbers of elements.tsv and LIMITS.md, {len(claims)} sentences of claims.tsv: {len(bad)} faults')

    def plant(name, fn):
        return name, fn
    m1 = copy.deepcopy(months)
    m1[next(i for i, r in enumerate(m1) if r['basis'] == 'drawn' and r['employer'] == 'anthropic' and r['month'] == '2026-09')]['net_dollars'] = '2302610.44'
    t1 = copy.deepcopy(totals)
    t1[0]['net_dollars'] = str(Decimal(t1[0]['net_dollars']) + Decimal('0.01'))
    e_val = copy.deepcopy(elements)
    next(e for e in e_val if e['element_id'] == 'val.2026-09')['text'] = '$2,302,611'
    e_key = copy.deepcopy(elements)
    next(e for e in e_key if e['element_id'] == 'key.a')['text'] = 'Anthropic'
    e_foot = copy.deepcopy(elements)
    f1 = next(e for e in e_foot if e['element_id'] == 'foot1')
    f1['text'] = f1['text'].replace('7,147,847.98', '7,147,847.89')
    e_drop = [e for e in elements if e['element_id'] != 'val.2026-08']
    m2 = copy.deepcopy(months)
    r2 = next(r for r in m2 if r['basis'] == 'rule' and r['employer'] == 'anthropic' and r['month'] == '2026-09')
    r2['recipient_committees'] = str(int(r2['recipient_committees']) + 1)
    ev1 = copy.deepcopy(every)
    ev1[0]['net_dollars_every_line_no_member_left_out'] = str(Decimal(ev1[0]['net_dollars_every_line_no_member_left_out']) + Decimal('0.01'))
    cl1 = dict(cells, amazon_above_jpmorgan_chase='452.23')
    cl2 = dict(cells, givers_four_names_under_two=str(int(cells['givers_four_names_under_two']) + 1))
    bracket_moved = re.sub(r'(<path data-mark="[0-9 -]+" d="M)([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) - 60:.2f}', html)
    c1 = copy.deepcopy(claims)
    c1[0]['sentence'] = c1[0]['sentence'].replace('$7.4 million', '$7.5 million')
    plants = [
        plant('a month of months.tsv moved by a cent', lambda: test_record(M, T, m1, totals)),
        plant('a total of totals.tsv moved by a cent', lambda: test_record(M, T, months, t1)),
        plant('a bar drawn 20 pixels taller', lambda: test_bars(html.replace(f'data-value="{M[("drawn", "anthropic", "2026-09")]}"', 'data-value="2502610.43"', 1), months)),
        plant('a bar given another month\'s value', lambda: test_bars(re.sub(r'data-bar="anthropic\.2026-10" data-value="[0-9.]+"', 'data-bar="anthropic.2026-10" data-value="599420.06"', html), months)),
        plant('a printed value changed by a dollar', lambda: test_elements(e_val, strings, cells)),
        plant('the legend shortened', lambda: test_elements(e_key, strings, cells)),
        plant('a number of the foot changed', lambda: test_elements(e_foot, strings, cells)),
        plant('a value left off a bar over $500,000', lambda: test_values(e_drop, months)),
        plant('a month\'s recipient committees moved by one', lambda: test_record(M, T, m2, totals, every, com, emp, employers, cells)),
        plant('a row of the every-line count moved by a cent', lambda: test_record(M, T, months, totals, ev1, com, emp, employers, cells)),
        plant('the margin of Amazon above JPMorgan Chase moved by a cent', lambda: test_record(M, T, months, totals, every, com, emp, employers, cl1)),
        plant('the names under two of the four moved by one', lambda: test_record(M, T, months, totals, every, com, emp, employers, cl2, meta)),
        plant('a PACs figure with no row in the record written into LIMITS.md', lambda: test_numbers({'LIMITS.md': limits + '\nWith the PACs added: $9.1 million beside $6.2 million.'}, vals)),
        plant('the bracket left off', lambda: test_bracket(re.sub(r'<path data-mark=[^>]*/>', '', html), elements)),
        plant('the bracket stretched over September', lambda: test_bracket(bracket_moved, elements)),
        plant('a number in LIMITS.md that the record lacks', lambda: test_numbers({'LIMITS.md': limits + '\nPlanted: $1,234,567.89.'}, vals)),
        plant('a number of a sentence of claims.tsv changed', lambda: test_claims(c1, cells, tests)),
        plant('a comparison that fails its rule', lambda: test_claims([dict(claims[0], test='nonexistent')], cells, tests)),
    ]
    caught = 0
    for name, fn in plants:
        r = fn()
        ok = bool(r)
        caught += ok
        if not ok:
            print('  PLANT NOT CAUGHT', name)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    good = not bad and caught == len(plants)
    print('check:', 'PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
