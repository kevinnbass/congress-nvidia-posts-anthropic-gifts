"""A second route over this folder. It recounts every counted row of record.tsv from the tables of record/ by its own code, and tests the
day of the study's members table (H.roster) against record/chambers.tsv; when the folder sits in the repository at figures/<entry>/, it
compares seven tables of record/ with the study's tables and the three sentences it quotes with the repository's METHODS.md and README.md.
It tests every text the card draws (elements.tsv) against its frame and the record; tests every dollar amount, every share and every count
written "N of M" in LIMITS.md, each of its sentences that says every, only, none, most, largest or first, and its sentences on the amount by
kind of committee, the memo receipts, the second count and the House on the Clerk's list; it scans the text files other than its scripts,
CHECKS.md and the two manifests for "hold" said of dollars and gifts "from Anthropic", and LIMITS.md, claims.tsv and elements.tsv for a
gift's date (in the gift's sentence or the next) and a word of order between a gift and the bill. Then it plants faults, one at a time,
in copies held in memory, and each must be rejected.

Usage: python3 -I -B build/check.py [--folder <this folder>]
Prints one line per part and a last line PASS or FAIL; exit 0 only on PASS. Reads only; writes and removes nothing.
"""
import argparse
import re
import sys
from pathlib import Path

ORD = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven'}
ORDER = re.compile(r'\b(after|following|followed|then|ahead of|before|days later|later|amid|as|while|when|since|in the wake of)\b', re.I)
ORDER_OK = re.compile(r"as their employer|as introduced|as filed|as the [A-Za-z' ,.]+? (prints|print|lists|list|gives|give|counts|count|has|have|reads|read|names|name|holds|hold)\b"
                      r"|such as|as a whole|as one|Except as provided in subsection|No action since|no later action|joined on a later day|as employer", re.I)
GIFTWORD = re.compile(r'\bgift|\bgave\b|\breceived\b|\$[0-9]', re.I)
BILLWORD = re.compile(r'H\.R\. ?9925|FRONTIER|\bbill\b|introduced|Sec\. 9', re.I)
MONTH = r'(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.?'
DATE = re.compile(r'\b' + MONTH + r' [0-9]{1,2}, 20[0-9]{2}|\b20[0-9]{2}-[0-9]{2}-[0-9]{2}\b')
# a sentence ends at . ! or ? followed by a space, but not after a month's short form, a section mark, "Rep" or an initial
SPLIT = re.compile(r'(?<!\bJan\.)(?<!\bFeb\.)(?<!\bMar\.)(?<!\bApr\.)(?<!\bAug\.)(?<!\bSept\.)(?<!\bOct\.)(?<!\bNov\.)(?<!\bDec\.)(?<!\bSec\.)(?<!\bRep\.)(?<!\b[A-Z]\.)(?<=[.!?])\s+|\n')
GIFT_RECORD = "The study's table of the gifts of lobbyists named on Anthropic's filings lists one gift to him by a lobbyist registered by Anthropic itself (in-house):"
REPORT_RECORD = "Anthropic's own report for the third quarter of 2026 (July 1 to Sept. 30, 2026; filed 2026-10-20, as the filing record prints it) names that lobbyist"
QUANT = re.compile(r'\b(every|only|none|most|largest|first)\b', re.I)
ROSTER_DAY = 'Nov. 26, 2026'
# days in the texts that are not the day of a gift: the study's members table, the Clerk's list (its day in Washington and in UTC), the
# study's cutoff for the count from 2025
NOT_GIFT_DAYS = (ROSTER_DAY, 'Dec. 7, 2026', '2026-12-08', 'Jan. 1, 2025')
SENTENCE_TABLES = ('LIMITS.md', 'claims.tsv', 'elements.tsv')
NOT_SCANNED = ('CHECKS.md', 'MANIFEST.tsv', 'MANIFEST.sha256')


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def load(F):
    files = {}
    for p in sorted(F.rglob('*')):
        if p.is_file() and p.suffix in ('.tsv', '.md', '.py', '.txt'):
            files[str(p.relative_to(F))] = p.read_text()
    return files


def money(x):
    return f'{x:.2f}'


