"""Counts the picture's numbers from three given tables of record/: ai_bills.tsv (every AI bill, read one by one), all_bills.tsv (every
bill and joint resolution of the 119th Congress in the saved record, with its two titles, its introduced date and its sponsor's party)
and read_and_left_out.tsv (every other measure that was read); and four numbers of LIMITS.md, point 7, from a fourth,
data_center_bills_beside_this_class.tsv. Writes record/months.tsv, record/quarters.tsv and record/cells.tsv.
A bill is counted once, in the month and the quarter of its introduced date, under the party of its one sponsor.
AI bills per 100 = 100 x the AI bills of a quarter / all bills and joint resolutions of that quarter; the division is written out in
quarters.tsv, column division.
Usage: python3 -I -B build/count.py [--out <new folder>]   Without --out it writes into this folder. It refuses a file that exists and
removes nothing.
"""
import argparse
import collections
import csv
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

F = Path(__file__).resolve().parent.parent
NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
ABBR = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
REFERRAL = re.compile(r'(?i)^(referred to|read twice|read the first time|introduced in|sponsor introductory|star print|assigned|sequentially|for a period)')
BY_NAME = re.compile(r'(?i:artificial[\s-]+intelligen)|(?<![A-Za-z])A\.?I\.?(?![A-Za-z])')


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def quarter(day):
    return f'{day[:4]}-Q{(int(day[5:7]) + 2) // 3}'


