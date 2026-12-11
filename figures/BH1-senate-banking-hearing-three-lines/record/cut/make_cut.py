#!/usr/bin/env python3
"""Senate Banking: three lines of gifts, after two corrections. A cut of the public tables, made by this one script.

Run:  python3 -I -B make_cut.py <clone of the public repository at the commit named below> <the corrections folder> <a new output folder>

It reads five published tables and three files of the published entry BR1, applies the two corrections that the corrections folder
holds (one line of the employees' table left out; nine lines of the PAC's later report added), and writes the tables of this cut.
Nothing is typed: every figure in the tables, in README.md and in SUMMARY.txt is counted here. Every check below must hold or
nothing is written. Counted by script; not checked by a person.
"""
import collections, hashlib, os, shutil, sys
from decimal import Decimal as D, ROUND_HALF_UP

REPO, CORR, OUT = sys.argv[1:4]
if os.path.exists(OUT): sys.exit('the output folder exists already: ' + OUT)
REPO_NAME = 'github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts'
COMMIT = '213a9712508fa6bfa7d3a1d5ed26094a33262aae'
BR1 = 'figures/BR1-blunt-rochester-campaign-refunds'
COMMITTEE = 'Senate Banking'
SECOND_GROUP_LEAVES_OUT = 'Tina Smith'   # the second group of this cut is the 24 without this member; why is the entry's to show (see README)
DATE_LINE = '2025-12-03'
INPUTS = collections.OrderedDict([
    ('T1', ('data/members/committee_rosters.tsv', 'a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df', 'the committee rosters of the study')),
    ('T2', ('data/members/members.tsv', '0d5968a0f4c92d5fcf0c8488ec67c3f04d985fb862991c5129c43716a2717b2b', 'the 533 members serving on Nov. 26, 2026')),
    ('T3', ('data/money/frozen_employee_gifts.tsv', '4b8c42a28924a692ee10769dc1851f2083369a5ac38f8b4dc737f970d160a6d7', 'gifts from people who list Anthropic as their employer, line by line')),
    ('T4', ('data/money/anthropac_gifts.tsv', '09ec25ca32b28dd71f272e5f94dc1483260969a9c7bc41bf92b8d274108ca37c', "the PAC's lines to members' committees, from the PAC's own reports")),
    ('T5', ('data/money/anthropic_lobbyist_gifts.tsv', '094483200eb018163985e066a89c0ae394ac9e594c1bd9a57388115710c28c77', "lobbyists' gifts (form LD-203) in quarters when a lobbying filing for Anthropic names the lobbyist")),
    ('T6', (BR1 + '/record/conduit_lines.tsv', '125022e19eacb55d5b998827299824e12941e28524dfa2d64c68902a314f7c57', "the conduit's lines in its report FEC-2033365, as the published entry BR1 holds them")),
    ('T7', (BR1 + '/record/not_shown_refunded.tsv', '45f7618f231512e5b68c1fe3c8feeea35d6bb7017e7681b38c8ce8c52b55a5ae', "the PAC's two lines to the campaign, as the published entry BR1 holds them")),
    ('T8', (BR1 + '/sources.tsv', '9508578f305d4a09d9e909b4c6d35d35dd5a05aea86c81f22868c98be5d3c88e', 'the filings the published entry BR1 read, each with the sha256 of the copy read')),
])
CORRECTIONS = collections.OrderedDict([
    ('C1', ('employees_line_left_out.tsv', '4c3e46c78cf8bc7a03e29f7233f9c660499a09213fb15d102bc3b2f6f07ef3bb', "the one line of the published employees' table that this cut leaves out")),
    ('C2', ('pac_report_FEC-2055736_lines.tsv', 'bebdb325e19befd2bfea675617d3df3a23b3be50bfdd21d94617eecca2276eb2', "nine lines of the PAC's report FEC-2055736, in the columns of the published PAC table")),
    ('C3', ('take_backs_for_other_members.tsv', 'a30024f966d1cf1f4a495b47247eafca4d9da3ba2b35efcbf9b42db2e7f1f4b3', "three take-backs of employees' gifts for members outside the committee, as the committees' own reports list them")),
])

checks = []
def need(ok, text):
    checks.append(('PASS ' if ok else 'FAIL ') + text)
    return ok
def table(path, want_sha):
    raw = open(path, 'rb').read()
    got = hashlib.sha256(raw).hexdigest()
    if got != want_sha: sys.exit('NOT THE FILE THIS CUT WAS MADE FROM: %s has sha256 %s, expected %s' % (path, got, want_sha))
    ls = raw.decode('utf-8').split('\n')
    assert ls[-1] == '', path
    head = ls[0].split('\t'); body = ls[1:-1]
    rows = []
    for l in body:
        c = l.split('\t'); assert len(c) == len(head), (path, l[:80])
        rows.append(dict(zip(head, c)))
    return head, body, rows
T = {k: table(os.path.join(REPO, p), s) for k, (p, s, w) in INPUTS.items()}
C = {k: table(os.path.join(CORR, p), s) for k, (p, s, w) in CORRECTIONS.items()}
money = lambda v: '$' + format(v, ',.2f')
plain = lambda v: format(v, '.2f')
pct = lambda a, b: str((D(100) * a / b).quantize(D('0.1'), rounding=ROUND_HALF_UP))

# ---- the two corrections ----
need(T['T3'][0] == C['C1'][0] and len(C['C1'][1]) == 1 and T['T3'][1].count(C['C1'][1][0]) == 1,
     "the line left out stands exactly once in the published employees' table, cell for cell")
left = C['C1'][2][0]
emp_pub = T['T3'][2]
emp_lines = [l for l in T['T3'][1] if l != C['C1'][1][0]]
emp = [dict(zip(T['T3'][0], l.split('\t'))) for l in emp_lines]
need(T['T4'][0] == C['C2'][0] and len(C['C2'][1]) == 9 and not set(C['C2'][1]) & set(T['T4'][1]) and all(r['file'] == '2055736' for r in C['C2'][2])
     and not any(r['file'] == '2055736' for r in T['T4'][2]),
     "the nine added lines are lines of report FEC-2055736, and the published PAC table holds no line of that report")
