"""Makes record.tsv from the tables in record/: every name, amount, count and date the card draws or a sentence of claims.tsv
or LIMITS.md cites, and the words copied from a source, each with its source and the words or rule it was taken by. The
labels and the joining words typed in record/card.tsv are not rows of it.

Read here: record/members.tsv (his row of the gifts study, with the two amounts the card draws, in the columns record/named.tsv
names), record/gift_lines.tsv (the study's lines of gifts from Anthropic's employees, and of Nvidia's employees dated 2025 or
later), record/nvidia_employee_lines.tsv, record/jfc_shares/shares_cotton.tsv, record/seats.tsv, record/member_totals_rows.tsv,
record/gifts_by_committee.tsv, the three tables of the PAC and lobbyists' lines, record/reference_committee_coverage.tsv,
record/windows_all_employees.tsv and record/fixed_rows.tsv (copied rows; TV.of.label is TV.of in capitals).

Usage: python3 -I -B build/make_record.py --out <dir>/record.tsv
Writes only the new file named by --out (it refuses a file that exists) and removes nothing.
"""
import argparse
import csv
import io
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
R = FOLDER / 'record'
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def whole(v):
    v = Decimal(v)
    return f'${v:,.0f}' if v == v.to_integral_value() else f'${v:,.2f}'


def cents(v):
    return f'${Decimal(v):,.2f}'