def per100(a, b, places):
    return str((Decimal(100) * a / b).quantize(Decimal(places), ROUND_HALF_UP))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(F))
    out = Path(ap.parse_args().out) / 'record'
    out.mkdir(parents=True, exist_ok=True)
    for n in ('months.tsv', 'quarters.tsv', 'cells.tsv'):
        if (out / n).exists():
            sys.exit(f'refused: {n} exists')
    ai, every, left = tsv(F / 'record' / 'ai_bills.tsv'), tsv(F / 'record' / 'all_bills.tsv'), tsv(F / 'record' / 'read_and_left_out.tsv')
    ids = {r['bill'] for r in ai}
    centers = tsv(F / 'record' / 'data_center_bills_beside_this_class.tsv')
    if len({r['bill'] for r in centers}) != len(centers) or {r['bill'] for r in centers if r['in_this_class'] == 'yes'} != ids & {r['bill'] for r in centers}:
        sys.exit('count: a data-center bill stands twice, or its mark does not agree with ai_bills.tsv')
    if len(ids) != len(ai) or not ids <= {r['bill'] for r in every} or ids & {r['bill'] for r in left}:
        sys.exit('count: a bill stands twice, or is not among all bills, or is both counted and left out')
    last = max(r['introduced'] for r in every)
    src = 'record/ai_bills.tsv and record/all_bills.tsv, column introduced'
    data = {}
    for name, key, whole in (('months', lambda d: d[:7], lambda k: k != last[:7]), ('quarters', quarter, lambda k: k != quarter(last))):
        a, p, b = collections.Counter(), collections.Counter(), collections.Counter()
        for r in ai:
            a[key(r['introduced'])] += 1
            p[key(r['introduced']), r['party']] += 1
        for r in every:
            b[key(r['introduced'])] += 1
        data[name] = (a, p, b)
        with open(out / f'{name}.tsv', 'x', encoding='utf-8') as f:
            f.write('\t'.join([name[:-1], 'democratic', 'republican', 'independent', 'ai_bills', 'all_bills_and_joint_resolutions', 'ai_bills_per_100', 'division', 'whole', 'read_from']) + '\n')
            for k in sorted(b):
                f.write('\t'.join([k, str(p[k, 'D']), str(p[k, 'R']), str(p[k, 'I']), str(a[k]), str(b[k]), per100(a[k], b[k], '0.01'), f'100 x {a[k]} / {b[k]}',
                                   'yes' if whole(k) else f'no: to {last}', src]) + '\n')
    qa, _, qb = data['quarters']
    ma, _, mb = data['months']
    party = collections.Counter(r['party'] for r in ai)
    allp = collections.Counter(r['party'] for r in every)
    moved = [r for r in ai if not REFERRAL.match(r['latest_action'])]
    house = [r for r in moved if r['bill'].startswith('H.') and r['latest_action'].startswith('Received in the Senate')]
    title = lambda r: re.sub(r'\s+of 202\d$', '', r['title'])
    same = collections.defaultdict(list)
    same_year = collections.defaultdict(list)
    for r in ai:
        same[title(r)].append(r['bill'])
        same_year[r['title']].append(r['bill'])
    both = [v for v in same.values() if len({b.startswith('S.') for b in v}) == 2]
    both_year = [v for v in same_year.values() if len({b.startswith('S.') for b in v}) == 2]
    close = [r for r in left if r['ruling'] == 'close case' and not r['bill'].split()[0] in ('H.Res.', 'S.Res.', 'H.Con.Res.', 'S.Con.Res.')]
    cp = collections.Counter(r['party'] for r in close)
    byname = [r for r in ai if BY_NAME.search(r['title'] + ' ' + r['official_title'])]
    np_ = collections.Counter(r['party'] for r in byname)
    res = collections.Counter(r['party'] for r in left if r['ruling'].startswith('resolution'))
    Q1, Q3 = '2025-Q1', '2026-Q3'
    A_, B_, L_, D_ = 'record/ai_bills.tsv', 'record/all_bills.tsv', 'record/read_and_left_out.tsv', 'record/data_center_bills_beside_this_class.tsv'
    cells = [('ai_bills', len(ai), 'the AI bills: bills and joint resolutions whose title or official title names AI, by the rule', A_ + ', its rows'),
             ('democratic', party['D'], 'AI bills with a Democratic sponsor', A_ + ', column party'), ('republican', party['R'], 'AI bills with a Republican sponsor', A_ + ', column party'),
             ('independent', party['I'], 'AI bills with an Independent sponsor', A_ + ', column party'),
             ('year_2025', sum(n for k, n in ma.items() if k < '2026'), 'AI bills introduced in 2025', A_ + ', column introduced'),
             ('year_2026', sum(n for k, n in ma.items() if k >= '2026'), 'AI bills introduced in 2026, to the last day', A_ + ', column introduced'),
             *[(f'{w}_{y}', sum(r['party'] == k and r['introduced'][:4] == y for r in ai), f'AI bills of {y} with {n} sponsor', A_ + ', columns party and introduced')
               for y in ('2025', '2026') for w, k, n in (('democratic', 'D', 'a Democratic'), ('republican', 'R', 'a Republican'))],
             ('last_day', f'{ABBR[int(last[5:7]) - 1]} {int(last[8:])}', f'the newest introduced date in the record, {last}', B_ + ', column introduced'),
             ('all_bills', f'{len(every):,}', 'all bills and joint resolutions', B_ + ', its rows'),
             ('all_democratic', f"{allp['D']:,}", 'all bills and joint resolutions with a Democratic sponsor', B_ + ', column party'),
             ('all_republican', f"{allp['R']:,}", 'all bills and joint resolutions with a Republican sponsor', B_ + ', column party'),
             ('democratic_per_100', per100(party['D'], allp['D'], '0.01'), f"100 x {party['D']} / {allp['D']}", A_ + '; ' + B_), ('republican_per_100', per100(party['R'], allp['R'], '0.01'), f"100 x {party['R']} / {allp['R']}", A_ + '; ' + B_),
             ('all_first_quarter', f'{qb[Q1]:,}', 'all bills and joint resolutions of January to March 2025', 'record/quarters.tsv, ' + Q1), ('all_third_quarter', f'{qb[Q3]:,}', 'all bills and joint resolutions of July to September 2026', 'record/quarters.tsv, ' + Q3),
             ('per_100_first_quarter', per100(qa[Q1], qb[Q1], '0.1'), f'100 x {qa[Q1]} / {qb[Q1]}, to one decimal', 'record/quarters.tsv, ' + Q1), ('per_100_third_quarter', per100(qa[Q3], qb[Q3], '0.1'), f'100 x {qa[Q3]} / {qb[Q3]}, to one decimal', 'record/quarters.tsv, ' + Q3),
             ('beyond_referral', len(moved), 'AI bills whose latest action is more than a referral', A_ + ', column latest_action'),
             ('passed_the_house', len(house), 'AI bills of the House whose latest action is their receipt in the Senate', A_ + ', column latest_action'),
             ('distinct_titles', len(same), 'distinct titles of the AI bills, a closing "of 2025" or "of 2026" dropped', A_ + ', column title'),
             ('titles_in_both_chambers', len(both), 'distinct titles that stand on a House bill and a Senate bill, the year dropped', A_ + ', column title'), ('bills_of_those_titles', sum(map(len, both)), 'AI bills that carry those titles', A_ + ', column title'),
             ('titles_word_for_word_in_both', len(both_year), 'the same with the title compared word for word, year included', A_ + ', column title'), ('bills_of_those_word_for_word', sum(map(len, both_year)), 'AI bills that carry those titles', A_ + ', column title'),
             ('names_ai_outright', len(byname), 'AI bills whose titles say artificial intelligence or AI', A_ + ', columns title and official_title'), ('outright_democratic', np_['D'], 'of those, Democratic', A_), ('outright_republican', np_['R'], 'of those, Republican', A_),
             ('outright_first_quarter', sum(quarter(r['introduced']) == Q1 for r in byname), 'of those, January to March 2025', A_), ('outright_third_quarter', sum(quarter(r['introduced']) == Q3 for r in byname), 'of those, July to September 2026', A_),
             ('close_cases', len(close), 'bills and joint resolutions left out as close cases', L_ + ', column ruling'), ('with_close_cases', len(ai) + len(close), 'the count with every close case let in', A_ + '; ' + L_),
             ('wide_democratic', party['D'] + cp['D'], 'of those, Democratic', A_ + '; ' + L_), ('wide_republican', party['R'] + cp['R'], 'of those, Republican', A_ + '; ' + L_),
             ('wide_first_quarter', qa[Q1] + sum(quarter(r['introduced']) == Q1 for r in close), 'of those, January to March 2025', A_ + '; ' + L_), ('wide_third_quarter', qa[Q3] + sum(quarter(r['introduced']) == Q3 for r in close), 'of those, July to September 2026', A_ + '; ' + L_),
             ('resolutions_apart', sum(res.values()), 'simple and concurrent resolutions that name AI, counted apart', L_ + ', column ruling'),
             ('read_and_left_out', len(left), 'measures read and left out, the resolutions among them', L_ + ', its rows'),
             ('in_the_summary_only', sum(r['found_by'] == 'summary search' for r in left), 'measures found by the summary alone: it names AI and their two titles do not', L_ + ', column found_by'),
             ('in_a_summary', sum(r['summary_names_ai'] == 'yes' for r in left if not r['ruling'].startswith('resolution')), 'all measures whose summary names AI and whose two titles do not', L_ + ', columns summary_names_ai and ruling'),
             ('in_a_summary_read_by_title', sum(r['summary_names_ai'] == 'yes' and r['found_by'] != 'summary search' for r in left if not r['ruling'].startswith('resolution')), 'of those, already read for a word in a title', L_ + ', columns summary_names_ai, found_by and ruling'),
             ('close_cases_law', sum(r['public_law'] != 'no' for r in close), 'close cases that became law', L_ + ', columns ruling and public_law'),
             ('data_centers_left_out', sum(bool(re.search(r'(?i)data\s?center', r['title'] + ' ' + r['official_title'])) for r in left if not r['ruling'].startswith('resolution')), 'measures left out that name data centers in a title and not AI', L_ + ', columns title and official_title'),
             ('data_center_bills', len(centers), 'bills and resolutions in the bills table of the figure DB1', D_ + ', its rows'),
             ('data_center_bills_in_this_class', sum(r['in_this_class'] == 'yes' for r in centers), 'of those, AI bills of this count', D_ + ', column in_this_class'),
             ('data_center_bills_by_title', sum(r['names_data_centers'] == 'yes: in a title' for r in centers), 'of those, a title names data centers', D_ + ', column names_data_centers'),
             ('data_center_bills_by_text', sum(r['names_data_centers'] in ('yes: in its text', 'by its text, in other words') for r in centers), 'of those, let in there on their text', D_ + ', column names_data_centers'),
             ('data_center_bills_not_named', sum(r['names_data_centers'].startswith('no') for r in centers), 'of those, read there and found not to name data centers', D_ + ', column names_data_centers')]
    cells += [('q' + k[:4] + k[-2:].lower(), qa[k], f'AI bills of the quarter {k}', 'record/quarters.tsv, ' + k) for k in sorted(qb)]
    cells += [('m' + k.replace('-', '_'), ma[k], f'AI bills of {NAMES[int(k[5:]) - 1]} {k[:4]}', 'record/months.tsv, ' + k) for k in sorted(mb)]
    with open(out / 'cells.tsv', 'x', encoding='utf-8') as f:
        f.write('id\tvalue\twhat\tread_from\n')
        for c in cells:
            f.write('\t'.join(map(str, c)) + '\n')
    print(f'count: {len(ai)} AI bills of {len(every)} bills and joint resolutions; wrote 3 files into record/')


if __name__ == '__main__':
    main()
