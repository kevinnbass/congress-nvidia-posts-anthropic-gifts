"""The money of the card, recounted from the input tables (the cut under record/cut/, copied byte for byte; its MANIFEST.sha256 is held
as record/cut/cut_manifest.sha256, the same bytes, so that the entry's own two manifests stay the only files of that name).
Standard library only. Imported by make_record.py.

Rules, as applied here:
  M1 a member's sum on the employees' line is the sum of the column usd of employees_lines.tsv over the member's lines (bioguide); on
     the PAC's line, the sum of the column amount of pac_lines.tsv (a void line is negative and is added); on the lobbyists' line, the
     sum of the column amount_usd of lobbyists_lines.tsv. Each sum must equal the member's cell in senators.tsv.
  M2 a member has a gift on a line when the line's sum is above zero; on any of the three lines when one of the three is.
  M3 the 23 who spoke are the members with a speaker label in the webcast captions (record/who_spoke.tsv), matched to senators.tsv by
     the last word of the name; the set must equal the column in_the_second_group of senators.tsv.
  M4 the employees' line by kind of committee: the column kind of employees_lines.tsv; a senator counts under a kind with a sum above
     zero there.
  M5 the Senate and the senators not on the committee: all_members_flags.tsv, chamber Senate, on_senate_banking 0 or 1; counts only.
  M6 the published tables as they stand: the cut's sum plus the line left out (lines_left_out.tsv, the employees' gift), and the cut's
     PAC sum plus the voided gift, with the count of senators each makes.
  M7 the exact test of each gap (the owner's rule A20): the 23 who spoke (record/who_spoke.tsv) beside the senators of
     all_members_flags.tsv with on_senate_banking 0, on any of the three lines (column any_of_the_three_lines) and on the employees'
     line (column employees_gifts); Fisher's exact test, two-sided: the sum of the probabilities of every table with the same margins
     that is as probable as the observed table or less, counted in exact fractions (fisher_two_sided below); printed to six decimals.
Every row of record.tsv names the files it was read from by their sha256 (column read_from_sha256, joined by " | "): for a row counted
over the line tables, each table read; for a row of the captions or a page, that file's (the owner's rule A19).
Every figure made here is compared with the cut's own figures.tsv, rates.tsv and by_kind_of_committee.tsv; a difference stops the
build with its place.
"""
import hashlib
import shutil
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

LINES = ('emp', 'pac', 'lob')
KINDS = ('campaign committee', 'joint fundraising committee', 'leadership PAC')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def cents(s):
    s = s.strip()
    neg = s.startswith('-')
    s = s.lstrip('-')
    whole, _, frac = s.partition('.')
    c = int(whole or '0') * 100 + int((frac + '00')[:2])
    return -c if neg else c


def usd(c):
    """$1,093,940.00"""
    return ('-' if c < 0 else '') + '$' + f'{abs(c) // 100:,}.{abs(c) % 100:02d}'


def dec(c):
    """1093940.00, as the input tables print a sum"""
    return ('-' if c < 0 else '') + f'{abs(c) // 100}.{abs(c) % 100:02d}'


def usd_short(c):
    """$1,093,940 where the cents are 0, else $2,320.50"""
    return usd(c)[:-3] if c % 100 == 0 else usd(c)


def pct(a, b):
    """a share to one decimal, rounded half up as the cut's rates.tsv prints it"""
    return f'{(a * 1000 + b // 2) // b / 10:.1f}'


def fisher_two_sided(a, n1, c, n2):
    """Fisher's exact test, two-sided, of a of n1 beside c of n2: every table with the same margins (n1, n2 and a + c) is weighed
    by its hypergeometric probability, comb(n1, k) * comb(n2, a + c - k) / comb(n1 + n2, a + c); the p-value is the sum over the
    tables as probable as the observed one or less. Exact fractions throughout: no rounding until the value is printed."""
    m = a + c
    whole = comb(n1 + n2, m)
    prob = {k: Fraction(comb(n1, k) * comb(n2, m - k), whole) for k in range(max(0, m - n2), min(m, n1) + 1)}
    return sum((q for q in prob.values() if q <= prob[a]), Fraction(0))


