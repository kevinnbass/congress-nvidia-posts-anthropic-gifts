"""Makes record.tsv and elements.tsv from the tables in record/.

record.tsv: every name, amount, count, date and quoted text the card and the texts use, each with its source. The copied rows
come from record/fixed_rows.tsv; the counted rows are counted here from the other tables of record/.
elements.tsv: every text the card draws, made from the frames of record/card.tsv.

Usage: python3 -I -B build/make_record.py [--folder <this folder>]
Writes only record.tsv and elements.tsv in the folder; refuses either if it exists; removes nothing.
"""
import argparse
import re
import sys
from pathlib import Path

ORDINAL = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven'}
MONTH = {'07': 'July', '09': 'Sept.', '10': 'Oct.'}


def read(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:]]


def usd(x, cents=True):
    x = float(x)
    if cents:
        return f'${x:,.2f}'
    return f'${int(x):,}'


def pct(a, b):
    return f'{100 * a / b:.1f}'


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTH[m]} {int(d)}, {y}'


def counted(rec, fixed):
    house = read(rec / 'house_members.tsv')
    ch = {r['channel']: r for r in read(rec / 'channels.tsv')}
    cham = read(rec / 'chambers.tsv')
    cmt = read(rec / 'house_committees.tsv')
    seats = read(rec / 'committee_seats.tsv')
    q3 = read(rec / 'lobbying_reports_2026_q3.tsv')
    out = []

    def add(i, kind, value, printed, what, source, words):
        out.append([i, kind, str(value), printed, what, source, words])

    T = 'record/house_members.tsv'
    hs = sorted(house, key=lambda r: -float(r['anthropic_employee_all']))
    ob = [r for r in house if r['member_key'] == 'obernolte'][0]
    rank = 1 + sum(1 for r in house if float(r['anthropic_employee_all']) > float(ob['anthropic_employee_all']))
    add('OB.all', 'amount', ob['anthropic_employee_all'], usd(ob['anthropic_employee_all'], False),
        'the sponsor\'s gifts from people who list Anthropic as their employer: the study\'s main count in every year it holds; drawn in whole dollars, cents left off',
        T, 'anthropic_employee_all=' + ob['anthropic_employee_all'])
    add('OB.since_2025', 'amount', ob['anthropic_employee_since_2025'], usd(ob['anthropic_employee_since_2025']),
        'the same, gifts dated Jan. 1, 2025 or later', T, 'anthropic_employee_since_2025=' + ob['anthropic_employee_since_2025'])
    add('OB.replay', 'amount', ob['anthropic_employee_replay_all'], usd(ob['anthropic_employee_replay_all']),
        'the study\'s second count, its matched filing replay (not drawn)', T, 'anthropic_employee_replay_all=' + ob['anthropic_employee_replay_all'])
    add('OB.rank', 'number', rank, str(rank), 'his place among the House members of the study\'s table by that amount (1 = largest)', T,
        'members with a larger anthropic_employee_all, plus one')
    add('OB.rank_words', 'text', rank, ORDINAL[rank], 'that place in words', T, 'OB.rank')
    for k, r in enumerate(hs[:5], 1):
        add(f'H5.{k}', 'amount', r['anthropic_employee_all'], f"{r['name']}: {usd(r['anthropic_employee_all'])}",
            f'the House member at place {k} by that amount', T, f"{r['member_key']} anthropic_employee_all={r['anthropic_employee_all']}")
    n = len(house)
    w = sum(1 for r in house if float(r['anthropic_employee_all']) > 0)
    w25 = sum(1 for r in house if float(r['anthropic_employee_since_2025']) > 0)
    add('H.n', 'number', n, str(n), 'House members in the study\'s table (its members of Nov. 26, 2026)', T, 'rows')
    add('H.with', 'number', w, str(w), 'of them, members with any gift from people who list Anthropic as their employer (anthropic_employee_all above 0)', T, 'rows with anthropic_employee_all > 0')
    add('H.pct', 'percent', pct(w, n), pct(w, n) + '%', 'that share', T, 'H.with / H.n')
    add('H.with_2025', 'number', w25, str(w25), 'members with any such gift dated Jan. 1, 2025 or later (not drawn: the card uses one basis)', T,
        'rows with anthropic_employee_since_2025 > 0')
    add('H.roster', 'date', '2026-11-26', 'Nov. 26, 2026', 'the day of the study\'s members table the House figures stand on', 'record/chambers.tsv',
        'the study\'s members of Nov. 26, 2026')
    pac, lob = ch['anthropic_pac'], ch['anthropic_lobbyist']
    C = 'record/channels.tsv'
    add('OB.pac', 'amount', pac['dollars'], usd(pac['dollars'], False), 'gifts of Anthropic\'s PAC to him, every year the study holds', C, 'anthropic_pac dollars=' + pac['dollars'])
    add('OB.pac_n', 'number', pac['gifts'], pac['gifts'], 'those gifts, counted', C, 'anthropic_pac gifts=' + pac['gifts'])
    add('OB.lob', 'amount', lob['dollars'], usd(lob['dollars'], False), 'gifts to him of lobbyists named on Anthropic\'s filings, every year the study holds', C,
        'anthropic_lobbyist dollars=' + lob['dollars'])
    add('OB.lob_n', 'number', lob['gifts'], lob['gifts'], 'those gifts, counted', C, 'anthropic_lobbyist gifts=' + lob['gifts'])
    add('OB.lob_own', 'number', lob['gifts_by_a_lobbyist_on_anthropics_own_filing'], lob['gifts_by_a_lobbyist_on_anthropics_own_filing'],
        'of those gifts, by a lobbyist named on Anthropic\'s own (in-house) filings', C, 'registrant ANTHROPIC')
    d7 = [r for r in cham if r['chamber'] == 'House' and r['members'] != str(n)][0]
    add('D7.n', 'number', d7['members'], d7['members'], 'House members on the Clerk\'s list read 2026-12-08 (UTC), the evening of Dec. 7 in Washington, with a figure', 'record/chambers.tsv', d7['basis'])
    add('D7.with', 'number', d7['with_any_gift'], d7['with_any_gift'], 'of them, with any such gift', 'record/chambers.tsv', d7['basis'])
    add('D7.pct', 'percent', pct(int(d7['with_any_gift']), int(d7['members'])), pct(int(d7['with_any_gift']), int(d7['members'])) + '%', 'that share',
        'record/chambers.tsv', 'D7.with / D7.n')
    add('D7.dpm', 'amount', f"{float(d7['dollars']) / int(d7['members']):.2f}", usd(float(d7['dollars']) / int(d7['members']), False),
        'dollars a member, that list', 'record/chambers.tsv', 'dollars / members')
    K = 'record/house_committees.tsv'
    ec = [r for r in cmt if r['code'] == 'IF00'][0]
    add('EC.n', 'number', ec['members_counted'], ec['members_counted'], 'members of the Committee on Energy and Commerce counted', K, 'members_counted')
    add('EC.with', 'number', ec['with_any_gift'], ec['with_any_gift'], 'of them, with any such gift', K, 'with_any_gift')
    add('EC.pct', 'percent', ec['pct_with_any_gift'], ec['pct_with_any_gift'] + '%', 'that share', K, 'pct_with_any_gift')
    add('EC.dollars', 'amount', ec['dollars'], usd(ec['dollars']), 'what its members received, summed', K, 'dollars')
    add('EC.dpm', 'amount', ec['dollars_per_member'], '$' + f"{int(float(ec['dollars_per_member']) + 0.5):,}", 'dollars a member', K, 'dollars_per_member')
    add('EC.cmt_n', 'number', len(cmt), str(len(cmt)), 'House committees in the repository\'s table', K, 'rows')
    r_d = 1 + sum(1 for r in cmt if float(r['dollars_per_member']) > float(ec['dollars_per_member']))
    r_p = 1 + sum(1 for r in cmt if float(r['pct_with_any_gift']) > float(ec['pct_with_any_gift']))
    add('EC.rank_dpm', 'number', r_d, ORDINAL.get(r_d, str(r_d)), 'its place among them by dollars a member', K, 'dollars_per_member')
    add('EC.rank_pct', 'number', r_p, ORDINAL.get(r_p, str(r_p)), 'its place among them by the share with any gift', K, 'pct_with_any_gift')
    eth = [r for r in cmt if r['code'] == 'SO00'][0]
    chn = [r for r in cmt if r['code'] == 'ZS00'][0]
    add('ETH.dpm', 'amount', eth['dollars_per_member'], usd(eth['dollars_per_member'], False), 'the Committee on Ethics: dollars a member', K, 'SO00 dollars_per_member')
    add('ETH.n', 'number', eth['members_counted'], eth['members_counted'], 'the Committee on Ethics: members counted', K, 'SO00 members_counted')
    add('CHN.pct', 'percent', chn['pct_with_any_gift'], chn['pct_with_any_gift'] + '%', 'the Select Committee on the Chinese Communist Party: share with any gift', K, 'ZS00 pct_with_any_gift')
    by = {r['bioguide']: r for r in house}
    three = [s['study_bioguide'] for s in seats if s['member_name_as_printed'] in ('Brett Guthrie', 'Jay Obernolte', 'Frank Pallone, Jr.', 'Frank Pallone')]
    add('EC.three', 'amount', f"{sum(float(by[b]['anthropic_employee_all']) for b in three):.2f}",
        usd(sum(float(by[b]['anthropic_employee_all']) for b in three)), 'what three of its members (Guthrie, Obernolte, Pallone) received, summed', 'record/committee_seats.tsv; ' + T,
        f'{len(three)} seats matched')
    add('EC.seats', 'number', len(seats), str(len(seats)), 'seat rows of the committee on the Clerk\'s page as the repository read it', 'record/committee_seats.tsv', 'rows')
    Q = 'record/lobbying_reports_2026_q3.tsv'
    inh = [r for r in q3 if r['in_house'] == 'yes']
    outs = [r for r in q3 if r['in_house'] == 'no']
    add('L.q3_reports', 'number', len(q3), str(len(q3)), 'third-quarter 2026 reports for Anthropic as client in the saved list of 2026 filings', Q, 'rows')
    add('L.q3_outside', 'number', len(outs), str(len(outs)), 'of them, outside firms\' reports', Q, 'in_house = no')
    add('L.q3_outside_naming', 'number', sum(1 for r in outs if r['names_hr9925'] == 'yes'), str(sum(1 for r in outs if r['names_hr9925'] == 'yes')),
        'of those, reports whose issue text names H.R. 9925 or the FRONTIER Act', Q, 'names_hr9925 = yes')
    add('L.activities', 'number', inh[0]['activities'], inh[0]['activities'], 'issue areas (activities) of Anthropic\'s own report', Q, 'activities')
    add('L.act_naming', 'number', inh[0]['activities_naming_hr9925'], inh[0]['activities_naming_hr9925'], 'of them, those whose issue text carries the words', Q, 'activities_naming_hr9925')
    add('L.areas', 'text', inh[0]['issue_areas_naming_hr9925_as_filed'], inh[0]['issue_areas_naming_hr9925_as_filed'], 'those issue areas, by the names the filing prints', Q, 'issue_areas_naming_hr9925_as_filed')
    add('L.lobbyists', 'number', inh[0]['lobbyists_named_under_those_activities'], WORDS[int(inh[0]['lobbyists_named_under_those_activities'])],
        'lobbyists the report names under the activities that name the bill', Q, 'lobbyists_named_under_those_activities')
    add('OB.lob_own_usd', 'amount', lob['that_gift_dollars'], usd(lob['that_gift_dollars']), 'the gift to him by the lobbyist on Anthropic\'s own filings', C, 'that_gift_dollars')
    add('OB.lob_own_date', 'date', lob['that_gift_date_as_the_table_prints_it'], lob['that_gift_date_as_the_table_prints_it'],
        'the date the study\'s table of lobbyists\' gifts gives that gift (stated in one sentence of LIMITS.md and nowhere else)', C, 'that_gift_date_as_the_table_prints_it')
    add('OB.lob_own_in_q3', 'text', lob['that_lobbyist_named_under_each_activity_naming_hr9925_in_the_q3_2026_own_report'],
        lob['that_lobbyist_named_under_each_activity_naming_hr9925_in_the_q3_2026_own_report'],
        'whether that lobbyist is named under each activity of Anthropic\'s own third-quarter 2026 report that names the bill (matched by the lobbyist\'s id on lda.gov)', C,
        'that_lobbyist_named_under_each_activity_naming_hr9925_in_the_q3_2026_own_report')
    F26 = 'record/lobbying_filings_2026.tsv'
    f26 = read(rec / 'lobbying_filings_2026.tsv')
    add('L.f2026', 'number', len(f26), str(len(f26)), 'lobbying filings of 2026 with Anthropic as client in the saved list', F26, 'rows')
    add('L.f2026_10152', 'number', sum(1 for r in f26 if r['names_hr10152'] == 'yes'), str(sum(1 for r in f26 if r['names_hr10152'] == 'yes')),
        'of them, filings whose issue text names H.R. 10152 or the Open-Source AI Leadership Act', F26, 'names_hr10152 = yes')
    B = 'record/bill_cosponsors.tsv'
    cs = read(rec / 'bill_cosponsors.tsv')
    later = [r for r in cs if r['is_original_cosponsor'] != 'True']
    add('B.cosp_n', 'number', len(cs), str(len(cs)), 'cosponsors in the bill record', B, 'rows')
    add('B.cosp_orig', 'number', len(cs) - len(later), str(len(cs) - len(later)), 'of them, original cosponsors', B, 'is_original_cosponsor = True')
    add('B.cosp_later', 'number', len(later), WORDS[len(later)], 'of them, cosponsors who joined on a later day', B, 'is_original_cosponsor = False')
    for k, d in enumerate(sorted({r['sponsorship_date'] for r in later}), 1):
        n_d = sum(1 for r in later if r['sponsorship_date'] == d)
        add(f'B.cosp_day{k}', 'date', d, day(d), f'a day cosponsors joined: {n_d} on that day', B, 'sponsorship_date')
        add(f'B.cosp_day{k}_n', 'number', n_d, str(n_d), 'cosponsors who joined that day', B, f'sponsorship_date = {d}')
    S = 'record/fixed_rows.tsv'
    heads = [r for r in fixed if r[0] in ('S9.a1', 'S9.a2', 'S9.a3')]
    add('S9.areas_n', 'number', len(heads), WORDS[len(heads)], 'the Covered Subject Areas of Sec. 9(a), counted', S, 'rows S9.a1 to S9.a3')
    add('OB.on_EC', 'text', 'yes' if any(s['study_bioguide'] == ob['bioguide'] for s in seats) else 'no', 'House Energy and Commerce',
        'whether the sponsor holds a seat on the Committee on Energy and Commerce', 'record/committee_seats.tsv', 'study_bioguide')
    add('L.codes', 'text', inh[0]['issue_codes_naming_hr9925'], inh[0]['issue_codes_naming_hr9925'].replace('; ', ', '), 'their issue codes', Q, 'issue_codes_naming_hr9925')
    # the bills named under each activity of the report that names H.R. 9925 (record/lobbying_q3_own_bills.tsv)
    QB = 'record/lobbying_q3_own_bills.tsv'
    qb = read(rec / 'lobbying_q3_own_bills.tsv')
    acts = sorted({r['activity_number'] for r in qb})
    per = {a: [r for r in qb if r['activity_number'] == a] for a in acts}
    sizes = {len(v) for v in per.values()}
    house_n = {sum(1 for r in v if r['chamber'] == 'House') for v in per.values()}
    senate_n = {sum(1 for r in v if r['chamber'] == 'Senate') for v in per.values()}
    if len(sizes) != 1 or len(house_n) != 1 or len(senate_n) != 1 or str(len(acts)) != inh[0]['activities_naming_hr9925']:
        sys.exit('refused: the activities naming the bill do not list the same number of bills')
    add('L.bills_n', 'number', sizes.pop(), str(len(per[acts[0]])), 'numbered bills (H.R. and S.) named under each activity of the report that names H.R. 9925', QB, 'lines per activity_number')
    add('L.bills_house', 'number', house_n.pop(), str(sum(1 for r in per[acts[0]] if r['chamber'] == 'House')), 'of them, House bills (H.R.)', QB, 'chamber = House, per activity')
    add('L.bills_senate', 'number', senate_n.pop(), str(sum(1 for r in per[acts[0]] if r['chamber'] == 'Senate')), 'of them, Senate bills (S.)', QB, 'chamber = Senate, per activity')
    # the sponsor's lines of the main count, by kind of committee (record/sponsor_lines_main_count.tsv: data/money/frozen_employee_gifts.tsv)
    MK = 'record/sponsor_lines_main_count.tsv'
    mk = read(rec / 'sponsor_lines_main_count.tsv')
    add('OB.lines_n', 'number', len(mk), str(len(mk)), 'his lines of the main count', MK, 'rows')
    for key, kind in (('cc', 'campaign committee'), ('jfc', 'joint fundraising committee')):
        rs = [r for r in mk if r['kind'] == kind]
        ids = sorted({r['filing_committee_id'] or r['committee_as_filed_id'] for r in rs})
        names = sorted({r['committee'] for r in rs})
        if len(ids) != 1 or len(names) != 1:
            sys.exit(f'refused: more than one committee of kind {kind}')
        add(f'OB.k_{key}_n', 'number', len(rs), str(len(rs)), f'his lines of the main count to a {kind}', MK, f'kind = {kind}')
        add(f'OB.k_{key}_usd', 'amount', f"{sum(float(r['usd']) for r in rs):.2f}", usd(sum(float(r['usd']) for r in rs)), f'their dollars, summed', MK, f'usd where kind = {kind}')
        add(f'OB.k_{key}_name', 'name', names[0], names[0].title().replace(' For ', ' for '), f'that {kind} as the table prints it', MK, 'committee')
        add(f'OB.k_{key}_id', 'text', ids[0], ids[0], f'its FEC committee id', MK, 'filing_committee_id')
    # the memo receipts of his own committees for the gifts to the joint fundraising committee (record/jfc_memo_receipts.tsv)
    JM = 'record/jfc_memo_receipts.tsv'
    jm = read(rec / 'jfc_memo_receipts.tsv')
    gifts = {}
    for r in jm:
        gifts.setdefault((r['giver'], r['joint_fundraising_committee_id']), float(r['gift_usd']))
    add('JFC.gifts', 'number', len(gifts), WORDS[len(gifts)], 'gifts to the joint fundraising committee in the table of memo receipts', JM, 'distinct giver')
    add('JFC.gift_usd', 'amount', f'{sum(gifts.values()):.2f}', usd(sum(gifts.values())), 'those gifts, summed', JM, 'gift_usd once per giver')
    add('JFC.shares', 'amount', f"{sum(float(r['share_usd']) for r in jm):.2f}", usd(sum(float(r['share_usd']) for r in jm)), 'the memo receipts his own committees report for them, summed', JM, 'share_usd')
    for key, cid in (('cc', 'C00720078'), ('lp', 'C00752790')):
        rs = [r for r in jm if r['receiving_committee_id'] == cid]
        add(f'JFC.{key}_n', 'number', len(rs), str(len(rs)), f'memo receipts of {cid}', JM, f'receiving_committee_id = {cid}')
        add(f'JFC.{key}_usd', 'amount', f"{sum(float(r['share_usd']) for r in rs):.2f}", usd(sum(float(r['share_usd']) for r in rs)), 'their dollars, summed', JM, f'share_usd where receiving_committee_id = {cid}')
        add(f'JFC.{key}_name', 'name', rs[0]['receiving_committee'], rs[0]['receiving_committee'].title().replace(' For ', ' for ').replace(' And ', ' and ').replace(' The ', ' the ').replace('Pac', 'PAC'),
            'that committee as the table prints it', JM, 'receiving_committee')
    add('JFC.not_in', 'amount', f"{sum(gifts.values()) - sum(float(r['share_usd']) for r in jm):.2f}", usd(sum(gifts.values()) - sum(float(r['share_usd']) for r in jm)),
        'the part of those gifts that is not in his own committees\' filings on file', JM, 'gifts less shares')
    sp = [r for r in jm if r['name_as_filed'].split(',')[0].strip().upper() != r['giver'].split(',')[0].strip().upper()]
    add('JFC.spelled', 'number', len(sp), WORDS.get(len(sp), str(len(sp))).capitalize(), 'memo receipts that spell the giver\'s surname otherwise than the joint fundraising committee does', JM,
        'name_as_filed against giver')
    # the second count's lines for him (record/sponsor_lines_second_count.tsv: data/money/employee_lines.tsv) and the causes of its difference
    SC = 'record/sponsor_lines_second_count.tsv'
    sc = read(rec / 'sponsor_lines_second_count.tsv')
    add('SL.n', 'number', len(sc), str(len(sc)), 'his lines of the second count', SC, 'rows')
    add('SL.usd', 'amount', f"{sum(float(r['dollars']) for r in sc):.2f}", usd(sum(float(r['dollars']) for r in sc)), 'their dollars, summed', SC, 'dollars')
    cond = [r for r in sc if r['basis'].startswith('conduit')]
    add('DIFF.twice_n', 'number', len(cond), WORDS[len(cond)], 'lines of the second count itemised by a conduit only', SC, 'basis begins "conduit"')
    add('DIFF.twice', 'amount', f"{sum(float(r['dollars']) for r in cond):.2f}", usd(sum(float(r['dollars']) for r in cond)), 'their dollars, summed', SC, 'dollars where basis begins "conduit"')
    add('DIFF.conduit_each', 'amount', f"{float(cond[0]['dollars']):.2f}" if len({r['dollars'] for r in cond}) == 1 else 'differ',
        usd(cond[0]['dollars']) if len({r['dollars'] for r in cond}) == 1 else 'differ', 'the amount of each of those lines', SC, 'dollars')
    lg = [r for r in sc if r['date'] == lob['that_gift_date_as_the_table_prints_it'] and f"{float(r['dollars']):.2f}" == lob['that_gift_dollars']]
    if len(lg) != 1:
        sys.exit('refused: the lobbyist\'s gift is not one line of the second count')
    add('DIFF.lobby', 'amount', f"{float(lg[0]['dollars']):.2f}", usd(lg[0]['dollars']), 'the line of the second count that is the gift of the lobbyist registered by Anthropic itself (same date and amount)', SC,
        'date and dollars equal to record/channels.tsv')
    # the committee's own lines of the same givers and days, against the conduit's lines (same first name, same first five letters of the surname)
    def who(r):
        last, _, first = r['giver_id'].partition(',')
        return (r['date'], first.strip(), last.strip()[:5])
    same = all(abs(sum(float(x['dollars']) for x in sc if not x['basis'].startswith('conduit') and who(x) == k)
                   - sum(float(x['dollars']) for x in cond if who(x) == k)) < 0.005 for k in {who(r) for r in cond})
    add('DIFF.same_days', 'text', 'yes' if same else 'no', 'yes' if same else 'no',
        'whether, for each giver and day of those lines, the committee\'s own report lines of the second count sum to the same dollars', SC, 'dollars by giver and date')
    chn_name = [r for r in cmt if r['code'] == 'ZS00'][0]['committee_as_printed']
    add('CHN.name', 'name', chn_name, chn_name, 'the select committee\'s name as the repository\'s table prints it', K, 'ZS00 committee_as_printed')
    d7s = re.search(r'([0-9]+) seated', d7['note'])
    add('D7.seated', 'number', d7s.group(1), d7s.group(1), 'House members seated on the day of the Clerk\'s list, as the note of record/chambers.tsv gives it', 'record/chambers.tsv', 'note')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    a = ap.parse_args()
    F = Path(a.folder)
    rec = F / 'record'
    for name in ('record.tsv', 'elements.tsv'):
        if (F / name).exists():
            sys.exit(f'refused: {name} exists')
    head = ['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words']
    fixed = [[r[h] for h in head] for r in read(rec / 'fixed_rows.tsv')]
    rows = fixed + counted(rec, fixed)
    ids = [r[0] for r in rows]
    if len(ids) != len(set(ids)):
        sys.exit('refused: an id twice')
    (F / 'record.tsv').write_text('\n'.join('\t'.join(r) for r in [head] + rows) + '\n')
    printed = {r[0]: r[3] for r in rows}
    el = []
    for c in read(rec / 'card.tsv'):
        text = re.sub(r'\[\[([A-Za-z0-9_.]+)\]\]', lambda m: printed[m.group(1)], c['frame'])
        typed = ' | '.join(x.strip() for x in re.split(r'\[\[[A-Za-z0-9_.]+\]\]', c['frame']) if x.strip())
        el.append([c['element_id'], c['row'], c['kind'], c['size_px_on_1500'], c['drawn'], text, c['rests_on'], typed])
    (F / 'elements.tsv').write_text('\n'.join('\t'.join(r) for r in [['element_id', 'row', 'kind', 'size_px_on_1500', 'drawn', 'text', 'rests_on', 'typed_words']] + el) + '\n')
    print(f'make_record: record.tsv {len(rows)} rows ({len(fixed)} copied, {len(rows) - len(fixed)} counted); elements.tsv {len(el)} texts')


if __name__ == '__main__':
    main()
