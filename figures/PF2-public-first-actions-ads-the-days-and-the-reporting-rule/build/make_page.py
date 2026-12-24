#!/usr/bin/env python3
"""Fills README.md and LIMITS.md from build/*.template.md and the tables.   python3 -I -B build/make_page.py"""
import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))


def rows(n):
    with open(os.path.join(ROOT, 'tables', n), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


v = {r['key']: r['value'] for r in rows('numbers.tsv')}
B = {'seat held': '', 'another office': '; stood for governor', 'not on a ballot': '; on no 2026 ballot'}
t = ['| member, and TV invoiced | closing words |', '|---|---|']  # two columns: they fit a phone's width
for m in rows('members.tsv'):
    if m['on_a_2026_ballot'] == 'another office':
        assert m['office_stood_for'].startswith('Governor'), m['member']
    w = m['closing_words_that_ask']
    t.append(f"| {m['member']} ({m['party']}, {m['seat']}{B[m['on_a_2026_ballot']]})<br>${float(m['tv_invoiced_usd']):,.0f} | {w if w == 'not read' else '“' + w + '”'} |")
v['members_table'] = '\n'.join(t)
MONTH = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
md = lambda x: f'{MONTH[int(x[5:7]) - 1]} {int(x[8:10])}'
t = ['| 2026 | primary | booked from | booked to |', '|---|---|---|---|']
for m in sorted((m for m in rows('windows.tsv') if m['on_a_2026_ballot'] == 'seat held' and m['tv_days_from'] == 'station papers'), key=lambda m: (int(m['days_from_the_primary_to_the_first_tv_day']), m['member'])):
    t.append(f"| {m['member']}{' (only ordered)' if m['shown_to_have_run'] == 'only ordered' else ''} | {md(m['primary_day'])} | {md(m['tv_first_day'])} | {md(m['tv_last_day'])} |")
v['days_table'] = '\n'.join(t)
for n in ('README', 'LIMITS'):
    s = open(os.path.join(HERE, n + '.template.md'), encoding='utf-8').read()
    s = re.sub(r'\{([a-z_0-9]+)\}', lambda m: v[m.group(1)], s)
    open(os.path.join(ROOT, n + '.md'), 'w', encoding='utf-8').write(s)
print('README.md and LIMITS.md made')