pac_pub = T['T4'][2]
pac = [dict(r, read_from='T4') for r in T['T4'][2]] + [dict(r, read_from='C2') for r in C['C2'][2]]
pac_lines = [('T4', l) for l in T['T4'][1]] + [('C2', l) for l in C['C2'][1]]
lob = T['T5'][2]; lob_lines = T['T5'][1]

# ---- the roster ----
ros = [r for r in T['T1'][2] if r['committee'] == COMMITTEE]
mem = {r['bioguide']: r for r in T['T2'][2]}
B = [r['bioguide'] for r in ros]
name = {r['bioguide']: r['member'] for r in ros}
need(len(B) == 24 and len(set(B)) == 24 and all(mem[b]['chamber'] == 'Senate' for b in B) and all(r['in_serving_cohort'] == 'yes' for r in ros),
     'the roster lists 24 members, each a senator of the 533')
need(sum(1 for b in B if name[b] == SECOND_GROUP_LEAVES_OUT) == 1, 'the member the second group leaves out is on the roster once')
B23 = [b for b in B if name[b] != SECOND_GROUP_LEAVES_OUT]
GROUPS = [('the 24 members', B), ('the 24 without ' + SECOND_GROUP_LEAVES_OUT, B23)]

def sums(rows, key, amt, split=None):
    tot = collections.defaultdict(D); part = collections.defaultdict(lambda: collections.defaultdict(D)); n = collections.Counter()
    for r in rows:
        tot[r[key]] += D(r[amt]); n[r[key]] += 1
        if split: part[r[key]][r[split]] += D(r[amt])
    return tot, part, n
E, EK, EN = sums(emp, 'bioguide', 'usd', 'kind')
P, PK, PN = sums(pac, 'member_bioguide', 'amount', 'recipient_type')
L, _, LN = sums(lob, 'bioguide', 'amount_usd')
E0, _, _ = sums(emp_pub, 'bioguide', 'usd'); P0, _, _ = sums(pac_pub, 'member_bioguide', 'amount')
need(not ({r['bioguide'] for r in emp} | {r['member_bioguide'] for r in pac} | {r['bioguide'] for r in lob}) - set(mem), 'every line of the three tables is keyed to one of the 533 members')
need(all(D(r['usd']) > 0 for r in emp) and all(D(r['amount_usd']) > 0 for r in lob), "no line of the employees' or the lobbyists' table is zero or negative")
EKINDS = ['campaign committee', 'joint fundraising committee', 'leadership PAC']
PKINDS = ['candidate committee', 'leadership PAC']
need({r['kind'] for r in emp if r['bioguide'] in B} <= set(EKINDS) and {r['recipient_type'] for r in pac if r['member_bioguide'] in B} <= set(PKINDS),
     'the kinds of committee on the lines of the 24 are the kinds this cut names')
has = lambda c, b: c.get(b, D(0)) > 0
anyof = lambda b: has(E, b) or has(P, b) or has(L, b)

def group_figures(S):
    g = {}
    g['emp'] = (sum(E.get(b, D(0)) for b in S), [b for b in S if has(E, b)])
    g['pac'] = (sum(P.get(b, D(0)) for b in S), [b for b in S if has(P, b)])
    g['lob'] = (sum(L.get(b, D(0)) for b in S), [b for b in S if has(L, b)])
    g['three'] = g['emp'][0] + g['pac'][0] + g['lob'][0]
    g['any'] = [b for b in S if anyof(b)]; g['none'] = [b for b in S if not anyof(b)]
    g['emp_or_pac'] = [b for b in S if has(E, b) or has(P, b)]
    late = (sum(D(r['usd']) for r in emp if r['bioguide'] in S and r['date'] >= DATE_LINE) + sum(D(r['amount']) for r in pac if r['member_bioguide'] in S and r['date'] >= DATE_LINE)
            + sum(D(r['amount_usd']) for r in lob if r['bioguide'] in S and r['date'] >= DATE_LINE))
    g['late'] = late
    g['ekind'] = {k: (sum(EK[b].get(k, D(0)) for b in S if b in EK), [b for b in S if b in EK and EK[b].get(k, D(0)) > 0], sum(1 for r in emp if r['bioguide'] in S and r['kind'] == k)) for k in EKINDS}
    g['pkind'] = {k: (sum(PK[b].get(k, D(0)) for b in S if b in PK), [b for b in S if b in PK and PK[b].get(k, D(0)) > 0], sum(1 for r in pac if r['member_bioguide'] in S and r['recipient_type'] == k)) for k in PKINDS}
    g['emp_pub'] = (sum(E0.get(b, D(0)) for b in S), [b for b in S if has(E0, b)])
    g['pac_pub'] = (sum(P0.get(b, D(0)) for b in S), [b for b in S if has(P0, b)])
    return g
G24, G23 = group_figures(B), group_figures(B23)

# ---- the figures this cut must give (they are the figures of the earlier count of the same tables; a different result stops the run) ----
need(len(G23['any']) == 19 and len(G24['any']) == 20 and len(G23['none']) == 4 and len(G23['emp_or_pac']) == 18, 'with any of the three lines: 19 of the 23, 20 of the 24; four of the 23 with none; 18 of the 23 with employees\' or the PAC\'s')
need(G23['emp'][0] == D('1093940.00') and len(G23['emp'][1]) == 17 and G24['emp'][0] == G23['emp'][0] and len(G24['emp'][1]) == 17, "employees' line: $1,093,940.00 to 17 senators (the 23 and the 24)")
need(G23['pac'][0] == D('26500.00') and len(G23['pac'][1]) == 11 and G24['pac'][0] == G23['pac'][0], "the PAC's line: $26,500.00 to 11 senators (the 23 and the 24)")
need(G24['pkind']['candidate committee'][0] == D('23000.00') and len(G24['pkind']['candidate committee'][1]) == 10 and G24['pkind']['leadership PAC'][0] == D('3500.00')
     and [name[b] for b in G24['pkind']['leadership PAC'][1]] == ['Katie Boyd Britt'], 'the PAC to candidate committees $23,000.00 to 10; to a leadership PAC $3,500.00 (Katie Boyd Britt)')
