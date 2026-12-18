"""Makes the tables of record/ and elements.tsv from the saved originals in record/originals/ (listed with address, time and sha256 in
record/originals/originals.tsv). Nothing is typed in by hand except the wording around the numbers; every number, date and name on the card is
read from the saved records here, and the script stops if a saved original is not the bytes its row names.
Writes into a new folder: record/reports.tsv (the two reports' fields as saved), record/lobbyists.tsv (the lobbyists Anthropic's own lobbying
reports name, the periods each is named in and the report each period rests on), record/ld203.tsv (every contribution report filed under the
registrant ANTHROPIC and its comments field), record/events.tsv (the dates of the time line), record/form1.tsv (the roles AnthroPAC's Form 1
lists), and elements.tsv (every text and mark of the card).
Usage: python3 -I -B build/make_record.py --out <new folder>. Refuses a folder that exists; removes nothing."""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
O = E / 'record' / 'originals'
REG = 401108320
SENTENCE = 'Filer serves as Board Member for Anthropic PBC Political Action Committee (AnthroPAC).'
REPORTS = {'4929fffa-404d-4e30-bb36-da3e6ae73834': 'lda_ld203_powell_4929fffa_print.html',
           'd76c79be-b24e-4c07-a5f8-d7b6a817f661': 'lda_ld203_peters_d76c79be_print.html'}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
PERIOD = {'first_quarter': 'Q1', 'second_quarter': 'Q2', 'third_quarter': 'Q3', 'fourth_quarter': 'Q4'}


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def ap_date(iso):
    y, m, d = (int(x) for x in iso[:10].split('-'))
    return f'{MONTHS[m - 1]} {d}, {y}'