def recount(files):
    """Every counted row, by another route than build/make_record.py."""
    e = []
    house = tsv(files['record/house_members.tsv'])
    rec = {r['id']: r for r in tsv(files['record.tsv'])}
    amt = [(float(r['anthropic_employee_all']), r['member_key'], r['name']) for r in house]
    amt.sort(reverse=True)
    keys = [k for _, k, _ in amt]
    want = {}
    ob = [a for a in amt if a[1] == 'obernolte'][0]
    want['OB.all'] = money(ob[0])
    want['OB.rank'] = str(keys.index('obernolte') + 1)
    want['OB.rank_words'] = want['OB.rank']
    for k in range(5):
        want[f'H5.{k + 1}'] = money(amt[k][0])
    want['H.n'] = str(len(house))
    want['H.with'] = str(len([a for a in amt if a[0] > 0]))
    want['H.pct'] = f"{int(1000 * int(want['H.with']) / int(want['H.n']) + 0.5) / 10:.1f}"
    want['H.with_2025'] = str(len([r for r in house if float(r['anthropic_employee_since_2025']) > 0]))
    obr = [r for r in house if r['member_key'] == 'obernolte'][0]
    want['OB.since_2025'] = obr['anthropic_employee_since_2025']
    want['OB.replay'] = obr['anthropic_employee_replay_all']
    ch = {r['channel']: r for r in tsv(files['record/channels.tsv'])}
    want['OB.pac'], want['OB.pac_n'] = ch['anthropic_pac']['dollars'], ch['anthropic_pac']['gifts']
    want['OB.lob'], want['OB.lob_n'] = ch['anthropic_lobbyist']['dollars'], ch['anthropic_lobbyist']['gifts']
    want['OB.lob_own'] = ch['anthropic_lobbyist']['gifts_by_a_lobbyist_on_anthropics_own_filing']
    if money(float(obr['anthropic_pac'])) != want['OB.pac']:
        e.append('PAC: channels.tsv dollars differ from anthropic_pac of house_members.tsv')
    if money(float(obr['anthropic_lobbyist'])) != want['OB.lob']:
        e.append('LOB: channels.tsv dollars differ from anthropic_lobbyist of house_members.tsv')
    cham = tsv(files['record/chambers.tsv'])
    d7 = [r for r in cham if r['chamber'] == 'House' and r['basis'].startswith('as the Clerk lists them')][0]
    want['D7.n'], want['D7.with'] = d7['members'], d7['with_any_gift']
    want['D7.pct'] = f"{int(1000 * int(d7['with_any_gift']) / int(d7['members']) + 0.5) / 10:.1f}"
    want['D7.dpm'] = money(float(d7['dollars']) / int(d7['members']))
    m = re.search(r'\b([0-9]+) seated, ([0-9]+) with a figure', d7['note'])
    want['D7.seated'] = m.group(1) if m else 'not in the note'
    if not m or m.group(2) != d7['members']:
        e.append('CHAMBERS: the note of the Clerk\'s list does not give the seated and the counted members')
    nov = [r for r in cham if r['chamber'] == 'House' and r['basis'].startswith("the study's members of Nov. 26")][0]
    if (nov['members'], nov['with_any_gift']) != (want['H.n'], want['H.with']):
        e.append('CHAMBERS: the published Nov. 26 House row differs from the recount of house_members.tsv')
    want['H.roster'] = '2026-11-26' if nov['basis'] == f"the study's members of {ROSTER_DAY}" else 'another day'
    cm = tsv(files['record/house_committees.tsv'])
    ec = [r for r in cm if r['committee_as_printed'] == 'Committee on Energy and Commerce'][0]
    want.update({'EC.n': ec['members_counted'], 'EC.with': ec['with_any_gift'], 'EC.pct': ec['pct_with_any_gift'], 'EC.dollars': ec['dollars'],
                 'EC.dpm': ec['dollars_per_member'], 'EC.cmt_n': str(len(cm))})
    want['EC.rank_dpm'] = str(sorted([float(r['dollars_per_member']) for r in cm], reverse=True).index(float(ec['dollars_per_member'])) + 1)
    want['EC.rank_pct'] = str(sorted([float(r['pct_with_any_gift']) for r in cm], reverse=True).index(float(ec['pct_with_any_gift'])) + 1)
    eth = [r for r in cm if r['committee_as_printed'] == 'Committee on Ethics'][0]
    chn = [r for r in cm if 'Chinese Communist Party' in r['committee_as_printed']][0]
    want.update({'ETH.dpm': eth['dollars_per_member'], 'ETH.n': eth['members_counted'], 'CHN.pct': chn['pct_with_any_gift'], 'CHN.name': chn['committee_as_printed']})
    seats = tsv(files['record/committee_seats.tsv'])
    hb = {r['bioguide']: float(r['anthropic_employee_all']) for r in house}
    want['EC.seats'] = str(len(seats))
    tot = sum(hb.get(s['study_bioguide'], 0.0) for s in seats)
    if money(tot) != ec['dollars']:
        e.append(f'EC: the 54 seats summed give {tot:.2f}, the committee table {ec["dollars"]}')
    if str(sum(1 for s in seats if hb.get(s['study_bioguide'], 0) > 0)) != ec['with_any_gift']:
        e.append('EC: seats with a gift differ from with_any_gift')
    three = [hb[s['study_bioguide']] for s in seats if s['member_name_as_printed'].split(',')[0] in ('Brett Guthrie', 'Jay Obernolte', 'Frank Pallone')]
    want['EC.three'] = money(sum(three)) if len(three) == 3 else 'three seats not found'
    q3 = tsv(files['record/lobbying_reports_2026_q3.tsv'])
    own = [r for r in q3 if r['registrant_as_filed'] == 'ANTHROPIC' and r['client_as_filed'] == 'ANTHROPIC']
    others = [r for r in q3 if r not in own]
    want.update({'L.q3_reports': str(len(q3)), 'L.q3_outside': str(len(others)),
                 'L.q3_outside_naming': str(len([r for r in others if r['names_hr9925'] != 'no'])),
                 'L.activities': own[0]['activities'], 'L.act_naming': own[0]['activities_naming_hr9925'],
                 'L.codes': own[0]['issue_codes_naming_hr9925']})
    want['L.areas'] = own[0]['issue_areas_naming_hr9925_as_filed']
    want['L.lobbyists'] = own[0]['lobbyists_named_under_those_activities']
    lo = ch['anthropic_lobbyist']
    want['OB.lob_own_usd'], want['OB.lob_own_date'] = lo['that_gift_dollars'], lo['that_gift_date_as_the_table_prints_it']
    want['OB.lob_own_in_q3'] = lo['that_lobbyist_named_under_each_activity_naming_hr9925_in_the_q3_2026_own_report']
    f26 = tsv(files['record/lobbying_filings_2026.tsv'])
    want['L.f2026'] = str(len(f26))
    want['L.f2026_10152'] = str(len([r for r in f26 if r['names_hr10152'] != 'no']))
    if len([r for r in f26 if r['names_hr9925'] != 'no' and r['filing_period'] == 'third_quarter']) != len([r for r in q3 if r['names_hr9925'] != 'no']):
        e.append('FILINGS: the third-quarter filings naming the bill differ between the two lobbying tables')
    # the bills listed under each activity that names the bill
    qb = tsv(files['record/lobbying_q3_own_bills.tsv'])
    by_act = {}
    for r in qb:
        by_act.setdefault(r['activity_number'], []).append(r)
    counts = {(len(v), sum(1 for r in v if r['bill_as_filed'].startswith('H.R.')), sum(1 for r in v if r['bill_as_filed'].startswith('S.'))) for v in by_act.values()}
    if len(counts) != 1 or str(len(by_act)) != want['L.act_naming'] or any('H.R.9925' not in [r['bill_as_filed'] for r in v] for v in by_act.values()):
        e.append('BILLS: the activities naming the bill do not list the same bills, or not H.R. 9925')
    if any((r['chamber'] == 'House') != r['bill_as_filed'].startswith('H.R.') for r in qb):
        e.append('BILLS: a chamber does not match its bill number')
    c = sorted(counts)[0]
    want['L.bills_n'], want['L.bills_house'], want['L.bills_senate'] = str(c[0]), str(c[1]), str(c[2])
    # his lines of the main count by kind of committee
    mk = tsv(files['record/sponsor_lines_main_count.tsv'])
    want['OB.lines_n'] = str(len(mk))
    if money(sum(float(r['usd']) for r in mk)) != want['OB.all']:
        e.append('KINDS: his lines of the main count do not sum to the card\'s amount')
    for key, kind in (('cc', 'campaign committee'), ('jfc', 'joint fundraising committee')):
        rs = [r for r in mk if r['kind'] == kind]
        want[f'OB.k_{key}_n'] = str(len(rs))
        want[f'OB.k_{key}_usd'] = money(sum(float(r['usd']) for r in rs))
        want[f'OB.k_{key}_name'] = rs[0]['committee'] if rs else ''
        want[f'OB.k_{key}_id'] = (rs[0]['filing_committee_id'] or rs[0]['committee_as_filed_id']) if rs else ''
    if len(mk) != sum(int(want[f'OB.k_{k}_n']) for k in ('cc', 'jfc')):
        e.append('KINDS: a line of another kind of committee')
    # the memo receipts
    jm = tsv(files['record/jfc_memo_receipts.tsv'])
    gifts = {}
    for r in jm:
        if gifts.get(r['giver'], r['gift_usd']) != r['gift_usd']:
            e.append('MEMO: one giver with two gift amounts')
        gifts[r['giver']] = r['gift_usd']
    want['JFC.gifts'] = str(len(gifts))
    want['JFC.gift_usd'] = money(sum(float(v) for v in gifts.values()))
    want['JFC.shares'] = money(sum(float(r['share_usd']) for r in jm))
    for key, cid in (('cc', 'C00720078'), ('lp', 'C00752790')):
        rs = [r for r in jm if r['receiving_committee_id'] == cid]
        want[f'JFC.{key}_n'], want[f'JFC.{key}_usd'] = str(len(rs)), money(sum(float(r['share_usd']) for r in rs))
        want[f'JFC.{key}_name'] = rs[0]['receiving_committee'] if rs else ''
    want['JFC.not_in'] = money(float(want['JFC.gift_usd']) - float(want['JFC.shares']))
    want['JFC.spelled'] = str(sum(1 for r in jm if r['name_as_filed'].upper().split(',')[0].strip() != r['giver'].split(',')[0].strip()))
    jfc_main = sorted((r['name_on_cards'], f"{float(r['usd']):.2f}") for r in mk if r['kind'] == 'joint fundraising committee')
    jfc_memo = sorted((g.replace(', ', ','), f'{float(v):.2f}') for g, v in gifts.items())
    if jfc_main != jfc_memo or any(r['joint_fundraising_committee_id'] != want['OB.k_jfc_id'] for r in jm):
        e.append('MEMO: the gifts of the table of memo receipts are not his gifts to the joint fundraising committee in the main count')
    # the second count and the causes of its difference
    sc = tsv(files['record/sponsor_lines_second_count.tsv'])
    want['SL.n'] = str(len(sc))
    want['SL.usd'] = money(sum(float(r['dollars']) for r in sc))
    if want['SL.usd'] != want['OB.replay']:
        e.append('SECOND COUNT: his lines do not sum to the study\'s replay column')
    cond = [r for r in sc if 'conduit' in r['basis'].split('|')[0]]
    want['DIFF.twice_n'] = str(len(cond))
    want['DIFF.twice'] = money(sum(float(r['dollars']) for r in cond))
    want['DIFF.conduit_each'] = money(float(cond[0]['dollars'])) if len({r['dollars'] for r in cond}) == 1 else 'differ'
    lg = [r for r in sc if (r['date'], money(float(r['dollars']))) == (lo['that_gift_date_as_the_table_prints_it'], lo['that_gift_dollars'])]
    want['DIFF.lobby'] = money(float(lg[0]['dollars'])) if len(lg) == 1 else 'not one line'
    same = True
    for r in cond:
        k = (r['date'], r['giver_id'].split(',')[1], r['giver_id'].split(',')[0][:5])
        mine = sum(float(x['dollars']) for x in sc if x not in cond and (x['date'], x['giver_id'].split(',')[1], x['giver_id'].split(',')[0][:5]) == k)
        theirs = sum(float(x['dollars']) for x in cond if (x['date'], x['giver_id'].split(',')[1], x['giver_id'].split(',')[0][:5]) == k)
        same &= abs(mine - theirs) < 0.005
    want['DIFF.same_days'] = 'yes' if same else 'no'
    if abs(float(want['OB.replay']) - float(want['OB.all']) - float(want['DIFF.twice']) - float(want['DIFF.lobby'] if want['DIFF.lobby'][0].isdigit() else 0)) > 0.004:
        e.append('DIFF: the second count less the main count is not the two causes summed')
    cs = tsv(files['record/bill_cosponsors.tsv'])
    want['B.cosp_n'] = str(len(cs))
    want['B.cosp_orig'] = str(len([r for r in cs if r['is_original_cosponsor'] == 'True']))
    lat = [r['sponsorship_date'] for r in cs if r['is_original_cosponsor'] == 'False']
    want['B.cosp_later'] = str(len(lat))
    for k, d in enumerate(sorted(set(lat)), 1):
        want[f'B.cosp_day{k}'], want[f'B.cosp_day{k}_n'] = d, str(lat.count(d))
    want['S9.areas_n'] = str(len([k for k in ('S9.a1', 'S9.a2', 'S9.a3') if rec.get(k, {}).get('kind') == 'quotation']))
    want['OB.on_EC'] = 'yes' if obr['bioguide'] in {s['study_bioguide'] for s in seats} else 'no'
    for k in ('L.lobbyists', 'B.cosp_later', 'S9.areas_n', 'JFC.gifts', 'DIFF.twice_n'):
        if rec.get(k, {}).get('printed') != WORDS.get(int(want[k])):
            e.append(f'WORDS {k}: the number in words differs from the recount')
    for k, v in want.items():
        got = rec.get(k, {}).get('value')
        if got != v:
            e.append(f'RECOUNT {k}: record.tsv {got}, recounted {v}')
    if rec['OB.rank_words']['printed'] != ORD.get(int(want['OB.rank']), '?'):
        e.append('RANK: the words of the place differ from the recount')
    return e, len(want)