need(G23['lob'][0] == D('74800.00') and G24['lob'][0] == D('75800.00'), "lobbyists' line: $74,800.00 (the 23), $75,800.00 (the 24)")
need(G23['three'] == D('1195240.00') and G24['three'] == D('1196240.00'), 'the three lines together: $1,195,240.00 (the 23), $1,196,240.00 (the 24)')
need(G23['late'] == D('1114600.00') and pct(G23['late'], G23['three']) == '93.3', 'the three lines, the 23, dated Dec. 3, 2025 or later: $1,114,600.00 (93.3%)')
need(G23['emp_pub'][0] == D('1100940.00') and len(G23['emp_pub'][1]) == 17 and G23['pac_pub'][0] == D('30000.00') and len(G23['pac_pub'][1]) == 12,
     "the published tables as they stand: employees $1,100,940.00 to 17, the PAC $30,000.00 to 12")
br = [b for b in B if name[b] == 'Lisa Blunt Rochester'][0]
need((E[br], P[br], L[br]) == (D('5000.00'), D('0.00'), D('5000.00')) and (E0[br], P0[br]) == (D('12000.00'), D('3500.00')),
     'Lisa Blunt Rochester: employees $5,000.00, the PAC $0.00, lobbyists $5,000.00 (the published tables: $12,000.00 and $3,500.00)')
need(sum(G24['ekind'][k][0] for k in EKINDS) == G24['emp'][0] and all(G24['ekind'][k] == G23['ekind'][k] for k in EKINDS), "the employees' line by kind of committee adds to the line; the same for the 23 and the 24")
need(all(r['registrant'].upper().find('ANTHROPIC') < 0 for r in lob if r['bioguide'] in B), "no lobbyist line of the 24 names Anthropic itself as the registrant (all are of outside firms)")

# ---- every member: who has a gift on which line ----
allm = [r['bioguide'] for r in T['T2'][2]]
need(len(allm) == 533 and collections.Counter(mem[b]['chamber'] for b in allm) == {'House': 433, 'Senate': 100}, 'the 533 members: 100 senators and 433 House members')
sen = [b for b in allm if mem[b]['chamber'] == 'Senate']; hou = [b for b in allm if mem[b]['chamber'] == 'House']
need(set(B) <= set(sen), 'the 24 are among the 100 senators')
RATE_GROUPS = [('Senate Banking, the 24 members', B), ('Senate Banking, the 24 without ' + SECOND_GROUP_LEAVES_OUT, B23), ('the Senate, 100 senators', sen),
               ('the Senate without the 24', [b for b in sen if b not in B]), ('the House, 433 members', hou), ('Congress, 533 members', allm)]
def rate(S):
    return collections.OrderedDict([('members', len(S)), ('any', sum(1 for b in S if anyof(b))), ('emp', sum(1 for b in S if has(E, b))), ('pac', sum(1 for b in S if has(P, b))),
                                    ('lob', sum(1 for b in S if has(L, b))), ('emp_or_pac', sum(1 for b in S if has(E, b) or has(P, b)))])
RATES = [(lab, rate(S)) for lab, S in RATE_GROUPS]
R = dict(RATES)
need(R['Congress, 533 members']['any'] == 310 and R['Congress, 533 members']['emp'] == 212 and R['the Senate, 100 senators']['emp'] == 62 and R['the House, 433 members']['emp'] == 150,
     'all members: 310 of 533 with any of the three lines; 212 with an employee\'s gift (62 of 100 senators, 150 of 433 House members)')
need(sum(P.values()) == D('215000.00') and R['Congress, 533 members']['pac'] == 87 and sum(1 if r['kind'] == 'contribution' else -1 for r in pac) == 93,
     'all members: the PAC $215,000.00, 93 gifts counted as its contribution lines less its other lines, to 87 members')
inhouse = [r for r in lob if 'ANTHROPIC' in r['registrant'].upper()]
only_inhouse = [b for b in {r['bioguide'] for r in inhouse} if not has(E, b) and not has(P, b) and not any(D(r['amount_usd']) > 0 for r in lob if r['bioguide'] == b and 'ANTHROPIC' not in r['registrant'].upper())]

# ---- three take-backs for members outside the committee: no count moves ----
tb = []
for r in C['C3'][2]:
    b = r['bioguide']
    ok = mem[b]['name'] == r['member'] and b not in B and E[b] - D(r['amount']) > 0
    need(ok, "%s is outside the committee and keeps employees' gifts above zero with the take-back off (%s less %s)" % (r['member'], money(E[b]), money(D(r['amount']))))
    tb.append(dict(r, employees_usd_in_the_table=plain(E[b]), with_the_take_back_off=plain(E[b] - D(r['amount']))))

# ---- the two lines left out, with the filings that take them back (from the published entry BR1) ----
src = {r['source_id']: r for r in T['T8'][2]}
cl = {r['line_number_in_the_filing']: r for r in T['T6'][2]}
receipt = [r for r in T['T6'][2] if r['form_type'] == 'SA11AI' and r['transaction_id'] == left['donor_filing_tran']]
need(left['donor_filing_file'] == '2033365' and len(receipt) == 1 and D(receipt[0]['amount']) == D(left['usd']) == D('7000.00') and receipt[0]['date'] == left['date'] == '2026-09-20'
     and left['bioguide'] == br and left['kind'] == 'campaign committee', "the line left out is the conduit's receipt line of Sept. 20, 2026 ($7,000.00) in report FEC-2033365, earmarked for the senator's campaign committee")
refund = [r for r in T['T6'][2] if r['form_type'] == 'SB28A' and r['transaction_id'].split('_')[-1] == left['donor_filing_tran'].split('_')[-1]]
need(len(refund) == 1 and D(refund[0]['amount']) == D('7000.00') and refund[0]['date'] == '2026-09-20' and refund[0]['memo_or_purpose'] == 'Contribution Refund'
     and (refund[0]['last_name_as_filed'], refund[0]['first_name_as_filed']) == (receipt[0]['last_name_as_filed'], receipt[0]['first_name_as_filed']),
     'the same report lists a refund line of the same amount, the same day, to the same name, with the same number in its transaction id')
