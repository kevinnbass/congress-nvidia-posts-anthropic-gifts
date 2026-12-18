#!/usr/bin/env python3
"""Rebuilds the figures of lines.tsv and pac_lines.tsv from the repository's tables and tests them.

Part 1 (lines.tsv): each figure as the tables print it, and without the one refunded gift of Sept. 20, 2026.
Part 2 (pac_lines.tsv): the PAC's figures as the PAC's table prints them (its reports on file through Oct. 14, 2026), and with the nine
contribution lines of the PAC's next report read in (record/pac_report_2055736_lines.tsv, in the columns of the PAC's table).

Run from anywhere:  python3 -I figures/PN2-note-on-a-refunded-gift-and-a-voided-gift/build/reproduce.py
Options:  --repo <folder>   the repository's root (default: three folders above this script)
          --entry <folder>  this note's folder (default: the folder above this script's folder)
          --plant           self-test 1: one dollar is added to the conduit's refund amount in memory; the test that the receipt and the
                            refund are of the same amount must then fail
          --plant-void      self-test 2: one dollar is added to the void line's amount in memory; the test that the PAC's gift and its
                            void cancel must then fail
Reads data/money/frozen_employee_gifts.tsv, data/money/employee_lines.tsv, data/controls/employee_lines/part-01.tsv,
data/money/member_totals.tsv, data/money/anthropac_gifts.tsv, data/money/windows_all.tsv, data/members/committee_rosters.tsv,
data/committees/MA1-all-committees/seats.tsv, members.tsv and gifts_by_committee.tsv, expected/analysis_w1/member_table.tsv and
expected/analysis_w2/member_table.tsv, and lines.tsv, pac_lines.tsv and the three tables under record/ of this folder. Writes nothing.
Exit 0 when every test passes (with a self-test: when the planted fault is caught); exit 1 otherwise.
"""
import argparse, csv, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--repo', default=str(Path(__file__).resolve().parents[3]))
ap.add_argument('--entry', default=str(Path(__file__).resolve().parents[1]))
ap.add_argument('--plant', action='store_true')
ap.add_argument('--plant-void', action='store_true')
a = ap.parse_args()
REPO, ENTRY = Path(a.repo), Path(a.entry)
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
f = lambda x: float(x or 0)
M = lambda v: format(v, ',.2f')
D = lambda v: ('-$' if v < -0.004 else '$') + format(abs(v), ',.2f')
SENATOR, NUMBER, GIFT = 'B001303', 'SA11AI_837257201', 7000.0
PAC_TRAN, PAC_GIFT, CAMPAIGN, LATER = '23134225', 3500.0, 'C00843391', '2055736'

fe = rd(REPO / 'data/money/frozen_employee_gifts.tsv')
el = [r for r in rd(REPO / 'data/money/employee_lines.tsv') if r['company'] == 'anthropic' and r['channel'] == 'employees']
part = rd(REPO / 'data/controls/employee_lines/part-01.tsv')
totals = rd(REPO / 'data/money/member_totals.tsv')
key2b = {r['member_key']: r['bioguide'] for r in totals}
is_row = lambda r: r['bioguide'] == SENATOR and r['donor_filing_tran'] == NUMBER
is_line = lambda r: key2b.get(r['member_key']) == SENATOR and r['transaction'] == NUMBER
B24 = [r['bioguide'] for r in rd(REPO / 'data/members/committee_rosters.tsv') if r['committee'] == 'Senate Banking']
seats = rd(REPO / 'data/committees/MA1-all-committees/seats.tsv')
com_usd = {r['bioguide']: f(r['anthropic_employee_all']) for r in rd(REPO / 'data/committees/MA1-all-committees/members.tsv')}
com_tab = {r['code']: r for r in rd(REPO / 'data/committees/MA1-all-committees/gifts_by_committee.tsv')}
pac = rd(REPO / 'data/money/anthropac_gifts.tsv')
windows = [r for r in rd(REPO / 'data/money/windows_all.tsv') if r['company'] == 'anthropic' and r['channel'] == 'company PAC']

def main_count(rows, keep, without):
    rr = [r for r in rows if keep(r) and not (without and is_row(r))]
    return round(sum(f(r['usd']) for r in rr), 2), len({r['bioguide'] for r in rr})