STUDY = [  # (table of record/, the study's file, how to compare)
    ('record/house_members.tsv', 'data/money/member_totals.tsv', 'columns'), ('record/house_members.tsv', 'data/members/members.tsv', 'names'),
    ('record/channels.tsv', 'data/money/anthropac_gifts.tsv', 'pac'), ('record/channels.tsv', 'data/money/anthropic_lobbyist_gifts.tsv', 'lobbyist'),
    ('record/chambers.tsv', 'data/committees/MA1-all-committees/chambers.tsv', 'whole'),
    ('record/house_committees.tsv', 'data/committees/MA1-all-committees/gifts_by_committee.tsv', 'house rows'),
    ('record/committee_seats.tsv', 'data/committees/MA1-all-committees/seats.tsv', 'seats'),
    ('record/sponsor_lines_main_count.tsv', 'data/money/frozen_employee_gifts.tsv', 'his lines'),
    ('record/sponsor_lines_second_count.tsv', 'data/money/employee_lines.tsv', 'his lines'),
]


def his_lines(text, key):
    t = text.rstrip('\n').split('\n')
    i = t[0].split('\t').index('member_key')
    return '\n'.join([t[0]] + [ln for ln in t[1:] if ln.split('\t')[i] == key]) + '\n'


def study(files, F):
    """Seven tables of record/ against the study's tables, and the sentences quoted from METHODS.md and README.md, when the folder sits at
    figures/<entry>/ of the repository."""
    R = F.parent.parent
    if not (R / 'data/money/member_totals.tsv').exists():
        return None, 0
    e = []
    mem = {r['member_key']: r for r in tsv((R / 'data/members/members.tsv').read_text())}
    tot = tsv((R / 'data/money/member_totals.tsv').read_text())
    hs = {r['member_key']: r for r in tsv(files['record/house_members.tsv'])}
    hk = [r['member_key'] for r in tot if mem[r['member_key']]['chamber'] == 'House']
    if sorted(hk) != sorted(hs):
        e.append('STUDY: the House members differ from the study\'s members table')
    for r in tot:
        h = hs.get(r['member_key'])
        if not h:
            continue
        for c in ('anthropic_employee_all', 'anthropic_employee_since_2025', 'anthropic_employee_replay_all', 'anthropic_pac', 'anthropic_lobbyist'):
            if h[c] != r[c]:
                e.append(f"STUDY: {r['member_key']} {c} {h[c]} here, {r[c]} in the study")
        m = mem[r['member_key']]
        if (h['name'], h['party'], h['state']) != (m['name'], m['party'], m['state']):
            e.append(f"STUDY: {r['member_key']} name, party or state differ")
    pac = [r for r in tsv((R / 'data/money/anthropac_gifts.tsv').read_text()) if r['member_key'] == 'obernolte']
    lob = [r for r in tsv((R / 'data/money/anthropic_lobbyist_gifts.tsv').read_text()) if r['member_key'] == 'obernolte']
    ch = {r['channel']: r for r in tsv(files['record/channels.tsv'])}
    if (str(len(pac)), money(sum(float(r['amount']) for r in pac))) != (ch['anthropic_pac']['gifts'], ch['anthropic_pac']['dollars']):
        e.append('STUDY: the PAC channel differs')
    if (str(len(lob)), money(sum(float(r['amount_usd']) for r in lob)), str(sum(1 for r in lob if r['registrant'] == 'ANTHROPIC'))) != (
            ch['anthropic_lobbyist']['gifts'], ch['anthropic_lobbyist']['dollars'], ch['anthropic_lobbyist']['gifts_by_a_lobbyist_on_anthropics_own_filing']):
        e.append('STUDY: the lobbyist channel differs')
    ownl = [r for r in lob if r['registrant'] == 'ANTHROPIC']
    if [(money(float(r['amount_usd'])), r['date']) for r in ownl] != [(ch['anthropic_lobbyist']['that_gift_dollars'], ch['anthropic_lobbyist']['that_gift_date_as_the_table_prints_it'])]:
        e.append('STUDY: the gift by the lobbyist registered by Anthropic itself differs')
    M = R / 'data/committees/MA1-all-committees'
    if (M / 'chambers.tsv').read_text() != files['record/chambers.tsv']:
        e.append('STUDY: record/chambers.tsv is not the repository\'s chambers.tsv')
    g = (M / 'gifts_by_committee.tsv').read_text().rstrip('\n').split('\n')
    if [g[0]] + [ln for ln in g[1:] if ln.split('\t')[1] == 'House'] != files['record/house_committees.tsv'].rstrip('\n').split('\n'):
        e.append('STUDY: record/house_committees.tsv is not the House rows of the repository\'s table')
    s = tsv((M / 'seats.tsv').read_text())
    keep = ['committee_code', 'committee_name_as_printed', 'member_name_as_printed', 'party', 'state', 'title_as_printed', 'seat_kind', 'study_bioguide', 'read_utc']
    if [[r[k] for k in keep] for r in s if r['committee_code'] == 'IF00'] != [[r[k] for k in keep] for r in tsv(files['record/committee_seats.tsv'])]:
        e.append('STUDY: record/committee_seats.tsv differs from the repository\'s seats')
    for mine, theirs, how in STUDY:
        if how == 'his lines' and his_lines((R / theirs).read_text(), 'obernolte') != files[mine]:
            e.append(f'STUDY: {mine} is not his lines of {theirs}')
    rec = {r['id']: r for r in tsv(files['record.tsv'])}
    meth = re.sub(r'\s+', ' ', (R / 'METHODS.md').read_text())
    readme = re.sub(r'\s+', ' ', (R / 'README.md').read_text())
    for rid, text in (('ST.methods_jfc', meth), ('ST.methods_main', meth), ('ST.on_file', readme)):
        if rec[rid]['value'] not in text:
            e.append(f'STUDY: the words of {rid} are not in the repository\'s file')
    return e, (len({x[0] for x in STUDY}), len({x[1] for x in STUDY}) + 2)