ns = {r['what']: r for r in T['T7'][2]}
pgift, pvoid = ns['the PAC to the campaign'], ns["the PAC's later line to the campaign, a negative amount"]
mine_gift = [r for r in pac if r['member_bioguide'] == br and r['kind'] == 'contribution']; mine_void = [r for r in pac if r['member_bioguide'] == br and r['kind'] == 'void']
need(len(mine_gift) == 1 and len(mine_void) == 1 and (mine_gift[0]['file'], mine_gift[0]['line_no'], mine_gift[0]['tran'], mine_gift[0]['date'], D(mine_gift[0]['amount'])) ==
     (pgift['filing_number'], pgift['line_number_in_the_filing'], pgift['transaction_id'], pgift['date'], D(pgift['amount'])) == ('2013792', '102', '23134225', '2026-08-06', D('3500.00')),
     "the PAC's gift of Aug. 6, 2026 ($3,500.00) is line 102 of its report FEC-2013792, in the PAC table and in BR1's record alike")
need((mine_void[0]['file'], mine_void[0]['line_no'], mine_void[0]['tran'], mine_void[0]['date'], D(mine_void[0]['amount'])) ==
     (pvoid['filing_number'], pvoid['line_number_in_the_filing'], pvoid['transaction_id'], pvoid['date'], D(pvoid['amount'])) == ('2055736', '103', '23423369', '2026-10-21', D('-3500.00'))
     and mine_void[0]['purpose'] == 'Void - Lisa Blunt Rochester For Senate' and mine_void[0]['read_from'] == 'C2',
     "the PAC's line of Oct. 21, 2026 (-$3,500.00, purpose 'Void - Lisa Blunt Rochester For Senate') is line 103 of its report FEC-2055736, in the added lines and in BR1's record alike")
def filing(fid): return src[fid]['public_address'], src[fid]['sha256_of_the_saved_copy_read']
LEFT_HEAD = ['line', 'senator', 'what', 'filing', 'filer', 'form_type', 'line_number_in_the_filing', 'transaction_id', 'date', 'amount', 'name_or_payee_as_filed', 'memo_or_purpose_as_filed',
             'address_of_the_filing', 'sha256_of_the_copy_of_the_filing_that_BR1_read', 'read_from']
LEFT = [
    ["employees'", name[br], "the gift, as the published employees' table holds it (left out of this cut)", 'FEC-2033365', 'ActBlue (C00401224), the conduit', receipt[0]['form_type'], receipt[0]['line_number_in_the_filing'],
     receipt[0]['transaction_id'], receipt[0]['date'], receipt[0]['amount'], receipt[0]['last_name_as_filed'] + ', ' + receipt[0]['first_name_as_filed'], receipt[0]['memo_or_purpose']] + list(filing('FEC-2033365')) + ['T6; C1'],
    ["employees'", name[br], 'the line that takes it back', 'FEC-2033365', 'ActBlue (C00401224), the conduit', refund[0]['form_type'], refund[0]['line_number_in_the_filing'],
     refund[0]['transaction_id'], refund[0]['date'], refund[0]['amount'], refund[0]['last_name_as_filed'] + ', ' + refund[0]['first_name_as_filed'], refund[0]['memo_or_purpose']] + list(filing('FEC-2033365')) + ['T6'],
    ["the PAC's", name[br], "the gift, as the published PAC table holds it (in pac_lines.tsv, with the line below it: together $0.00)", 'FEC-2013792', pgift['payer'], pgift['form_type'], pgift['line_number_in_the_filing'],
     pgift['transaction_id'], pgift['date'], pgift['amount'], pgift['payee'], mine_gift[0]['purpose']] + list(filing('FEC-2013792')) + ['T7; T4'],
    ["the PAC's", name[br], 'the line that takes it back', 'FEC-2055736', pvoid['payer'], pvoid['form_type'], pvoid['line_number_in_the_filing'],
     pvoid['transaction_id'], pvoid['date'], pvoid['amount'], pvoid['payee'], mine_void[0]['purpose']] + list(filing('FEC-2055736')) + ['T7; C2'],
]

bad = [c for c in checks if c.startswith('FAIL')]
if bad:
    print('\n'.join(checks)); sys.exit('NOTHING WRITTEN: %d checks failed' % len(bad))

# ================= writing =================
os.makedirs(os.path.join(OUT, 'corrections'))
def put(rel, text):
    with open(os.path.join(OUT, rel), 'w', encoding='utf-8', newline='') as fh: fh.write(text)
def tsv(rel, head, rows): put(rel, '\t'.join(head) + '\n' + ''.join('\t'.join(str(c) for c in r) + '\n' for r in rows))
for k, (p, s, w) in CORRECTIONS.items(): shutil.copyfile(os.path.join(CORR, p), os.path.join(OUT, 'corrections', p))
shutil.copyfile(os.path.abspath(__file__), os.path.join(OUT, 'make_cut.py'))

tsv('sources.tsv', ['source_id', 'what', 'where', 'sha256', 'data_lines'],
    [[k, w, 'the public repository %s at commit %s: %s' % (REPO_NAME, COMMIT, p), s, len(T[k][1])] for k, (p, s, w) in INPUTS.items()] +
    [[k, w, 'this folder: corrections/' + p, s, len(C[k][1])] for k, (p, s, w) in CORRECTIONS.items()])

# the lines of the 24, each as its table prints it, with the source before it
tsv('employees_lines.tsv', ['read_from'] + T['T3'][0], [['T3'] + l.split('\t') for l in emp_lines if dict(zip(T['T3'][0], l.split('\t')))['bioguide'] in B])
tsv('pac_lines.tsv', ['read_from'] + T['T4'][0], [[s] + l.split('\t') for s, l in pac_lines if dict(zip(T['T4'][0], l.split('\t')))['member_bioguide'] in B])
tsv('lobbyists_lines.tsv', ['read_from'] + T['T5'][0], [['T5'] + l.split('\t') for l in lob_lines if dict(zip(T['T5'][0], l.split('\t')))['bioguide'] in B])
tsv('lines_left_out.tsv', LEFT_HEAD, LEFT)
tsv('take_backs_for_other_members.tsv', C['C3'][0] + ['employees_usd_in_the_table', 'with_the_take_back_off', 'read_from'], [[r[h] for h in C['C3'][0]] + [r['employees_usd_in_the_table'], r['with_the_take_back_off'], 'C3; T3'] for r in tb])

