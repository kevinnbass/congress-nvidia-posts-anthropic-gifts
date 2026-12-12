"""Counts the clients by year from record/reports.tsv and writes bars.tsv, clients.tsv, folds.tsv and cells.tsv.
A client is a client name as filed, folded: capitals; every character but A to Z, 0 to 9 and the space made a space; the whole words
INC, LLC, PBC, CORP, CORPORATION, CO, COMPANY and THE dropped. A year counts a client once. One method for every year, 2016 to 2025:
record/reports.tsv holds the latest version of every quarterly report in a database copy of the register whose issue text the rule
could match, with the copy's client names, and every report of the two public tables. The bars count the reports marked yes in the
column counted: an issue text holds the words "artificial intelligence", or the letters AI standing alone and not read as another
meaning. bars.tsv also gives the count on those two words alone, and the clients on every report of the two public tables.
Usage: python3 -I -B build/count.py [--out <new folder>] [--tables <folder that holds lda_baseline.csv and lda_baseline_additions.csv>]
With --tables (the control) it first tests that the rows of record/reports.tsv marked S1 or S2 are the rows of those two tables, whose
sha256 it checks against sources.tsv, and prints what the rule counts of them, what it leaves and what it finds that they lack. It refuses a file that exists and removes nothing.
"""
import argparse
import collections
import csv
import hashlib
import re
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
YEARS = [str(y) for y in range(2016, 2026)]
TABLES = {'S1': 'lda_baseline.csv', 'S2': 'lda_baseline_additions.csv'}


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def fold(name):
    return ' '.join(re.sub(r'\b(INC|LLC|PBC|CORP|CORPORATION|CO|COMPANY|THE)\b', '', re.sub(r'[^A-Z0-9 ]', ' ', name.upper())).split())


def wide(name):
    """A wider fold, for comparing only: 'A on behalf of B' is B; what follows formerly, FKA, DBA, AKA, 'a subsidiary', 'and its' or
    'and various' goes, with every bracket; LTD, LLP, LP, LIMITED and INCORPORATED are dropped too."""
    s = re.split(r'\bON BEHALF OF\b|\bOBO\b', name.upper())[-1]
    s = re.sub(r'\([^)]*\)?', ' ', s)
    s = re.split(r'\bFORMERLY\b|\bF\.?K\.?A\b|\bF/K/A\b|\bD\.?B\.?A\b|\bD/B/A\b|\bA\.?K\.?A\b|\bA SUBSIDIARY\b|\bAND ITS\b|\bAND VARIOUS\b', s)[0]
    return ' '.join(re.sub(r'\b(LTD|LLP|LP|L L C|L P|LIMITED|INCORPORATED)\b', '', fold(s)).split()) or fold(name)