def strings(files):
    """The texts the card draws."""
    e = []
    rec = {r['id']: r for r in tsv(files['record.tsv'])}
    els = tsv(files['elements.tsv'])
    card = {r['element_id']: r for r in tsv(files['record/card.tsv'])}
    E = {r['element_id']: r['text'] for r in els}
    for r in els:
        fr = card.get(r['element_id'])
        if fr is None:
            e.append(f"EL {r['element_id']}: not in record/card.tsv")
            continue
        ids = re.findall(r'\[\[([A-Za-z0-9_.]+)\]\]', fr['frame'])
        if any(i not in rec for i in ids):
            e.append(f"EL {r['element_id']}: an id not in record.tsv")
            continue
        if re.sub(r'\[\[([A-Za-z0-9_.]+)\]\]', lambda m: rec[m.group(1)]['printed'], fr['frame']) != r['text']:
            e.append(f"EL {r['element_id']}: text differs from its frame filled from record.tsv")
        for i in [x.strip() for x in r['rests_on'].split(';') if x.strip()]:
            if i not in rec:
                e.append(f"EL {r['element_id']}: rests on {i}, not in record.tsv")
        if re.search('[‘’“”]', r['text']):
            e.append(f"EL {r['element_id']}: a curly quotation mark")
        if r['row'] == '3' and DATE.search(r['text']):
            e.append(f"EL {r['element_id']}: a date in the sponsor's row")
        t = ORDER_OK.sub('', r['text'])
        if ORDER.search(t):
            e.append(f"EL {r['element_id']}: an order word ({ORDER.search(t).group(0)})")
        if re.search(r'same day|since Jan\. 1, 2025|\bhold(s|ing)?\b[^.]{0,40}\$[0-9]|\$[0-9][0-9,.]*[^.]{0,15}\bhold', r['text'], re.I):
            e.append(f"EL {r['element_id']}: a word the card may not draw")
        if re.search(r"from Anthropic(?!'s)\b", r['text']) and 'Anthropic as their employer' not in r['text']:
            e.append(f"EL {r['element_id']}: \"from Anthropic\"")
    b = rec['S9.b']['value']
    if E.get('r1.quote') != '"' + b + '"' or '...' in E.get('r1.quote', '') or not b.startswith('Except as provided in subsection (c), ') \
            or not b.endswith('with respect to any Covered Subject Area.'):
        e.append('WHOLE: Sec. 9(b) is not drawn whole, from "Except as provided in subsection (c)," to its end')
    if len(re.findall(r'\w+', E.get('r1.quote', ''))) != len(re.findall(r'\w+', b)):
        e.append('WHOLE: a word of Sec. 9(b) dropped or added')
    h1 = E.get('h1', '')
    if h1 != f"{rec['B.sponsor']['printed']}'s {rec['B.short']['printed']} would bar new state obligations on AI developers in {rec['S9.areas_n']['printed']} areas.":
        e.append('TOP LINE: not the top line made of its cells')
    if rec['S9.areas_n']['value'] != '3' or GIFTWORD.search(h1) or DATE.search(h1):
        e.append('TOP LINE: the areas are not three, or a gift or a date in it')
    if E.get('r2.where') != (f"one of {rec['L.bills_n']['printed']} bills named under each of {rec['L.act_naming']['printed']} of the report's "
                             f"{rec['L.activities']['printed']} issue areas ({rec['L.areas']['printed']})") \
            or rec['L.areas']['value'] != 'Computer Industry; Science/Technology':
        e.append('THE LINE UNDER THE REPORT\'S WORDS: not its three numbers and the filing\'s own names of its two areas')
    for k, want in (('r3.num', '$102,257'), ('r3.unit', 'from people who list Anthropic as their employer'), ('r3.rank', 'second among House members'),
                    ('r3.base', '150 of the 433 House members have any such gift')):
        if E.get(k) != want:
            e.append(f'SPONSOR ROW {k}: {E.get(k)!r} is not the fixed text')
    if rec['OB.all']['printed'] != '$' + f"{int(float(rec['OB.all']['value'])):,}":
        e.append('AMOUNT: the drawn amount is not the whole dollars of OB.all')
    for k, rid in (('r1.a1', 'S9.a1'), ('r1.a2', 'S9.a2'), ('r1.a3', 'S9.a3')):
        if rec[rid]['value'] not in E.get(k, ''):
            e.append(f'AREAS {k}: not the heading\'s own words')
    if E.get('r2.quote') != '"' + rec['L.words']['value'] + '"':
        e.append('REPORT: the words as filed are not drawn whole')
    feet = ' '.join(v for k, v in E.items() if k.startswith('foot'))
    for f in ('A record of gifts shows who gave and who received, not why.', 'A lobbying report names an issue or a bill, not a position.', 'not checked by a person', 'Sources:'):
        if f not in feet:
            e.append(f'FOOT: {f!r} missing')
    if not (ROSTER_DAY in feet and "the study's count in every year it holds" in feet):
        e.append('FOOT: the basis line missing')
    if 'cents' in feet:
        e.append('FOOT: the cents clause is drawn')
    if any(rec['D7.n']['value'] in v or rec['D7.with']['value'] in v for v in E.values()):
        e.append('ROSTER: a figure of the Clerk\'s list on the card')
    return e, len(els)


