"""Makes every table and every number behind the seven cards from the repository's own tables and this folder's own input tables.
Repository tables read (paths from the repository root): data/members/members.tsv, data/controls/controls_by_member.tsv, data/money/anthropac_gifts.tsv
(read as it stands, frozen), data/money/frozen_employee_gifts.tsv, data/money/anthropic_lobbyist_gifts.tsv, data/controls/employee_lines/part-*.tsv,
figures/SD6-same-day-employer-bars/record/lines_went.tsv and lines_came.tsv, figures/C1-cotton-three-listed-bills/record/bills_named_34.tsv.
This folder's own input tables: record/pac_report_2055736_lines.tsv (the nine payment lines of FEC-2055736), record/refunds_in_the_denominator.tsv,
record/cosponsors_of_the_named_bills.tsv (the cosponsor rows of the 34 named bills), record/blind_count_givers.tsv and record/name_spellings_joined.tsv.
A void undoes the payment its own purpose line names (by its date, to the same committee, of the same amount); where the line names none, as with every
refund, it undoes the latest earlier payment of the same amount to the same committee.
Writes into a new folder: record/members.tsv (the 533 members), record/pac_lines.tsv, record/strata.tsv, record/who_gave_first.tsv,
record/dollars_in_the_table.tsv, record/employers.tsv, record/markers.tsv, record/givers.tsv, record.tsv (every number, with its card and how it is made)
and elements.tsv (every text and mark of the seven cards, with what it rests on).
Standard library only. Usage: python3 -I -B build/make_record.py --out <new folder> [--repo <root of the repository; default ../..>]
Refuses a folder that exists; removes nothing."""
import argparse
import datetime as dt
import glob
import re
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
START, PAC_FIRST_EXPECTED = '2025-01-01', '2026-06-29'
OMNIBUS = {'H.R. 1', 'H.R. 8800', 'S. 1071', 'S. 2296', 'S. 4784'}
EMPLOYER = {'anthropic': 'Anthropic', 'microsoft': 'Microsoft', 'openai': 'OpenAI', 'google': 'Google', 'apple': 'Apple', 'comcast': 'Comcast', 'amazon': 'Amazon',
            'goldman_sachs': 'Goldman Sachs', 'meta': 'Meta', 'att': 'AT&T', 'qualcomm': 'Qualcomm', 'jpmorgan_chase': 'JPMorgan Chase', 'boeing': 'Boeing', 'pfizer': 'Pfizer',
            'lockheed_martin': 'Lockheed Martin', 'walmart': 'Walmart', 'nvidia': 'Nvidia', 'broadcom': 'Broadcom', 'micron': 'Micron', 'intel': 'Intel', 'amd': 'AMD'}
