"""Makes record.tsv and elements.tsv from the tables of record/ (build/count.py writes count.tsv, largest_days.tsv, limits.tsv and the
others; strings.tsv holds the frames of the drawn texts; members_six.tsv the six members as the study's members table prints them;
fec_utah_primary_2026.tsv the row of fec.gov's page read for one row; fec_own_state_rows_2026.tsv the page's rows of the states of the
rows drawn without a calendar fact, and each one's control row, as fixed cells; fixed_rows.tsv the quotations).
Usage: python3 -I -B build/make_record.py [--folder <this folder>]   Refuses a file that exists; removes nothing.
"""
import argparse
import collections
import datetime
import re
import sys
from pathlib import Path

MONTH = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
WORD = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven'}
SRC = 'the study\'s data/money/frozen_employee_gifts.tsv, counted by build/count.py'
SRC2 = 'the study\'s data/money/frozen_employee_gifts.tsv and data/controls/employee_lines/, counted by build/count.py'


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTH[int(m) - 1]} {int(d)}, {y}'


def usd(x):
    return f'${float(x):,.0f}' if float(x) == int(float(x)) else f'${float(x):,.2f}'


def printed(k, v):
    if k in ('first_date', 'last_date', 'dates.notice_first', 'dates.notice_last'):
        return day(v)
    if k == 'large.min_usd':
        return f'${int(v):,}'
    if k == 'usd_total':
        return f'${float(v):,.2f}'
    if k == 'seed':
        return v
    return f'{int(v):,}' if v.isdigit() else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    for n in ('record.tsv', 'elements.tsv'):
        if (F / n).exists():
            sys.exit(f'refused: {n} exists')
    rows = []
    for name in ('count.tsv', 'limits.tsv'):
        for r in tsv(F / 'record' / name):
            rows.append((r['id'], 'count', r['value'], printed(r['id'], r['value']), r['what'] + f' (record/{name})', SRC2 if r['id'].startswith('others') else SRC))
    for r in tsv(F / 'record' / 'by_kind.tsv'):
        k = r['kind'].replace(' ', '_')
        for c in ('lines', 'givers', 'observed', 'shuffle_mean', 'shuffle_max', 'runs_at_or_above', 'ratio'):
            rows.append((f'kind.{k}.{c}', 'count', r[c], printed(c, r[c]), f'{r["kind"]}: {c.replace("_", " ")} (record/by_kind.tsv)', SRC))
    OS = tsv(F / 'record' / 'other_seeds.tsv')
    hs = [int(r['highest']) for r in OS]
    rows += [('other_sets.highest_low', 'count', str(min(hs)), str(min(hs)), 'the lowest of the highest counts of ten further sets of 1,000 shuffles', SRC),
             ('other_sets.highest_high', 'count', str(max(hs)), str(max(hs)), 'the highest of those highest counts', SRC)]
    v = {r[0]: r[2] for r in rows}
    rows.append(('shuffle_mean_whole', 'count', v['shuffle_mean'], f'{float(v["shuffle_mean"]):.0f}', 'the mean of the shuffled calendars, to the whole gift', SRC))
    rows.append(('member_days_5plus.word_upper', 'count', v['member_days_5plus'], WORD[int(v['member_days_5plus'])].upper(), 'member-days of five or more givers, in words', SRC))
    M = {r['member_key']: r for r in tsv(F / 'record' / 'members_six.tsv')}
    by = collections.defaultdict(list)
    for r in tsv(F / 'record' / 'largest_days.tsv'):
        by[int(r['rank'])].append(r)
    MS = 'the study\'s data/members/members.tsv (record/members_six.tsv)'
    for k in range(1, int(v['member_days_5plus']) + 1):
        L = by[k]
        m = M[L[0]['member_key']]
        amounts = collections.Counter(float(x['usd']) for x in L)
        each = amounts.most_common(1)[0][0]
        rr = [(f'r{k}.date', L[0]['date'], day(L[0]['date']), 'the member-day\'s date', SRC),
              (f'r{k}.weekday', L[0]['date'], v[f'big{k}.weekday'], 'its day of the week', SRC),
              (f'r{k}.member', m['member_key'], m['name'], 'the member as the members table prints the name', MS),
              (f'r{k}.party_state', m['member_key'], f'{m["party"]}-{m["state"]}', 'the member\'s party and state', MS),
              (f'r{k}.givers', L[0]['givers'], L[0]['givers'], 'givers on the member-day', SRC),
              (f'r{k}.givers_word', L[0]['givers'], WORD[int(L[0]['givers'])], 'givers on the member-day, in words', SRC),
              (f'r{k}.lines', L[0]['lines'], L[0]['lines'], 'lines on the member-day', SRC),
              (f'r{k}.each', str(each), usd(each), 'the amount most of its lines carry', SRC),
              (f'r{k}.total', str(sum(float(x['usd']) for x in L)), usd(sum(float(x['usd']) for x in L)), 'the dollars of its lines', SRC),
              (f'r{k}.committee', L[0]['committee'], L[0]['committee'], 'the receiving committee as the table prints it (its kind: ' + L[0]['kind'] + ')', SRC),
              (f'r{k}.committee_title', L[0]['committee'], L[0]['committee'].title(), 'the same name with a capital letter only at the start of each word', SRC),
              (f'r{k}.kind', L[0]['kind'], L[0]['kind'], 'the kind of the receiving committee as the table prints it (column kind)', SRC),
              (f'r{k}.date_from', v[f'big{k}.date_from'], v[f'big{k}.date_from'], 'where its lines\' dates come from', SRC)]
        odd = sorted(float(x['usd']) for x in L if float(x['usd']) != each)
        if len(odd) == 2:
            rr += [(f'r{k}.split_a', str(odd[0]), usd(odd[0]), 'one giver\'s two lines on the member-day: the first', SRC),
                   (f'r{k}.split_b', str(odd[1]), usd(odd[1]), 'one giver\'s two lines on the member-day: the second', SRC)]
        if v[f'big{k}.date_from'] == 'notice':
            rr.append((f'r{k}.all_notice', f'{len(L)} of {len(L)} lines notice', 'every line from a 48-hour notice', 'every line of the member-day has allocation_type notice', SRC))
        dd = datetime.date.fromisoformat(L[0]['date']) + datetime.timedelta(days=1)
        if dd.month in (3, 6, 9, 12) and (dd + datetime.timedelta(days=1)).day == 1:
            rr.append((f'r{k}.quarter_end', dd.isoformat(), 'the day before a quarter\'s end', 'the next day is the last day of a calendar quarter (a fact of the calendar; no page read)', 'the calendar'))
        rows += [(a, 'count', b, c, d, e) for a, b, c, d, e in rr]
        for i, x in enumerate(L, 1):
            rows.append((f'r{k}.line{i}', 'count', x['usd'], usd(x['usd']), f'row {k}, line {i}: amount, {x["kind"]}', SRC))
    # the FEC's page, saved in record/fec_page/ (address, time, status, sha256): its Utah Primary row is read from the page and must
    # equal the fixed row of record/fec_utah_primary_2026.tsv
    import hashlib
    FP = F / 'record' / 'fec_page'
    body = (FP / 'body.html').read_text()
    m = re.search(r'election-report-notice-utah/>Utah\s+Primary</a></td>\s*<td>([^<]+)</td>(?:\s*<td>[^<]+</td>){3}\s*<td>([^<]+)</td>', body)
    if not m or hashlib.sha256((FP / 'body.html').read_bytes()).hexdigest() != (FP / 'sha256').read_text().split()[0]:
        sys.exit('the FEC page does not hold its Utah Primary row, or its sha256 differs')
    u = tsv(F / 'record' / 'fec_utah_primary_2026.tsv')[0]
    if (u['election_date'], u['48_hour_notices']) != (m.group(1).strip(), m.group(2).strip()) or 'Congressional pre-election reporting dates (2026)' not in body:
        sys.exit('the fixed Utah row differs from the saved page, or the page lacks its main heading')
    saved = (FP / 'fetched_utc').read_text().strip()
    FSRC = 'fec.gov, "Congressional pre-election reporting dates (2026)", saved in record/fec_page/ on ' + saved[:10] + ', read by build/make_record.py'
    mo, dd, yy = m.group(1).strip().split('/')
    prim = datetime.date(int(yy), int(mo), int(dd))
    n1, n2 = [datetime.date(int(x.split('/')[2]), int(x.split('/')[0]), int(x.split('/')[1])) for x in m.group(2).strip().split(' - ')]
    rows += [('FEC.utah_primary', 'count', m.group(1).strip(), f'{MONTH[prim.month - 1]} {prim.day}', 'Utah Primary, election day (the page prints ' + m.group(1).strip() + ')', FSRC),
             ('FEC.utah_primary_full', 'count', m.group(1).strip(), day(prim.isoformat()), 'the same, with its year', FSRC),
             ('FEC.utah_48h', 'count', m.group(2).strip(), m.group(2).strip(), 'Utah Primary, the 48-hour notice period as the page prints it', FSRC),
             ('FEC.utah_48h_first', 'count', n1.isoformat(), day(n1.isoformat()), 'the first day of that period', FSRC),
             ('FEC.utah_48h_last', 'count', n2.isoformat(), day(n2.isoformat()), 'the last day of that period', FSRC),
             ('FEC.title', 'count', 'Congressional pre-election reporting dates (2026)', 'Congressional pre-election reporting dates (2026)', 'the page\'s main heading as the page prints it', FSRC),
             ('FEC.saved', 'count', saved[:10], day(saved[:10]), 'the day the page was saved', FSRC)]
    # the rows drawn without a calendar fact (no element rK.fact in strings.tsv): the test of LIMITS.md, a row of the record. Every row
    # of the page whose first cell begins with the member's state's name is read; none may have a 48-hour notice period that holds the
    # member-day. The control: the same test on the rows of every other state finds at least one that holds it (the first, in the
    # page's order, is printed), so the test can see a hit.
    def mdy(x):
        mo, dd, yy = x.strip().split('/')
        return datetime.date(int(yy), int(mo), int(dd))
    STATE = {'TX': 'Texas', 'SC': 'South Carolina', 'UT': 'Utah', 'NC': 'North Carolina', 'NM': 'New Mexico'}
    page_rows = []
    for tr in re.findall(r'<tr>(.*?)</tr>', body, re.S):
        cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        if len(cells) == 6 and re.fullmatch(r'[0-9/]+ - [0-9/]+', cells[5]):
            name = cells[0].replace('~*', '').strip()
            page_rows.append((name, mdy(cells[1].split('~')[0]), mdy(cells[5].split(' - ')[0]), mdy(cells[5].split(' - ')[1])))
    if len(page_rows) < 80:
        sys.exit('the FEC page: its rows of 48-hour notice periods were not read')
    rows += [('FEC.rows_with_period', 'count', str(len(page_rows)), str(len(page_rows)), 'rows of the page (elections it lists) with a 48-hour notice period', FSRC),
             ('FEC.rows_sc_general', 'count', str(sum(1 for r in page_rows if r[0].startswith('South Carolina') and 'General' in r[0])), '0', 'rows for South Carolina\'s general election', FSRC),
             ('FEC.rows_nm_general', 'count', str(sum(1 for r in page_rows if r[0].startswith('New Mexico') and 'General' in r[0])), '0', 'rows for New Mexico\'s general election', FSRC)]
    if rows[-1][2] != '0' or rows[-2][2] != '0':
        sys.exit('the FEC page lists a general election of South Carolina or New Mexico')
    fixed = [(r['row'], r['fec_row'], r['election_date'], r['48_hour_notices'], r['holds_the_day'], r['role']) for r in tsv(F / 'record' / 'fec_own_state_rows_2026.tsv')]
    made = []
    fact_rows = {s['element_id'].split('.')[0] for s in tsv(F / 'record' / 'strings.tsv') if s['element_id'].endswith('.fact')}
    for k in range(1, int(v['member_days_5plus']) + 1):
        if f'r{k}' in fact_rows:
            continue
        d = datetime.date.fromisoformat(by[k][0]['date'])
        st = STATE[M[by[k][0]['member_key']]['state']]
        own_rows = [r for r in page_rows if r[0] == st or r[0].startswith(st + ' ')]
        hold = [r for r in own_rows if r[2] <= d <= r[3]]
        near = min(own_rows, key=lambda r: min(abs((r[2] - d).days), abs((r[3] - d).days)))
        ctl = [r for r in page_rows if r not in own_rows and r[2] <= d <= r[3]]
        if not own_rows or hold or not ctl:
            sys.exit(f'row {k}: the test of the 48-hour notice periods of {st} does not hold as LIMITS.md says it')
        fmt = lambda x: f'{x.month:02d}/{x.day:02d}/{x.year}'
        made += [(f'r{k}', r[0], fmt(r[1]), f'{fmt(r[2])} - {fmt(r[3])}', 'yes' if r in hold else 'no', 'the member\'s state') for r in own_rows]
        made.append((f'r{k}', ctl[0][0], fmt(ctl[0][1]), f'{fmt(ctl[0][2])} - {fmt(ctl[0][3])}', 'yes', 'control: another state'))
        rows += [(f'r{k}.fec_state', 'count', st, st, 'the member\'s state, as the FEC page names it', FSRC),
                 (f'r{k}.fec_state_rows', 'count', str(len(own_rows)), str(len(own_rows)), f'rows of {st} on the page with a 48-hour notice period', FSRC),
                 (f'r{k}.fec_state_rows_holding', 'count', str(len(hold)), str(len(hold)), f'of them, rows whose period holds row {k}\'s date', FSRC),
                 (f'r{k}.fec_nearest', 'count', near[0], near[0], f'the row of {st} whose period lies nearest row {k}\'s date', FSRC),
                 (f'r{k}.fec_nearest_election', 'count', near[1].isoformat(), day(near[1].isoformat()), 'its election day', FSRC),
                 (f'r{k}.fec_nearest_first', 'count', near[2].isoformat(), day(near[2].isoformat()), 'the first day of its 48-hour notice period', FSRC),
                 (f'r{k}.fec_nearest_last', 'count', near[3].isoformat(), day(near[3].isoformat()), 'the last day of that period', FSRC),
                 (f'r{k}.fec_control', 'count', ctl[0][0], ctl[0][0], f'the control: the first row of another state, in the page\'s order, whose period holds row {k}\'s date', FSRC),
                 (f'r{k}.fec_control_first', 'count', ctl[0][2].isoformat(), day(ctl[0][2].isoformat()), 'the first day of its period', FSRC),
                 (f'r{k}.fec_control_last', 'count', ctl[0][3].isoformat(), day(ctl[0][3].isoformat()), 'the last day of its period', FSRC),
                 (f'r{k}.fec_control_rows', 'count', str(len(ctl)), str(len(ctl)), f'rows of other states whose period holds row {k}\'s date', FSRC)]
    if made != fixed:
        sys.exit('the rows of the states read from the FEC page differ from the fixed cells of record/fec_own_state_rows_2026.tsv')
    gap = (prim - datetime.date.fromisoformat(by[1][0]['date'])).days
    rows += [('r1.days_to_primary', 'count', str(gap), {5: 'five'}.get(gap, str(gap)), 'days from row 1\'s date to Utah\'s primary day', SRC + '; record/fec_page/'),
             ('rule.two', 'count', '2', 'two', 'the least givers of a member-day in member_days_2plus', SRC),
             ('rule.three', 'count', '3', 'three', 'the least givers of a member-day in member_days_3plus', SRC),
             ('rule.five', 'count', '5', 'five', 'the least givers of a member-day in member_days_5plus (the rule of the rows)', SRC),
             ('runs.word', 'count', v['runs'], 'thousand', 'the shuffled calendars, in words (a thousand)', SRC),
             ('shuffle_over_observed', 'count', f'{float(v["shuffle_mean"]) / int(v["observed"]):.2f}', 'about half', 'the shuffles\' mean over the observed count, in words', SRC)]
    L = {r['id']: r['value'] for r in tsv(F / 'record' / 'limits.tsv')}
    C = {r['id']: r['value'] for r in tsv(F / 'record' / 'count.tsv')}
    for k in ('others_all.two_plus.expected', 'others.two_plus.expected', 'others_all.three_plus.expected', 'others.three_plus.expected', 'others.one.expected'):
        rows.append((k + '_1', 'count', L[k], f'{float(L[k]):.1f}', 'the same, to one decimal', SRC))
    rows += [('others_all.one.expected_whole', 'count', L['others_all.one.expected'], f'{int(float(L["others_all.one.expected"]) + 0.5):,}', 'to the whole gift', SRC),
             ('large.shuffle_mean_whole', 'count', C['large.shuffle_mean'], str(int(float(C['large.shuffle_mean']) + 0.5)), 'on the lines of $1,000 or more: the shuffles\' mean, to the whole gift', SRC)]
    four = len({(r['member_key'], r['date']) for r in tsv(F / 'record' / 'largest_days.tsv') if r['givers'] == '4'})
    rows.append(('member_days_4', 'count', str(four), {5: 'five'}.get(four, str(four)), 'member-days of exactly four givers (record/largest_days.tsv), in words', SRC))
    nshow = int(L['dates.share_redated']) + int(L['dates.before2025']) + int(L['dates.schedule_a.no_pointer'])
    rows.append(('dates.not_shown', 'count', str(nshow), str(nshow), 'lines whose pointer does not show the date as a report\'s or a notice\'s: shares re-dated by their gift, lines before 2025, lines without a pointer', SRC))
    for r in tsv(F / 'record' / 'fixed_rows.tsv'):
        rows.append((r['id'], 'quotation', r['value'], r['printed'], r['what'], r['source']))
    P = {r[0]: r[3] for r in rows}
    with open(F / 'record.tsv', 'x') as f:
        f.write('id\tkind\tvalue\tprinted\twhat\tsource\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    with open(F / 'elements.tsv', 'x') as f:
        f.write('element_id\tkind\tsize_px_on_1500\tdrawn\ttext\trests_on\n')
        for s in tsv(F / 'record' / 'strings.tsv'):
            ids = [i.strip() for i in s['rests_on'].split(';') if i.strip()]
            text = re.sub(r'\{([^{}]+)\}', lambda m: P[m.group(1)] if m.group(1) in ids else sys.exit(f'{m.group(1)} is not in rests_on'), s['frame'])
            f.write('\t'.join([s['element_id'], s['kind'], s['size_px_on_1500'], 'yes', text, s['rests_on']]) + '\n')
    print(f'make_record: {len(rows)} record rows; elements written')


if __name__ == '__main__':
    main()