def late_of(b):
    return (sum(D(r['usd']) for r in emp if r['bioguide'] == b and r['date'] >= DATE_LINE) + sum(D(r['amount']) for r in pac if r['member_bioguide'] == b and r['date'] >= DATE_LINE)
            + sum(D(r['amount_usd']) for r in lob if r['bioguide'] == b and r['date'] >= DATE_LINE))
E25 = lambda b: sum((D(r['usd']) for r in emp if r['bioguide'] == b and r['date'] >= '2025-01-01'), D(0))
SEN_HEAD = ['order_on_the_roster', 'bioguide', 'senator', 'party', 'state', 'title_on_the_roster', 'in_the_second_group',
            'employees_usd', 'employees_lines', 'employees_dated_2025_or_later_usd', 'employees_to_campaign_committee_usd', 'employees_to_joint_fundraising_committee_usd', 'employees_to_leadership_pac_usd',
            'pac_usd', 'pac_lines', 'pac_to_candidate_committee_usd', 'pac_to_leadership_pac_usd', 'lobbyists_usd', 'lobbyists_lines', 'three_lines_together_usd',
            'dated_%s_or_later_usd' % DATE_LINE, 'gift_on_any_of_the_three_lines', 'employees_or_pac', 'read_from']
SEN = []
for i, b in enumerate(B, 1):
    z = D(0)
    SEN.append([i, b, name[b], mem[b]['party'], mem[b]['state'], ros[i - 1]['title'], 1 if b in B23 else 0,
                plain(E.get(b, z)), EN.get(b, 0), plain(E25(b))] + [plain(EK[b].get(k, z)) if b in EK else '0.00' for k in EKINDS] +
               [plain(P.get(b, z)), PN.get(b, 0)] + [plain(PK[b].get(k, z)) if b in PK else '0.00' for k in PKINDS] +
               [plain(L.get(b, z)), LN.get(b, 0), plain(E.get(b, z) + P.get(b, z) + L.get(b, z)), plain(late_of(b)), 1 if anyof(b) else 0, 1 if has(E, b) or has(P, b) else 0, 'T1; T2; T3; T4; C2; T5'])
tsv('senators.tsv', SEN_HEAD, SEN)

names = lambda bs: '; '.join(name[b] for b in bs)
KIND = []
for lab, S, g in (('the 24 members', B, G24), ('the 24 without ' + SECOND_GROUP_LEAVES_OUT, B23, G23)):
    for k in EKINDS: KIND.append([lab, "employees'", k, plain(g['ekind'][k][0]), g['ekind'][k][2], len(g['ekind'][k][1]), names(g['ekind'][k][1]), 'T3'])
    for k in PKINDS: KIND.append([lab, "the PAC's", k, plain(g['pkind'][k][0]), g['pkind'][k][2], len(g['pkind'][k][1]), names(g['pkind'][k][1]), 'T4; C2'])
    KIND.append([lab, "lobbyists'", 'no kind is given: the LD-203 report names a payee and an honoree, printed as filed in lobbyists_lines.tsv', plain(g['lob'][0]),
                 sum(1 for r in lob if r['bioguide'] in S), len(g['lob'][1]), names(g['lob'][1]), 'T5'])
tsv('by_kind_of_committee.tsv', ['group', 'line', 'kind_of_committee_the_gift_was_made_to', 'usd', 'lines', 'senators', 'the_senators', 'read_from'], KIND)

tsv('rates.tsv', ['group', 'members', 'with_a_gift_on_any_of_the_three_lines', 'share_pct', 'with_employees_gifts', 'share_pct_employees', 'with_the_pacs_gifts', 'with_lobbyists_gifts', 'with_employees_or_the_pacs', 'read_from'],
    [[lab, r['members'], r['any'], pct(D(r['any']), D(r['members'])), r['emp'], pct(D(r['emp']), D(r['members'])), r['pac'], r['lob'], r['emp_or_pac'], 'T1; T2; T3; T4; C2; T5'] for lab, r in RATES])
tsv('all_members_flags.tsv', ['bioguide', 'name', 'party', 'chamber', 'state', 'on_senate_banking', 'employees_gifts', 'the_pacs_gifts', 'lobbyists_gifts', 'any_of_the_three_lines', 'read_from'],
    [[b, mem[b]['name'], mem[b]['party'], mem[b]['chamber'], mem[b]['state'], 1 if b in B else 0, 1 if has(E, b) else 0, 1 if has(P, b) else 0, 1 if has(L, b) else 0, 1 if anyof(b) else 0, 'T1; T2; T3; T4; C2; T5'] for b in allm])