SCOPE = 'Personal gifts since Jan. 1, 2025, Nov. 26 table. AnthroPAC through Nov. 23, 2026, net of voids and refunds.'
TIED = 'Committees tied to a member: campaigns, leadership PACs, joint fundraisers.'
SRC = 'Source: FEC.'


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def write(p, head, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    out = ['\t'.join(head)] + ['\t'.join(str(r[h]) for h in head) if isinstance(r, dict) else '\t'.join(str(x) for x in r) for r in rows]
    p.write_text('\n'.join(out) + '\n', encoding='utf-8')


def usd(x):
    return f'{x:.2f}'


def half_up(fr):
    """a Fraction rounded to the nearest whole number, halves up"""
    return int((fr * 2 + 1) // 2)


def pct(a, b):
    return half_up(Fraction(100 * a, b))


def p2(a, b):
    return f'{float(Fraction(100 * a, b)):.2f}'


def display(name):
    """a member's name as it reads: the csv quotation of members.tsv undone"""
    if len(name) > 1 and name[0] == name[-1] == '"':
        return name[1:-1].replace('""', '"')
    return name


def nice(d):
    m = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(d[5:7]) - 1]
    return f'{m} {int(d[8:])}, {d[:4]}'


def named_date(purpose):
    """the date a void's purpose line names, as yyyy-mm-dd, or None"""
    m = re.search(r'\b(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b', purpose)
    if not m:
        return None
    y = m.group(3) if len(m.group(3)) == 4 else '20' + m.group(3)
    return f'{y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}'


def undo(xs):
    """marks each PAC line of one member: stands, undone by a later line, or undoes an earlier payment"""
    good = sorted([x for x in xs if x['usd'] > 0], key=lambda x: (x['date'], x['transaction']))
    for x in xs:
        x['what_became_of_it'] = 'stands'
    for v in sorted([x for x in xs if x['usd'] < 0], key=lambda x: (x['date'], x['transaction'])):
        same = [p for p in good if p['committee_id'] == v['committee_id'] and p['usd'] == -v['usd'] and p['date'] <= v['date']]
        nd = named_date(v['purpose']) if v['kind'] == 'void' else None
        if nd:
            c = [p for p in same if p['date'] == nd]
            assert len(c) == 1, ('the void names a payment not found once', v)
            hit, how = c[0], f'names the payment of {nd}'
        else:
            assert same, v
            hit, how = same[-1], 'names no payment: the latest earlier payment of the same amount'
        hit['what_became_of_it'] = f"undone by the line of {v['date']} ({v['filing']}, line {v['line']})"
        v['what_became_of_it'] = f'undoes an earlier payment; {how}'
        good.remove(hit)


def count(repo):
    M = {m['member_key']: m for m in tsv(repo / 'data' / 'members' / 'members.tsv')}
    keys = sorted(M)
    assert len(keys) == 533, len(keys)
    ctl = {r['member_key']: r for r in tsv(repo / 'data' / 'controls' / 'controls_by_member.tsv')}
    # ---- AnthroPAC, net of voids and refunds: the frozen table and the nine lines of FEC-2055736
    lines = []
    for src, rows in (('data/money/anthropac_gifts.tsv', tsv(repo / 'data' / 'money' / 'anthropac_gifts.tsv')),
                      ('record/pac_report_2055736_lines.tsv', tsv(E / 'record' / 'pac_report_2055736_lines.tsv'))):
        for r in rows:
            lines.append(dict(member_key=r['member_key'], date=r['date'], usd=float(r['amount']), kind=r['kind'], committee_id=r['recipient_id'], committee=r['recipient'],
                              purpose=r['purpose'], filing=f"FEC-{r['file']}", line=r['line_no'] or '-', transaction=r['tran'], table=src))
    assert sum(1 for x in lines if x['table'].startswith('record/')) == 9
    by = defaultdict(list)
    for x in lines:
        by[x['member_key']].append(x)
    for xs in by.values():
        undo(xs)
    net = {k: round(sum(x['usd'] for x in xs), 2) for k, xs in by.items()}
    pick = {k for k in net if net[k] > 0}
    first_pac = {k: sorted([x for x in by[k] if x['what_became_of_it'] == 'stands' and x['usd'] > 0],
                           key=lambda x: (x['date'], x['filing'], int(x['line']) if x['line'] != '-' else 0))[0] for k in pick}
    # ---- personal gifts of people who listed Anthropic as employer, dated 2025 on, frozen Nov. 26, 2026
    alias = {r['as_written']: r['joined_as'] for r in tsv(E / 'record' / 'name_spellings_joined.tsv')}
    gifts = defaultdict(list)
    for r in tsv(repo / 'data' / 'money' / 'frozen_employee_gifts.tsv'):
        if r['date'] >= START:
            assert r['member_key'] in M
            gifts[r['member_key']].append(r)
    for g in gifts.values():
        for r in g:
            u = r['pack_public_url']
            on_file = u.split('/dcdev/')[1].split('/')[1].split('.fec')[0] if '/dcdev/' in u else ''
            tran = r['filing_tran'] or r['donor_filing_tran'] or r['pack_transaction_id']
            r['where_filing'] = r['filing_file'] or r['donor_filing_file'] or on_file or (f"page image {u.split('?')[1]}" if 'fecimg' in u else '-')
            r['where_line'] = r['filing_line_no'] or r['donor_filing_line_no'] or (f'transaction {tran}' if tran else '-')
            r['giver'] = alias.get(r['name_on_cards'], r['name_on_cards'])
    first_gift = {k: min(g, key=lambda r: (r['date'], r['where_filing'].zfill(9), r['where_line'].zfill(12), r['seq'].zfill(6))) for k, g in gifts.items()}
    total = {k: round(sum(float(r['usd']) for r in g), 2) for k, g in gifts.items()}
    assert all(v > 0 for v in total.values())
    # ---- strata for the expected count of LIMITS: chamber x party side x fifth of itemized fundraising since 2025, less Anthropic personal gifts
    side = {k: 'R' if M[k]['party'] == 'R' else 'D' for k in keys}
    fund = {k: max(0.0, float(ctl[k]['fundraising_itemised_since_2025']) - float(ctl[k]['anthropic_dollars_since_2025'])) for k in keys}
    stratum = {}
    for c in ('House R', 'House D', 'Senate R', 'Senate D'):
        ks = sorted([k for k in keys if f"{M[k]['chamber']} {side[k]}" == c], key=lambda k: (fund[k], k))
        for i, k in enumerate(ks):
            stratum[k] = f'{c}, fifth {i * 5 // len(ks) + 1}'
    # ---- card 2: dollars since 2025 from people who listed each of 21 employers, by member, from the corrected lines
    key = lambda r: tuple(r[c] for c in ('company', 'channel', 'member_key', 'date', 'dollars', 'giver_id', 'recipient', 'filing', 'line', 'transaction'))  # noqa: E731
    sd = repo / 'figures' / 'SD6-same-day-employer-bars' / 'record'
    went = Counter(key(r) for r in tsv(sd / 'lines_went.tsv'))
    L = []
    for p in sorted(glob.glob(str(repo / 'data' / 'controls' / 'employee_lines' / 'part-*.tsv'))):
        for r in tsv(p):
            if went[key(r)] > 0:
                went[key(r)] -= 1
            else:
                L.append(r)
    assert sum(went.values()) == 0
    L += tsv(sd / 'lines_came.tsv')
    emp_usd = defaultdict(lambda: defaultdict(Fraction))
    for r in L:
        if r['channel'] == 'employees' and r['date'] >= START and r['member_key'] in M:
            emp_usd[r['company']][r['member_key']] += Fraction(r['dollars'])
    assert set(emp_usd) == set(EMPLOYER), sorted(emp_usd)
    # ---- card 5: lobbyist gifts and named bills
    lob = defaultdict(Fraction)
    for r in tsv(repo / 'data' / 'money' / 'anthropic_lobbyist_gifts.tsv'):
        if r['date'] >= START and r['member_key'] in M:
            lob[r['member_key']] += Fraction(r['amount_usd'])
    lobby = {k for k, v in lob.items() if v > 0}
    bio = {m['bioguide']: k for k, m in M.items()}
    bills = tsv(repo / 'figures' / 'C1-cotton-three-listed-bills' / 'record' / 'bills_named_34.tsv')
    assert len(bills) == 34
    named = {k for k in keys if False}
    tie_bill = defaultdict(list)
    for b in bills:
        if b['sponsor_bioguide'] in bio:
            tie_bill[bio[b['sponsor_bioguide']]].append(f"sponsor {b['bill']}")
    want = {(('hr' if b['bill'].startswith('H.R.') else 's'), b['bill'].rsplit(' ', 1)[1]): b['bill'] for b in bills if b['bill'] not in OMNIBUS}
    for r in tsv(E / 'record' / 'cosponsors_of_the_named_bills.tsv'):
        b = (r['bill_type'], r['bill_number'])
        if b in want and r['cosponsor_bioguide_id'] in bio and r['is_withdrawn'] != 'True':
            tie_bill[bio[r['cosponsor_bioguide_id']]].append(f'cosponsor {want[b]}')
    named = set(tie_bill)
    return dict(M=M, keys=keys, lines=lines, net=net, pick=pick, first_pac=first_pac, gifts=gifts, first_gift=first_gift, total=total, fund=fund, stratum=stratum,
                emp_usd=emp_usd, lobby=lobby, named=named, bill_of=tie_bill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--repo', default=str(E.parent.parent))
    a = ap.parse_args()
    out, repo = Path(a.out), Path(a.repo)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    C = count(repo)
    M, keys, net, pick, first_pac, gifts, first_gift, total = C['M'], C['keys'], C['net'], C['pick'], C['first_pac'], C['gifts'], C['first_gift'], C['total']
    has = set(gifts)
    others = set(keys) - pick
    d1 = min(first_pac[k]['date'] for k in pick)
    assert d1 == PAC_FIRST_EXPECTED
    before = {k for k in has if first_gift[k]['date'] < d1}
    nmark = {k: (k in pick) + (k in C['lobby']) + (k in C['named']) for k in keys}
    # ---- members
    rows, both = [], []
    for k in keys:
        fp, fg = first_pac.get(k), first_gift.get(k)
        if fp and fg:
            days = (dt.date.fromisoformat(fp['date']) - dt.date.fromisoformat(fg['date'])).days
            who = 'personal donors first' if days > 0 else ('AnthroPAC first' if days < 0 else 'same day')
            both.append((k, fg, fp, days, who))
        else:
            days, who = '-', '-'
        rows.append(dict(member_key=k, name=M[k]['name'], chamber=M[k]['chamber'], party=M[k]['party'],
                         anthropac='yes' if k in pick else 'no', anthropac_net_usd=usd(net[k]) if k in net else '-',
                         anthropac_first_standing_date=fp['date'] if fp else '-', anthropac_first_standing_filing=fp['filing'] if fp else '-',
                         anthropac_first_standing_line=fp['line'] if fp else '-', anthropac_first_standing_committee=fp['committee'] if fp else '-',
                         personal='yes' if k in has else 'no', personal_gifts_since_2025=len(gifts.get(k, [])), personal_usd_since_2025=usd(total[k]) if k in total else '0.00',
                         first_personal_date=fg['date'] if fg else '-', first_personal_filing=(f"FEC-{fg['where_filing']}" if fg['where_filing'][0].isdigit() else fg['where_filing']) if fg else '-',
                         first_personal_line=fg['where_line'] if fg else '-', first_personal_committee=fg['committee'] if fg else '-',
                         personal_before_2026_06_29='yes' if k in before else 'no', who_gave_first=who, days_personal_before_anthropac=days,
                         marker_lobbyist_gift='yes' if k in C['lobby'] else 'no', marker_named_bill='; '.join(C['bill_of'][k]) if k in C['named'] else 'no', markers=nmark[k],
                         fundraising_less_anthropic_usd=usd(C['fund'][k]), stratum=C['stratum'][k]))
    write(out / 'record' / 'members.tsv', list(rows[0]), rows)
    write(out / 'record' / 'pac_lines.tsv', ['member_key', 'date', 'usd', 'kind', 'committee_id', 'committee', 'purpose', 'filing', 'line', 'transaction', 'what_became_of_it', 'table'],
          [dict(x, usd=usd(x['usd'])) for x in sorted(C['lines'], key=lambda x: (x['member_key'], x['date'], x['transaction']))])
    # card 3 order: personal donors first by first personal gift, then the AnthroPAC-first rows the same way
    both.sort(key=lambda b: (b[4] != 'personal donors first', b[1]['date'], b[2]['date'], b[0]))
    write(out / 'record' / 'who_gave_first.tsv', ['row', 'member_key', 'name', 'first_personal_date', 'first_personal_filing', 'first_personal_line',
                                                  'first_anthropac_date', 'first_anthropac_filing', 'first_anthropac_line', 'days_personal_before_anthropac', 'who_gave_first'],
          [(i, k, M[k]['name'], fg['date'], f"FEC-{fg['where_filing']}" if fg['where_filing'][0].isdigit() else fg['where_filing'], fg['where_line'],
            fp['date'], fp['filing'], fp['line'], d, w) for i, (k, fg, fp, d, w) in enumerate(both, 1)])
    # expected count for LIMITS
    st = defaultdict(list)
    for k in keys:
        st[C['stratum'][k]].append(k)
    srows, exp = [], 0.0
    for s in sorted(st, key=lambda s: (s.split(',')[0], int(s[-1]))):
        ks = st[s]
        N, n, K, x = len(ks), sum(k in pick for k in ks), sum(k in has for k in ks), sum(k in pick and k in has for k in ks)
        exp += n * K / N
        srows.append((s, N, n, K, x, f'{n * K / N:.4f}'))
    write(out / 'record' / 'strata.tsv', ['stratum', 'members', 'anthropac_members', 'members_with_personal_gifts', 'anthropac_members_with_personal_gifts', 'expected_n_times_K_over_N'], srows)
    # card 4: the dated dollar total
    ref = tsv(E / 'record' / 'refunds_in_the_denominator.tsv')
    cents = {k: round(total[k] * 100) for k in total}
    all_c, pick_c = sum(cents.values()), sum(cents[k] for k in pick if k in cents)
    write(out / 'record' / 'dollars_in_the_table.tsv', ['who', 'members', 'usd_in_the_nov26_table'],
          [('all members with such gifts', len(total), usd(all_c / 100)), ('the members AnthroPAC gave to', len(pick & has), usd(pick_c / 100)),
           ('the other members', len(has - pick), usd((all_c - pick_c) / 100))])
    for r in ref:
        assert r['member_key'] not in pick and total[r['member_key']] > float(r['usd']), r
    # card 2: employers
    erows = []
    for c, mus in C['emp_usd'].items():
        A = {k for k, v in mus.items() if v >= 1000}
        a87, a446 = len(A & pick), len(A & others)
        gap = Fraction(100 * a87, len(pick)) - Fraction(100 * a446, len(others))
        erows.append((c, EMPLOYER[c], a87, len(pick), p2(a87, len(pick)), a446, len(others), p2(a446, len(others)), f'{float(gap):.2f}', half_up(gap), gap))
    erows.sort(key=lambda r: (-r[-1], r[0]))
    write(out / 'record' / 'employers.tsv', ['employer', 'as_drawn', 'of_87', 'n_87', 'pct_87', 'of_446', 'n_446', 'pct_446', 'gap_points', 'gap_points_rounded'], [r[:-1] for r in erows])
    # card 5: the three markers
    trows = []
    for q in range(4):
        g = [k for k in keys if nmark[k] == q]
        trows.append((q, len(g), sum(k in has for k in g), p2(sum(k in has for k in g), len(g)), pct(sum(k in has for k in g), len(g))))
    write(out / 'record' / 'markers.tsv', ['markers', 'members', 'with_personal_gifts', 'pct', 'pct_rounded'], trows)
    # card 6: givers, by the name rules of the blind count
    funds = {r['giver']: r['funds_pac'] == '1' for r in tsv(E / 'record' / 'blind_count_givers.tsv')}
    gu = defaultdict(int)
    for g in gifts.values():
        for r in g:
            gu[r['giver']] += round(float(r['usd']) * 100)
    assert set(gu) == set(funds), sorted(set(gu) ^ set(funds))
    grows = sorted(((g, 'yes' if funds[g] else 'no', usd(c / 100)) for g, c in gu.items()), key=lambda r: (r[1] != 'yes', -float(r[2]), r[0]))
    write(out / 'record' / 'givers.tsv', ['giver', 'gave_to_anthropac', 'personal_usd_to_members_since_2025'], grows)
    fund_c = sum(c for g, c in gu.items() if funds[g])
    assert sum(gu.values()) == all_c
    # ---- counts
    P, O = len(pick), len(others)
    nA, nB = len(pick & has), len(has - pick)
    gaps = [d for _, _, _, d, _ in both]
    n1, n2, n0 = sum(d > 0 for d in gaps), sum(d < 0 for d in gaps), sum(d == 0 for d in gaps)
    T = {r[0]: r for r in trows}
    emp = {r[0]: r for r in erows}
    nF = sum(funds.values())
    V = [('N', 'all', 'members in the study', 533, 'rows of record/members.tsv'),
         ('P', 'all', 'members AnthroPAC gave to, net of voids and refunds', P, 'anthropac = yes: net of the member\'s lines in record/pac_lines.tsv above $0'),
         ('P.usd', 'LIMITS', 'AnthroPAC dollars to those members, net', usd(sum(net[k] for k in pick)), 'sum of anthropac_net_usd where anthropac = yes'),
         ('O', 'all', 'the other members', O, 'anthropac = no'),
         ('A', '1', 'AnthroPAC members with personal gifts', nA, 'anthropac = yes and personal = yes'),
         ('A.pct', '1', 'the same, percent', pct(nA, P), 'A / P, rounded half up'),
         ('B', '1', 'other members with personal gifts', nB, 'anthropac = no and personal = yes'),
         ('B.pct', '1', 'the same, percent', pct(nB, O), 'B / O, rounded half up'),
         ('X', 'LIMITS', 'expected among members alike', f'{exp:.1f}', 'record/strata.tsv: sum of n x K / N over 20 strata'),
         ('EN', '2', 'employers compared', len(erows), 'rows of record/employers.tsv'),
         ('E1', '2', 'Anthropic: members AnthroPAC gave to with $1,000 or more in all from people who listed Anthropic as employer', emp['anthropic'][2], 'record/employers.tsv'),
         ('E1.pct', '2', 'the same, percent', half_up(Fraction(100 * emp['anthropic'][2], P)), 'record/employers.tsv'),
         ('E2', '2', 'Anthropic: the other members with $1,000 or more in all', emp['anthropic'][5], 'record/employers.tsv'),
         ('E2.pct', '2', 'the same, percent', half_up(Fraction(100 * emp['anthropic'][5], O)), 'record/employers.tsv'),
         ('EG', '2', 'Anthropic: the gap, in points', emp['anthropic'][9], 'record/employers.tsv'),
         ('EG.next', '2', 'the next largest gap, in points, and its employer', f"{erows[1][9]} {erows[1][1]}", 'record/employers.tsv'),
         ('F1', '3', 'personal donors first', n1, 'record/who_gave_first.tsv'),
         ('F2', '3', 'AnthroPAC first', n2, 'record/who_gave_first.tsv'),
         ('F0', '3', 'same day', n0, 'record/who_gave_first.tsv'),
         ('MED', '3', 'median days, first personal gift before first AnthroPAC payment that stood, all with both', f'{statistics.median(gaps):g}', 'median of days_personal_before_anthropac'),
         ('D1', '3', "AnthroPAC's first payment", d1, 'earliest anthropac_first_standing_date'),
         ('RISCH', '3', "James E. Risch: AnthroPAC's first payment that stood", f"{first_pac['risch']['date']} {first_pac['risch']['filing']} line {first_pac['risch']['line']}", 'record/pac_lines.tsv'),
         ('P.pct', '4', 'the members AnthroPAC gave to as a share of the 533, percent', pct(P, 533), 'P / N, rounded half up'),
         ('G.all', '4', 'personal gift dollars since 2025 in the Nov. 26 table', usd(all_c / 100), 'record/dollars_in_the_table.tsv'),
         ('G.pick', '4', 'the same, at the members AnthroPAC gave to', usd(pick_c / 100), 'record/dollars_in_the_table.tsv'),
         ('G.pick.r', '4', 'the same, to the dollar', f'{round(pick_c / 100):,}', 'G.pick rounded'),
         ('G.all.r', '4', 'all, to the dollar', f'{round(all_c / 100):,}', 'G.all rounded'),
         ('G.pct', '4', 'the share of the dollars at those members, percent', pct(pick_c, all_c), 'G.pick / G.all, rounded half up'),
         ('REF', 'LIMITS', 'refunds held in G.all', f"{len(ref)}: {usd(sum(float(r['usd']) for r in ref))}", 'record/refunds_in_the_denominator.tsv'),
         *[(f'T{q}', '5', f'members with {q} of the three markers', T[q][1], 'record/markers.tsv') for q in range(4)],
         *[(f'T{q}.has', '5', f'members with {q} of the three markers and personal gifts', T[q][2], 'record/markers.tsv') for q in range(4)],
         *[(f'T{q}.pct', '5', f'the same, percent', T[q][4], 'record/markers.tsv') for q in range(4)],
         ('T.lobby', '5', 'members with a gift from a lobbyist named for Anthropic, Jan. 1, 2025 through June 2026', len(C['lobby']), 'marker_lobbyist_gift = yes'),
         ('T.bill', '5', 'members who sponsored a named bill or cosponsored a named bill other than the five omnibus bills', len(C['named']), 'marker_named_bill not no'),
         ('GV', '6', 'people who listed Anthropic as employer and gave to members since 2025, by the name rules of the blind count', len(gu), 'record/givers.tsv'),
         ('GV.f', '6', "of the donors, names on AnthroPAC's donor list", nF, 'record/givers.tsv gave_to_anthropac = yes'),
         ('GV.o', '6', 'the other givers', len(gu) - nF, 'record/givers.tsv gave_to_anthropac = no'),
         ('GV.usd', '6', 'personal dollars to members from those who also gave to AnthroPAC', usd(fund_c / 100), 'record/givers.tsv'),
         ('GV.usd.r', '6', 'the same, to the dollar', f'{round(fund_c / 100):,}', 'GV.usd rounded'),
         ('GV.pct', '6', 'the share of all such dollars, percent', pct(fund_c, all_c), 'GV.usd / G.all, rounded half up'),
         ('W', '7', 'members with a personal gift dated before June 29, 2026', len(before), 'personal_before_2026_06_29 = yes'),
         ('W.p', '7', 'of those members, AnthroPAC recipients', len(before & pick), 'and anthropac = yes'),
         ('W.pct', '7', 'the same, percent', pct(len(before & pick), len(before)), 'rounded half up'),
         ('WO', '7', 'the other members', 533 - len(before), 'personal_before_2026_06_29 = no'),
         ('WO.p', '7', 'of those members, AnthroPAC recipients', len(pick - before), 'and anthropac = yes'),
         ('WO.pct', '7', 'the same, percent', pct(len(pick - before), 533 - len(before)), 'rounded half up'),
         ('GIFTS', 'all', 'personal gift rows dated 2025 on', sum(len(g) for g in gifts.values()), 'personal_gifts_since_2025 summed')]
    write(out / 'record.tsv', ['id', 'card', 'what', 'value', 'how'], V)
    v = {r[0]: str(r[3]) for r in V}
    # ---- elements of the seven cards
    el = []

    def t(card, k, text, on):
        el.append((card, f'c{card}.{k}', 'text', text, '-', on))

    def mk(card, k, kind, value, on):
        el.append((card, f'c{card}.{k}', kind, '-', value, on))
    foot = f'{v["N"]} members serving Nov. 26, 2026. {SCOPE} {TIED} {SRC}'
    # card 1
    t(1, 'kicker', 'AnthroPAC and personal gifts', 'scope')
    t(1, 'title', f"{v['A.pct']}% of AnthroPAC recipients also had personal gifts, compared with {v['B.pct']}% of other members.", 'record.tsv A.pct, B.pct')
    t(1, 'a.label', f'{v["A"]} of the {v["P"]} AnthroPAC recipients', 'record.tsv A, P')
    t(1, 'a.pct', f'{v["A.pct"]}%', 'record.tsv A.pct')
    t(1, 'b.label', f'{v["B"]} of the other {v["O"]} members', 'record.tsv B, O')
    t(1, 'b.pct', f'{v["B.pct"]}%', 'record.tsv B.pct')
    t(1, 'counted', 'One square per member. Red: committees tied to the member got personal gifts from people who listed Anthropic as employer.', 'record/members.tsv personal')
    t(1, 'foot', foot, 'record.tsv N; scope')
    for blk, ks in (('A', pick), ('B', others)):
        red = sorted([k for k in ks if k in has], key=lambda k: (first_gift[k]['date'], k))
        grey = sorted([k for k in ks if k not in has])
        for i, k in enumerate(red + grey, 1):
            mk(1, f'{blk}.{i:03d}', 'square', 'red' if k in has else 'grey', f'record/members.tsv {k}')
    # card 2
    t(2, 'kicker', '21 employers compared', 'record/employers.tsv')
    t(2, 'title', f"Anthropic had the largest gap of {len(erows)} employers, at {erows[0][9]} percentage points.", 'record/employers.tsv gap_points')
    t(2, 'key.87', f'share of the {v["P"]} members AnthroPAC gave to', 'record.tsv P')
    t(2, 'key.446', f'share of the other {v["O"]}', 'record.tsv O')
    t(2, 'key.gap', 'gap', 'record/employers.tsv')
    for i, r in enumerate(erows, 1):
        c = r[0]
        t(2, f'r{i:02d}.name', r[1], f'record/employers.tsv {c}')
        t(2, f'r{i:02d}.gap', (f'+{r[9]}' if r[9] > 0 else f'{r[9]}') + (' points' if i == 1 else ''), f'record/employers.tsv {c} gap_points_rounded')
        mk(2, f'r{i:02d}.m446', 'dot', f"{'red' if c == 'anthropic' else 'grey'} {r[7]}", f'record/employers.tsv {c} pct_446')
        mk(2, f'r{i:02d}.m87', 'dot', f"{'red' if c == 'anthropic' else 'ink'} {r[4]}", f'record/employers.tsv {c} pct_87')
    for x in (0, 25, 50, 75, 100):
        t(2, f'axis.{x}', f'{x}%', 'axis')
    t(2, 'counted', 'Share of members whose committees got at least $1,000 in total from people listing the same employer.', 'record/employers.tsv')
    t(2, 'foot', f'{v["N"]} members serving Nov. 26, 2026. Matched filings since Jan. 1, 2025, archive through Dec. 3, 2026; coverage varies. AnthroPAC through Nov. 23, 2026, net of voids and refunds. {SRC}', 'scope')
    # card 3
    t(3, 'kicker', 'Who gave first', 'record/who_gave_first.tsv')
    t(3, 'title', f"Personal donors gave first for {v['F1']} of the {v['A']} members who had both.", 'record.tsv F1, F2')
    t(3, 'big', f'{v["F1"]} of {v["A"]}', 'record.tsv F1, A')
    t(3, 'big.label', f'{v["F2"]} PAC first. Median for all {v["A"]}: {v["MED"]} days', 'record.tsv F2, A, MED')
    t(3, 'pacfirst', f'AnthroPAC first ({v["F2"]})', 'record.tsv F2')
    for m in ('2025-01', '2026-01'):
        t(3, f'axis.{m}', m[:4], 'axis: Jan. 1 of the year')
    for i, (k, fg, fp, d, w) in enumerate(both, 1):
        t(3, f'r{i:02d}.name', display(M[k]['name']), f'record/who_gave_first.tsv row {i}')
        mk(3, f'r{i:02d}.dot', 'dot', f"red {fg['date']}", f'record/who_gave_first.tsv row {i} first_personal_date')
        mk(3, f'r{i:02d}.sq', 'dot', f"ink {fp['date']}", f'record/who_gave_first.tsv row {i} first_anthropac_date')
    t(3, 'counted', f"First gifts to linked committees. Red dots show people who listed Anthropic as employer. Black squares show each first PAC payment that stood.", 'record/who_gave_first.tsv; record.tsv D1')
    t(3, 'd1', nice(d1), 'record.tsv D1: the red line')
    t(3, 'foot', f'{v["N"]} members serving Nov. 26, 2026. {SCOPE} {SRC}', 'scope')
    # card 4
    t(4, 'kicker', 'A dated snapshot', 'record/dollars_in_the_table.tsv')
    t(4, 'title', f"AnthroPAC recipients were {v['P.pct']}% of members and accounted for {v['G.pct']}% of personal gift dollars in the Nov. 26 table.", 'record.tsv P.pct, G.pct')
    t(4, 'bar1.label', f'Members: {v["P"]} of {v["N"]}', 'record.tsv P, N')
    t(4, 'bar1.pct', f'{v["P.pct"]}%', 'record.tsv P.pct')
    t(4, 'bar2.label', f'Dollars: ${v["G.pick.r"]} of ${v["G.all.r"]}, before refund corrections', 'record.tsv G.pick, G.all')
    t(4, 'bar2.pct', f'{v["G.pct"]}%', 'record.tsv G.pct')
    mk(4, 'bar1', 'bar', f'red {p2(P, 533)}', 'record.tsv P, N')
    mk(4, 'bar2', 'bar', f'red {float(Fraction(100 * pick_c, all_c)):.2f}', 'record.tsv G.pick, G.all')
    t(4, 'counted', 'Red: AnthroPAC recipients. Dollars: personal gifts since Jan. 1, 2025 from people who listed Anthropic as employer to committees tied to members.', 'record/dollars_in_the_table.tsv')
    t(4, 'foot', f'{v["N"]} members serving Nov. 26, 2026. Dollars as recorded in the Nov. 26 table, four refunds not taken out. AnthroPAC through Nov. 23, 2026, net of voids and refunds. {SRC}', 'scope')
    # card 5
    t(5, 'kicker', 'Three markers', 'record/markers.tsv')
    t(5, 'title', f'Personal gifts went to {v["T0.pct"]}% of members with none of these three markers and {v["T3.pct"]}% with all three.', 'record/markers.tsv')
    names = ['None', 'One', 'Two', 'All three']
    for q in range(4):
        t(5, f'col{q}.name', names[q], 'record/markers.tsv')
        t(5, f'col{q}.pct', f'{v[f"T{q}.pct"]}%', f'record.tsv T{q}.pct')
        t(5, f'col{q}.n', f'{v[f"T{q}.has"]} of {v[f"T{q}"]}', f'record.tsv T{q}.has, T{q}')
        mk(5, f'col{q}.bar', 'bar', f"red {T[q][3]}", 'record/markers.tsv')
    t(5, 'markers', "The three markers: AnthroPAC support; a gift from a lobbyist named for Anthropic, through June 2026; sponsoring or cosponsoring a bill named in Anthropic's lobbying reports.", 'record/members.tsv markers')
    t(5, 'counted', 'Share of members whose committees got personal gifts from people who listed Anthropic as employer.', 'record/markers.tsv')
    t(5, 'foot', f'{v["N"]} members serving Nov. 26, 2026. {SCOPE} Lobbyist gifts Jan. 2025 through June 2026. Omnibus bills: sponsors only. Sources: FEC, LDA, Congress.gov.', 'scope')
    # card 6
    t(6, 'kicker', "AnthroPAC's donor list", 'record/givers.tsv')
    t(6, 'title', f"{v['GV.f']} personal donors matched names on AnthroPAC's donor list.", 'record.tsv GV.f, GV.pct')
    t(6, 'bar.label', f'Share of personal gift dollars, names matched: ${v["GV.usd.r"]} of ${v["G.all.r"]}, before refund corrections', 'record.tsv G.all')
    t(6, 'bar.pct', f'{v["GV.pct"]}%', 'record.tsv GV.pct')
    t(6, 'bar.rest', f'{100 - int(v["GV.pct"])}%', 'record.tsv GV.pct')
    mk(6, 'bar', 'bar', f'red {float(Fraction(fund_c, all_c) * 100):.2f}', 'record.tsv GV.usd, G.all')
    t(6, 'people.label', f'The {v["GV"]} personal donors, one square each', 'record.tsv GV')
    t(6, 'people.f', f'{v["GV.f"]} matched names on the list', 'record.tsv GV.f')
    t(6, 'people.o', f'{v["GV.o"]} did not', 'record.tsv GV.o')
    for i, r in enumerate(grows, 1):
        mk(6, f'{"F" if r[1] == "yes" else "O"}.{i:03d}', 'square', 'red' if r[1] == 'yes' else 'ink', f'record/givers.tsv row {i}')
    t(6, 'counted', 'Personal gifts from people who listed Anthropic as employer to committees tied to members. We matched names after grouping five pairs of name variants.', 'record/givers.tsv')
    t(6, 'foot', f'{v["N"]} members serving Nov. 26, 2026. {SCOPE} The donor list: AnthroPAC\'s own reports. {SRC}', 'scope')
    # card 7
    t(7, 'kicker', 'The other way round', 'record/members.tsv')
    t(7, 'title', f"AnthroPAC later backed {v['W.pct']}% of members with earlier personal gifts and {v['WO.pct']}% of those without.", 'record.tsv W.pct, WO.pct')
    t(7, 'a.label', f'{v["W.p"]} of the {v["W"]} members with earlier personal gifts', 'record.tsv W.p, W')
    t(7, 'a.pct', f'{v["W.pct"]}%', 'record.tsv W.pct')
    t(7, 'b.label', f'{v["WO.p"]} of the other {v["WO"]} members', 'record.tsv WO.p, WO')
    t(7, 'b.pct', f'{v["WO.pct"]}%', 'record.tsv WO.pct')
    t(7, 'counted', f"Red: AnthroPAC gave. Earlier: a gift from people who listed Anthropic as employer to committees tied to the member, Jan. 1, 2025 through June 28, 2026.", 'record.tsv D1')
    t(7, 'foot', f'{v["N"]} members serving Nov. 26, 2026. AnthroPAC\'s first payment: {nice(d1)}; through Nov. 23, 2026, net of voids and refunds. {TIED} {SRC}', 'scope')
    for blk, ks in (('A', before), ('B', set(keys) - before)):
        red = sorted([k for k in ks if k in pick], key=lambda k: (first_pac[k]['date'], k))
        grey = sorted([k for k in ks if k not in pick])
        for i, k in enumerate(red + grey, 1):
            mk(7, f'{blk}.{i:03d}', 'square', 'red' if k in pick else 'grey', f'record/members.tsv {k}')
    write(out / 'elements.tsv', ['card', 'element_id', 'kind', 'text', 'value', 'rests_on'], el)
    print(f'make_record: {len(rows)} members\ncard 1: {nA} of {P} and {nB} of {O}\ncard 2: Anthropic {emp["anthropic"][2]} and {emp["anthropic"][5]}, gap {emp["anthropic"][9]}\n'
          f'card 3: {n1} / {n2} / {n0}, median {statistics.median(gaps):g} days\ncard 4: {v["P.pct"]}% and {v["G.pct"]}%\ncard 5: '
          + ', '.join(f'{T[q][2]} of {T[q][1]}' for q in range(4)) + f'\ncard 6: {nF} of {len(gu)} donors, {v["GV.pct"]}%\ncard 7: {v["W.p"]} of {v["W"]} and {v["WO.p"]} of {v["WO"]}\n'
          f'expected {exp:.1f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