def sentences(text):
    return [x[2:] if x.startswith('- ') else x for x in SPLIT.split(text) if x.strip()]


def words(files):
    """The text files of the folder but its scripts, CHECKS.md and the two manifests: "hold" for dollars, "from Anthropic"; in LIMITS.md,
    claims.tsv and elements.tsv, a gift's date (in the gift's sentence or the next) and a word of order between a gift and the bill."""
    e = []
    n = 0
    for name, t in files.items():
        if (name.startswith('build/') and name.endswith('.py')) or name in NOT_SCANNED:
            continue
        n += 1
        if re.search(r'\bhold(s|ing)?\b[^.\n]{0,40}\$[0-9]|\$[0-9][0-9,.]*[^.\n]{0,15}\bhold', t, re.I):
            e.append(f'HOLD {name}')
        if re.search(r"(gifts?|money|dollars|\$[0-9][0-9,.]*) from Anthropic(?!'s)\b", t):
            e.append(f'FROM {name}')
        if name in SENTENCE_TABLES:
            ss = sentences(t)
            def dated(x):
                for d in NOT_GIFT_DAYS:
                    x = x.replace(d, ' ')
                return DATE.search(x)
            for k, sent in enumerate(ss):
                allowed = sent.startswith(GIFT_RECORD) or (sent.startswith(REPORT_RECORD) and k > 0 and ss[k - 1].startswith(GIFT_RECORD))
                gift = re.search(r'\bgifts?\b', sent.replace('gifts study', ''))
                if gift and dated(sent) and not allowed:
                    e.append(f'GIFTDATE {name}: {sent[:60]!r}')
                if gift and k + 1 < len(ss) and dated(ss[k + 1]) \
                        and not (ss[k + 1].startswith(REPORT_RECORD) and sent.startswith(GIFT_RECORD)) and not ss[k + 1].startswith('#'):
                    e.append(f'GIFTDATE {name}: a date in the sentence after a gift: {ss[k + 1][:60]!r}')
                if GIFTWORD.search(sent) and BILLWORD.search(sent):
                    if ORDER.search(ORDER_OK.sub('', sent)):
                        e.append(f'ORDER {name}: {ORDER.search(ORDER_OK.sub("", sent)).group(0)!r} in {sent[:60]!r}')
    return e, n