LOB_ONLY = [b for b in G23['any'] if not has(E, b) and not has(P, b)]
NO_EMP = [b for b in G23['any'] if not has(E, b)]
OLD_ONLY = [b for b in G23['emp'][1] if E25(b) == 0]
SMALL = sorted(G23['any'], key=lambda b: (E.get(b, D(0)) + P.get(b, D(0)) + L.get(b, D(0)), B.index(b)))[:3]
r23, r24, rs, rr, rc, rh = R[RATE_GROUPS[1][0]], R[RATE_GROUPS[0][0]], R['the Senate, 100 senators'], R['the Senate without the 24'], R['Congress, 533 members'], R['the House, 433 members']
FIG = [
 ('F.members', 24, 'members of the committee on the roster'), ('F.second_group', 23, 'the 24 without ' + SECOND_GROUP_LEAVES_OUT),
 ('F.any_23', len(G23['any']), 'of the 23, senators with a gift on any of the three lines'), ('F.any_24', len(G24['any']), 'of the 24, the same'),
 ('F.none_23', len(G23['none']), 'of the 23, senators with no gift on any of the three lines'), ('F.none_23_names', names(G23['none']), 'their names, in roster order'),
 ('F.none_24_names', names(G24['none']), 'of the 24, the senators with no gift on any of the three lines'),
 ('F.emp_usd', plain(G23['emp'][0]), "employees' line, the 23 (the 24 the same): the sum"), ('F.emp_senators', len(G23['emp'][1]), 'senators with a gift on it'),
 ('F.emp_lines', sum(1 for r in emp if r['bioguide'] in B), 'its lines'),
] + [('F.emp_%s_usd' % k.replace(' ', '_'), plain(G24['ekind'][k][0]), "employees' line, gifts made to a %s: the sum" % k) for k in EKINDS] + \
    [('F.emp_%s_senators' % k.replace(' ', '_'), len(G24['ekind'][k][1]), 'senators with such a gift') for k in EKINDS] + [
 ('F.pac_usd', plain(G23['pac'][0]), "the PAC's line, the 23 (the 24 the same): the sum, voids taken off"), ('F.pac_senators', len(G23['pac'][1]), 'senators with a sum above zero on it'),
 ('F.pac_candidate_committee_usd', plain(G24['pkind']['candidate committee'][0]), "the PAC's line to candidate committees"), ('F.pac_candidate_committee_senators', len(G24['pkind']['candidate committee'][1]), 'senators'),
 ('F.pac_leadership_pac_usd', plain(G24['pkind']['leadership PAC'][0]), "the PAC's line to a leadership PAC"), ('F.pac_leadership_pac_senators', names(G24['pkind']['leadership PAC'][1]), 'the senator'),
 ('F.lob_usd_23', plain(G23['lob'][0]), "lobbyists' line, the 23: the sum"), ('F.lob_senators_23', len(G23['lob'][1]), 'senators with a gift on it'),
 ('F.lob_usd_24', plain(G24['lob'][0]), "lobbyists' line, the 24: the sum"), ('F.lob_senators_24', len(G24['lob'][1]), 'senators with a gift on it'),
 ('F.lob_firms_24', len({r['registrant'] for r in lob if r['bioguide'] in B}), 'outside firms named as registrant on the lines of the 24'),
 ('F.three_usd_23', plain(G23['three']), 'the three lines together, the 23'), ('F.three_usd_24', plain(G24['three']), 'the three lines together, the 24'),
 ('F.emp_or_pac_23', len(G23['emp_or_pac']), "of the 23, senators with a gift on the employees' or the PAC's line"),
 ('F.lob_only_23', len(LOB_ONLY), "of the 23, senators whose only line is the lobbyists'"), ('F.lob_only_23_names', names(LOB_ONLY), 'their names'),
 ('F.no_emp_23', len(NO_EMP), "of the 23 with a gift on some line, senators with none on the employees' line"), ('F.no_emp_23_names', names(NO_EMP), 'their names'),
 ('F.emp_before_2025_only_23', len(OLD_ONLY), "of the 23, senators whose gifts on the employees' line are all dated before 2025"), ('F.emp_before_2025_only_23_names', names(OLD_ONLY), 'their names'),
 ('F.emp_2025_or_later_23', len(G23['emp'][1]) - len(OLD_ONLY), "of the 23, senators with a gift on the employees' line dated 2025 or later"),
 ('F.smallest_three_23', '; '.join('%s %s' % (name[b], money(E.get(b, D(0)) + P.get(b, D(0)) + L.get(b, D(0)))) for b in SMALL), 'of the 23 with a gift on some line, the three smallest sums of the three lines together'),
 ('F.late_usd_23', plain(G23['late']), 'the three lines, the 23, lines dated %s or later' % DATE_LINE), ('F.late_pct_23', pct(G23['late'], G23['three']), 'its share of the three lines together, percent'),
 ('F.published_emp_usd', plain(G23['emp_pub'][0]), "employees' line in the published table as it stands (with the line this cut leaves out)"), ('F.published_emp_senators', len(G23['emp_pub'][1]), 'senators'),
 ('F.published_pac_usd', plain(G23['pac_pub'][0]), "the PAC's line in the published table as it stands (without the nine later lines)"), ('F.published_pac_senators', len(G23['pac_pub'][1]), 'senators'),
 ('F.senate_any', rs['any'], 'of 100 senators, with a gift on any of the three lines'), ('F.senate_emp', rs['emp'], "of 100 senators, with a gift on the employees' line"),
 ('F.rest_of_senate_members', rr['members'], 'senators not on the committee'), ('F.rest_of_senate_any', rr['any'], 'of them, with a gift on any of the three lines'), ('F.rest_of_senate_emp', rr['emp'], "of them, with a gift on the employees' line"),
 ('F.house_any', rh['any'], 'of 433 House members, with a gift on any of the three lines'), ('F.house_emp', rh['emp'], "of 433 House members, with a gift on the employees' line"),
 ('F.congress_any', rc['any'], 'of 533 members, with a gift on any of the three lines'), ('F.congress_emp', rc['emp'], "of 533 members, with a gift on the employees' line"),
 ('F.first_date_24', min([r['date'] for r in emp if r['bioguide'] in B] + [r['date'] for r in pac if r['member_bioguide'] in B] + [r['date'] for r in lob if r['bioguide'] in B]), 'the earliest date on a line of the 24'),
 ('F.last_date_24', max([r['date'] for r in emp if r['bioguide'] in B] + [r['date'] for r in pac if r['member_bioguide'] in B] + [r['date'] for r in lob if r['bioguide'] in B]), 'the latest date on a line of the 24'),
]
tsv('figures.tsv', ['key', 'value', 'what_it_counts'], FIG)
F = {k: v for k, v, w in FIG}
m2 = lambda key: '$' + format(D(F[key]), ',.2f')
employers = collections.Counter(r['employer_as_filed'] for r in emp if r['bioguide'] in B)
emp_cells = '; '.join('%s (%d)' % (('"%s"' % k) if k else 'an empty cell', n) for k, n in sorted(employers.items(), key=lambda kv: (-kv[1], kv[0])))
firms = '; '.join(sorted({r['registrant'] for r in lob if r['bioguide'] in B}))