def six(f):
    """a fraction to six decimals, rounded half up"""
    n = (f * 10 ** 6 * 2 + 1) // 2
    return f'{n // 10 ** 6}.{n % 10 ** 6:06d}'


def stop(msg):
    sys.exit(f'money: STOP: {msg}')


def copy_cut(cut, out):
    C = out / 'record' / 'cut'
    man = {}
    mname = 'MANIFEST.sha256' if (cut / 'MANIFEST.sha256').is_file() else 'cut_manifest.sha256'
    for line in (cut / mname).read_text(encoding='utf-8').splitlines():
        h, _, name = line.partition('  ')
        man[name.strip()] = h
    files = sorted(p for p in cut.rglob('*') if p.is_file())
    names = {str(p.relative_to(cut)) for p in files} - {mname}
    if names != set(man):
        stop(f'the input folder and its manifest differ: {sorted(names ^ set(man))}')
    rows = []
    for p in files:
        r = str(p.relative_to(cut))
        b = p.read_bytes()
        if r != mname and sha(b) != man[r]:
            stop(f'{r} differs from its sha256 in the manifest of the input tables')
        dst = C / ('cut_manifest.sha256' if r == mname else r)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst)
        rows.append({'file_in_the_entry': str(dst.relative_to(out)), 'file_in_the_cut': 'MANIFEST.sha256' if r == mname else r,
                     'bytes': len(b), 'sha256': sha(b)})
    return sorted(rows, key=lambda r: r['file_in_the_entry'])