def test_tables(folder, rows):
    want = {r['source_id']: r['sha256'] for r in tsv(F / 'sources.tsv')}
    for s, name in TABLES.items():
        p = Path(folder) / name
        if hashlib.sha256(p.read_bytes()).hexdigest() != want[s]:
            sys.exit(f'{name} is not the table named in sources.tsv')
        with open(p, newline='', encoding='utf-8') as f:
            a = sorted((r['year'], r['quarter'], r['filing_uuid'], ' '.join(r['client'].split()), r['issue_basis']) for r in csv.DictReader(f))
        b = sorted((r['year'], r['quarter'], r['filing_uuid'], r['client_in_the_public_table'], r['issue_basis_in_the_public_table']) for r in rows if r['in_the_public_tables'] == s)
        if a != b:
            sys.exit(f'record/reports.tsv does not hold the rows of {name}')
    t = [r for r in rows if r['in_the_public_tables'] in TABLES]
    k = sum(r['counted'] == 'yes' for r in t)
    lack = sum(r['counted'] == 'yes' and r['in_the_public_tables'].startswith('no: the public') for r in rows)
    print(f'count: the control: the two public tables hold {len(t)} reports of 2019 to 2025; the rule counts {k} of them, leaves {len(t) - k}, and counts {lack} that they lack')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--tables')
    a = ap.parse_args()
    rows = tsv(F / 'record' / 'reports.tsv')
    if a.tables:
        test_tables(a.tables, rows)
    out = (Path(a.out) if a.out else F) / 'record'
    out.mkdir(parents=True, exist_ok=True)

    def write(name, head, body):
        with open(out / name, 'x', encoding='utf-8') as f:
            f.write('\n'.join('\t'.join(str(v) for v in r) for r in [head] + body) + '\n')

    counted, words, every = (collections.defaultdict(set) for _ in range(3))
    n, nw = collections.Counter(), collections.Counter()
    raw, wid = collections.defaultdict(set), collections.defaultdict(set)
    for r in rows:
        y, c = r['year'], fold(r['client_as_filed'])
        if r['in_the_public_tables'] in TABLES:
            every[y].add(fold(r['client_in_the_public_table']))
        if r['counted'] != 'yes':
            continue
        counted[y].add(c)
        n[y] += 1
        raw[y].add(' '.join(r['client_as_filed'].upper().split()))
        wid[y].add(wide(r['client_as_filed']))
        if r['the_issue_text_holds'] == 'words':
            words[y].add(c)
            nw[y] += 1

    def src(y):
        return 'record/reports.tsv, counted yes (S3)'
    write('bars.tsv', ['year', 'clients', 'reports', 'clients_by_the_two_words', 'reports_by_the_two_words', 'clients_on_any_report_of_the_public_tables', 'read_from'],
          [[y, len(counted[y]), n[y], len(words[y]), nw[y], len(every[y]) if y >= '2019' else 'no table', src(y)] for y in YEARS])
    write('clients.tsv', ['year', 'client_folded', 'holds_the_two_words', 'read_from'], [[y, c, 'yes' if c in words[y] else 'no', src(y)] for y in YEARS for c in sorted(counted[y])])
    write('folds.tsv', ['year', 'names_as_filed_in_capitals', 'the_fold_drawn', 'a_wider_fold', 'read_from'],
          [[y, len(raw[y]), len(counted[y]), len(wid[y]), src(y)] for y in YEARS])
    allc = {r['year']: r for r in tsv(F / 'record' / 'all_clients.tsv')}
    fa = tsv(F / 'record' / 'first_anthropic.tsv')
    first = next(r for r in fa if r['kind'] == 'quarterly report')
    reg = next(r for r in fa if r['kind'] == 'registration')
    cp = tsv(F / 'record' / 'copy.tsv')[0]
    MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    day = lambda d: f"{MONTHS[int(d[5:7]) - 1]} {int(d[8:10])}, {d[:4]}"
    anth = min(r['year'] + ' ' + r['quarter'] for r in rows if r['counted'] == 'yes' and 'ANTHROPIC' in fold(r['client_as_filed']).split())
    if anth != first['year'] + ' ' + first['quarter']:
        sys.exit('the first report of a client named Anthropic differs between the tables')
    n19, n25 = len(counted['2019']), len(counted['2025'])
    cells = [[f'clients_{y}', len(counted[y]), f'clients counted in {y}', f'record/bars.tsv, {y}, clients'] for y in YEARS]
    cells += [[f'words_{y}', len(words[y]), f'clients of {y} by the two words alone', f'record/bars.tsv, {y}, clients_by_the_two_words'] for y in YEARS]
    cells += [['anthropic_year', anth.split()[0], 'the year of the first report of a client named Anthropic', 'record/first_anthropic.tsv; record/reports.tsv'],
              ['anthropic_quarter', anth.split()[1], 'its quarter', 'record/first_anthropic.tsv; record/reports.tsv'],
              ['anthropic_day', day(first['day_posted']), 'the day it was posted', 'record/first_anthropic.tsv'],
              ['anthropic_registration_day', day(reg['day_posted']), 'the day the first registration naming a client named Anthropic was posted', 'record/first_anthropic.tsv'],
              ['copy_first_day', day(cp['first_row_taken']), 'the first day the copy of the register was taken', 'record/copy.tsv'],
              ['copy_last_day', day(cp['last_row_taken']), 'the last day the copy of the register was taken', 'record/copy.tsv'],
              ['copy_newest_day', day(cp['newest_filing_posted']), 'the day its newest filing was posted', 'record/copy.tsv'],
              ['copy_month', MONTHS[int(cp['last_row_taken'][5:7]) - 1], 'the month the copy was taken', 'record/copy.tsv'],
              ['copy_year', cp['last_row_taken'][:4], 'the year the copy was taken', 'record/copy.tsv'],
              ['times_2019_to_2025', f'{n25 / n19:.2f}', 'clients of 2025 divided by clients of 2019', 'record/bars.tsv']]
    tab = [r for r in rows if r['in_the_public_tables'] in TABLES]
    lack = [r for r in rows if r['in_the_public_tables'].startswith('no: the public')]
    cells += [['tables_reports', f'{len(tab):,}', 'reports of 2019 to 2025 in the two public tables', 'record/reports.tsv, in_the_public_tables S1 or S2'],
              ['tables_counted', f"{sum(r['counted'] == 'yes' for r in tab):,}", 'of them, counted by the rule', 'record/reports.tsv'],
              ['tables_left', f"{sum(r['counted'] != 'yes' for r in tab):,}", 'of them, left by the rule', 'record/reports.tsv'],
              ['tables_lack_counted', str(sum(r['counted'] == 'yes' for r in lack)), 'reports counted that the public tables lack', 'record/reports.tsv'],
              ['tables_lack_all', str(len(lack)), 'reports of 2019 to 2025 with the words or the letters that the public tables lack', 'record/reports.tsv']]
    read = collections.Counter(r['the_letters_read_as'] for r in rows if r['the_issue_text_holds'] in ('letters_other', 'letters_bill_title_alone'))
    for k, i in (('no: American Indian/Alaska Native', 'read_aian'), ('no: Amnesty International', 'read_amnesty'), ('no: a water allocation', 'read_water'),
                 ('not settled: the title of an AI Traffic Act alone', 'read_traffic_act')):
        cells.append([i, str(read[k]), f'reports whose letters read: {k}', 'record/reports.tsv, the_letters_read_as'])
    unsettled = {fold(r['client_as_filed']) for r in rows if r['year'] == '2024' and r['the_issue_text_holds'] == 'letters_bill_title_alone'}
    cells.append(['clients_2024_with_the_traffic_act', str(len(counted['2024'] | unsettled)), 'clients of 2024 if the two reports that cite only an AI Traffic Act were counted', 'record/reports.tsv'])
    ama = {fold(r['client_as_filed']) for r in rows if r['year'] == '2018' and r['counted'] == 'yes' and fold(r['client_as_filed']) == 'AMERICAN MEDICAL ASSOCIATION'
           and not any(q['year'] == '2018' and q['counted'] == 'yes' and q['the_issue_text_holds'] == 'words' and fold(q['client_as_filed']) == 'AMERICAN MEDICAL ASSOCIATION' for q in rows)}
    cells.append(['clients_2018_without_the_letters_of_the_american_medical_association', str(len(counted['2018'] - ama)), 'clients of 2018 without the reports of the American Medical Association that hold the letters alone', 'record/reports.tsv'])
    lo = [r for r in rows if r['year'] < '2019' and r['the_issue_text_holds'].startswith('letters')]
    cells += [['letters_alone_2016_2018', str(len(lo)), 'reports of 2016 to 2018 with the letters alone', 'record/letters_only_2016_2018.tsv'],
              ['letters_alone_2016_2018_counted', str(sum(r['counted'] == 'yes' for r in lo)), 'of them, counted', 'record/letters_only_2016_2018.tsv'],
              ['letters_alone_2016_2018_not', str(sum(r['counted'] != 'yes' for r in lo)), 'of them, not counted', 'record/letters_only_2016_2018.tsv']]
    for r in tsv(F / 'record' / 'any_version.tsv'):
        cells.append([f"any_version_{r['year']}", r['clients_on_any_version'], f"clients of {r['year']} on any version of a report", 'record/any_version.tsv'])
    for y, k in (('2019', n19), ('2025', n25)):
        m = int(allc[y]['clients_on_latest_reports_with_activity'])
        cells += [[f'all_clients_{y}', f'{m:,}', f'clients on every report with activity, {y}, same fold', 'record/all_clients.tsv'],
                  [f'share_{y}', f'{100 * k / m:.2f}', f'the counted clients of {y} in every 100 of them', 'record/bars.tsv; record/all_clients.tsv']]
    write('cells.tsv', ['id', 'value', 'what', 'read_from'], cells)
    print('count: clients by year ' + ', '.join(f'{y} {len(counted[y])}' for y in YEARS) + f'; {sum(n.values())} reports; wrote 4 files into record/')


if __name__ == '__main__':
    main()