SUMMARY = """SENATE BANKING: THREE LINES OF GIFTS, AFTER TWO CORRECTIONS
Every figure here is counted by make_cut.py from the tables named in sources.tsv. Counted by script; not checked by a person.

THE 24 MEMBERS AND THE SECOND GROUP (the 24 without {out})
  with a gift on any of the three lines: {any23} of the 23; {any24} of the 24
  of the 23, with none: {none23} ({none_names})
  employees' line (people who list Anthropic as their employer): {emp} to {empn} senators, on {empl} lines (the 23 and the 24 alike)
     by the kind of committee the gift was made to: campaign committees {ec} to {ecn}; joint fundraising committees {ej} to {ejn}; leadership PACs {el} to {eln}
  the PAC's line (Anthropic PBC Political Action Committee, C00946111; voids taken off): {pac} to {pacn} senators (the 23 and the 24 alike)
     to candidate committees {pc} to {pcn}; to a leadership PAC {pl} ({pln})
  lobbyists' line (form LD-203 gifts in quarters when a lobbying filing for Anthropic names the lobbyist; {firms} outside firms): {lob23} to {lob23n} of the 23; {lob24} to {lob24n} of the 24
  the three lines together (never one sum under the company's name): {three23} (the 23); {three24} (the 24)
  of the 23, with a gift on the employees' or the PAC's line: {eop}
  of the {any23}: on the lobbyists' line alone {lo} ({lon}); with none on the employees' line {ne} ({nen}); with employees' gifts all dated before 2025 {oo} ({oon})
  the three smallest sums of the three lines together: {small}
  the three lines, the 23, lines dated {dl} or later: {late} ({latep}%)

THE SAME MEASURES FOR THE SENATE AND FOR CONGRESS (the 533 members serving on Nov. 26, 2026)
  any of the three lines: the Senate {sa} of 100; senators not on the committee {ra} of {rm}; the House {hou_a} of 433; Congress {ca} of 533
  employees' line: the Senate {se} of 100; senators not on the committee {re} of {rm}; the House {hou_e} of 433; Congress {ce} of 533

THE TWO LINES THIS CUT LEAVES OUT, WHICH THE PUBLISHED TABLES STILL HOLD (lines_left_out.tsv)
  employees' line: $7,000.00 dated Sept. 20, 2026, earmarked through the conduit for Lisa Blunt Rochester for Senate; the conduit's report FEC-2033365 lists a refund of it the same day
  the PAC's line: $3,500.00 dated Aug. 6, 2026 (report FEC-2013792); the PAC's report FEC-2055736 lists it as "Void" on Oct. 21, 2026
  the published tables as they stand: employees {pe} to {pen} senators; the PAC {pp} to {ppn} senators
""".format(out=SECOND_GROUP_LEAVES_OUT, any23=F['F.any_23'], any24=F['F.any_24'], none23=F['F.none_23'], none_names=F['F.none_23_names'], emp=m2('F.emp_usd'), empn=F['F.emp_senators'], empl=F['F.emp_lines'],
           ec=m2('F.emp_campaign_committee_usd'), ecn=F['F.emp_campaign_committee_senators'], ej=m2('F.emp_joint_fundraising_committee_usd'), ejn=F['F.emp_joint_fundraising_committee_senators'],
           el=m2('F.emp_leadership_PAC_usd'), eln=F['F.emp_leadership_PAC_senators'], pac=m2('F.pac_usd'), pacn=F['F.pac_senators'], pc=m2('F.pac_candidate_committee_usd'), pcn=F['F.pac_candidate_committee_senators'],
           pl=m2('F.pac_leadership_pac_usd'), pln=F['F.pac_leadership_pac_senators'], firms=F['F.lob_firms_24'], lob23=m2('F.lob_usd_23'), lob23n=F['F.lob_senators_23'], lob24=m2('F.lob_usd_24'), lob24n=F['F.lob_senators_24'],
           three23=m2('F.three_usd_23'), three24=m2('F.three_usd_24'), eop=F['F.emp_or_pac_23'], lo=F['F.lob_only_23'], lon=F['F.lob_only_23_names'], ne=F['F.no_emp_23'], nen=F['F.no_emp_23_names'],
           oo=F['F.emp_before_2025_only_23'], oon=F['F.emp_before_2025_only_23_names'], small=F['F.smallest_three_23'], dl=DATE_LINE, late=m2('F.late_usd_23'), latep=F['F.late_pct_23'],
           sa=F['F.senate_any'], ra=F['F.rest_of_senate_any'], rm=F['F.rest_of_senate_members'], hou_a=F['F.house_any'], ca=F['F.congress_any'],
           se=F['F.senate_emp'], re=F['F.rest_of_senate_emp'], hou_e=F['F.house_emp'], ce=F['F.congress_emp'],
           pe=m2('F.published_emp_usd'), pen=F['F.published_emp_senators'], pp=m2('F.published_pac_usd'), ppn=F['F.published_pac_senators'])
put('SUMMARY.txt', SUMMARY)