def make(cut, out, h):
    copied = copy_cut(cut, out)
    C = out / 'record' / 'cut'
    S = {r['bioguide']: r for r in tsv(C / 'senators.tsv')}
    F = {r['key']: r['value'] for r in tsv(C / 'figures.tsv')}
    RT = {r['group']: r for r in tsv(C / 'rates.tsv')}
    BK = tsv(C / 'by_kind_of_committee.tsv')
    sh = {r['file_in_the_cut']: r['sha256'] for r in copied}
    FILE = {'senators': sh['senators.tsv'], 'emp': sh['employees_lines.tsv'], 'pac': sh['pac_lines.tsv'], 'lob': sh['lobbyists_lines.tsv'],
            'flags': sh['all_members_flags.tsv'], 'left': sh['lines_left_out.tsv'], 'figures': sh['figures.tsv'], 'readme': sh['README.md'],
            'captions': h['cap_sha'], 'roster': h['mem_sha'], 'page': h['hp_sha']}
    G23 = ('senators', 'roster', 'captions')   # the 23: senators.tsv, joined to the roster and the captions (rule M3)
    G24 = ('senators', 'roster')

    def src(*keys):
        out = []
        for k in keys:
            for x in (k if isinstance(k, tuple) else (k,)):
                if FILE[x] not in out:
                    out.append(FILE[x])
        return ' | '.join(out)
    emp = {b: 0 for b in S}
    pac = dict(emp)
    lob = dict(emp)
    kind = {(b, k): 0 for b in S for k in KINDS}
    nemp = dict(emp)
    for r in tsv(C / 'employees_lines.tsv'):
        if r['bioguide'] in S:
            emp[r['bioguide']] += cents(r['usd'])
            nemp[r['bioguide']] += 1
            if r['kind'] not in KINDS:
                stop(f'employees_lines.tsv: a kind not of the three: {r["kind"]}')
            kind[(r['bioguide'], r['kind'])] += cents(r['usd'])
    for r in tsv(C / 'pac_lines.tsv'):
        if r['member_bioguide'] in S:
            pac[r['member_bioguide']] += cents(r['amount'])
    for r in tsv(C / 'lobbyists_lines.tsv'):
        if r['bioguide'] in S:
            lob[r['bioguide']] += cents(r['amount_usd'])
    for b, s in S.items():
        for mine, col in ((emp, 'employees_usd'), (pac, 'pac_usd'), (lob, 'lobbyists_usd')):
            if mine[b] != cents(s[col]):
                stop(f'senators.tsv {s["senator"]} {col}: the lines add to {usd(mine[b])}, the cell is {s[col]}')
        for k, col in zip(KINDS, ('employees_to_campaign_committee_usd', 'employees_to_joint_fundraising_committee_usd',
                                  'employees_to_leadership_pac_usd')):
            if kind[(b, k)] != cents(s[col]):
                stop(f'senators.tsv {s["senator"]} {col}')
    # M3: who spoke, joined by the last word of the name
    by_last = {}
    for b, s in S.items():
        by_last.setdefault(s['senator'].split()[-1].upper(), []).append(b)
    ws = h['ws']
    for w in ws:
        k = w['name_on_roster'].split()[-1].upper()
        if len(by_last.get(k, [])) != 1:
            stop(f'the roster name {w["name_on_roster"]} matches {len(by_last.get(k, []))} rows of senators.tsv')
        w['bioguide'] = by_last[k][0]
        w['name_in_the_input_tables'] = S[w['bioguide']]['senator']
        if (w['spoke'] == 'yes') != (S[w['bioguide']]['in_the_second_group'] == '1'):
            stop(f'{w["name_on_roster"]}: the captions say spoke = {w["spoke"]}, the input tables in_the_second_group = '
                 f'{S[w["bioguide"]]["in_the_second_group"]}: the set of the 23 differs; the owner counts again before a card is drawn')
    if len({w['bioguide'] for w in ws}) != len(S) or len(ws) != len(S):
        stop('the roster page and senators.tsv do not hold the same members')
    spoke = [w for w in ws if w['spoke'] == 'yes']
    nos = [w for w in ws if w['spoke'] != 'yes']
    sp = [w['bioguide'] for w in spoke]
    allb = [w['bioguide'] for w in ws]
    V = {}

    def put(k, v, what, how, read):
        if not read:
            stop(f'{k}: no file named by its sha256')
        V[k] = (str(v), what, how, read)

    def n_with(d, group):
        return sum(1 for b in group if d[b] > 0)

    anyv = {b: int(emp[b] > 0 or pac[b] > 0 or lob[b] > 0) for b in S}
    # card rows
    rows = []
    for k, w in enumerate(spoke + nos, 1):
        b = w['bioguide']
        put(f'M{k}.name', S[b]['senator'], f'member {k} of the card: the name as the input tables print it', 'record/card_rows.tsv, column name_in_the_input_tables', src('senators'))
        put(f'M{k}.spoke', 1 if w['spoke'] == 'yes' else 0, f'member {k}: 1 when a speaker label of the member stands in the captions',
            'record/who_spoke.tsv, column spoke', src('captions', 'roster'))
        for ln, d in zip(LINES, (emp, pac, lob)):
            put(f'M{k}.{ln}_cents', d[b], f'member {k}: the sum on the {dict(emp="employees", pac="PAC", lob="lobbyists")[ln]} line, in cents',
                'rule M1 over the lines of the input tables', src(ln))
        put(f'M{k}.any', anyv[b], f'member {k}: 1 with a gift on any of the three lines', 'rule M2', src(*LINES))
        rows.append({'card_order': k, 'name_in_the_input_tables': S[b]['senator'], 'bioguide': b, 'spoke': w['spoke'],
                     'first_label_cue': w['first_label_cue'], 'employees_usd': dec(emp[b]), 'pac_usd': dec(pac[b]),
                     'lobbyists_usd': dec(lob[b]), 'gift_on_any_of_the_three_lines': anyv[b],
                     'senators_tsv_sha256': sh['senators.tsv'], 'who_spoke_tsv': 'record/who_spoke.tsv',
                     'read_from_sha256': src('senators', *LINES, 'captions', 'roster')})
    n23, n24 = len(sp), len(allb)
    any23, any24 = n_with({b: anyv[b] for b in S}, sp), n_with({b: anyv[b] for b in S}, allb)
    none23 = [S[b]['senator'] for b in S if b in sp and not anyv[b]]   # in roster order, as the input tables list them
    put('N.members', n24, 'members of the committee on the roster', 'record/who_spoke.tsv, rows', src(G24))
    put('N.spoke', n23, 'members with a speaker label in the webcast captions', 'record/who_spoke.tsv, spoke = yes', src(G23))
    put('N.any23', any23, 'of the 23 who spoke, senators with a gift on any of the three lines', 'rule M2', src(*LINES, G23))
    put('N.any24', any24, 'of the 24 members, the same', 'rule M2', src(*LINES, G24))
    put('N.none23', len(none23), 'of the 23, senators with no gift on any of the three lines', 'rule M2', src(*LINES, G23))
    put('N.none23_names', '; '.join(none23), 'their names, in the order of senators.tsv', 'rule M2', src(*LINES, G23))
    nospeak = [S[b]['senator'] for b in allb if b not in sp]
    put('N.nospeak_name', '; '.join(nospeak), 'the member with no speaker label in the captions', 'record/who_spoke.tsv', src(G23))
    for ln, d in zip(LINES, (emp, pac, lob)):
        put(f'L.{ln}_cents23', sum(d[b] for b in sp), f'the {ln} line, the 23: the sum in cents', 'rule M1', src(ln, G23))
        put(f'L.{ln}_cents24', sum(d[b] for b in allb), f'the {ln} line, the 24: the sum in cents', 'rule M1', src(ln, G24))
        put(f'L.{ln}_n23', n_with(d, sp), f'the {ln} line: of the 23, senators with a sum above zero', 'rule M2', src(ln, G23))
        put(f'L.{ln}_n24', n_with(d, allb), f'the {ln} line: of the 24, the same', 'rule M2', src(ln, G24))
    put('L.emp_lines', sum(nemp[b] for b in sp), 'the employees\' line, the 23: its lines', 'employees_lines.tsv, rows of the 23', src('emp', G23))
    put('L.three_cents23', sum(emp[b] + pac[b] + lob[b] for b in sp), 'the three lines together, the 23, in cents', 'rule M1, added', src(*LINES, G23))
    for i, kd in enumerate(KINDS, 1):
        put(f'K{i}.kind', kd, f'kind {i} of committee on the employees\' line', 'employees_lines.tsv, column kind', src('emp'))
        put(f'K{i}.cents', sum(kind[(b, kd)] for b in sp), f'the employees\' line to a {kd}, the 23, in cents', 'rule M4', src('emp', G23))
        put(f'K{i}.n', sum(1 for b in sp if kind[(b, kd)] > 0), f'senators of the 23 with such a gift', 'rule M4', src('emp', G23))
    put('K.total_cents', sum(kind[(b, kd)] for b in sp for kd in KINDS), 'the three kinds added: the employees\' line, the 23',
        'rule M4', src('emp', G23))
    # M5
    flags = tsv(C / 'all_members_flags.tsv')
    sen = [r for r in flags if r['chamber'] == 'Senate']
    rest = [r for r in sen if r['on_senate_banking'] == '0']
    put('R.senate_n', len(sen), 'senators in all_members_flags.tsv', 'rule M5', src('flags'))
    put('R.senate_any', sum(r['any_of_the_three_lines'] == '1' for r in sen), 'of the 100, senators with a gift on any of the three lines', 'rule M5', src('flags'))
    put('R.senate_emp', sum(r['employees_gifts'] == '1' for r in sen), 'of the 100, senators with a gift on the employees\' line', 'rule M5', src('flags'))
    put('R.rest_n', len(rest), 'senators not on the committee', 'rule M5', src('flags'))
    put('R.rest_any', sum(r['any_of_the_three_lines'] == '1' for r in rest), 'of them, with a gift on any of the three lines', 'rule M5', src('flags'))
    put('R.rest_emp', sum(r['employees_gifts'] == '1' for r in rest), 'of them, with a gift on the employees\' line', 'rule M5', src('flags'))
    put('R.com_any_pct', pct(any23, n23), 'the 23: the share with a gift on any line, percent', 'N.any23 / N.spoke', src(*LINES, G23))
    put('R.com_emp_pct', pct(int(V['L.emp_n23'][0]), n23), 'the 23: the share with an employees\' gift, percent', 'L.emp_n23 / N.spoke', src('emp', G23))
    put('R.rest_any_pct', pct(int(V['R.rest_any'][0]), len(rest)), 'the other senators: the share with a gift on any line, percent', 'R.rest_any / R.rest_n', src('flags'))
    put('R.rest_emp_pct', pct(int(V['R.rest_emp'][0]), len(rest)), 'the other senators: the share with an employees\' gift, percent', 'R.rest_emp / R.rest_n', src('flags'))
    # M7: the exact test of each gap, counted from all_members_flags.tsv: the 23 beside the senators not on the committee
    fl23 = [r for r in sen if r['bioguide'] in set(sp)]
    if len(fl23) != n23:
        stop(f'all_members_flags.tsv holds {len(fl23)} of the {n23} who spoke as senators')
    for col, key, cmp_, said in (('any_of_the_three_lines', 'any', any23, 'any of the three lines'),
                                 ('employees_gifts', 'emp', int(V['L.emp_n23'][0]), 'the employees\' line')):
        a = sum(r[col] == '1' for r in fl23)
        c = sum(r[col] == '1' for r in rest)
        if a != cmp_:
            stop(f'all_members_flags.tsv, column {col}: {a} of the {n23}; the line tables {cmp_}')
        put(f'T.p_{key}', six(fisher_two_sided(a, n23, c, len(rest))),
            f'the exact test of the gap on {said}: {a} of the {n23} who spoke '
            f'beside {c} of the {len(rest)} senators not on the committee; the two-sided p-value, to six decimals (half up); the card prints '
            f'it to two decimals (half up)',
            f'rule M7: Fisher\'s exact test, two-sided (build/money.py, fisher_two_sided), over all_members_flags.tsv, column {col}: '
            f'the rows of the {n23} of record/who_spoke.tsv beside the rows with chamber Senate and on_senate_banking 0',
            src('flags', 'captions', 'roster'))
    # M6
    lo = tsv(C / 'lines_left_out.tsv')
    left_emp = [r for r in lo if r['line'] == "employees'" and r['what'].startswith('the gift')]
    left_pac = [r for r in lo if r['line'] == "the PAC's" and r['what'].startswith('the gift')]
    if len(left_emp) != 1 or len(left_pac) != 1:
        stop('lines_left_out.tsv: not one gift on each of the two lines')
    pub_emp = int(V['L.emp_cents24'][0]) + cents(left_emp[0]['amount'])
    pub_pac = int(V['L.pac_cents24'][0]) + cents(left_pac[0]['amount'])
    lb = [w['bioguide'] for w in ws if w['name_in_the_input_tables'] == left_pac[0]['senator']]
    pub_pac_n = int(V['L.pac_n24'][0]) + (1 if lb and pac[lb[0]] <= 0 else 0)
    put('P.emp_cents', pub_emp, 'the employees\' line as the published table holds it (the cut\'s sum and the line left out)', 'rule M6', src('emp', 'left', G24))
    put('P.pac_cents', pub_pac, 'the PAC\'s line as the published table holds it (the cut\'s sum and the voided gift)', 'rule M6', src('pac', 'left', G24))
    put('P.pac_n', pub_pac_n, 'senators on the PAC\'s line in the published table', 'rule M6', src('pac', 'left', G24))
    for i, r in enumerate((left_emp[0], left_pac[0]), 1):
        back = [x for x in lo if x['line'] == r['line'] and x['what'].startswith('the line that takes')][0]
        put(f'X{i}.line', r['line'], f'left out {i}: the line', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.date', r['date'], f'left out {i}: the date of the gift', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.cents', cents(r['amount']), f'left out {i}: the amount in cents', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.filing', r['filing'], f'left out {i}: the filing of the gift', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.back_filing', back['filing'], f'left out {i}: the filing that takes it back', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.back_date', back['date'], f'left out {i}: the date of the line that takes it back', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.back_what', back['memo_or_purpose_as_filed'], f'left out {i}: the purpose or memo cell of that line, as filed', 'lines_left_out.tsv', src('left'))
        put(f'X{i}.senator', r['senator'], f'left out {i}: the senator', 'lines_left_out.tsv', src('left'))
    # 3(b) of the owner's note: read from figures.tsv (the cut's own counts of the 19), recounted where the tables allow
    lob_only = [S[b]['senator'] for b in S if b in sp and lob[b] > 0 and emp[b] == 0 and pac[b] <= 0]
    no_emp = [S[b]['senator'] for b in S if b in sp and anyv[b] and emp[b] == 0]
    smallest = sorted(((emp[b] + pac[b] + lob[b], S[b]['senator']) for b in sp if anyv[b]))[:3]
    put('B.lob_only_names', '; '.join(lob_only), 'of the 23, senators whose only line is the lobbyists\'', 'rule M2', src(*LINES, G23))
    put('B.no_emp_names', '; '.join(no_emp), 'of the 19, senators with none on the employees\' line', 'rule M2', src(*LINES, G23))
    put('B.smallest', '; '.join(f'{n} {usd(c)}' for c, n in smallest), 'of the 19, the three smallest sums of the three lines together', 'rule M1', src(*LINES, G23))
    put('B.emp_before_2025_names', F['F.emp_before_2025_only_23_names'], 'of the 23, senators whose gifts on the employees\' line are all dated '
        'before 2025', 'figures.tsv, F.emp_before_2025_only_23_names (and employees_lines.tsv, column date)',
        src('figures', 'emp', G23))
    eb = [S[b]['senator'] for b in S if b in sp and emp[b] > 0 and cents(S[b]['employees_dated_2025_or_later_usd']) == 0]
    late = {}
    for r in tsv(C / 'employees_lines.tsv'):
        if r['bioguide'] in sp:
            late[r['bioguide']] = max(late.get(r['bioguide'], ''), r['date'])
    eb2 = [S[b]['senator'] for b in S if b in sp and emp[b] > 0 and late.get(b, '') < '2025-01-01']
    if '; '.join(eb) != F['F.emp_before_2025_only_23_names'] or eb != eb2:
        stop('the senators whose employees\' gifts are all dated before 2025 differ from figures.tsv')
    put('D.on_file', '2026-11-26', 'the filings on file', 'README.md of the input tables, section Limits, "Dates"', src('readme'))
    put('D.through', '2026-12-09', 'refunds and voids read in reports filed through', 'README.md of the input tables, section Limits, "Dates"', src('readme'))
    # compare with the cut's own figures
    want = {'N.any23': 'F.any_23', 'N.any24': 'F.any_24', 'N.none23': 'F.none_23', 'N.none23_names': 'F.none_23_names',
            'L.emp_n23': 'F.emp_senators', 'L.pac_n23': 'F.pac_senators', 'L.lob_n23': 'F.lob_senators_23', 'L.lob_n24': 'F.lob_senators_24',
            'L.emp_lines': 'F.emp_lines', 'R.senate_any': 'F.senate_any', 'R.senate_emp': 'F.senate_emp', 'R.rest_n': 'F.rest_of_senate_members',
            'R.rest_any': 'F.rest_of_senate_any', 'R.rest_emp': 'F.rest_of_senate_emp', 'K1.n': 'F.emp_campaign_committee_senators',
            'K2.n': 'F.emp_joint_fundraising_committee_senators', 'K3.n': 'F.emp_leadership_PAC_senators', 'P.pac_n': 'F.published_pac_senators',
            'B.lob_only_names': 'F.lob_only_23_names', 'B.no_emp_names': 'F.no_emp_23_names', 'N.spoke': 'F.second_group', 'N.members': 'F.members'}
    money_want = {'L.emp_cents23': 'F.emp_usd', 'L.pac_cents23': 'F.pac_usd', 'L.lob_cents23': 'F.lob_usd_23', 'L.lob_cents24': 'F.lob_usd_24',
                  'L.three_cents23': 'F.three_usd_23', 'K1.cents': 'F.emp_campaign_committee_usd', 'K2.cents': 'F.emp_joint_fundraising_committee_usd',
                  'K3.cents': 'F.emp_leadership_PAC_usd', 'P.emp_cents': 'F.published_emp_usd', 'P.pac_cents': 'F.published_pac_usd'}
    bad = [f'{k} {V[k][0]} / {f} {F[f]}' for k, f in want.items() if V[k][0] != F[f]]
    bad += [f'{k} {V[k][0]} / {f} {F[f]}' for k, f in money_want.items() if int(V[k][0]) != cents(F[f])]
    if smallest and V['B.smallest'][0] != F['F.smallest_three_23']:
        bad.append(f'B.smallest {V["B.smallest"][0]} / F.smallest_three_23 {F["F.smallest_three_23"]}')
    com = RT['Senate Banking, the 24 without Tina Smith']
    rs = RT['the Senate without the 24']
    for k, (row, col) in {'R.com_any_pct': (com, 'share_pct'), 'R.com_emp_pct': (com, 'share_pct_employees'),
                          'R.rest_any_pct': (rs, 'share_pct'), 'R.rest_emp_pct': (rs, 'share_pct_employees')}.items():
        if V[k][0] != row[col]:
            bad.append(f'{k} {V[k][0]} / rates.tsv {row["group"]} {col} {row[col]}')
    for k, (row, col) in {'N.any23': (com, 'with_a_gift_on_any_of_the_three_lines'), 'R.rest_any': (rs, 'with_a_gift_on_any_of_the_three_lines'),
                          'R.rest_emp': (rs, 'with_employees_gifts'), 'L.emp_n23': (com, 'with_employees_gifts')}.items():
        if V[k][0] != row[col]:
            bad.append(f'{k} {V[k][0]} / rates.tsv {row["group"]} {col} {row[col]}')
    for i, kd in enumerate(KINDS, 1):
        r = [x for x in BK if x['group'] == 'the 24 without Tina Smith' and x['line'] == "employees'" and x['kind_of_committee_the_gift_was_made_to'] == kd]
        if len(r) != 1 or cents(r[0]['usd']) != int(V[f'K{i}.cents'][0]) or r[0]['senators'] != V[f'K{i}.n'][0]:
            bad.append(f'K{i} / by_kind_of_committee.tsv')
    if int(V['K.total_cents'][0]) != int(V['L.emp_cents23'][0]):
        bad.append('the kinds do not add to the employees\' line')
    if bad:
        stop('the recount differs from the input tables\' own figures: ' + '; '.join(bad))
    # the tables of record/
    from make_record import wtsv
    wtsv(out / 'record' / 'card_rows.tsv', list(rows[0]), rows)
    wtsv(out / 'record' / 'input_tables.tsv', ['file_in_the_entry', 'file_in_the_cut', 'bytes', 'sha256'], copied)
    wsr = h['ws']
    wtsv(out / 'record' / 'who_spoke.tsv', ['order', 'name_on_roster', 'name_in_the_input_tables', 'bioguide', 'party', 'state', 'spoke',
                                            'label_as_captioned', 'first_label_cue', 'segment', 'segment_sha256', 'captions_sha256',
                                            'roster_sha256'], wsr)
    rec = ['id\tvalue\twhat\thow\tread_from_sha256'] + [f'{k}\t{v}\t{w}\t{hw}\t{rf}' for k, (v, w, hw, rf) in V.items()]
    return V, rec


if __name__ == '__main__':
    sys.exit('money.py is run through make_record.py')
