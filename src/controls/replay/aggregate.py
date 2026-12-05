"""Build the member controls, label census and reference replay comparison."""
import json
from collections import Counter, defaultdict
from decimal import Decimal

from common import ARCHIVE, ARCHIVE_THROUGH, DATA, HERE, TABLES, WORK, d, db, serving, tsv, write
from employer_rules import GROUPS
from replay_patterns import PATTERNS, REFERENCES

WINDOWS = {'since_2025': '2025-01-01', 'since_2026': '2026-01-01'}
REPLAY_FIELDS = ('bioguide', 'member_key', 'company', 'window', 'replayed_dollars',
                 'reference_dollars', 'replayed_gifts', 'reference_gifts', 'difference_dollars',
                 'difference_gifts', 'difference_cause', 'ours_only_lines', 'reference_only_lines')


def totals(rows):
    result = defaultdict(lambda: [Decimal(0), 0])
    for row in rows:
        for window, start in WINDOWS.items():
            if row['date'] >= start:
                value = result[row['member_key'], row['company'], window]
                value[0] += d(row['dollars'])
                value[1] += int(row['gift'])
    return result


def compare_reference(members, result, ours):
    old = {r['member_key']: r for r in tsv(DATA / 'money/by_member_all.tsv')}
    assert old.keys() == members.keys()
    old_lines = list(tsv(DATA / 'money/employee_lines.tsv'))
    def key(r):
        return r['filing'], r['line'], str(d(r['dollars'])), r['gift'], r['date'], r['committee_id'], r['basis']
    differences = []
    for company in REFERENCES:
        for window, start in WINDOWS.items():
            for mk, person in members.items():
                usd, gifts = result[mk, company, window]
                stub = f'{company}_employee_{window}'
                expected_usd, expected_n = d(old[mk][stub + '_dollars']), int(old[mk][stub + '_gifts'])
                if (usd, gifts) == (expected_usd, expected_n):
                    continue
                actual_lines = Counter(key(r) for r in ours if r['company'] == company and r['member_key'] == mk and r['date'] >= start)
                reference_lines = Counter(key(r) for r in old_lines if r['company'] == company and r['member_key'] == mk and r['date'] >= start)
                extra, missing = actual_lines - reference_lines, reference_lines - actual_lines
                labels = sorted({basis.split(' | ')[0] for _, _, _, _, _, _, basis in (*extra, *missing)})
                differences.append(dict(bioguide=person['bioguide'], member_key=mk, company=company, window=window,
                                        replayed_dollars=d(usd), reference_dollars=expected_usd,
                                        replayed_gifts=gifts, reference_gifts=expected_n,
                                        difference_dollars=d(usd-expected_usd), difference_gifts=gifts-expected_n,
                                        difference_cause='; '.join(labels) or 'Aggregate differs with identical dated evidence',
                                        ours_only_lines=json.dumps(list(extra.elements()), ensure_ascii=False),
                                        reference_only_lines=json.dumps(list(missing.elements()), ensure_ascii=False)))
    write(HERE/'replay_differences.tsv', differences, REPLAY_FIELDS)
    return differences


def employer_spellings():
    filed, occupation_only, seen = defaultdict(Counter), Counter(), set()
    for row in tsv(WORK / 'employee_recent_unadjusted.tsv'):
        if row['disposition'] == 'refund':
            continue
        company = row['company']
        employer = row['employer']
        key = company, row['filing'], row['line'], employer, row['occupation']
        if key in seen:
            continue
        seen.add(key)
        if PATTERNS[company].search(employer.upper() + ' | '):
            filed[company][employer] += 1
        else:
            occupation_only[company] += 1
    rows = []
    for name, pattern in PATTERNS.items():
        frequencies = sorted(filed[name].items(), key=lambda x: (-x[1], x[0].casefold(), x[0]))
        rows.append(dict(employer=name, pattern=pattern.pattern, field_rule='Uppercased employer or occupation',
                         spelling_scope='As filed in labelled member-replay records, before final routing and refunds',
                         distinct_filed_employer_spellings=len(frequencies), employer_field_records=sum(filed[name].values()),
                         occupation_only_records=occupation_only[name],
                         top_ten_filed_spellings=json.dumps(frequencies[:10], ensure_ascii=False)))
    write(HERE / 'employer_patterns.tsv', rows)
    write(TABLES / 'all_matched_employer_spellings.tsv',
          (dict(employer=name, spelling=spelling, records=n) for name in PATTERNS
           for spelling, n in sorted(filed[name].items(), key=lambda x: (-x[1], x[0].casefold(), x[0]))),
          ('employer', 'spelling', 'records'))