README = """# Senate Banking: three lines of gifts, after two corrections

A cut of the public tables of `{repo}` at commit `{commit}`, made by one script (`make_cut.py`, in this folder).
Counted by script; not checked by a person. `SUMMARY.txt` gives the figures in words; `figures.tsv` gives each as a cell.

## The three lines

1. **Employees' line.** Gifts from people who list Anthropic as their employer, line by line, from the receiving committees' and the
   conduits' reports to the FEC (`employees_lines.tsv`, {empl} lines for the 24 members). The employer cells on these lines, as filed:
   {emp_cells}. The table's own columns say where each line was read.
2. **The PAC's line.** Lines of Anthropic PBC Political Action Committee (C00946111) to the committees of the 24, from the PAC's own
   reports (`pac_lines.tsv`). A senator's sum is the gifts less the lines that take them back.
3. **Lobbyists' line.** Gifts that lobbyists report on form LD-203, counted in the quarters when a lobbying filing for Anthropic
   names the lobbyist (`lobbyists_lines.tsv`; the `rule` cell of each line names the quarter). For the 24 every line is of one of
   {firms_n} outside firms: {firms}.

The three lines are three kinds of giver. They are never added into one sum under the company's name; `three_lines_together_usd`
is the three sums side by side, added.

## The two corrections

The published tables and the post of Dec. 3 hold two gifts that this cut leaves out (`lines_left_out.tsv`, with the filing, the
line number and the transaction id of each line):

- **Employees' line: $7,000.00, dated Sept. 20, 2026.** Earmarked through the conduit ActBlue for Lisa Blunt Rochester for Senate.
  The conduit's report FEC-2033365 lists the receipt and, the same day, a refund of the same amount to the same name. The published
  entry `{br1}` records both lines. This cut takes the one line out of the employees' table
  (`corrections/employees_line_left_out.tsv`).
- **The PAC's line: $3,500.00, dated Aug. 6, 2026.** The PAC's report FEC-2013792 lists the gift; its later report FEC-2055736 lists
  the same amount as a negative line dated Oct. 21, 2026 with the purpose "Void - Lisa Blunt Rochester For Senate". The published PAC
  table ends before that report. This cut adds the report's nine lines to the PAC table (`corrections/pac_report_FEC-2055736_lines.tsv`);
  one of the nine is for a member of this committee.

With both: employees' line {emp} to {empn} senators (the published table: {pe} to {pen}); the PAC's line {pac} to {pacn} senators
(the published table: {pp} to {ppn}). No published file is changed by this cut.

## The files

| file | what it holds |
|---|---|
| `senators.tsv` | the 24 members in roster order, each with the three sums, the employees' and the PAC's sums by kind of committee, and two marks |
| `employees_lines.tsv`, `pac_lines.tsv`, `lobbyists_lines.tsv` | every line of the 24, each as its table prints it, with the source id before it |
| `lines_left_out.tsv` | the two gifts left out and the lines that take them back |
| `by_kind_of_committee.tsv` | each line by the kind of committee the gift was made to: sum, lines, senators |
| `rates.tsv` | the same counts for the committee, the Senate, the Senate without the committee, the House and Congress |
| `all_members_flags.tsv` | for each of the 533 members: a gift on each line, yes or no (no sums; see the limits) |
| `take_backs_for_other_members.tsv` | three take-backs for members outside the committee that the employees' table does not yet take off |
| `figures.tsv`, `SUMMARY.txt` | the figures |
| `sources.tsv` | every table read, with its place in the repository and its sha256 |
| `corrections/` | the three small tables the script reads beside the repository |
| `make_cut.py` | the script; run again with `python3 -I -B make_cut.py <clone at the commit> corrections <a new folder>` |
| `MANIFEST.sha256` | the sha256 of every other file here |

## Limits

- **Who spoke at the hearing is not in this cut.** The second group, "the 24 without {out}", is counted here because an earlier
  count of these tables used it; that it is the set of senators who spoke at the hearing of Dec. 3, 2026 has to be shown from the
  hearing's own record. With {out} in, the counts are {any24} of 24; without, {any23} of 23.
- **A senator counts with any sum above zero.** Of the {any23}: {lo} on the lobbyists' line alone ({lon}); {ne} with none on the
  employees' line ({nen}); {oo} whose gifts on the employees' line are all dated before 2025 ({oon}). The three smallest sums of
  the three lines together: {small}.
- **The lobbyists' line counts a lobbyist's own gift,** in a quarter when a lobbying filing names the lobbyist for Anthropic. The
  lobbyist's firm may file for other clients in the same quarter; this cut does not count them.
- **Dates.** The tables hold the filings on file on Nov. 26, 2026. Refunds and voids were read in reports filed through Dec. 9, 2026.
  A share by date ("dated {dl} or later") is a share by date and nothing more.
- **Kind of committee** is the committee a gift was made to. A joint fundraising committee shares what it receives out to other
  committees; this cut does not follow the shares. The LD-203 form gives no kind of committee: the payee and the honoree are
  printed as filed.
- **The Senate's and Congress's rows are counts, not sums.** A pass over later reports found three take-backs of employees' gifts for
  members outside the committee that the table does not yet take off ($6,000.00 in all; `take_backs_for_other_members.tsv`). Each
  of the three members keeps employees' gifts above zero with the take-back off, so no count in `rates.tsv` moves; sums for all
  members are left out of this cut for that reason.
- **The lobbyists' line for all members** holds {inh} lines on which the registrant is Anthropic itself (none for the 24). {only_inh}
  of the 533 members would have no gift on any line without those lines.
- **The committee beside the Senate.** Of the Senate's {sa} senators with a gift on any of the three lines, {any24} sit on this
  committee: the row "the Senate without the 24" sets the committee beside the other {rm} senators.
- A record of gifts shows who received them, not why anyone asked what they asked.
""".format(repo=REPO_NAME, commit=COMMIT, empl=F['F.emp_lines'], emp_cells=emp_cells, firms_n=F['F.lob_firms_24'], firms=firms, br1=BR1, emp=m2('F.emp_usd'), empn=F['F.emp_senators'],
           pe=m2('F.published_emp_usd'), pen=F['F.published_emp_senators'], pac=m2('F.pac_usd'), pacn=F['F.pac_senators'], pp=m2('F.published_pac_usd'), ppn=F['F.published_pac_senators'],
           out=SECOND_GROUP_LEAVES_OUT, any24=F['F.any_24'], any23=F['F.any_23'], dl=DATE_LINE, lo=F['F.lob_only_23'], lon=F['F.lob_only_23_names'], ne=F['F.no_emp_23'], nen=F['F.no_emp_23_names'],
           oo=F['F.emp_before_2025_only_23'], oon=F['F.emp_before_2025_only_23_names'], small=F['F.smallest_three_23'], inh=len(inhouse), only_inh=len(only_inhouse), sa=F['F.senate_any'], rm=F['F.rest_of_senate_members'])
put('README.md', README)
put('checks.txt', '\n'.join(checks) + '\n')

man = []
for root, dirs, files in os.walk(OUT):
    dirs.sort()
    for f in sorted(files):
        p = os.path.join(root, f); rel = os.path.relpath(p, OUT)
        if rel != 'MANIFEST.sha256': man.append((rel, hashlib.sha256(open(p, 'rb').read()).hexdigest()))
man.sort()
put('MANIFEST.sha256', ''.join('%s  %s\n' % (h, rel) for rel, h in man))
print('\n'.join(checks)); print(); print(SUMMARY); print('files: %d and the manifest' % len(man))