def second_count(keep, without):
    by = {}
    for r in el:
        if keep(r) and not (without and is_line(r)): by[r['member_key']] = by.get(r['member_key'], 0.0) + f(r['dollars'])
    return round(sum(by.values()), 2), sum(1 for v in by.values() if v > 0.004)
def committee(code, without):
    # the committee table's own printed sum and count; the senator holds a seat on the committee and keeps a gift without this one
    seated = any(r['committee_code'] == code and r['study_bioguide'] == SENATOR for r in seats)
    usd, n = f(com_tab[code]['dollars']), int(com_tab[code]['with_any_gift'])
    if without and seated:
        usd -= GIFT
        if com_usd.get(SENATOR, 0.0) - GIFT <= 0.004: n -= 1
    return round(usd, 2), n
def groups(window, without):
    n, c = [0, 0, 0, 0], [0, 0, 0, 0]
    for r in rd(REPO / 'expected' / window / 'member_table.tsv'):
        v = f(r['anthropic_employee_all']) - (GIFT if without and r['bioguide'] == SENATOR else 0.0)
        k = 0 if v < 0.01 else 1 if v < 10000 else 2 if v < 50000 else 3
        n[k] += 1; c[k] += int(r['consensus_critical_hostile'] or 0) > 0
    return ['%d of %d' % (c[k], n[k]) for k in range(4)]
def pac_figure(rows, keep):
    # dollars: the sum of the lines; gifts: one for a contribution line, one off for a line that takes one back; members: with a sum above zero
    by, gifts = {}, 0
    for r in rows:
        if not keep(r): continue
        by[r['member_bioguide']] = by.get(r['member_bioguide'], 0.0) + f(r['amount'])
        gifts += 1 if r['kind'] == 'contribution' else -1
    return round(sum(by.values()), 2), gifts, sum(1 for v in by.values() if v > 0.004)
in24 = lambda r: r['bioguide'] in B24
k24 = {k for k, b in key2b.items() if b in B24}
FIG = {
 'senate_banking_main_all_years': lambda w: main_count(fe, in24, w),
 'senate_banking_main_since_2026': lambda w: main_count(fe, lambda r: in24(r) and r['date'] >= '2026-01-01', w),
 'senate_banking_main_to_campaign_committees': lambda w: main_count(fe, lambda r: in24(r) and r['kind'] == 'campaign committee', w),
 'senate_banking_second_count_since_2026': lambda w: second_count(lambda r: r['member_key'] in k24 and r['date'] >= '2026-01-01', w),
 'senate_banking_second_count_since_2025': lambda w: second_count(lambda r: r['member_key'] in k24 and r['date'] >= '2025-01-01', w),
 'all_members_main_all_years': lambda w: main_count(fe, lambda r: True, w),
 'all_members_second_count_since_2025': lambda w: second_count(lambda r: r['date'] >= '2025-01-01', w),
 'the_senator_main_all_years': lambda w: main_count(fe, lambda r: r['bioguide'] == SENATOR, w),
 'committee_SSCM_main_all_years': lambda w: committee('SSCM', w),
 'committee_SSEV_main_all_years': lambda w: committee('SSEV', w),
 'committee_SSHR_main_all_years': lambda w: committee('SSHR', w),
}
GRP = {'month_one_above_0_to_under_10000': ('analysis_w1', 1), 'month_one_10000_to_under_50000': ('analysis_w1', 2),
       'hearing_week_above_0_to_under_10000': ('analysis_w2', 1), 'hearing_week_10000_to_under_50000': ('analysis_w2', 2)}
PAC = {'pac_senate_banking': lambda r: r['member_bioguide'] in B24, 'pac_the_senator': lambda r: r['member_bioguide'] == SENATOR, 'pac_all_members': lambda r: True}

