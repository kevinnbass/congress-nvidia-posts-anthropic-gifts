"""Makes record.tsv and elements.tsv from the tables of record/ (count.py writes count.tsv and the others; strings.tsv holds the
frames of the drawn texts). record.tsv: every number and date the picture and the texts use, with its printed form and source.
elements.tsv: every text the picture draws, its size on the 1500-pixel page and the record ids it rests on.
Usage: python3 -I -B build/make_record.py [--folder <this folder>]   Refuses a file that exists; removes nothing.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

MONTH = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
SRC = 'the study\'s data/money/frozen_employee_gifts.tsv, counted by build/count.py'


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTH[int(m) - 1]} {int(d)}, {y}'


def printed(k, v):
    if k in ('first_date', 'last_date', 'dates.notice_first', 'dates.notice_last'):
        return day(v)
    if k == 'usd_total':
        return f'${float(v):,.2f}'
    if k == 'large.min_usd':
        return f'${int(v):,}'
    if k == 'seed':
        return v
    if v.isdigit():
        return f'{int(v):,}'
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    for n in ('record.tsv', 'elements.tsv'):
        if (F / n).exists():
            sys.exit(f'refused: {n} exists')
    C = tsv(F / 'record' / 'count.tsv')
    rows = [(r['id'], r['value'], printed(r['id'], r['value']), r['what'], SRC) for r in C]
    v = {r['id']: r['value'] for r in C}
    rows.append(('shuffle_mean_whole', v['shuffle_mean'], f'{float(v["shuffle_mean"]):.0f}', 'the mean of the shuffled calendars, to the whole gift', SRC))
    for r in tsv(F / 'record' / 'by_kind.tsv'):
        k = r['kind'].replace(' ', '_')
        for c in ('lines', 'givers', 'observed', 'shuffle_mean', 'shuffle_max', 'runs_at_or_above', 'ratio'):
            rows.append((f'kind.{k}.{c}', r[c], printed(c, r[c]), f'{r["kind"]}: {c.replace("_", " ")} (record/by_kind.tsv)', SRC))
    for r in tsv(F / 'record' / 'limits.tsv'):
        rows.append((r['id'], r['value'], printed(r['id'], r['value']), r['what'] + ' (record/limits.tsv)', SRC))
    OS = tsv(F / 'record' / 'other_seeds.tsv')
    for r in OS:
        rows.append((f'seed{r["seed"]}.highest', r['highest'], r['highest'], f'the highest of 1,000 shuffles with seed {r["seed"]}', SRC))
        rows.append((f'seed{r["seed"]}.mean', r['mean'], r['mean'], f'the mean of 1,000 shuffles with seed {r["seed"]}', SRC))
    hs = [int(r['highest']) for r in OS]
    rows += [('other_sets.n', str(len(OS)), {10: 'Ten'}.get(len(OS), str(len(OS))), 'further sets of 1,000 shuffles (record/other_seeds.tsv)', SRC),
             ('other_sets.highest_low', str(min(hs)), str(min(hs)), 'the lowest of their highest counts', SRC),
             ('other_sets.highest_high', str(max(hs)), str(max(hs)), 'the highest of their highest counts', SRC),
             ('other_sets.at_or_above', str(sum(int(r['runs_at_or_above_observed']) for r in OS)), str(sum(int(r['runs_at_or_above_observed']) for r in OS)),
              'their runs at or above the observed count, together', SRC)]
    BIG = max(int(r['givers']) for r in tsv(F / 'record' / 'largest_days.tsv'))
    W = {2: 'Two', 6: 'six'}
    L = {r['id']: r['value'] for r in tsv(F / 'record' / 'limits.tsv')}
    notice_days = sum(1 for k, x in L.items() if k.endswith('.date_from') and x == 'notice')
    rows += [('runs.word', v['runs'], 'thousand', 'the shuffled calendars, in words (a thousand)', SRC),
             ('observed_pct.words', v['observed_pct'], 'About a third', 'the observed share in words: about a third', SRC),
             ('shuffle_over_observed', f'{float(v["shuffle_mean"]) / int(v["observed"]):.2f}', 'about half',
              'the shuffles\' mean over the observed count, in words', SRC),
             ('big.notice_days', str(notice_days), W[notice_days], 'of the member-days of five or more givers, those whose lines all come from 48-hour notices', SRC),
             ('member_days_2plus.rule', '2', 'two', 'the member-days of member_days_2plus: two or more givers, in words', SRC),
             ('largest_member_day.word', str(BIG), {7: 'seven'}.get(BIG, 'NOT SEVEN'), 'the givers of the largest member-day (record/largest_days.tsv), in words', SRC),
             ('member_days_5plus.word', L['member_days_5plus'], W[int(L['member_days_5plus'])], 'member-days of five or more givers, in words', SRC),
             ('others.two_plus.expected_whole', L['others.two_plus.expected'], str(int(float(L["others.two_plus.expected"]) + 0.5)),
              'the expected count of the member\'s own month on the member-days of two or more givers, to the whole gift (from the unrounded value)', SRC),
             ('others.two_plus.expected_1', L['others.two_plus.expected'], f'{float(L["others.two_plus.expected"]):.1f}', 'the same, to one decimal', SRC),
             ('others.three_plus.expected_1', L['others.three_plus.expected'], f'{float(L["others.three_plus.expected"]):.1f}', 'the same on three or more givers, to one decimal', SRC),
             ('others.one.expected_1', L['others.one.expected'], f'{float(L["others.one.expected"]):.1f}', 'the same on member-days of one giver, to one decimal', SRC),
             ('large.shuffle_mean_1', v['large.shuffle_mean'], f'{float(v["large.shuffle_mean"]):.1f}', 'on the lines of $1,000 or more: the shuffles\' mean', SRC),
             ('large.shuffle_mean_whole', v['large.shuffle_mean'], str(int(float(v['large.shuffle_mean']) + 0.5)), 'on the lines of $1,000 or more: the shuffles\' mean, to the whole gift (from the unrounded value)', SRC),
             ('others_all.two_plus.expected_whole', L['others_all.two_plus.expected'], str(int(float(L['others_all.two_plus.expected']) + 0.5)),
              'every gift: the expected count of the member\'s own month on the member-days of two or more givers, to the whole gift', SRC),
             ('others_all.two_plus.expected_1', L['others_all.two_plus.expected'], f'{float(L["others_all.two_plus.expected"]):.1f}', 'the same, to one decimal', SRC),
             ('others_all.three_plus.expected_1', L['others_all.three_plus.expected'], f'{float(L["others_all.three_plus.expected"]):.1f}', 'every gift, three or more givers, to one decimal', SRC),
             ('others_all.one.expected_whole', L['others_all.one.expected'], f'{int(float(L["others_all.one.expected"]) + 0.5):,}', 'every gift, member-days of one giver, to the whole gift', SRC)]
    # the FEC's page, saved in record/fec_page/ (address, time, status, sha256); its Utah Primary row as fixed rows
    import hashlib
    FP = F / 'record' / 'fec_page'
    body = (FP / 'body.html').read_text()
    m = re.search(r'election-report-notice-utah/>Utah\s+Primary</a></td>\s*<td>([^<]+)</td>(?:\s*<td>[^<]+</td>){3}\s*<td>([^<]+)</td>', body)
    if not m or hashlib.sha256((FP / 'body.html').read_bytes()).hexdigest() != (FP / 'sha256').read_text().split()[0]:
        sys.exit('the FEC page does not hold its Utah Primary row, or its sha256 differs')
    FSRC = 'fec.gov, "Congressional pre-election reporting dates (2026)", saved in record/fec_page/ on ' + (FP / 'fetched_utc').read_text().strip()[:10] + ', read by build/make_record.py'
    mo, dd, yy = m.group(1).split('/')
    rows += [('FEC.utah_primary', f'{yy}-{mo}-{dd}', day(f'{yy}-{mo}-{dd}'), 'Utah Primary, election day (the page prints ' + m.group(1) + ')', FSRC),
             ('FEC.utah_48h', m.group(2).strip(), m.group(2).strip(), 'Utah Primary, the 48-hour notice period as the page prints it', FSRC),
             ('FEC.utah_48h_first', '-'.join(m.group(2).split(' - ')[0].split('/')[i] for i in (2, 0, 1)), day('-'.join(m.group(2).split(' - ')[0].split('/')[i] for i in (2, 0, 1))), 'the first day of that period', FSRC),
             ('FEC.utah_48h_last', '-'.join(m.group(2).split(' - ')[1].split('/')[i] for i in (2, 0, 1)), day('-'.join(m.group(2).split(' - ')[1].split('/')[i] for i in (2, 0, 1))), 'the last day of that period', FSRC),
             ('FEC.title', 'Congressional pre-election reporting dates (2026)', 'Congressional pre-election reporting dates (2026)', 'the page\'s title as the page prints it' if 'Congressional pre-election reporting dates (2026)' in body else sys.exit('the FEC page lacks its title'), FSRC),
             ('big1.days_to_primary', str((datetime.date.fromisoformat(f'{yy}-{mo}-{dd}') - datetime.date.fromisoformat(L['big1.member_day'].split()[1])).days),
              {5: 'five'}.get((datetime.date.fromisoformat(f'{yy}-{mo}-{dd}') - datetime.date.fromisoformat(L['big1.member_day'].split()[1])).days, 'NOT FIVE'),
              'days from the largest member-day to Utah\'s primary day, in words', FSRC + '; record/limits.tsv'),
             ('FEC.saved', (FP / 'fetched_utc').read_text().strip()[:10], day((FP / 'fetched_utc').read_text().strip()[:10]), 'the day the page was saved', FSRC)]
    rows.append(('dates.not_shown', str(int(L['dates.share_redated']) + int(L['dates.before2025']) + int(L['dates.schedule_a.no_pointer'])),
                 str(int(L['dates.share_redated']) + int(L['dates.before2025']) + int(L['dates.schedule_a.no_pointer'])),
                 'lines whose pointer does not show the date as a report\'s or a notice\'s: shares re-dated by their gift, lines before 2025, lines without a pointer', SRC))
    for k, x in L.items():
        if k.endswith('.member_day'):
            rows.append((k.replace('.member_day', '.date'), x.split()[1], day(x.split()[1]), f'the date of the member-day {k.split(".")[0]}', SRC))
    for r in tsv(F / 'record' / 'fixed_rows.tsv'):
        rows.append((r['id'], r['value'], r['printed'], r['what'], r['source']))
    P = {r[0]: r[2] for r in rows}
    with open(F / 'record.tsv', 'x') as f:
        f.write('id\tkind\tvalue\tprinted\twhat\tsource\n')
        for r in rows:
            r = (r[0], 'quotation' if r[0].startswith('Q.') else 'count', *r[1:])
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