def fundraiser_totals():
    reports = list(tsv(TABLES/'fundraising_by_report.tsv'))
    by_file = {int(row['file']): row for row in reports}
    indexed = {}
    with db(ARCHIVE/'index.sqlite') as conn:
        for row in conn.execute(
            """select file_number,amends,day from filings
               where base_form in ('F3','F3X') and day <= ? and file_number is not null
               group by file_number having day=min(day)""", (ARCHIVE_THROUGH,)):
            if row['amends']:
                indexed[int(row['file_number'])] = int(row['amends'])
    replacements = {}
    for newer, row in by_file.items():
        seen = {newer}
        prior = indexed.get(newer)
        while prior and prior not in seen:
            seen.add(prior)
            older = by_file.get(prior)
            if older and all(older[k] == row[k] for k in ('committee_id', 'coverage_from', 'coverage_through')):
                replacements[prior] = str(newer)
            prior = indexed.get(prior)
    observed = defaultdict(lambda: [Decimal(0), 0, Decimal(0), 0, 0, 0])
    periods = defaultdict(list)
    dispositions = []
    for row in reports:
        member = observed[row['member_key']]
        if int(row['file']) in replacements:
            dispositions.append(dict(**row, replacement_filing=replacements[int(row['file'])],
                                     treatment='Both receipt totals use the same-period cross-form amendment'))
            continue
        member[0] += d(row['itemised_receipts'])
        member[1] += int(row['itemised_gifts'])
        if row['cycle_period'] == 'yes':
            member[4] += 1
            if row['summary_total_receipts']:
                member[2] += d(row['summary_total_receipts'])
                member[3] += 1
            periods[row['committee_id']].append((row['coverage_from'], row['coverage_through'], row['file']))
        elif row['coverage_from'] < '2025-01-01' <= row['coverage_through']:
            member[5] += 1
            dispositions.append(dict(**row, replacement_filing='',
                                     treatment='Itemised receipts use their individual dates; total summary straddles cycle start'))
    overlaps = []
    for committee, ordered in sorted(periods.items()):
        highest = ('', '', '')
        for start, end, file in sorted(ordered):
            if start <= highest[1]:
                overlaps.append(dict(committee_id=committee, filing_1=highest[2], filing_2=file,
                                     previous_coverage_through=highest[1], coverage_from=start,
                                     coverage_through=end))
            if end > highest[1]:
                highest = (start, end, file)
    write(TABLES / 'fundraising_summary_period_overlaps.tsv', overlaps,
          ('committee_id', 'filing_1', 'filing_2', 'previous_coverage_through', 'coverage_from', 'coverage_through'))
    write(TABLES / 'fundraising_report_dispositions.tsv', dispositions,
          (*reports[0], 'replacement_filing', 'treatment'))
    return observed


def build_member_rows(members, employee_totals, fundraising):
    for key, person in sorted(members.items(), key=lambda item: item[1]['bioguide']):
        total, gifts, cycle, with_summary, expected, crosses = fundraising[key]
        row = dict(bioguide=person['bioguide'], member_key=key,
                   fundraising_itemised_since_2025=d(total), fundraising_gifts_since_2025=gifts,
                   fundraising_total_receipts_cycle_2026=d(cycle) if with_summary else '',
                   fundraising_cycle_summary_reports=with_summary, fundraising_cycle_eligible_reports=expected,
                   fundraising_cycle_crossing_reports=crosses)
        for window in WINDOWS:
            for company in PATTERNS:
                amount, count = employee_totals[key, company, window]
                row[f'{company}_dollars_{window}'] = d(amount)
                row[f'{company}_gifts_{window}'] = count
            for group, names in GROUPS.items():
                row[f'{group}_dollars_{window}'] = d(sum(row[f'{name}_dollars_{window}'] for name in names))
                row[f'{group}_gifts_{window}'] = sum(row[f'{name}_gifts_{window}'] for name in names)
        yield row


def main():
    members = serving(db())
    lines = list(tsv(TABLES / 'employee_recent_lines.tsv'))
    result = totals(lines)
    differences = compare_reference(members, result, lines)
    write(HERE / 'controls_by_member.tsv', build_member_rows(members, result, fundraiser_totals()))
    employer_spellings()
    print('Reference differences', len(differences), flush=True)
    print('Roster and dated employee evidence:', len(members), len(lines), flush=True)


if __name__ == '__main__':
    main()