def run(planted, planted_void):
    res = []
    def t(ok, label):
        res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + label)
    print('== 1. The refunded gift of Sept. 20, 2026')
    rows = [r for r in fe if is_row(r)]
    t(len(rows) == 1 and rows[0]['date'] == '2026-09-20' and f(rows[0]['usd']) == GIFT and rows[0]['kind'] == 'campaign committee'
      and rows[0]['allocation_type'] == 'conduit' and rows[0]['donor_filing_file'] == '2033365',
      'the main count holds the gift once: %s, $%s, %s, taken from the conduit\'s report %s, line %s' % (
          rows[0]['date'] if rows else '-', M(f(rows[0]['usd'])) if rows else '-', rows[0]['kind'] if rows else '-', rows[0]['donor_filing_file'] if rows else '-', NUMBER))
    l2 = [r for r in el if is_line(r)]; l3 = [r for r in part if r.get('transaction') == NUMBER and r.get('company') == 'anthropic']
    t(len(l2) == 1 and f(l2[0]['dollars']) == GIFT and len(l3) == 1, 'the second count holds the same receipt line once ($%s), and so does its copy under data/controls (%d)' % (M(f(l2[0]['dollars'])) if l2 else '-', len(l3)))
    cl = rd(ENTRY / 'record/conduit_lines.tsv')
    rec = [r for r in cl if r['line_type'] == 'SA11AI']; ref = [r for r in cl if r['line_type'] == 'SB28A']
    amt = f(ref[0]['amount']) + (1.0 if planted else 0.0) if ref else None
    t(len(cl) == 2 and len(rec) == 1 and len(ref) == 1 and rec[0]['transaction_id'] == NUMBER and ref[0]['transaction_id'] == NUMBER.replace('SA11AI', 'SB28A')
      and rec[0]['date'] == ref[0]['date'] == '2026-09-20' and f(rec[0]['amount']) == amt == GIFT,
      'the conduit\'s report lists the receipt and its refund under one number, on one day, for one amount: received $%s, refunded $%s' % (M(f(rec[0]['amount'])) if rec else '-', M(amt) if ref else '-'))
    lines = {r['figure']: r for r in rd(ENTRY / 'lines.tsv')}
    t(set(lines) == set(FIG) | set(GRP), 'lines.tsv holds the %d figures this script rebuilds (%d)' % (len(FIG) + len(GRP), len(lines)))
    for k, fn in FIG.items():
        (u0, n0), (u1, n1) = fn(False), fn(True)
        r = lines.get(k, {})
        ok = bool(r) and abs(f(r['as_the_tables_print_it']) - u0) < 0.005 and int(r['members_as_printed']) == n0 and abs(f(r['without_the_gift']) - u1) < 0.005 and int(r['members_without']) == n1 and abs(u0 - u1 - GIFT) < 0.005
        t(ok, '%s: $%s to %d as the tables print it; $%s to %d without the gift' % (k, M(u0), n0, M(u1), n1))
    for code in ('SSCM', 'SSEV', 'SSHR'):
        t(any(r['committee_code'] == code and r['study_bioguide'] == SENATOR for r in seats) and abs(com_usd.get(SENATOR, 0.0) - 12000.0) < 0.005,
          'the committee table seats the senator on %s and counts $%s for the senator' % (code, M(com_usd.get(SENATOR, 0.0))))
    for k, (w, i) in GRP.items():
        g0, g1 = groups(w, False)[i], groups(w, True)[i]
        r = lines.get(k, {})
        t(bool(r) and r['as_the_tables_print_it'] == g0 and r['without_the_gift'] == g1, '%s: %s posted criticism as the tables print it; %s without the gift' % (k, g0, g1))
    for w in ('analysis_w1', 'analysis_w2'):
        g0, g1 = groups(w, False), groups(w, True)
        t(g0[0] == g1[0] and g0[3] == g1[3], '%s: the groups at $0 (%s) and at $50,000 or more (%s) are the same with and without the gift' % (w, g0[0], g0[3]))

    print('== 2. The gift of the PAC listed as void on Oct. 21, 2026')
    g = [r for r in pac if r['tran'] == PAC_TRAN]
    t(len(g) == 1 and g[0]['date'] == '2026-08-06' and f(g[0]['amount']) == PAC_GIFT and g[0]['kind'] == 'contribution' and g[0]['recipient_id'] == CAMPAIGN
      and g[0]['member_bioguide'] == SENATOR and g[0]['file'] == '2013792' and not any(r['file'] == LATER for r in pac),
      'the PAC\'s table holds the gift once: %s, $%s, report %s, line %s, transaction %s; no row of the table is from report %s' % (
          g[0]['date'] if g else '-', M(f(g[0]['amount'])) if g else '-', g[0]['file'] if g else '-', g[0]['line_no'] if g else '-', PAC_TRAN, LATER))
    later = rd(ENTRY / 'record/pac_report_2055736_lines.tsv')
    v = [r for r in later if r['recipient_id'] == CAMPAIGN]
    vamt = f(v[0]['amount']) + (1.0 if planted_void else 0.0) if v else None
    t(len(later) == 9 and all(r['file'] == LATER and r['line'] == 'SB23' and r['date'] == '2026-10-21' for r in later) and len(v) == 1 and v[0]['kind'] == 'void'
      and v[0]['purpose'] == 'Void - Lisa Blunt Rochester For Senate' and g and abs(f(g[0]['amount']) + vamt) < 0.005,
      'the PAC\'s next report (%s) has nine contribution lines; one is for the same committee, dated %s, "%s": the gift %s and that line %s cancel' % (
          LATER, v[0]['date'] if v else '-', v[0]['purpose'] if v else '-', D(f(g[0]['amount'])) if g else '-', D(vamt) if v else '-'))
    t(sum(1 for r in later if r['member_bioguide'] in B24) == 1 and sum(1 for r in later if r['kind'] == 'void') == 5 and sum(1 for r in later if r['kind'] == 'contribution') == 4,
      'of the nine lines, five take a gift back and four are gifts (net %s); one of the nine is for a member of the Senate Banking Committee: this void' % D(sum(f(r['amount']) for r in later)))
    u, n, m = pac_figure(pac, lambda r: True)
    t(len(windows) == 3 and all(abs(f(w['dollars']) - u) < 0.005 and int(w['gifts']) == n and int(w['members']) == m and w['on_file_through'] == '2026-10-14' for w in windows),
      'data/money/windows_all.tsv prints the PAC\'s line as the table\'s rows give it: $%s in %d gifts to %d members, on file through %s' % (M(u), n, m, windows[0]['on_file_through'] if windows else '-'))
    plines = {r['figure']: r for r in rd(ENTRY / 'pac_lines.tsv')}
    t(set(plines) == set(PAC), 'pac_lines.tsv holds the %d figures this script rebuilds (%d)' % (len(PAC), len(plines)))
    for k, keep in PAC.items():
        (u0, n0, m0), (u1, n1, m1) = pac_figure(pac, keep), pac_figure(pac + later, keep)
        r = plines.get(k, {})
        ok = (bool(r) and abs(f(r['dollars_as_printed']) - u0) < 0.005 and int(r['gifts_as_printed']) == n0 and int(r['members_as_printed']) == m0
              and abs(f(r['dollars_with_the_later_report']) - u1) < 0.005 and int(r['gifts_with']) == n1 and int(r['members_with']) == m1)
        t(ok, '%s: $%s in %d gifts to %d as the PAC\'s table prints it; $%s in %d gifts to %d with the later report' % (k, M(u0), n0, m0, M(u1), n1, m1))
    mine = [r for r in totals if r['bioguide'] == SENATOR]
    t(len(mine) == 1 and all(abs(f(mine[0][c]) - PAC_GIFT) < 0.005 for c in ('anthropic_pac', 'anthropic_pac_since_2025', 'anthropic_pac_since_2026')),
      'data/money/member_totals.tsv prints $%s for the senator in its three PAC columns' % (M(f(mine[0]['anthropic_pac'])) if mine else '-'))
    at = rd(ENTRY / 'record/pac_gifts_to_the_committee_at_the_recipients.tsv')
    by_c = {}
    for r in pac:
        if r['member_bioguide'] in B24: by_c[r['recipient_id']] = by_c.get(r['recipient_id'], 0.0) + f(r['amount'])
    same = {r['recipient_id']: f(r['pac_table_usd']) for r in at} == {k: round(x, 2) for k, x in by_c.items()}
    listed = [r for r in at if abs(f(r['recipient_lists_received_usd']) - f(r['recipient_lists_taken_back_usd']) - f(r['pac_table_usd'])) < 0.005]
    absent = [r for r in at if f(r['recipient_lists_received_usd']) == 0.0]
    t(same and len(at) == 12 and len(listed) == 8 and len(absent) == 4 and len(listed) + len(absent) == len(at) and any(r['recipient_id'] == CAMPAIGN for r in absent),
      'of the PAC\'s %d gifts to members of the committee ($%s), the recipients\' own reports on file list %d; %d are not listed there ($%s), this gift among them' % (
          len(at), M(sum(by_c.values())), len(listed), len(absent), M(sum(f(r['pac_table_usd']) for r in absent))))

    print('== 3. Both together, the 24 members of the Senate Banking Committee')
    tot24 = [r for r in totals if r['bioguide'] in B24]
    e0, p0, l0 = (sum(f(r[c]) for r in tot24) for c in ('anthropic_employee_all', 'anthropic_pac', 'anthropic_lobbyist'))
    any0 = sum(1 for r in tot24 if f(r['anthropic_employee_all']) + f(r['anthropic_pac']) + f(r['anthropic_lobbyist']) > 0.004)
    any1 = sum(1 for r in tot24 if f(r['anthropic_employee_all']) + f(r['anthropic_pac']) + f(r['anthropic_lobbyist']) - ((GIFT + PAC_GIFT) if r['bioguide'] == SENATOR else 0.0) > 0.004)
    e1 = main_count(fe, in24, True)[0]; p1 = pac_figure(pac + later, PAC['pac_senate_banking'])[0]
    t(len(tot24) == 24 and abs(e0 - main_count(fe, in24, False)[0]) < 0.005 and abs(p0 - pac_figure(pac, PAC['pac_senate_banking'])[0]) < 0.005 and abs((e0 + p0 + l0) - (e1 + p1 + l0) - GIFT - PAC_GIFT) < 0.005,
      'the three lines together: $%s as the tables print them (employees $%s, the PAC $%s, lobbyists $%s); $%s with both gifts out (employees $%s, the PAC $%s, lobbyists $%s)' % (
          M(e0 + p0 + l0), M(e0), M(p0), M(l0), M(e1 + p1 + l0), M(e1), M(p1), M(l0)))
    t(any0 == any1, 'senators of the 24 with any of the three lines: %d as the tables print them; %d with both gifts out (the senator keeps $%s from an employee and $%s from lobbyists)' % (
          any0, any1, M(f(mine[0]['anthropic_employee_all']) - GIFT) if mine else '-', M(f(mine[0]['anthropic_lobbyist'])) if mine else '-'))
    print('== 4. Three later refunds for other members (taken out of no figure above)')
    tb = rd(ENTRY / 'record/take_backs_for_other_members.tsv')
    tot = {r['bioguide']: r for r in totals}
    t(len(tb) == 3 and all(r['bioguide'] in tot and r['bioguide'] not in B24 for r in tb),
      'record/take_backs_for_other_members.tsv holds three refund lines, none for a member of the Senate Banking Committee: %s' % '; '.join(
          '%s $%s (%s, %s line %s)' % (r['member'], M(f(r['amount'])), r['date'], r['filing'], r['line_number_in_the_filing']) for r in tb))
    held = [r for r in tb if r['bioguide'] in tot and abs(f(tot[r['bioguide']]['anthropic_employee_all']) - f(r['employees_usd_in_the_table'])) < 0.005
            and abs(f(r['employees_usd_in_the_table']) - f(r['amount']) - f(r['with_the_take_back_off'])) < 0.005 and f(r['with_the_take_back_off']) > 0.004]
    t(len(held) == len(tb) == 3, 'data/money/member_totals.tsv prints for each of the three the sum the record gives, and each keeps gifts with the refund off: %s' % '; '.join(
          '%s $%s, $%s with it off' % (r['member'], M(f(r['employees_usd_in_the_table'])), M(f(r['with_the_take_back_off']))) for r in tb))
    off = round(sum(f(r['amount']) for r in tb), 2)
    (u0, n0), (u1, n1) = FIG['all_members_main_all_years'](False), FIG['all_members_main_all_years'](True)
    t(abs(off - 6000.0) < 0.005 and n0 == n1, 'the three together: $%s; all members, main count, all years: $%s to %d as the tables print it; $%s to %d without the refunded gift of part 1; $%s to %d with the three later refunds off as well' % (
          M(off), M(u0), n0, M(u1), n1, M(u1 - off), n1))
    return res
res = run(a.plant, a.plant_void)
if a.plant or a.plant_void:
    caught = not all(res)
    print('SELF-TEST: the planted dollar %s' % ('is caught (a FAIL line above)' if caught else 'IS NOT CAUGHT'))
    sys.exit(0 if caught else 1)
print('RESULT: %s (%d tests)' % ('PASS' if all(res) else 'FAIL', len(res)))
sys.exit(0 if all(res) else 1)