def plain(page):
    s = re.sub(r'<(style|script)\b.*?</\1>', ' ', page, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--out', required=True)
    out = Path(a.parse_args().out)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    orig = {r['file']: r for r in tsv(O / 'originals.tsv')}
    for f, r in orig.items():
        if hashlib.sha256((O / f).read_bytes()).hexdigest() != r['sha256']:
            sys.exit(f'make_record: {f} is not the bytes originals.tsv names')
    rec = out / 'record'
    rec.mkdir(parents=True)

    # 1. every contribution report (LD-203) filed under ANTHROPIC: 2025 and 2026 from lda.gov, 2024 from the database copy
    ld = []
    for f in ('lda_api_contributions_anthropic_2025.json', 'lda_api_contributions_anthropic_2026.json'):
        d = json.loads((O / f).read_text(encoding='utf-8'))
        assert d['next'] is None and d['count'] == len(d['results']), f
        for r in d['results']:
            assert r['registrant']['id'] == REG
            lb = r['lobbyist'] or {}
            ld.append({'filing_uuid': r['filing_uuid'], 'type': r['filing_type'], 'year': str(r['filing_year']), 'posted': r['dt_posted'],
                       'filer': r['filer_type'], 'lobbyist_id': str(lb.get('id') or ''), 'last_name': lb.get('last_name') or '',
                       'comments': r['comments'] or '', 'pacs': '; '.join(r['pacs'] or []), 'source': f})
    for r in tsv(O / 'lda_lake_contributions_anthropic_2024.tsv'):
        ld.append({'filing_uuid': r['filing_uuid'], 'type': r['filing_type'], 'year': r['filing_year'], 'posted': r['dt_posted'],
                   'filer': 'lobbyist' if r['lobbyist_id'] else 'organization', 'lobbyist_id': r['lobbyist_id'], 'last_name': r['lobbyist_last_name'],
                   'comments': r['comments'], 'pacs': '', 'source': 'lda_lake_contributions_anthropic_2024.tsv'})
    for r in ld:
        r['board_comment'] = 'yes' if SENTENCE in r['comments'] else 'no'
    ld.sort(key=lambda r: r['posted'])
    H = ['filing_uuid', 'type', 'year', 'posted', 'filer', 'lobbyist_id', 'last_name', 'board_comment', 'comments', 'pacs', 'source']
    (rec / 'ld203.tsv').write_text('\t'.join(H) + '\n' + ''.join('\t'.join(r[h] for h in H) + '\n' for r in ld), encoding='utf-8')

    # 2. the lobbyists Anthropic's own registration and lobbying reports name, 2024 to 2026
    named = {}
    for f in ('lda_api_filings_anthropic_2025.json', 'lda_api_filings_anthropic_2026.json'):
        d = json.loads((O / f).read_text(encoding='utf-8'))
        assert d['next'] is None and d['count'] == len(d['results']), f
        for r in d['results']:
            assert r['registrant']['id'] == REG
            per = f'{r["filing_year"]} {PERIOD[r["filing_period"]]}'
            for act in r['lobbying_activities']:
                for x in act['lobbyists']:
                    lb = x['lobbyist']
                    n = named.setdefault(str(lb['id']), {'name': ' '.join(p.title() for p in (lb['first_name'], lb['middle_name'], lb['last_name']) if p),
                                                         'last': lb['last_name'].title(), 'periods': {}})
                    n['periods'].setdefault(per, set()).add(f'{r["filing_type"]} {r["filing_uuid"]} posted {r["dt_posted"][:10]} ({f})')
    for r in tsv(O / 'lda_lake_filings_anthropic_2024.tsv'):
        per = '2024 ' + (r['filing_type'] if r['filing_type'] in ('Q1', 'Q2', 'Q3', 'Q4') else 'Q1')
        for x in filter(None, r['lobbyists_named'].split('; ')):
            i, first, last = x.split(' ', 2)
            n = named.setdefault(i, {'name': f'{first.title()} {last.title()}', 'last': last.title(), 'periods': {}})
            n['periods'].setdefault(per, set()).add(f'{r["filing_type"]} {r["filing_uuid"]} posted {r["dt_posted"][:10]} (lda_lake_filings_anthropic_2024.tsv)')
    by = {}
    for r in ld:
        if r['lobbyist_id']:
            by.setdefault(r['lobbyist_id'], []).append(r)
    rows = []
    for i, n in named.items():
        ps = sorted(n['periods'])
        mine = by.get(i, [])
        board = 'yes' if any(r['board_comment'] == 'yes' for r in mine) else 'no'
        rows.append({'lobbyist_id': i, 'name': n['name'], 'last_name': n['last'], 'first_period_named': ps[0],
                     'first_named_on': sorted(n['periods'][ps[0]], key=lambda x: (x.split(' posted ')[1], x))[0], 'periods_named': ', '.join(ps),
                     'ld203_filed': str(len(mine)), 'ld203_with_board_comment': ', '.join(r['filing_uuid'] for r in mine if r['board_comment'] == 'yes') or '-',
                     'board_comment': board, 'square': 'red' if board == 'yes' else 'grey'})
    rows.sort(key=lambda r: (r['square'] != 'red', r['first_period_named'], r['last_name']))
    H = list(rows[0])
    (rec / 'lobbyists.tsv').write_text('\t'.join(H) + '\n' + ''.join('\t'.join(r[h] for h in H) + '\n' for r in rows), encoding='utf-8')
    n_all = len(rows)
    red = [r for r in rows if r['square'] == 'red']
    grey = [r for r in rows if r['square'] == 'grey']
    nofile = [r for r in grey if r['ld203_filed'] == '0']

    # 3. the two reports, as saved by the lda.gov API and as each print view shows the fields
    d = json.loads((O / 'lda_api_contributions_anthropic_2026.json').read_text(encoding='utf-8'))
    rep = []
    for r in d['results']:
        if r['filing_uuid'] not in REPORTS:
            continue
        pg = plain((O / REPORTS[r['filing_uuid']]).read_text(encoding='utf-8'))
        assert SENTENCE in pg and r['comments'] in pg and 'Mid-Year (January 1 - June 30)' in pg, r['filing_uuid']
        lb = r['lobbyist']
        rep.append({'filing_uuid': r['filing_uuid'], 'form': 'LD-203', 'type': r['filing_type_display'], 'period': r['filing_period_display'],
                    'year': str(r['filing_year']), 'posted': r['dt_posted'], 'posted_eastern_date': r['dt_posted'][:10],
                    'lobbyist_id': str(lb['id']), 'lobbyist': ' '.join(p for p in (lb['first_name'], lb['middle_name'], lb['last_name']) if p),
                    'registrant': r['registrant']['name'], 'registrant_id': str(r['registrant']['id']), 'comments': r['comments'],
                    'pacs': '; '.join(r['pacs']) or '-', 'no_contributions': str(r['no_contributions']), 'print_view': r['filing_document_url'],
                    'saved_print_view': REPORTS[r['filing_uuid']]})
    rep.sort(key=lambda r: r['posted'])
    assert [r['lobbyist_id'] for r in rep] == [r['lobbyist_id'] for r in sorted(red, key=lambda r: r['ld203_with_board_comment'] != rep[0]['filing_uuid'])]
    H = list(rep[0])
    (rec / 'reports.tsv').write_text('\t'.join(H) + '\n' + ''.join('\t'.join(r[h] for h in H) + '\n' for r in rep), encoding='utf-8')

    # 4. AnthroPAC: Form 1 (date, the roles it lists) and the first payments (Anthropic's own LD-203 for mid-2026)
    f1 = plain((O / 'fec_form1_1957481.html').read_text(encoding='utf-8'))
    m = re.search(r'2\. Date: (\d\d)/(\d\d)/(\d{4})', f1)
    reg_date = f'{m.group(3)}-{m.group(1)}-{m.group(2)}'
    roles = [('Custodian of Records', 'Allison Rossi'), ('Treasurer', 'Allison Rossi'), ('Designated Agent(s)', 'Jared Powell')]
    for role, who in roles:
        assert re.search(re.escape(role) + r': ' + re.escape(who), f1), role
    assert 'Board' not in f1 and 'board' not in f1
    (rec / 'form1.tsv').write_text('role_as_printed\tname_as_printed\tnote\n' + ''.join(f'{r}\t{w}\t' + ('title printed: Assistant Treasurer' if r.startswith('Designated') else '-') + '\n' for r, w in roles)
                                   + 'Board\t-\tthe words "board" and "Board" do not occur on the page\n', encoding='utf-8')
    org = [r for r in d['results'] if r['filer_type'] == 'organization' and r['filing_type'] == 'MM']
    assert len(org) == 1
    pay = sorted({x['date'] for x in org[0]['contribution_items']})
    first_pay = pay[0]
    n_pay = sum(1 for x in org[0]['contribution_items'] if x['date'] == first_pay)

    ev = [('e1', red[0]['first_period_named'], f'{red[0]["last_name"]} first named', red[0]['first_named_on']),
          ('e2', red[1]['first_period_named'], f'{red[1]["last_name"]} first named', red[1]['first_named_on']),
          ('e3', reg_date, 'AnthroPAC registered', 'fec_form1_1957481.html: "2. Date: 04/03/2026"'),
          ('e4', first_pay, "AnthroPAC's first payments", f'{org[0]["filing_uuid"]} ({n_pay} items dated {first_pay}; lda_api_contributions_anthropic_2026.json)'),
          ('e5', rep[0]['posted_eastern_date'], f'{red[0]["last_name"]}\'s report filed', f'{rep[0]["filing_uuid"]} posted {rep[0]["posted"]}'),
          ('e6', rep[1]['posted_eastern_date'], f'{red[1]["last_name"]}\'s report filed', f'{rep[1]["filing_uuid"]} posted {rep[1]["posted"]}')]
    (rec / 'events.tsv').write_text('event\twhen\twhat\trests_on\n' + ''.join('\t'.join(e) + '\n' for e in ev), encoding='utf-8')
    assert [rep[0]['lobbyist_id'], rep[1]['lobbyist_id']] == [red[0]['lobbyist_id'], red[1]['lobbyist_id']]

    def when(x):
        return ap_date(x) if '-' in x else x

    # 5. elements.tsv: every text and every mark
    E_ = []

    def t(i, text, rests):
        E_.append((i, 'text', text, '-', rests))
    t('kicker', "Who is on AnthroPAC's board", '-')
    t('title', f'Two Anthropic lobbyists reported serving on AnthroPAC\'s board.', 'record/reports.tsv comments; record/lobbyists.tsv board_comment')
    for k, r in enumerate(rep, 1):
        t(f'doc{k}.label', f'Lobbying contribution report (LD-203), mid-year {r["year"]}, filed {ap_date(r["posted_eastern_date"])}', f'record/reports.tsv {r["filing_uuid"]} posted, period')
        t(f'doc{k}.who', red[k - 1]["name"], f'record/lobbyists.tsv {red[k - 1]["lobbyist_id"]}')
        E_.append((f'crop.r{k}_filer', 'crop', '-', f'r{k}_filer', 'record/crops/crops.tsv'))
        E_.append((f'crop.r{k}_comment', 'crop', '-', f'r{k}_comment', 'record/crops/crops.tsv'))
        E_.append((f'hl.r{k}_comment', 'highlight', '-', f'r{k}_comment', 'record/crops/crops.tsv highlights'))
    t('count.head', f'The {n_all} lobbyists Anthropic\'s own lobbying reports have named since 2024, one square each', 'record/lobbyists.tsv rows')
    for k, r in enumerate(rows, 1):
        E_.append((f'sq.{k}', 'square', '-', r['square'], f'record/lobbyists.tsv {r["lobbyist_id"]} {r["last_name"]}'))
    t('count.red', f'{len(red)} report serving on AnthroPAC\'s board', 'record/lobbyists.tsv board_comment = yes')
    t('count.rednames', ' and '.join(r['last_name'] for r in red), 'record/lobbyists.tsv board_comment = yes')
    t('count.grey', f'{len(grey)} others: no such comment ({len(nofile)} have filed no report yet)', 'record/lobbyists.tsv board_comment = no; ld203_filed')
    t('line.head', 'When', '-')
    for e in ev:
        t(f'tl.{e[0]}.when', when(e[1]), f'record/events.tsv {e[0]}')
        t(f'tl.{e[0]}.what', e[2], f'record/events.tsv {e[0]}')
        E_.append((f'tl.{e[0]}.dot', 'dot', '-', ('red ' if e[0] in ('e5', 'e6') else 'ink ') + e[1], f'record/events.tsv {e[0]}'))
    t('neither', "Neither report says who selected AnthroPAC's recipients.", 'record/reports.tsv comments; originals')
    t('foot', 'An LD-203 is a lobbyist\'s semiannual report of political contributions. Sources: the Senate\'s lobbying disclosure, lda.gov '
      '(both reports; Anthropic\'s lobbying reports, 2024 to 2026); FEC, AnthroPAC\'s Form 1.',
      'record/originals/originals.tsv')
    (out / 'elements.tsv').write_text('element_id\tkind\ttext\tvalue\trests_on\n' + ''.join('\t'.join(x) + '\n' for x in E_), encoding='utf-8')
    print(f'make_record: {n_all} lobbyists named ({len(red)} with the board comment), {len(ld)} contribution reports, {len(rep)} reports, {len(E_)} elements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