QUANT_TESTS = {
    # a fragment of a LIMITS.md sentence that says every, only, none, most, largest or first -> the test of it
    'in every year it holds': lambda r: r['OB.all']['source_words'].startswith('anthropic_employee_all='),
    'in every year the study holds': lambda r: r['OB.all']['source_words'].startswith('anthropic_employee_all='),
    'first of the': lambda r: r['EC.rank_dpm']['value'] == '1' and r['EC.rank_pct']['value'] == '1',
    'None of the': lambda r: r['L.q3_outside_naming']['value'] == '0',
    'the only one of the': lambda r: r['L.q3_outside_naming']['value'] == '0' and r['L.act_naming']['value'] != '0',
    'action list holds only': lambda r: r['B.last_action']['value'] == r['B.introduced']['value'],
    'none of them is a hearing or a mark-up': lambda r: r['B.last_action']['value'] == r['B.introduced']['value'] and 'none a hearing or a mark-up' in r['B.actions_n']['what'],
    'under each of the': lambda r: r['OB.lob_own_in_q3']['value'] == 'yes' and r['L.act_naming']['value'] == '2',
    'None of the 33': lambda r: r['L.f2026_10152']['value'] == '0',
    'are the only ones whose period runs past that day': lambda r: r['H10152.introduced']['value'] > '2026-06-30',
    'not only the frontier developers': lambda r: 'builds, designs, codes, produces, trains, or owns' in r['S9.d']['value'] and 'frontier' not in r['S9.d']['value'],
    'that only the conduit itemises': lambda r: r['DIFF.twice_n']['value'] == '3' and 'basis begins "conduit"' in r['DIFF.twice']['source_words'],
    'The five largest amounts': lambda r: [float(r[f'H5.{k}']['value']) for k in range(1, 6)] == sorted([float(r[f'H5.{k}']['value']) for k in range(1, 6)], reverse=True) and r['H5.2']['printed'].startswith('Jay Obernolte'),
    'the largest amount': lambda r: float(r['H5.1']['value']) > float(r['OB.all']['value']) and r['H5.2']['value'] == r['OB.all']['value'],
}