def long_day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    members = plain(R / 'members.tsv')
    named = plain(R / 'named.tsv')
    lines = plain(R / 'gift_lines.tsv')
    nvl = plain(R / 'nvidia_employee_lines.tsv')
    shares = plain(R / 'jfc_shares' / 'shares_cotton.tsv')
    seats = plain(R / 'seats.tsv')
    totals = {r['bioguide']: r for r in plain(R / 'member_totals_rows.tsv')}
    gbc = plain(R / 'gifts_by_committee.tsv')
    pac = plain(R / 'anthropac_gifts.tsv')
    alob = plain(R / 'anthropic_lobbyist_gifts.tsv')
    nlob = plain(R / 'nvidia_lobbyist_gifts.tsv')
    fixed = plain(R / 'fixed_rows.tsv')
    cov = plain(R / 'reference_committee_coverage.tsv')
    win = plain(R / 'windows_all_employees.tsv')
    m = members[0]
    rows = []

    def add(i, kind, value, printed, what, source, words):
        rows.append([i, kind, value, printed, what, source, words])

    S = 'record/members.tsv'
    add('COT.name', 'name', m['name'], m['name'], "the member's name as drawn (the study's members table)", S, f"name={m['name']}")
    add('COT.party', 'party', m['party'], m['party'], "the member's party letter", S, f"party={m['party']}")
    add('COT.state', 'state', m['state'], m['state'], "the member's state", S, f"state={m['state']}")
    add('COT.committee', 'committee', m['committee'], m['committee'], "the committee as the Senate's page prints its name (record/seats.tsv)",
        S, f"committee={m['committee']}")
    add('COT.title', 'title', m['title'], m['title'], "his title on it as the Senate's page prints it (record/seats.tsv)", S, f"title={m['title']}")
    for n in named:
        col = n['column']
        add(f"{n['key']}.amount", 'amount', m[col], whole(m[col]), f"the amount the card draws: the study's column {col}", S, f'{col}={m[col]}')
    for col in ('anthropic_employee_all', 'anthropic_employee_replay_since_2025', 'nvidia_employee_since_2025', 'anthropic_employee_since_2026', 'anthropic_pac_since_2025', 'anthropic_lobbyist_since_2025',
                'nvidia_employee_all', 'nvidia_lobbyist_since_2025'):
        add(f'COL.{col}', 'amount', m[col], cents(m[col]), f"the study's column {col}", S, f'{col}={m[col]}')

    G = 'record/gift_lines.tsv'
    ant = [g for g in lines if g['company'] == 'anthropic']
    nv = [g for g in lines if g['company'] == 'nvidia']
    tot = sum((Decimal(g['usd']) for g in ant), Decimal(0))
    add('ANT.n', 'number', str(len(ant)), str(len(ant)), "lines of gifts from Anthropic's employees", G, 'count of lines with company = anthropic')
    add('ANT.sum', 'amount', f'{tot:.2f}', cents(tot), 'those lines summed', G, 'sum of usd over lines with company = anthropic')
    a26 = [g for g in ant if g['date'] >= '2026-01-01']
    s26 = sum((Decimal(g['usd']) for g in a26), Decimal(0))
    add('ANT.n_2026', 'number', str(len(a26)), str(len(a26)), 'of those, lines dated 2026', G, 'date 2026-01-01 or later')
    add('ANT.sum_2026', 'amount', f'{s26:.2f}', cents(s26), 'those lines summed', G, 'sum of usd over them')
    a25 = [g for g in ant if g['date'] >= '2025-01-01']
    add('ANT.n_2025', 'number', str(len(a25)), str(len(a25)), 'of those, lines dated Jan. 1, 2025 or later', G, 'date 2025-01-01 or later')
    first, last = min(g['date'] for g in ant), max(g['date'] for g in ant)
    add('ANT.first', 'date', first, long_day(first), 'the first date of those lines', G, 'least date')
    add('ANT.last', 'date', last, long_day(last), 'the last date of those lines', G, 'greatest date')
    ns = sum((Decimal(g['usd']) for g in nv), Decimal(0))
    nlast = max(g['date'] for g in nv)
    add('NV.last', 'date', nlast, long_day(nlast), "the last date of the lines of Nvidia's employees dated Jan. 1, 2025 or later", G, 'greatest date')
    add('NV.n', 'number', str(len(nv)), str(len(nv)), "lines of gifts from Nvidia's employees dated Jan. 1, 2025 or later", G,
        'count of lines with company = nvidia')
    add('NV.sum', 'amount', f'{ns:.2f}', cents(ns), 'those lines summed', G, 'sum of usd over lines with company = nvidia')
    nall = sum((Decimal(g['dollars']) for g in nvl), Decimal(0))
    add('NV.n_all', 'number', str(len(nvl)), str(len(nvl)), "lines of gifts from Nvidia's employees in every year the study holds",
        'record/nvidia_employee_lines.tsv', 'count of lines')
    add('NV.sum_all', 'amount', f'{nall:.2f}', cents(nall), 'those lines summed', 'record/nvidia_employee_lines.tsv', 'sum of dollars')
    for k, kind in (('CAMP', 'campaign committee'), ('JFC', 'joint fundraising committee')):
        ks = [g for g in ant if g['kind'] == kind]
        s = sum((Decimal(g['usd']) for g in ks), Decimal(0))
        add(f'{k}.n', 'number', str(len(ks)), str(len(ks)), f"lines of Anthropic's employees with kind {kind}", G, f'kind = {kind}')
        add(f'{k}.sum', 'amount', f'{s:.2f}', cents(s), 'those lines summed', G, 'sum of usd')
        add(f'{k}.first', 'date', min(g['date'] for g in ks), long_day(min(g['date'] for g in ks)), 'their first date', G, 'least date')
        add(f'{k}.last', 'date', max(g['date'] for g in ks), long_day(max(g['date'] for g in ks)), 'their last date', G, 'greatest date')
        add(f'{k}.committee', 'text', ks[0]['filing_committee_id'], ks[0]['committee'], 'the committee of those lines', G, 'committee; filing_committee_id')
        if k == 'JFC':
            givers = {g['name_as_filed'] for g in ks}
            add('JFC.givers', 'number', str(len(givers)), str(len(givers)), 'givers of those lines (distinct name_as_filed)', G, 'distinct name_as_filed')
        if k == 'CAMP':
            each = sorted({g['usd'] for g in ks})
            add('CAMP.each', 'amount', each[0] if len(each) == 1 else '', cents(each[0]) if len(each) == 1 else '',
                'the amount of each of those lines, where they are all one amount', G, 'distinct usd')
    J = 'record/jfc_shares/shares_cotton.tsv'
    own = Decimal(0)
    for cid in sorted({s['receiving_committee_id'] for s in shares}):
        ss = [s for s in shares if s['receiving_committee_id'] == cid]
        v = sum((Decimal(s['share_usd']) for s in ss), Decimal(0))
        own += v
        add(f'SH.{cid}.n', 'number', str(len(ss)), str(len(ss)), f"memo receipts of {ss[0]['receiving_committee']}", J, f'receiving_committee_id = {cid}')
        add(f'SH.{cid}.sum', 'amount', f'{v:.2f}', cents(v), 'their shares summed', J, 'sum of share_usd')
    jfc_total = sum((Decimal(g['usd']) for g in ant if g['kind'] == 'joint fundraising committee'), Decimal(0))
    add('SH.own', 'amount', f'{own:.2f}', cents(own), "the shares his own committees report, summed", J, 'sum of share_usd')
    add('SH.not', 'amount', f'{jfc_total - own:.2f}', cents(jfc_total - own), "the gifts to the joint fundraising committee less those shares",
        f'{G}; {J}', 'JFC.sum - SH.own')
    T = 'record/seats.tsv'
    slin = [s for s in seats if s['committee_code'] == 'SLIN' and s['seat_kind'] == 'voting member']
    withg = [s for s in slin if Decimal(totals[s['study_bioguide']]['anthropic_employee_all']) > 0]
    add('INTEL.n', 'number', str(len(slin)), str(len(slin)), "voting members of the Select Committee on Intelligence on the Senate's page", T,
        'committee_code = SLIN and seat_kind = voting member')
    add('INTEL.with', 'number', str(len(withg)), str(len(withg)), "of those, members whose anthropic_employee_all is above 0",
        f'{T}; record/member_totals_rows.tsv', 'anthropic_employee_all > 0')
    exo = [s for s in seats if s['committee_code'] == 'SLIN' and s['seat_kind'] == 'ex officio']
    add('INTEL.exo', 'number', str(len(exo)), str(len(exo)), 'ex officio members of the committee on the page, counted apart', T,
        'committee_code = SLIN and seat_kind = ex officio')
    add('INTEL.read', 'date', slin[0]['read_utc'], slin[0]['read_utc'], "when the Senate's page of the committee was read", T, 'read_utc')
    allseats = sum((Decimal(totals[s['study_bioguide']]['anthropic_employee_all']) for s in seats if s['committee_code'] == 'SLIN'), Decimal(0))
    add('INTEL.sum_all_seats', 'amount', f'{allseats:.2f}', cents(allseats),
        "the members of the Select Committee on Intelligence on the Senate's page, its ex officio members included: anthropic_employee_all summed",
        f'{T}; record/member_totals_rows.tsv', 'sum of anthropic_employee_all over the rows with committee_code = SLIN')
    place = 1 + sum(1 for r in gbc if Decimal(r['dollars']) > allseats)
    add('INTEL.place_all_seats', 'number', str(place), {1: 'first', 2: 'second', 3: 'third'}.get(place, str(place)),
        'the place that sum would take among the full committees of record/gifts_by_committee.tsv by dollars', f'{T}; record/gifts_by_committee.tsv',
        '1 + count of rows with dollars above the sum')
    ssas = next(s for s in seats if s['committee_code'] == 'SSAS')
    add('COT.ssas', 'text', ssas['seat_kind'], ssas['committee_name_as_printed'], 'his seat on the Committee on Armed Services', T, f"seat_kind={ssas['seat_kind']}")
    C = 'record/gifts_by_committee.tsv'
    ranked = sorted(gbc, key=lambda r: Decimal(r['dollars']), reverse=True)
    add('CMTE.n', 'number', str(len(gbc)), str(len(gbc)), 'full committees in the table', C, 'count of rows')
    for i, code in ((1, 'SSAS'), (2, 'SSAP')):
        r = ranked[i - 1]
        add(f'CMTE.{i}', 'amount', r['dollars'], cents(r['dollars']), f"place {i} by dollars: {r['committee_as_printed']} ({r['chamber']}, {r['code']})",
            C, f"code={r['code']}; dollars={r['dollars']}")
    for k, t, col, what in (('PAC', pac, 'amount', "lines of the gifts of Anthropic's PAC to him"),
                            ('ALOB', alob, 'amount_usd', "lines of the gifts to him of lobbyists named on Anthropic's filings"),
                            ('NLOB', [r for r in nlob if r['date'] >= '2025-01-01'], 'dollars',
                             "lines of the gifts to him of lobbyists named on Nvidia's filings, dated Jan. 1, 2025 or later")):
        s = sum((Decimal(r[col]) for r in t), Decimal(0))
        src = 'record/' + {'PAC': 'anthropac_gifts', 'ALOB': 'anthropic_lobbyist_gifts', 'NLOB': 'nvidia_lobbyist_gifts'}[k] + '.tsv'
        add(f'{k}.n', 'number', str(len(t)), str(len(t)), what, src, 'count of lines')
        add(f'{k}.sum', 'amount', f'{s:.2f}', cents(s), 'those lines summed', src, f'sum of {col}')
    V = 'record/reference_committee_coverage.tsv'
    through = sorted({r['coverage_through'] for r in cov})
    add('COV.through', 'date', through[-1] if len(through) == 1 else '', through[-1] if len(through) == 1 else '',
        "the last day of the reports covered, the same for each of his committees", V, 'coverage_through')
    for r in cov:
        add(f"COV.{r['committee_id']}", 'text', r['kind'], f"{r['name']} ({r['committee_id']})", f"the kind of {r['name']} as that table lists it", V,
            f"committee_id={r['committee_id']}; kind={r['kind']}")
    W = 'record/windows_all_employees.tsv'
    wt = sorted({r['on_file_through'] for r in win})
    add('WIN.through', 'date', wt[-1] if len(wt) == 1 else '', long_day(wt[-1]) if len(wt) == 1 else '',
        "the day through which the second count holds filings on file, the same in each of its rows of employees", W, 'on_file_through')
    for f in fixed:
        add(f['id'], f['kind'], f['value'], f['printed'], f['what'], f['source'], f['source_words'])
        if f['id'] == 'TV.of':
            add('TV.of.label', 'text', f['value'], f['value'].upper(), 'the same name in capitals, as the label under his name draws it',
                'record/fixed_rows.tsv TV.of', 'TV.of in capitals')
    ids = [r[0] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit('make_record: an id stands twice')
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words'])
    w.writerows(rows)
    with open(a.out, 'x', encoding='utf-8', newline='') as f:
        f.write(buf.getvalue())
    print(f"make_record: record.tsv {len(rows)} rows; Anthropic employees {cents(tot)} in {len(ant)} lines; Nvidia employees since 2025 "
          f"{cents(ns)} in {len(nv)} lines; shares reported {cents(own)}; not in his own committees' filings {cents(jfc_total - own)}")


if __name__ == '__main__':
    main()
