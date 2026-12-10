#!/usr/bin/env python3
"""Rebuilds the right-hand column of lines.tsv (the tables' figure for each line of the post) and tests it.

Run from anywhere:  python3 -I figures/PN1-note-on-the-comparison-post-of-dec-3/build/reproduce.py
Options:  --repo <folder>   the repository's root (default: three folders above this script)
          --entry <folder>  this note's folder (default: the folder above this script's folder)
          --plant           self-test: one dollar is added to one senator's Nvidia sum in memory; the comparison must then fail
Reads data/members/committee_rosters.tsv, data/money/member_totals.tsv, data/money/by_member_all.tsv and
data/money/employee_lines.tsv. Writes nothing.
Exit 0 when every test passes (with --plant: when the planted fault is caught); exit 1 otherwise.
"""
import argparse, csv, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--repo', default=str(Path(__file__).resolve().parents[3]))
ap.add_argument('--entry', default=str(Path(__file__).resolve().parents[1]))
ap.add_argument('--plant', action='store_true')
a = ap.parse_args()
REPO, ENTRY = Path(a.repo), Path(a.entry)
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
f = lambda x: float(x or 0)
ros = [r for r in rd(REPO / 'data/members/committee_rosters.tsv') if r['committee'] == 'Senate Banking']
mt = {r['bioguide']: dict(r) for r in rd(REPO / 'data/money/member_totals.tsv')}
for r in rd(REPO / 'data/money/by_member_all.tsv'):          # the Nvidia PAC column stands in this table only
    if r['bioguide'] in mt: mt[r['bioguide']]['nvidia_pac_since_2026_dollars'] = r['nvidia_pac_since_2026_dollars']
B24 = [r['bioguide'] for r in ros]
name = {r['bioguide']: r['member'] for r in ros}
COLS = [('employees', 'Anthropic', 'anthropic_employee_since_2026'), ('employees', 'Nvidia', 'nvidia_employee_since_2026'),
        ('company PAC', 'Anthropic', 'anthropic_pac_since_2026'), ('company PAC', 'Nvidia', 'nvidia_pac_since_2026_dollars'),
        ('lobbyists named on the company\'s filings', 'Anthropic', 'anthropic_lobbyist_since_2026'),
        ('lobbyists named on the company\'s filings', 'Nvidia', 'nvidia_lobbyist_since_2026')]
def line(S, col):
    return (round(sum(f(mt[b][col]) for b in S), 2), sum(1 for b in S if f(mt[b][col]) > 0))
def run(planted):
    if planted:
        b = next(b for b in B24 if f(mt[b]['nvidia_employee_since_2026']) > 0)
        mt[b]['nvidia_employee_since_2026'] = str(f(mt[b]['nvidia_employee_since_2026']) + 1.0)
    res = []
    def t(ok, label):
        res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + label)
    t(len(B24) == 24, 'the roster table lists 24 members of the Senate Banking Committee (%d)' % len(B24))
    # the post's 23: the one member whose removal makes the three Anthropic lines equal the post's
    POST_A = {'anthropic_employee_since_2026': (1043600.00, 14), 'anthropic_pac_since_2026': (30000.00, 12), 'anthropic_lobbyist_since_2026': (49000.00, 12)}
    fit = [b for b in B24 if all(line([x for x in B24 if x != b], c) == v for c, v in POST_A.items())]
    t([name[b] for b in fit] == ['Tina Smith'], 'the post\'s three Anthropic lines fit the 24 without one member, and only one: %s' % [name[b] for b in fit])
    S = [b for b in B24 if name[b] != 'Tina Smith']
    rows = rd(ENTRY / 'lines.tsv')
    t(len(rows) == 6, 'lines.tsv holds six lines (%d)' % len(rows))
    for (ch, co, col), r in zip(COLS, rows):
        usd, n = line(S, col)
        ok = (r['channel'], r['company']) == (ch, co) and abs(f(r['tables_usd']) - usd) < 0.005 and int(r['tables_senators']) == n
        same = abs(f(r['post_usd']) - usd) < 0.005 and (r['post_senators'] == '' or int(r['post_senators']) == n)
        ok = ok and (r['post_equals_tables'] == ('yes' if same else 'no'))
        t(ok, '%s, %s: the tables give $%s to %d senators (column %s); the post gives $%s%s; equal: %s' % (
            ch, co, format(usd, ',.2f'), n, col, format(f(r['post_usd']), ',.0f'),
            (' to %s' % r['post_senators']) if r['post_senators'] else '', 'yes' if same else 'no'))
    key = {mt[b]['member_key'] for b in S}
    el = [r for r in rd(REPO / 'data/money/employee_lines.tsv') if r['company'] == 'nvidia' and r['member_key'] in key and r['date'] >= '2026-01-01']
    late = [r for r in el if r['filing'] in ('2057411', '2058201')]
    t(len(el) == 45 and round(sum(f(r['dollars']) for r in el), 2) == 7868.85 and len(late) == 4 and round(sum(f(r['dollars']) for r in late), 2) == 66.15
      and round(sum(f(r['dollars']) for r in el if r not in late), 2) == 7802.70,
      'Nvidia employees\' lines since Jan. 1, 2026: %d lines, $%s; without the %d lines of FEC reports 2057411 and 2058201 ($%s): $%s' % (
          len(el), format(sum(f(r['dollars']) for r in el), ',.2f'), len(late), format(sum(f(r['dollars']) for r in late), ',.2f'),
          format(sum(f(r['dollars']) for r in el if r not in late), ',.2f')))
    small = [b for b in S if 0 < f(mt[b]['nvidia_employee_since_2026']) < 200]
    t(len(small) == 4, 'senators with under $200 on the Nvidia employees\' line: %d of the %d on it' % (len(small), line(S, 'nvidia_employee_since_2026')[1]))
    u, n = line(S, 'anthropic_employee_replay_since_2026')
    t((u, n) == (1049200.00, 16), 'the second count of Anthropic employees\' gifts since Jan. 1, 2026: $%s to %d senators' % (format(u, ',.2f'), n))
    return res
res = run(a.plant)
if a.plant:
    caught = not all(res)
    print('SELF-TEST: the planted dollar %s' % ('is caught (a FAIL line above)' if caught else 'IS NOT CAUGHT'))
    sys.exit(0 if caught else 1)
print('RESULT: %s (%d tests)' % ('PASS' if all(res) else 'FAIL', len(res)))
sys.exit(0 if all(res) else 1)