def limits(files):
    e = []
    rec = {r['id']: r for r in tsv(files['record.tsv'])}
    t = files['LIMITS.md']
    printed = set()
    for r in rec.values():
        printed.add(r['printed'])
        printed.add(r['value'])
        if re.fullmatch(r'[0-9]+\.[0-9]{2}', r['value']):
            printed.add(f"${float(r['value']):,.2f}")
        printed.update(re.findall(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?', r['printed']))
    for m in re.finditer(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?', t):
        if m.group(0) not in printed:
            e.append(f'LIMITS amount {m.group(0)} is not printed by any row of record.tsv')
    for m in re.finditer(r'\b([0-9]+) of (the )?([0-9]+)\b', t):
        pair = (m.group(1), m.group(3))
        rp = {(rec['H.with']['value'], rec['H.n']['value']), (rec['D7.with']['value'], rec['D7.n']['value']), (rec['EC.with']['value'], rec['EC.n']['value']),
              (rec['H.with_2025']['value'], rec['H.n']['value']), (rec['L.act_naming']['value'], rec['L.activities']['value']),
              (rec['EC.rank_dpm']['value'], rec['EC.cmt_n']['value'])}
        if pair not in rp:
            e.append(f'LIMITS count "{m.group(0)}" is not a pair of record.tsv')
    for m in re.finditer(r'\b([0-9]+\.[0-9])%', t):
        if m.group(0) not in printed:
            e.append(f'LIMITS share {m.group(0)} is not printed by any row of record.tsv')
    ss = sentences(t)
    sc = tsv(files['record/sponsor_lines_second_count.tsv'])
    if sum(1 for x in sc if 'only the conduit itemizes it' in x['basis']) != int(rec['DIFF.twice_n']['value']):
        e.append('LIMITS: the lines "only the conduit itemises" are not the lines the table says so of')
    for sent in ss:
        if QUANT.search(sent):
            keys = [k for k in QUANT_TESTS if k in sent]
            if not keys:
                e.append(f'LIMITS: a sentence with {QUANT.search(sent).group(0)!r} has no test: {sent[:70]!r}')
            for k in keys:
                if not QUANT_TESTS[k](rec):
                    e.append(f'LIMITS: the test of {k!r} fails')
    # the two records of the lobbyist: each its own sentence, each with its date, no word of order between them
    g = [x for x in ss if x.startswith(GIFT_RECORD)]
    rr = [x for x in ss if x.startswith(REPORT_RECORD)]
    if len(g) != 1 or len(rr) != 1:
        e.append('LIMITS: the two records of the lobbyist are not two sentences')
    else:
        if rec['OB.lob_own_usd']['printed'] not in g[0] or rec['OB.lob_own_date']['value'] not in g[0]:
            e.append('LIMITS: the gift record lacks its amount or its date')
        if f"one of the {rec['L.lobbyists']['printed']} lobbyists" not in rr[0] or rec['OB.lob_own_in_q3']['value'] != 'yes':
            e.append('LIMITS: the report record is not what the record holds')
        if ORDER.search(ORDER_OK.sub('', g[0] + ' ' + rr[0])):
            e.append('LIMITS: a word of order in the two records of the lobbyist')
        i, j = t.index(g[0]) + len(g[0]), t.index(rr[0])
        if j < i or t[i:j].strip():
            e.append('LIMITS: something stands between the two records of the lobbyist')
    if rec['B.cosp_later']['printed'] not in t or any(rec[f'B.cosp_day{k}']['printed'].replace(', 2026', '') not in t for k in (1, 2, 3)):
        e.append('LIMITS: the cosponsors who joined later are not given with their days')
    for rid in ('S9.c', 'S9.d', 'A.june', 'S9.b', 'ST.methods_jfc', 'ST.methods_main'):
        if rec[rid]['value'] not in t:
            e.append(f'LIMITS: {rid} is not quoted whole')
    P = {k: v['printed'] for k, v in rec.items()}
    kinds = (f"his {P['OB.lines_n']} lines of the main count give: campaign committee, {P['OB.k_cc_name']} ({P['OB.k_cc_id']}), {P['OB.k_cc_n']} lines, "
             f"{P['OB.k_cc_usd']}; joint fundraising committee, {P['OB.k_jfc_name']} ({P['OB.k_jfc_id']}), {P['OB.k_jfc_n']} gifts, {P['OB.k_jfc_usd']}.")
    if kinds not in t or rec['OB.k_jfc_name']['value'] != 'OBERNOLTE VICTORY FUND':
        e.append('LIMITS: the amount by kind of committee is not the record\'s')
    memo = (f"Of the {P['JFC.gifts']} gifts, {P['JFC.gift_usd']}, to {P['OB.k_jfc_name']}, his own committees report memo receipts for {P['JFC.shares']} "
            f"({P['JFC.cc_name']} {P['JFC.cc_n']} receipts, {P['JFC.cc_usd']}; {P['JFC.lp_name']}, his leadership PAC, {P['JFC.lp_n']} receipts, {P['JFC.lp_usd']}); "
            f"{P['JFC.not_in']} is not in his own committees' filings on file.")
    if memo not in t or rec['JFC.gift_usd']['value'] != rec['OB.k_jfc_usd']['value'] or f"{P['JFC.spelled']} memo receipt spells" not in t:
        e.append('LIMITS: the memo receipts are not the record\'s')
    clerk = (f"The House's line counts the {P['D7.n']} House members with a row in the gifts study; {P['D7.seated']} were seated that day "
             "(Mark Tedford, sworn in Nov. 30, 2026, has no row).")
    note = [r for r in tsv(files['record/chambers.tsv']) if r['basis'].startswith('as the Clerk lists them') and r['chamber'] == 'House'][0]['note']
    if clerk not in t or 'Mark Tedford, sworn in Nov. 30, 2026, is seated and has no row in the study' not in note:
        e.append('LIMITS: the sentence on the Clerk\'s list is not the record\'s')
    second = (f"{P['DIFF.twice_n']} lines of {P['DIFF.conduit_each']} that only the conduit itemises make {P['DIFF.twice']}, and for each of their givers and days "
              f"the committee's own lines of that count sum to the same dollars")
    if second not in t or rec['DIFF.same_days']['value'] != 'yes' or f"one line of {P['DIFF.lobby']} is the gift of the lobbyist" not in t:
        e.append('LIMITS: the causes of the second count are not the record\'s')
    return e, len(re.findall(r'\$[0-9]', t))


def run(files, F):
    out, errs = [], []
    for name, fn in (('recount', recount), ('strings', strings), ('limits', limits)):
        e, n = fn(files)
        out.append(f'{name}: {n} items, {len(e)} faults')
        errs += e
    e, n = words(files)
    out.append(f'words: {n} text files (all but the scripts, CHECKS.md and the two manifests), {len(e)} faults')
    errs += e
    e, n = study(files, F)
    if e is None:
        out.append('study: not in the repository tree; the tables of record/ were not compared with the study\'s')
    else:
        out.append(f'study: {n[0]} tables of record/ compared with {n[1]} files of the repository, {len(e)} faults')
        errs += e
    return out, errs


def plant(files, name, old, new):
    f = dict(files)
    if old not in f[name]:
        raise SystemExit(f'planted fault cannot be placed: {old!r} not in {name}')
    f[name] = f[name].replace(old, new, 1)
    return f


GR = "lobbyist registered by Anthropic itself (in-house): $500.00, dated 2026-05-20 in that table."
FAULTS = [  # (label, file, text, the text planted in its place, a words the fault's message must hold, or '' for any fault)
    ('the sponsor\'s amount', 'record/house_members.tsv', '\tobernolte\tJay Obernolte\tR\tCA\t102257.18', '\tobernolte\tJay Obernolte\tR\tCA\t102257.19', ''),
    ('a party letter', 'record/house_members.tsv', '\tobernolte\tJay Obernolte\tR\t', '\tobernolte\tJay Obernolte\tD\t', ''),
    ('the drawn place', 'elements.tsv', 'second among House members', 'first among House members', ''),
    ('the base drawn on the other list', 'elements.tsv', '150 of the 433 House members', '149 of the 431 House members', ''),
    ('an order word on the card', 'elements.tsv', 'second among House members', 'second among House members after the bill', ''),
    ('a gift date in the sponsor\'s row', 'elements.tsv', 'have any such gift', 'have any such gift, first on Nov. 3, 2025', ''),
    ('Sec. 9(b) cut at its opening', 'elements.tsv', '"Except as provided in subsection (c), no State', '"... no State', 'WHOLE'),
    ('a word dropped in Sec. 9(b)', 'elements.tsv', 'any law, regulation, order,', 'any law, order,', 'WHOLE'),
    ('the limit dropped from Sec. 9(b)', 'elements.tsv', ' with respect to any Covered Subject Area."', '."', 'WHOLE'),
    ('another top line', 'elements.tsv', "Jay Obernolte's FRONTIER Act would bar new state obligations on AI developers in three areas.", 'H.R. 9925, the FRONTIER Act, introduced July 23, 2026 by Jay Obernolte, R-CA', 'TOP LINE'),
    ('the codes in place of the areas\' names', 'elements.tsv', '(Computer Industry; Science/Technology)', '(CPI, SCI)', ''),
    ('the bills drawn as 17', 'elements.tsv', 'one of 18 bills named', 'one of 17 bills named', ''),
    ('one more bill under one activity', 'record/lobbying_q3_own_bills.tsv', '\t1\tCPI\tComputer Industry\tH.R.5360\tHouse\n', '\t1\tCPI\tComputer Industry\tH.R.5360\tHouse\nd0b9f104-2212-4fcc-8304-5c978c366768\t1\tCPI\tComputer Industry\tH.R.5361\tHouse\n', 'BILLS'),
    ('a House bill counted as a Senate bill', 'record.tsv', 'L.bills_house\tnumber\t7\t7', 'L.bills_house\tnumber\t6\t6', 'L.bills_house'),
    ('the Senate bills counted as 12', 'record.tsv', 'L.bills_senate\tnumber\t11\t11', 'L.bills_senate\tnumber\t12\t12', 'L.bills_senate'),
    ('the bills counted as 19', 'record.tsv', 'L.bills_n\tnumber\t18\t18', 'L.bills_n\tnumber\t19\t19', 'L.bills_n'),
    ('the cents clause back on the foot', 'elements.tsv', 'House members serving Nov. 26, 2026.', 'House members serving Nov. 26, 2026. Amounts in whole dollars, cents left off.', ''),
    ('a cosponsor day changed', 'record/bill_cosponsors.tsv', '2026-10-01\tFalse', '2026-10-02\tFalse', ''),
    ('an outside filing naming H.R. 10152', 'record/lobbying_filings_2026.tsv', '\tno\tno\n', '\tno\tyes\n', ''),
    ('a gift date outside the one sentence', 'LIMITS.md', '# Limits', '# Limits\n\nHe received a gift dated 2026-05-20.', 'GIFTDATE'),
    ('a gift date with a short month', 'LIMITS.md', '# Limits', '# Limits\n\nHe received a gift on Oct. 3, 2026.', 'GIFTDATE'),
    ('a gift date before the word gift', 'LIMITS.md', '# Limits', '# Limits\n\nOn Oct. 3, 2026 he received a gift.', 'GIFTDATE'),
    ('a gift date in the next sentence', 'LIMITS.md', '# Limits', '# Limits\n\nHe received a gift. It is dated Oct. 3, 2026.', 'a date in the sentence after a gift'),
    ('a word of order between the two records', 'LIMITS.md', GR, GR.replace(' in that table.', ' in that table, later than the report.'), 'a word of order in the two records'),
    ('the lobbyist not under both activities', 'record/channels.tsv', '2026-05-20\tyes', '2026-05-20\tno', ''),
    ('a heading not in its own words', 'elements.tsv', '(3) "Frontier ai incident reporting"', '(3) "Frontier AI incident reports"', ''),
    ('the words as filed changed', 'elements.tsv', '"H.R.9925 - FRONTIER Act; provisions related to Artificial Intelligence"', '"H.R.9925 - FRONTIER Act"', ''),
    ('a foot sentence missing', 'elements.tsv', 'A lobbying report names an issue or a bill, not a position.', '', ''),
    ('one more house with a gift', 'record/house_members.tsv', '\tgomez\tJimmy Gomez\tD\tCA\t0.00', '\tgomez\tJimmy Gomez\tD\tCA\t5.00', ''),
    ('the committee\'s dollars', 'record/house_committees.tsv', '1014436.77', '1014436.78', ''),
    ('an outside report naming the bill', 'record/lobbying_reports_2026_q3.tsv', 'BALLARD PARTNERS\tANTHROPIC, PBC\t2026-10-15T20:16:51-04:00\tno\t1\tno', 'BALLARD PARTNERS\tANTHROPIC, PBC\t2026-10-15T20:16:51-04:00\tno\t1\tyes', ''),
    ('the PAC gifts counted', 'record/channels.tsv', 'anthropac_gifts.tsv\t1\t', 'anthropac_gifts.tsv\t2\t', ''),
    ('a line of the main count changed', 'record/sponsor_lines_main_count.tsv', '\t2826.5\tcampaign committee\t', '\t2826.6\tcampaign committee\t', 'OB.k_cc_usd'),
    ('a gift to the joint committee called a campaign gift', 'record/sponsor_lines_main_count.tsv', '\t10000.0\tjoint fundraising committee\t', '\t10000.0\tcampaign committee\t', 'OB.k_jfc_n'),
    ('a memo receipt changed', 'record/jfc_memo_receipts.tsv', '\tSA12\t2026-07-23\t5000.00\t', '\tSA12\t2026-07-23\t5500.00\t', 'JFC.shares'),
    ('the spelling of the giver made equal', 'record/jfc_memo_receipts.tsv', '\tHulimann, Sylvia\t', '\tHurlimann, Sylvia\t', 'JFC.spelled'),
    ('a conduit line changed', 'record/sponsor_lines_second_count.tsv', '\t2026-08-13\t3643.56\t1\tSOHLDICKSTEIN', '\t2026-08-13\t3643.57\t1\tSOHLDICKSTEIN', ''),
    ('the memo sentence with another amount', 'LIMITS.md', 'memo receipts for $25,500.00', 'memo receipts for $25,000.00', ''),
    ('the Clerk\'s sentence without the seated', 'LIMITS.md', '432 were seated that day', '431 were seated that day', 'Clerk'),
    ('a LIMITS amount not in the record', 'LIMITS.md', '# Limits', '# Limits\n\nIts members received $1,014,436.70.', ''),
    ('a LIMITS count not in the record', 'LIMITS.md', '# Limits', '# Limits\n\n31 of 54 members.', ''),
    ('a quantifier without a test', 'LIMITS.md', '# Limits', '# Limits\n\nHe is the largest of all.', ''),
    ('subsection (c) not whole', 'LIMITS.md', 'governments.', 'governments', ''),
    ('Sec. 9(d) not whole', 'LIMITS.md', 'solely a deployer of the artificial intelligence model.', 'solely a deployer.', 'S9.d'),
    ('a curly quotation mark', 'elements.tsv', '"H.R.9925', '“H.R.9925', ''),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    files = load(F)
    out, errs = run(files, F)
    for ln in out:
        print(ln)
    for x in errs:
        print('  FAULT', x)
    caught = 0
    for label, name, old, new, must in FAULTS:
        _, e = run(plant(files, name, old, new), F)
        if e and (not must or any(must in x for x in e)):
            caught += 1
        else:
            print(f'  PLANTED FAULT NOT CAUGHT: {label}')
    print(f'planted faults: {caught} of {len(FAULTS)} rejected')
    ok = not errs and caught == len(FAULTS)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
